// SPDX-License-Identifier: GPL-2.0-only
/* RMX1931 Samsung SOFEF03F-M, fixed 60 Hz command mode. */
#include <linux/backlight.h>
#include <linux/delay.h>
#include <linux/gpio/consumer.h>
#include <linux/module.h>
#include <linux/ktime.h>
#include <linux/of.h>
#include <linux/regulator/consumer.h>

#include <drm/display/drm_dsc_helper.h>
#include <drm/drm_mipi_dsi.h>
#include <drm/drm_modes.h>
#include <drm/drm_panel.h>

struct sofef_cmd {
	u8 type, delay, len;
	const u8 *data;
};

#include "panel-samsung-sofef03f-m-data.h"

struct sofef {
	struct drm_panel panel;
	struct mipi_dsi_device *dsi;
	struct drm_dsc_config dsc;
	struct regulator *vddio, *lab;
	struct gpio_desc *reset, *vci, *mode;
	struct backlight_device *bl;
	struct mutex lock; /* Serialize panel power and brightness transfers. */
	bool ready, lit;
};

static struct sofef *to_sofef(struct drm_panel *panel)
{
	return container_of(panel, struct sofef, panel);
}

static int sofef_send(struct sofef *ctx, const struct sofef_cmd *cmd,
		      size_t count, bool lp)
{
	struct mipi_dsi_device *dsi = ctx->dsi;
	size_t i;

	/* Keep vendor long writes even for two-byte payloads. */
	for (i = 0; i < count; i++, cmd++) {
		struct mipi_dsi_msg msg = {
			.channel = dsi->channel,
			.type = cmd->type,
			.flags = lp ? MIPI_DSI_MSG_USE_LPM : 0,
			.tx_buf = cmd->data,
			.tx_len = cmd->len,
		};
		ssize_t ret = dsi->host->ops->transfer(dsi->host, &msg);

		if (ret < 0) {
			dev_err(&dsi->dev, "packet %zu (%02x) failed: %zd\n",
				i, cmd->data[0], ret);
			return ret;
		}
		if (cmd->delay)
			msleep(cmd->delay);
	}
	return 0;
}

static int sofef_brightness(struct backlight_device *bl)
{
	struct sofef *ctx = bl_get_data(bl);
	int level = backlight_get_brightness(bl);
	const char *stage = "ready";
	int ret;

	guard(mutex)(&ctx->lock);
	if (!ctx->ready) {
		if (!level)
			return 0;
		ret = -EAGAIN;
		goto failed;
	}
	if (!ctx->lit) {
		if (!level)
			return 0;
		stage = "29";
		ret = sofef_send(ctx, sofef_light, ARRAY_SIZE(sofef_light), false);
		if (ret)
			goto failed;
		ctx->lit = true;
	}
	stage = "51";
	ret = mipi_dsi_dcs_set_display_brightness_large(ctx->dsi, level);
	if (!ret)
		return 0;
failed:
	dev_err(&ctx->dsi->dev, "RMX1931 backlight level=%d failure=%s:%d\n",
		level, stage, ret);
	return ret;
}

static const struct backlight_ops sofef_bl_ops = {
	.update_status = sofef_brightness,
};

/* Timestamp existing reset operations; no extra reset transition. */
static int sofef_reset_trace(struct sofef *ctx, int logical, bool direction)
{
	int ret = direction ? gpiod_direction_output(ctx->reset, logical) :
		gpiod_set_value_cansleep(ctx->reset, logical);
	u64 ns = ktime_get_ns();
	int raw = ret ? -1 : gpiod_get_raw_value_cansleep(ctx->reset);

	dev_info(&ctx->dsi->dev,
		 "RMX1931 DSI_RESET ns=%llu direction=%u logical_cmd=%d active_low=%u raw_readback=%d ret=%d\n",
		 ns, direction, logical, gpiod_is_active_low(ctx->reset), raw, ret);
	return ret;
}

static void sofef_power_off(struct sofef *ctx)
{
	ctx->ready = false;
	ctx->lit = false;
	sofef_reset_trace(ctx, 1, true);
	msleep(22);
	gpiod_direction_output(ctx->mode, 0);
	usleep_range(1000, 2000);
	gpiod_direction_output(ctx->vci, 0);
	usleep_range(1000, 2000);
	regulator_disable(ctx->lab);
	regulator_disable(ctx->vddio);
}

static void sofef_trace_rails(struct sofef *ctx, const char *phase)
{
	int vddio = regulator_is_enabled(ctx->vddio);
	int lab = regulator_is_enabled(ctx->lab);

	dev_info(&ctx->dsi->dev,
		 "RMX1931 DSI_RAILS phase=%s ns=%llu vddio_enabled=%d lab_enabled=%d\n",
		 phase, ktime_get_ns(), vddio, lab);
}

static int sofef_prepare(struct drm_panel *panel)
{
	struct sofef *ctx = to_sofef(panel);
	struct drm_dsc_picture_parameter_set pps;
	const char *stage = "vddio";
	int ret;

	guard(mutex)(&ctx->lock);
	/* The DSI host computes the encoder settings before panel prepare. */
	drm_dsc_pps_payload_pack(&pps, &ctx->dsc);
	if (memcmp(&pps, sofef_on[1].data + 1, sizeof(pps))) {
		dev_err(panel->dev, "RMX1931 prepare failed=dsc:%d\n", -EINVAL);
		return -EINVAL;
	}

	sofef_trace_rails(ctx, "before-enable");
	ret = regulator_enable(ctx->vddio);
	if (ret)
		goto report;
	msleep(20);
	stage = "lab";
	ret = regulator_enable(ctx->lab);
	if (ret) {
		regulator_disable(ctx->vddio);
		goto report;
	}
	usleep_range(1000, 2000);
	stage = "vci";
	ret = gpiod_direction_output(ctx->vci, 1);
	if (ret)
		goto fail;
	usleep_range(1000, 2000);
	stage = "mode";
	ret = gpiod_direction_output(ctx->mode, 1);
	if (ret)
		goto fail;
	usleep_range(1000, 2000);
	/* Active-low reset, physical high / low / high. */
	sofef_trace_rails(ctx, "before-reset");
	stage = "reset";
	ret = sofef_reset_trace(ctx, 0, true);
	if (ret)
		goto fail;
	usleep_range(5000, 6000);
	ret = sofef_reset_trace(ctx, 1, false);
	if (ret)
		goto fail;
	usleep_range(10000, 11000);
	ret = sofef_reset_trace(ctx, 0, false);
	if (ret)
		goto fail;
	msleep(20);
	stage = "init";
	ret = sofef_send(ctx, sofef_on, ARRAY_SIZE(sofef_on), true);
	if (ret)
		goto fail;
	sofef_trace_rails(ctx, "prepared");
	ctx->ready = true;
	dev_info(panel->dev, "RMX1931 panel prepared\n");
	return 0;
fail:
	sofef_power_off(ctx);
report:
	dev_err(panel->dev, "RMX1931 prepare failed=%s:%d\n", stage, ret);
	return ret;
}

static int sofef_enable(struct drm_panel *panel)
{
	return backlight_enable(to_sofef(panel)->bl);
}

static int sofef_disable(struct drm_panel *panel)
{
	return backlight_disable(to_sofef(panel)->bl);
}

static int sofef_unprepare(struct drm_panel *panel)
{
	struct sofef *ctx = to_sofef(panel);

	guard(mutex)(&ctx->lock);
	dev_info(panel->dev, "RMX1931 panel unprepare\n");
	if (ctx->ready) {
		sofef_send(ctx, sofef_off, ARRAY_SIZE(sofef_off), true);
		sofef_power_off(ctx);
	}
	return 0;
}

static const struct drm_display_mode sofef_mode = {
	.clock = (1144 * 2428 * 60 + 500) / 1000,
	.hdisplay = 1080, .hsync_start = 1112, .hsync_end = 1128, .htotal = 1144,
	.vdisplay = 2400, .vsync_start = 2412, .vsync_end = 2416, .vtotal = 2428,
	.type = DRM_MODE_TYPE_DRIVER | DRM_MODE_TYPE_PREFERRED,
};

static int sofef_get_modes(struct drm_panel *panel, struct drm_connector *connector)
{
	struct drm_display_mode *mode = drm_mode_duplicate(connector->dev, &sofef_mode);

	if (!mode)
		return -ENOMEM;
	drm_mode_set_name(mode);
	drm_mode_probed_add(connector, mode);
	connector->display_info.width_mm = 68;
	connector->display_info.height_mm = 152;
	return 1;
}

static const struct drm_panel_funcs sofef_funcs = {
	.prepare = sofef_prepare,
	.enable = sofef_enable,
	.disable = sofef_disable,
	.unprepare = sofef_unprepare,
	.get_modes = sofef_get_modes,
};

static int sofef_probe(struct mipi_dsi_device *dsi)
{
	struct device *dev = &dsi->dev;
	struct backlight_properties props = {
		.type = BACKLIGHT_RAW,
		.max_brightness = 1023,
	};
	struct sofef *ctx;
	int ret;

	if (!of_machine_is_compatible("realme,rmx1931"))
		return -ENODEV;
	ctx = devm_drm_panel_alloc(dev, struct sofef, panel, &sofef_funcs,
				   DRM_MODE_CONNECTOR_DSI);
	if (IS_ERR(ctx))
		return PTR_ERR(ctx);
	mutex_init(&ctx->lock);
	ctx->dsi = dsi;
	ctx->panel.prepare_prev_first = true;
	ctx->vddio = devm_regulator_get(dev, "vddio");
	if (IS_ERR(ctx->vddio))
		return dev_err_probe(dev, PTR_ERR(ctx->vddio), "vddio\n");
	ctx->lab = devm_regulator_get(dev, "lab");
	if (IS_ERR(ctx->lab))
		return dev_err_probe(dev, PTR_ERR(ctx->lab), "lab\n");
	ret = regulator_set_voltage(ctx->vddio, 1800000, 1800000);
	if (ret)
		return ret;
	ret = regulator_set_voltage(ctx->lab, 3000000, 3000000);
	if (ret)
		return ret;
	ctx->reset = devm_gpiod_get(dev, "reset", GPIOD_ASIS);
	if (IS_ERR(ctx->reset))
		return dev_err_probe(dev, PTR_ERR(ctx->reset), "reset\n");
	ctx->mode = devm_gpiod_get(dev, "mode", GPIOD_ASIS);
	if (IS_ERR(ctx->mode))
		return dev_err_probe(dev, PTR_ERR(ctx->mode), "mode\n");
	ctx->vci = devm_gpiod_get(dev, "vci", GPIOD_ASIS);
	if (IS_ERR(ctx->vci))
		return dev_err_probe(dev, PTR_ERR(ctx->vci), "vci\n");

	ctx->dsc = (struct drm_dsc_config) {
		.dsc_version_major = 1, .dsc_version_minor = 1,
		.slice_height = 30, .slice_width = 540, .slice_count = 2,
		.bits_per_component = 8, .bits_per_pixel = 8 << 4,
		.block_pred_enable = true,
	};
	dsi->dsc = &ctx->dsc;
	dsi->lanes = 4;
	dsi->format = MIPI_DSI_FMT_RGB888;
	/* The stock SOFEF03F-M profile does not force the clock lane to HS. */
	dsi->mode_flags = MIPI_DSI_CLOCK_NON_CONTINUOUS;
	/* Stock RMX1931 leaves DSI_EOT_PACKET_CTRL.TX_EOT_APPEND clear. */
	if (of_machine_is_compatible("realme,rmx1931"))
		dsi->mode_flags |= MIPI_DSI_MODE_NO_EOT_PACKET;
	mipi_dsi_set_drvdata(dsi, ctx);
	ctx->bl = devm_backlight_device_register(dev, "rmx1931-panel", dev, ctx,
						 &sofef_bl_ops, &props);
	if (IS_ERR(ctx->bl))
		return PTR_ERR(ctx->bl);
	drm_panel_add(&ctx->panel);
	ret = mipi_dsi_attach(dsi);
	if (ret)
		drm_panel_remove(&ctx->panel);
	return ret;
}

static void sofef_remove(struct mipi_dsi_device *dsi)
{
	struct sofef *ctx = mipi_dsi_get_drvdata(dsi);

	drm_panel_disable(&ctx->panel);
	drm_panel_unprepare(&ctx->panel);
	mipi_dsi_detach(dsi);
	drm_panel_remove(&ctx->panel);
}

static const struct of_device_id sofef_match[] = {
	{ .compatible = "samsung,sofef03f-m" },
	{}
};
MODULE_DEVICE_TABLE(of, sofef_match);

static struct mipi_dsi_driver sofef_driver = {
	.probe = sofef_probe,
	.remove = sofef_remove,
	.driver = {
		.name = "panel-samsung-sofef03f-m",
		.of_match_table = sofef_match,
	},
};
module_mipi_dsi_driver(sofef_driver);

MODULE_DESCRIPTION("Samsung SOFEF03F-M RMX1931 panel");
MODULE_LICENSE("GPL");
