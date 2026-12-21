// SPDX-License-Identifier: GPL-2.0-only
/* Synaptics S3706-family: RMX1931 supplies verified defaults. */
#include <linux/delay.h>
#include <linux/bitops.h>
#include <linux/gpio/consumer.h>
#include <linux/i2c.h>
#include <linux/input/mt.h>
#include <linux/interrupt.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/regulator/consumer.h>
#include <linux/unaligned.h>

#define S3706_RECORD	8
#define S3706_STATUS	0x06
#define S3706_OBJECTS	0x08
#define S3706_ATTENTION	0x0b
#define S3706_CONTROL	0x0d
#define S3706_IRQ_MASK	0x0e
#define S3706_TOUCH	BIT(2)

struct s3706 {
	struct i2c_client *client;
	struct input_dev *input;
	struct gpio_desc *reset;
	struct regulator *vdd;
	struct regulator *vio;
	bool powered;
	bool contact_seen;
	bool strict_identity;
	unsigned int slots;
	unsigned int max_x;
	unsigned int max_y;
	unsigned int max_contacts;
	unsigned long reported_slots;
	u64 frames;
	u64 releases;
};

static int s3706_read(struct s3706 *ts, u8 reg, void *buf, u16 len)
{
	struct i2c_client *client = ts->client;
	struct i2c_msg msgs[] = {
		{ .addr = client->addr, .len = 1, .buf = &reg },
		{ .addr = client->addr, .flags = I2C_M_RD, .len = len, .buf = buf },
	};
	int ret = i2c_transfer(client->adapter, msgs, ARRAY_SIZE(msgs));

	return ret < 0 ? ret : ret == ARRAY_SIZE(msgs) ? 0 : -EIO;
}

static int s3706_write(struct s3706 *ts, u8 reg, u8 val)
{
	u8 msg[] = { reg, val };
	int ret = i2c_master_send(ts->client, msg, sizeof(msg));

	return ret < 0 ? ret : ret == sizeof(msg) ? 0 : -EIO;
}

static int s3706_configure(struct s3706 *ts)
{
	static const struct {
		u8 reg;
		u8 expected[4];
	} checks[] = {
		{ 0xdd, { 0x49, 0x00, 0x13, 0x08 } }, /* F12 */
		{ 0xe3, { 0x2a, 0x21, 0x0d, 0x06 } }, /* F01 */
		{ 0xe9, { 0x22, 0x00, 0x0c, 0x00 } }, /* F34 */
		{ 0x13, { 0x37, 0x04, 0x5f, 0x09 } }, /* X and Y limits */
		{ 0x0c, { 0xcc, 0x18, 0x30, 0x13 } }, /* Firmware ID */
	};
	u8 data[4], ctrl;
	int i, ret;

	ret = s3706_write(ts, 0xff, 0);
	if (ret)
		return ret;

	if (ts->strict_identity) {
		for (i = 0; i < ARRAY_SIZE(checks); i++) {
			ret = s3706_read(ts, checks[i].reg, data, sizeof(data));
			if (ret)
				return ret;
			if (memcmp(data, checks[i].expected, sizeof(data)))
				return -ENODEV;
		}
	}

	ret = s3706_read(ts, S3706_STATUS, data, 1);
	if (ret)
		return ret;
	/* Reject flash programming, CRC and other error states. */
	if (data[0] & BIT(6) || (data[0] & 0x0f) > 1)
		return -EIO;

	ret = s3706_read(ts, S3706_CONTROL, &ctrl, 1);
	if (ret)
		return ret;
	ret = s3706_write(ts, S3706_CONTROL, (ctrl & 0xf8) | BIT(7));
	if (ret)
		return ret;
	ret = s3706_read(ts, S3706_STATUS + 1, data, 1);
	if (ret)
		return ret;
	return s3706_write(ts, S3706_IRQ_MASK, S3706_TOUCH);
}

static void s3706_power_off(void *arg)
{
	struct s3706 *ts = arg;

	if (!ts->powered)
		return;
	gpiod_set_value_cansleep(ts->reset, 1);
	regulator_disable(ts->vio);
	regulator_disable(ts->vdd);
	ts->powered = false;
}

static int s3706_start(struct s3706 *ts)
{
	int ret;

	ret = regulator_enable(ts->vdd);
	if (ret)
		return ret;
	/* Board VIO regulator includes the 10 ms reset hold time. */
	ret = regulator_enable(ts->vio);
	if (ret) {
		regulator_disable(ts->vdd);
		return ret;
	}
	ts->powered = true;
	ret = gpiod_set_value_cansleep(ts->reset, 0);
	if (!ret) {
		msleep(80);
		ret = s3706_configure(ts);
	}
	if (ret)
		s3706_power_off(ts);
	return ret;
}

static void s3706_sync(struct s3706 *ts)
{
	input_mt_sync_frame(ts->input);
	input_sync(ts->input);
}

static void s3706_log_stats(struct s3706 *ts)
{
	dev_info(&ts->client->dev,
		 "S3706 stats frames=%llu max_contacts=%u releases=%llu\n",
		 (unsigned long long)ts->frames, ts->max_contacts,
		 (unsigned long long)ts->releases);
}

static void s3706_release_slots(struct s3706 *ts)
{
	if (ts->reported_slots) {
		ts->releases += hweight_long(ts->reported_slots);
		ts->reported_slots = 0;
		s3706_log_stats(ts);
	}
	s3706_sync(ts);
}

static int s3706_frame(struct s3706 *ts)
{
	u8 objects[10 * S3706_RECORD], data[2];
	unsigned long active, reported = 0, released;
	unsigned int contacts;
	bool log_stats = false;
	int slot, ret;

	ret = s3706_read(ts, S3706_STATUS, data, sizeof(data));
	if (ret)
		return ret;
	if (data[0])
		return -EIO;
	if (!(data[1] & S3706_TOUCH))
		return 0;

	ret = s3706_read(ts, S3706_ATTENTION, data, sizeof(data));
	if (ret)
		return ret;
	active = get_unaligned_le16(data) & GENMASK(ts->slots - 1, 0);
	if (active) {
		ret = s3706_read(ts, S3706_OBJECTS, objects,
				  fls(active) * S3706_RECORD);
		if (ret)
			return ret;
	}

	for_each_set_bit(slot, &active, ts->slots) {
		const u8 *obj = objects + slot * S3706_RECORD;
		u16 x = get_unaligned_le16(obj + 1) & 0xfff;
		u16 y = get_unaligned_le16(obj + 3) & 0xfff;

		if (!obj[0] || x > ts->max_x || y > ts->max_y)
			continue;
		reported |= BIT(slot);
		input_mt_slot(ts->input, slot);
		input_mt_report_slot_state(ts->input, MT_TOOL_FINGER, true);
		input_report_abs(ts->input, ABS_MT_POSITION_X, x);
		input_report_abs(ts->input, ABS_MT_POSITION_Y, y);
		input_report_abs(ts->input, ABS_MT_PRESSURE, obj[5]);
		if (!ts->contact_seen) {
			ts->contact_seen = true;
			dev_info(&ts->client->dev, "S3706 contact detected\n");
		}
	}
	ts->frames++;
	released = ts->reported_slots & ~reported;
	ts->releases += hweight_long(released);
	ts->reported_slots = reported;
	contacts = hweight_long(reported);
	if (contacts > ts->max_contacts) {
		ts->max_contacts = contacts;
		log_stats = true;
	}
	if (released || !(ts->frames % 32))
		log_stats = true;
	if (log_stats)
		s3706_log_stats(ts);
	s3706_sync(ts);
	return 0;
}

static irqreturn_t s3706_irq(int irq, void *arg)
{
	struct s3706 *ts = arg;

	if (s3706_frame(ts)) {
		s3706_release_slots(ts);
		dev_err_ratelimited(&ts->client->dev, "S3706 frame error\n");
		msleep(20);
	}
	return IRQ_HANDLED;
}

static int s3706_probe(struct i2c_client *client)
{
	struct device *dev = &client->dev;
	struct input_dev *input;
	struct s3706 *ts;
	int ret;

	if (!of_machine_is_compatible("realme,rmx1931") ||
	    client->addr != 0x20 || client->irq <= 0 ||
	    !i2c_check_functionality(client->adapter, I2C_FUNC_I2C))
		return -ENODEV;

	ts = devm_kzalloc(dev, sizeof(*ts), GFP_KERNEL);
	if (!ts)
		return -ENOMEM;
	ts->client = client;
	i2c_set_clientdata(client, ts);
	ts->slots = 10;
	ts->max_x = 1079;
	ts->max_y = 2399;
	device_property_read_u32(dev, "synaptics,slots", &ts->slots);
	device_property_read_u32(dev, "synaptics,x-max", &ts->max_x);
	device_property_read_u32(dev, "synaptics,y-max", &ts->max_y);
	ts->strict_identity = device_property_read_bool(dev,
							"synaptics,strict-identity");
	if (!ts->slots || ts->slots > 10)
		return dev_err_probe(dev, -EINVAL, "Invalid S3706 slot count\n");
	if (!ts->max_x || !ts->max_y)
		return dev_err_probe(dev, -EINVAL, "Invalid S3706 axes\n");
	ts->reset = devm_gpiod_get(dev, "reset", GPIOD_OUT_HIGH);
	if (IS_ERR(ts->reset))
		return dev_err_probe(dev, PTR_ERR(ts->reset), "S3706 reset\n");
	ts->vdd = devm_regulator_get(dev, "vdd");
	if (IS_ERR(ts->vdd))
		return dev_err_probe(dev, PTR_ERR(ts->vdd), "S3706 VDD\n");
	ts->vio = devm_regulator_get(dev, "vio");
	if (IS_ERR(ts->vio))
		return dev_err_probe(dev, PTR_ERR(ts->vio), "S3706 VIO\n");

	ret = s3706_start(ts);
	if (ret)
		return dev_err_probe(dev, ret, "S3706 startup failed\n");
	ret = devm_add_action_or_reset(dev, s3706_power_off, ts);
	if (ret)
		return ret;

	input = devm_input_allocate_device(dev);
	if (!input)
		return -ENOMEM;
	ts->input = input;
	input->name = "Synaptics S3706";
	input->id.bustype = BUS_I2C;
	input_set_abs_params(input, ABS_MT_POSITION_X, 0, ts->max_x, 0, 0);
	input_set_abs_params(input, ABS_MT_POSITION_Y, 0, ts->max_y, 0, 0);
	input_set_abs_params(input, ABS_MT_PRESSURE, 0, 255, 0, 0);
	ret = input_mt_init_slots(input, ts->slots,
				  INPUT_MT_DIRECT | INPUT_MT_DROP_UNUSED);
	if (ret)
		return ret;
	ret = input_register_device(input);
	if (ret)
		return ret;
	ret = devm_request_threaded_irq(dev, client->irq, NULL, s3706_irq,
					IRQF_ONESHOT, "rmx1931-s3706", ts);
	if (ret)
		return dev_err_probe(dev, ret, "S3706 IRQ failed\n");
	return 0;
}

static int s3706_suspend(struct device *dev)
{
	struct s3706 *ts = dev_get_drvdata(dev);

	disable_irq(ts->client->irq);
	s3706_release_slots(ts);
	s3706_power_off(ts);
	return 0;
}

static int s3706_resume(struct device *dev)
{
	struct s3706 *ts = dev_get_drvdata(dev);
	int ret = s3706_start(ts);

	if (!ret)
		enable_irq(ts->client->irq);
	return ret;
}

static DEFINE_SIMPLE_DEV_PM_OPS(s3706_pm, s3706_suspend, s3706_resume);

static const struct of_device_id s3706_match[] = {
	{ .compatible = "realme,rmx1931-s3706" },
	{ .compatible = "synaptics-s3706" },
	{}
};
MODULE_DEVICE_TABLE(of, s3706_match);

static struct i2c_driver s3706_driver = {
	.driver = {
		.name = "rmx1931-s3706",
		.of_match_table = s3706_match,
		.pm = pm_sleep_ptr(&s3706_pm),
	},
	.probe = s3706_probe,
};
module_i2c_driver(s3706_driver);

MODULE_DESCRIPTION("Realme X2 Pro S3706 multitouch driver");
MODULE_LICENSE("GPL");
