**Current handoff:** [23 December results and archived captures](runs-20261223/README.md). The sections below describe earlier candidates.

# Diagnostic package review — 2026-12-22

## Readback-validation candidate — not flashed

[Review contract and new package pair](readback-validation.md),
[incremental diff](readback-validation.patch), [build log](build-readback.log).
Changes only the once-last intervention: contrasting 0x0C first, raw
request/readback/count recording, and conservative one-byte framing checks.
Geometry, clocks, reset and recovery behavior remain unchanged. The prior
same-SSPP split stays in this baseline; no two-SSPP experiment is included.

## Post-split source investigation

[Findings](post-split-investigation.md) and [comparison script](compare-dsc-dsi.py).
PPS, sampled DSC configuration and normalized mux selectors match. DCS
receive validation remains inadequate to trust the repeated 0x9c responses.
A true two-SSPP change requires resource-managed allocation, not another
multirect flag. No new image or flash; last verified system is Android 14.

## Split candidate tested; original system restored

[One-run result](split-run1-results.md) and [raw measurement excerpts](split-run1-measurements.log).
The user reported a persistent ~2 mm grey/gibberish band with the Realme
logo, supported by a supplied still photo. No four bands: not a success.
Seam=540 with two mixers, both VIG0 rectangles and EXT3 staging were captured.
Timed recovery and paired restoration succeeded; Android 14 boot completion
and original boot/DTBO hashes verified. Earlier not-flashed wording below
describes the pre-test review checkpoint. No second split test was performed.

## Mixer-boundary candidate, not yet flashed

Latest [four findings](split-findings.md), [kernel-only candidate diff](mixer-boundary-split.patch),
[build log](build-split.log), and [new package pair](split-package.md).
The candidate uses existing same-SSPP multirect, not two separately allocated
DMA pipes. See the findings for corrected startup-series timing and the
per-snapshot downstream route decode. Raw measurement excerpts:
[run 1](run1-measurements.log), [run 2](run2-measurements.log),
[run 3](run3-measurements.log).

## Hardware test completed; original system restored

See [three-run report](hardware-runs-20261222.md). One diagnostic install,
three timed returns to TWRP, and one paired restore completed. Original
boot/DTBO hashes verified; Android 14 boot completion verified over ADB.
Visual outcomes differ across runs. Passive worker/underflow counts remained
zero, with one unchanged reset entry per boot. Panel read timed out in run 1;
all four returned `0x9c` in runs 2/3, requiring freshness validation before
interpretation. No additional device experiment is authorized by this result.
Earlier not-flashed statements below describe the pre-test package review.

## Current revision: error-worker/reset counters

This revision supersedes the `1f8e27871c67` package below for review; retain
that older pair as history, not as the current candidate.

- [Current cumulative incremental diff](diagnostic-current.patch), against
  the same pre-existing staged index.
- [Current build log](build-counters.log).
- [Saved-capture audit](error-worker-audit.md).

Current output: `kernel-out/rmx1931-6.18-diagnostic/f3378eb321d5`.

| File | SHA-256 |
| --- | --- |
| RMX1931-DIAG-6.18.zip | `b25ee421cd7507071cf66cc34f63c442205d07e1482857a7fd83fdb2277b7029` |
| RMX1931-RESTORE-4.14.zip | `1c03a5ad629c5e0c90f7c21588edd3ab0661fdf366337b4c0c1400f84bba35f5` |
| boot-diagnostic.img | `f3378eb321d515664a4ad5450f49767605e3d70f1842f2eec86d94173c09b139` |

All seven manifest hashes passed; unpacked diagnostic and original restore
payload hashes also matched. Use the restore ZIP from this exact pair: its
installer expects the new diagnostic hash, unlike the older restore ZIP.

New software-only accounting records worker invocations, last worker status
and timestamp, underflow-worker count, and all soft-reset entries with their
last timestamp. These count entry, not reset completion. Normal startup and
disable resets are included, so correlate with phase baselines, worker count
and underflow count. Existing reset/control writes are unchanged. The USB
replay filter now explicitly retains `dsi_err_worker: status=`; the host
fixture verifies retention. A one-shot replay still cannot deliver later
events; phase snapshots retain the counter evidence without log dependence.

The three MMIO reads after each retained kick plus software accounting add
execution overhead; no numerical microsecond bound was measured. Recovery
still uses normal shutdown and is not lock-independent. No flash, device
query, key-combination verification or recovery-risk acceptance occurred.

## Previous revision (historical)

Built, hash-verified, not flashed. Source review and recovery-path review
are still required. No package bytes were changed by this documentation pass.

## Review files

- [Incremental implementation diff](diagnostic-incremental.patch), relative
  to the prior staged index, not a standalone clean-tree port.
- [Full build log](build.log).
- [Feedback, results table and pasted diff](../../../CONTRIBUTING.md).

## Package list

Output directory: `kernel-out/rmx1931-6.18-diagnostic/1f8e27871c67` in the
parent workspace, not inside this repository.

| File | SHA-256 |
| --- | --- |
| RMX1931-DIAG-6.18.zip | `c19c41c59756bfcde68958264fd056ec68c2a6222a0bc7865945b466e42635f3` |
| RMX1931-RESTORE-4.14.zip | `d5290d212a69f462817a1a16dc6a317b2b8617afacc44c04c00cbf28f00da46e` |
| boot-diagnostic.img | `1f8e27871c670c8f210743b0fc0ddb75db731d795972e53f2a121ef391c60f13` |

Both ZIP boot payloads are 100663296 bytes. Restore payload hash:
`b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`.
Pinned DTBO hash:
`76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`.
Neither ZIP replaces DTBO. All seven SHA256SUMS entries passed verification.

## Recovery finding

The 90-second timer is a separate process, but the recovery helper uses sync
and a normal reboot syscall. Normal device shutdown reaches MSM KMS atomic
shutdown and modeset locking; runtime-PM waits and DSI/panel shutdown can
also depend on display operations. **Recovery is not proven independent of
locks held by a stalled panel-read intervention.** Userspace timeout cannot
cancel every blocked kernel operation. This is a review blocker, not a
successful recovery test. No emergency reset or shutdown bypass was added.

## Proposed multi-boot procedure after approval

One diagnostic flash, three separate diagnostic boots, one final restore.
The timed recovery request selects recovery but does not rewrite boot. After
each successful TWRP return, verify the diagnostic boot and unchanged DTBO
hashes before rebooting System for the next run without reflashing. Stop on
any recovery/hash failure. Keep each run's film (including before the read),
capture and observation together. Restore the original boot once at the end,
verify boot/DTBO, then verify Android 14 boots. Do not run this procedure until
the package and the recovery limitation are reviewed and approved.
