// SPDX-License-Identifier: GPL-2.0-only
#include <assert.h>
#include <stdio.h>

#include "../../drivers/gpu/drm/msm/dsi/rmx1931_readback.h"

int main(void)
{
	unsigned int n;

	assert(rmx1931_check_short_dcs(0, 0, 4, 0x21, 0) == RMX_RX_NO_CLEAR);
	assert(rmx1931_check_short_dcs(1, 4, 4, 0x21, 0) == RMX_RX_CLEAR_NOT_EMPTY);
	assert(rmx1931_check_short_dcs(1, 0, 0, 0x21, 0) == RMX_RX_NO_DATA);
	for (n = 1; n <= 255; n++) {
		if (n != 4)
			assert(rmx1931_check_short_dcs(1, 0, n, 0x21, 0) ==
			       RMX_RX_UNSUPPORTED_COUNT);
	}
	assert(rmx1931_check_short_dcs(1, 0, 4, 0x21, 0) == RMX_RX_VALID);
	assert(rmx1931_check_short_dcs(1, 0, 4, 0x61, 1) == RMX_RX_VALID);
	assert(rmx1931_check_short_dcs(1, 0, 4, 0x61, 0) == RMX_RX_WRONG_CHANNEL);
	assert(rmx1931_check_short_dcs(1, 0, 4, 0x11, 0) == RMX_RX_WRONG_TYPE);
	assert(rmx1931_check_short_dcs(1, 0, 4, 0x02, 0) == RMX_RX_WRONG_TYPE);
	assert(rmx1931_check_short_dcs(1, 0, 4, 0x1c, 0) == RMX_RX_WRONG_TYPE);
	assert(rmx1931_check_short_dcs(1, 0, 4, 0x22, 0) == RMX_RX_WRONG_TYPE);
	puts("PASS: diagnostic DCS clear/count/channel/type validation");
	return 0;
}
