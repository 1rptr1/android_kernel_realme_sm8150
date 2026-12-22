# Diagnostic hardware runs — 2026-12-22

## Final device state

Original Android 14 boot restored after three diagnostic boots. TWRP
readback matched original boot
`b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`
and unchanged DTBO
`76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`.
After reboot, ADB reported Android `14`, `sys.boot_completed=1`, kernel
`4.14.348-openela-perf+`, and boot animation `stopped`.

## Procedure actually performed

The user explicitly accepted the recovery prerequisite before installation.
TWRP 3.7.0_12-0 identified RMX1931L1, 100663296-byte boot partition.
Original boot/DTBO and both transferred ZIP hashes passed preflight.
One diagnostic install used ZIP
`b25ee421cd7507071cf66cc34f63c442205d07e1482857a7fd83fdb2277b7029`.
Boot readback matched
`f3378eb321d515664a4ad5450f49767605e3d70f1842f2eec86d94173c09b139`.
Three boots used that same image without reflashing between them; all returned
automatically to TWRP. Boot and DTBO hashes were checked after each return.
The paired restore ZIP
`1c03a5ad629c5e0c90f7c21588edd3ab0661fdf366337b4c0c1400f84bba35f5`
was re-transferred to recovery RAM and verified, then installed once after
run 3. No DTBO writes or kernel behavior changes were made during the tests.

Successful recovery in these runs does not prove lock-independent recovery
for a future stalled read. Hardware key behavior was not exercised by Codex.

## Per-boot observations and held-state measurements

Visual observations below are user reports made during each run. No film was
provided or reviewed; do not equate an absent line with a correctly displayed
four-band pattern.

| Run | User-reported visual outcome | CTL starts / retained | Worker / underflow-worker / reset entries at held | End-of-hold DCS results |
| --- | --- | --- | --- | --- |
| 1 | Very thin grey line in middle, staying, with Realme logo visible. | 17 / 16 | 0 / 0 / 1 | `0x0A`: `ret=-110`, length 0; later commands aborted. Inconclusive. |
| 2 | Brief ~2 mm grey line; user subsequently clarified that the screen then went black. | 16 / 16 | 0 / 0 / 1 | `0x0A`, `0x0E`, `0x0F`, `0x05`: return/length 1, each byte `0x9c`. |
| 3 | “no line”. Logo state and correct pattern visibility not confirmed. | 15 / 15 | 0 / 0 / 1 | Same four commands each return/length 1 and byte `0x9c`. |

Held CTL/PP/frame-done callback counts agree: 17/17/17, 16/16/16,
15/15/15 respectively. These are callbacks, not panel acknowledgements.
Repeated debugfs aliases expose duplicate samples; they are not extra boots
or additional panel-read attempts. Skipped-already-attempted records follow
the one actual intervention per boot.

The reset entry timestamp remains the same across prewrite/postwrite/sent/held
within each run: run 1 `1129181926 ns`, run 2 `791349374 ns`, run 3
`765065989 ns`. Error-worker count, underflow-worker count and last error
remain zero in captured snapshots before the intervention. No additional
soft-reset entry was recorded during that passive window. These counters do
not exclude every unobserved/transient hardware error or measure reset
completion.

The retained kick samples show FIFO `0x11111010`, status `0x00000000`,
interrupt word `0x02000200`. The documented CMD_MDP_FIFO_UNDERFLOW bit 7
and CMD_DMA_FIFO_UNDERFLOW bit 10 are clear in that FIFO value. Run 1's
seventeenth kick is outside FIFO retention. Live held MDP clock reads are
200000000 Hz and software core vote is 165201120 Hz (max 460000000 Hz).
Exact first-kick hardware clock rate remains unavailable.

Framebuffer CPU readback at held is 10444800 bytes in all runs, SHA-256
`af89422ad985859a38fe259fa5897ea8c902cfefac92f67060ca1b42aee924ba`.
Runs 1/2 have matching sent hashes. Run 3 has sent phase delimiters but no
captured sent `FB_CONTENT` hash line; do not assume it was measured. CPU
readback is not device-side fetch or panel-delivery proof.

## Panel-read caution and predetermined interpretation

Run 1's timeout is not a valid panel status. Its status word changes from
`0x0` to `0x13` during the intervention; preserve that change without
inventing a cause. Runs 2/3 return the same byte for four different commands.
Those are raw transport results, **not a verified clean-panel verdict**;
validate readback freshness/command association before decoding their meaning.

The proposed underflow-worker/reset explanation is not supported by the
recorded passive counts in these boots. Do not disable reset handling on
this evidence. Preserve the predetermined next-step table: failed read means
no conclusion/no behavior change. Route decoding and panel-read validation
can proceed source-only; no mixer split or other new hardware experiment is
authorized by this report.

## Capture integrity

Raw capture directory in the parent workspace:
`kernel-out/capture-f3378eb321d5-20261222-hOSAJp/`.

| File | SHA-256 |
| --- | --- |
| run1.log | `0b9239de79e41edf4c98c660b5334cc906012adaadd81bc4cdb2c760fc03b165` |
| run2.log | `27a23457b39ebd930f24964172243b3ecb3e76c31665c536f0b61e91e0f57978` |
| run3.log | `ed947d6cc1626dea40e3d30dc43bfb706c4327064431794cae54d62dd9284b40` |

Host receipt timestamps are not kernel event timestamps. The host observer
was extended to continue through the final intervention rather than stop at
held. Run 1 ended with a host `tcsetattr` EIO on USB removal after capturing
held and intervention results; expected-disconnect cleanup was fixed for
runs 2/3, which exited successfully. This changed only the host listener,
not the flashed image. Capture contents are retained unchanged.
