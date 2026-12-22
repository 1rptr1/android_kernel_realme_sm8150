# One-shot DCS readback-validation diagnostic — 2026-12-22

Built and hash-verified, **not flashed**. Last verified phone installation
remains original Android 14. Review this diff before another device test.

## Scope and baseline

This candidate is based on the already-tested same-VIG0 two-rectangle split;
it does not change or revert that geometry. Clock policy, DSC/PPS, reset
handling, timed recovery, hold duration and initramfs control flow are unchanged.
The panel-read intervention remains once per active host per boot, last after
the passive held snapshot, command/device trylocked, fail-fast without retry.

Only this explicitly active RMX1931 intervention uses the new one-byte parser.
Ordinary DCS reads retain their existing parser and behavior. The earlier
generic short-read uninitialized-tail defect is not silently fixed for all
callers: this diagnostic bypasses that copy path and uses initialized bounded
storage instead. No second-SSPP resource-policy change is bundled.

## Requests and telemetry

Fixed command permutation versus the previous image:
`0x0C, 0x05, 0x0F, 0x0E, 0x0A` (pixel format first, power mode last).
No hardcoded expected pixel-format byte is assumed for this panel. A failed
first command aborts all remaining commands, as before; this is not a retry
or an attempt to force a successful power-mode result.

For each attempted command the existing PANEL_READ return/length/value and
status/FIFO/interrupt words remain. A new PANEL_RX line adds:

- Command and four bytes of the CPU-built DCS-read DMA header, with tx_seen.
  This confirms construction, not what actually crossed the wire.
- Raw readback control and DATA0..3 before transfer preparation.
- Readback control immediately after the existing clear sequence; clear_seen
  distinguishes a missing/unsupported clear from a measured zero count.
- Readback control/count, DATA0..3 and parsed four-byte response header after
  successful request TX, with rx_seen. On a TX failure, raw registers are
  still sampled after restore but rx_seen remains zero and parsed_header is
  not evidence of a response.
- Numeric framing/count check result, defined below.

The successful-TX count/header capture is before normal transfer restoration;
status-after is sampled after restore. These are distinct points, not an
atomic hardware snapshot. Count uses RDBK_DATA_CTRL[23:16] from this tree.
Short response header byte order matches the existing parser's ntohl path:
DATA0 bits31:24 are Data ID, bits23:16 are the one-byte payload.

The debugfs endpoint preallocates a 16 KiB seq_file buffer before show() so
the expanded bounded report fits without seq-file growth replaying a
side-effecting show. Aliases still report already-attempted rather than
reissuing commands. This does not make a later seek/reopen a retry mechanism.

## Conservative one-byte framing/count policy

| check | Meaning | Result |
| --- | --- | --- |
| 0 | Unchecked: TX/preparation did not reach the diagnostic parser | Preserve original transfer failure; raw words are not a response |
| 1 | No clear observed | -EPROTO; abort |
| 2 | Hardware count nonzero immediately after clear | -EPROTO; abort |
| 3 | Hardware count zero after request TX | -ENODATA; abort |
| 4 | Count other than four bytes | -EPROTO; abort, unverified framing |
| 5 | Response VC differs from requested channel | -EPROTO; abort |
| 6 | Response type is not one-byte DCS short response 0x21 | -EPROTO; abort |
| 7 | Observed clear-to-zero, count4, correct VC/type | Copy only header byte1, return1 |

Count8 (possible ACK-plus-response) is deliberately rejected as unsupported
framing, not interpreted as a definite panel fault. ACK/error, generic,
two-byte, long and partial responses do not pass this one-byte policy.
No ECC checking, command echo, electrical validation or proof of command
association is added. A repeated 0x9c can still pass these framing checks;
that does not establish a healthy panel or settle freshness by itself.

## Predefined interpretation

| Outcome | Meaning / next step |
| --- | --- |
| TX timeout/preparation failure | Inconclusive; retain tx_seen/clear_seen/rx_seen and raw words. No geometry/reset change from this result. |
| No count progression, wrong type/channel, partial/unsupported framing | Prior payload cannot be trusted. Inspect the observed raw framing before proposing a narrowly scoped RX change. |
| Different valid payload for 0x0C, later commands return distinct values | Stronger evidence of independent command responses; verify panel-defined meanings before interpreting power/link state. |
| All payloads 0x9c even after order change | Still suspicious, even if framing passes. Compare CPU request bytes and clear/count/header progression; do not declare all registers healthy. |
| Four visible grey bands | Display success criterion only; the read result is separately evaluated. A line/no line remains failure. |

## Verification and review files

[Incremental diff](readback-validation.patch), against commit 58d18d5ff.
[Build log](build-readback.log). The actual policy header is host-tested via
`bash tools/rmx1931/check-readback.sh`: no-clear, uncleared count, zero count,
all unsupported counts 1..255, correct/incorrect VC, ACK, generic, long and
two-byte response types. ARM64 compilation, panel/PPS, pattern and replay
checks pass. These are functional/compile checks, not runtime evidence.

## New paired package

Parent workspace directory: `kernel-out/rmx1931-6.18-diagnostic/a8000dc95984`.

| File | SHA-256 |
| --- | --- |
| RMX1931-DIAG-6.18.zip | `2a449a695f1d7597b4b3011403a571b36a2b01faa37b06a95a2645b41a75031b` |
| RMX1931-RESTORE-4.14.zip | `9e69ab6294b3b0a50e6f1a1bca0665f4069adcffae6b0b86abf76d9db954163a` |
| boot-diagnostic.img | `a8000dc95984cde79a180c3f54db0a23aba06b0378ab9400e1b047a4a6b84b77` |

All seven manifest entries and the unpacked diagnostic/restore payloads
verified. Restore payload is pinned original
`b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`.
Use this exact pair; the previous split restore expects a different boot hash.
Neither package writes DTBO. Normal-shutdown recovery is still not independent
of display locks; userspace timeout is not guaranteed kernel cancellation.
