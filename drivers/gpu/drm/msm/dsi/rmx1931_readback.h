/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef RMX1931_READBACK_H
#define RMX1931_READBACK_H

/* Diagnostic-only one-byte DCS policy, independent of MMIO for host tests.
 * An eight-byte ACK+response layout is deliberately unverified here.
 * This checks framing/count progression, not ECC or command association.
 */
enum rmx1931_rx_result {
	RMX_RX_UNCHECKED,
	RMX_RX_NO_CLEAR,
	RMX_RX_CLEAR_NOT_EMPTY,
	RMX_RX_NO_DATA,
	RMX_RX_UNSUPPORTED_COUNT,
	RMX_RX_WRONG_CHANNEL,
	RMX_RX_WRONG_TYPE,
	RMX_RX_VALID,
};

static inline enum rmx1931_rx_result
rmx1931_check_short_dcs(int clear_seen, unsigned int cleared_count,
		       unsigned int count, unsigned char data_id,
		       unsigned int channel)
{
	if (!clear_seen)
		return RMX_RX_NO_CLEAR;
	if (cleared_count)
		return RMX_RX_CLEAR_NOT_EMPTY;
	if (!count)
		return RMX_RX_NO_DATA;
	if (count != 4)
		return RMX_RX_UNSUPPORTED_COUNT;
	if ((data_id >> 6) != channel)
		return RMX_RX_WRONG_CHANNEL;
	/* 0x21 is a one-byte DCS short-read response. */
	if ((data_id & 0x3f) != 0x21)
		return RMX_RX_WRONG_TYPE;
	return RMX_RX_VALID;
}
#endif
