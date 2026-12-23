# RMX1931 display decision record — 23 December 2026

**Decision: no repeat boot of the unchanged split or readback-only image for the pixel fault.**
Goal: four correct full-width grey bands replacing the logo throughout the hold,
followed by verified restoration. A diagnostic fill is an intermediate result only.

## Evidence boundary

- [Split run](split-run1-results.md): logo plus narrow bright strip despite
  two mixers, seam 540, REC1 staged, 14 start/done callbacks and no held
  underflow-worker entries. This proves neither correct fetch nor panel receipt.
- Re-ran the [comparison](post-split-investigation.md): 128 PPS bytes and
  296 common DSC words match. Different workloads and times; not a wire trace.
  [Panel table](../../../drivers/gpu/drm/panel/panel-samsung-sofef03f-m-data.h#L34)
  already specifies 0–1079 and 0–2399. Do not blindly resend the window.
- The split read timed out at 0x0A. [Candidate 53ab1338b](readback-validation.md)
  is built, not hardware-tested. It tests reply framing, not pixel delivery.
  Revisit only when a specific panel-state decision depends on a trustworthy reply.

## Before any device work

1. Use tested 1ee59db7c4c3 as control. Map its first kickoff and held
   snapshots to framebuffer pitch, format, address/offset per rectangle,
   LM stages, CTL flush, DSC and DSI status. Mark missing fields unknown.
   If a concrete mismatch explains the strip, review that single fix first.
2. Otherwise review a board-only, default-off constant-fill control.
   [Plane fill](../../../drivers/gpu/drm/msm/disp/dpu1/dpu_plane.c#L618)
   visits both rectangles; [SSPP](../../../drivers/gpu/drm/msm/disp/dpu1/dpu_hw_sspp.c)
   clears addresses and selects separate constant registers. Verify actual
   pipe support, both fill-enable bits, multirect mode, destination bounds,
   stage and flush survive the early return at dpu_plane.c:1435. Fill also
   changes format/scaling/QoS; it cannot isolate memory alone. If unsupported
   or unobservable, stop before packaging.
3. Review diff and build checks, original boot/DTBO and paired restore hashes
   before one authorized test. Timed recovery shares display shutdown and
   can hang. Keep recovery, panel sequence, clocks, routing, timing and hold
   unchanged. No new DCS probes. Record hash, log and timed visual evidence.
   Restore and verify original hashes and Android boot before another test.

## One experiment, predetermined exits

Use opaque dark grey then light grey on both halves at existing commits
spaced far enough to see; log expected transition and both latched states
(or label register samples as programmed only). Exclude white error fallback.

| Observation | Next decision |
|---|---|
| Both full-screen levels in order | Audit normal source layout, mapping, cache visibility and format/QoS differences. Restore normal fetch and test one evidenced correction. |
| One half changes | Compare REC0/1 enable, destination, stage and flush on the failed side. Consider managed dual SSPP only with evidence implicating shared-pipe operation. |
| Same strip/logo with verified fill programming | Inspect shared path: correlate CTL start, TE, pingpong done, DSI completion/errors and panel initialization order. Do not infer a bad panel. |
| Only first level updates | Examine subsequent kick/TE and flush progression before changing initialization. |
| Missing evidence, fallback or recovery failure | Inconclusive. Resolve capture or recovery first; no identical rerun. |

Record each result here with the hypothesis eliminated and the next discriminating
observation. Do not combine allocator, panel, clock and readback changes.

## Offline results and [fill diff](fill.patch)

Rechecked capture-1ee59db7c4c3-20261222-c3R05H/run1.log. XR24 FB91
pitch 4352 = 4320 visible + 32 padding. Independently hashing 600 rows per
shade (16/64/128/192 including padding) gives
af89422ad985859a38fe259fa5897ea8c902cfefac92f67060ca1b42aee924ba,
matching sent and held (10,444,800 bytes). First kick and last read SSPP1:
both bases 0x2000 match the cached IOVA, stride pair 0x11001100,
formats 0x236ff, sizes 0x0960021c, X origins 0/540 for source and output.
Right offset is 2160 bytes via source X, not a second base adjustment.
CTL1 +0x18 before/after first three starts: 804200c1/0, 004200c1/0,
004200c1/0. No obvious layout mismatch. Actual bus reads remain unknown.

The split commits cluster within 1.45–2.25 s, so counting commits would
not provide two visible holds. Candidate f0d40d68080c requests dark at
pattern write and redraws the same first row 15 s after sent for light.
It preserves normal multirect setup and overrides at flush instead of using
the early return. Check live SSPP1 +30/+174 bit 22, +3c/+180 both
ff303030 then ffb0b0b0, +170=3, unchanged output rectangles and routing.
A requested phase alone is not a commit. Existing validated DCS probe runs
only after held. ARM64 build, host checks, seven hashes and both ZIP boot
payloads passed. TWRP 3.7.0_12-0 RMX1931L1 boot and DTBO matched originals
before installation. No hardware result implied by package verification.

## Hardware result — f0d40d68080c, one boot

User observed Realme logo → gibberish grey line → black. Neither sustained
grey was reported; timing relative to the transition is unknown. Serial
observer restarted after interruption; all four frame sections recovered.
Some serial lines interleave; use intact records, not absence of errors.

| Live SSPP1 | Both source addresses | Both formats | Both constants | Mode |
|---|---|---|---|---|
| Prewrite | 2000 | 000236ff | 00000000 | 3 |
| Postwrite and sent | 0 | 004237ff | ff303030 | 3 |
| Held | 0 | 004237ff | ffb0b0b0 | 3 |

Hex above. Both output rectangles stayed 540×2400 at X=0/540.
ID1 reached 17 CTL starts, 17 PP done, 17 frame done. Held worker and
underflow-worker counts zero, reset entries one. This is programmed
state, not proof of latch or visible pixels. Normal framebuffer contents
alone are a poor explanation. Do not repeat fill or change allocators yet.

Distinct CPU headers for 0C/05/0F/0E yielded count 4 and identical
219c001e after clear; 0A yielded count 8 with the same first word,
rejected (-71). No reliable per-command panel state. Next compare actual
DSI command DMA source, mapping and trigger order against downstream;
distinguish CPU-built bytes from what hardware fetched. Correlate the
last kick with TE/PP and DSI completion before proposing another boot.
Timed TWRP return succeeded. Paired restore installed once; independent
boot and DTBO hashes matched originals.

## Trigger correction — c2a22b6634eb

The earlier common FRAME_DSI_REG comparison omitted logical 0x80.
[Updated decoder](compare-dsc-dsi.py) reads the raw DSI_DUMP row instead:
downstream physical +0x84 (second word) = 80000044 at startup and also
before panel packets 6/7, versus upstream logical +0x80 (first word)
80001004 in split and fill captures. The vendor SOFEF03F-M DTS specifies
trigger_sw for both DMA and MDP; dsi_setup_trigger_controls encodes SW as 4.
The 6.18 [host](../../../drivers/gpu/drm/msm/dsi/dsi_host.c#L1294)
selected NONE for MDP. Test SW only for this board/panel in command mode.
Expected 80001044, not 80000044: preserve bit 12 because the upstream
transfer path relies on hardware DMA idle gating without a software wait.
No manual trigger write. Embedded DMA base/length, watermark and barrier
sequence already follows the downstream path; actual bytes fetched unknown.

Restored normal four-band ramdisk and removed the fill override (saved in
[fill patch](fill.patch)). Image and modules built, host checks passed,
seven manifest entries and both boot payloads verified. If the trigger
reads back correctly but bands still fail, SW selection alone is insufficient.
Check command-engine activity and TE timing rather than inferring receipt
from PP completions. Do not clear bit 12 without a safe idle strategy.

### Trigger run 1 — 23 December 2026

One boot, capture-c2a22b6634eb/run1.log. All 54 raw trigger samples
80001044. Held framebuffer matched the four-band digest above; CTL/PP/frame
counts 14/14/14, worker/underflow-worker 0/0, reset entries 1. PPS and 296
common DSC words still match. After hold, 0x0C timed out (-110), TX header
0c0006a0, clear observed, no RX sample; subsequent reads skipped. This
does not establish panel state during the hold. User saw the Realme logo and gibberish line persist; no bands.
SW selection alone did not fix the display. Next inspect TE and DSI
command-engine activity at kickoff, not another trigger-only boot.
Timed TWRP return, paired restore, original boot/DTBO hashes and Android 14
boot completion verified (4.14.348-openela-perf+, boot animation stopped).

## TX EOT test — cb2bc62162d3

Both stock DTBs omit qcom,mdss-dsi-tx-eot-append. Vendor dsi_panel.c
reads it as a boolean; dsi_ctrl_hw_cmn.c maps it to bit 0. Working 4.14
physical 0xcc = 0, while all 54 trigger-run dumps show logical 0xc8 = 1.
Use the standard NO_EOT_PACKET panel flag; keep trigger 80001044.
All 14 unique prior after-start samples had MDP_BUSY clear, but sampling
immediately after CTL start can precede TE. Held INTF2 +298 upper count
advanced 28 in 446 ms; not proof of external TE. Autorefresh +2b4=1
does not enable it (bit 31 clear). Reset GPIO readbacks were high/low/high.

[Timeline decoder](frame-timeline.py) merges repeated snapshots by event,
block and ordinal. First 32 per type/block only. Pre_snapshot precedes
the expensive register capture; use after_start for post-trigger time.
RD_PTR is an IRQ callback, not a physical pin measurement; it depends on
IRQ registration. IRQ hooks timestamp only, no register access. Added
passive live DSI 080/c8 reads. ARM64 build, host tests, seven hashes and
both ZIP payloads verified.

### EOT run 1 — 23 December

Brief green line at bottom, then black (user observation). No bands.
Live 080=80001044 and 0c8=0. In capture-cb2bc62162d3/run1.log all
17 CTL IRQs have PP/frame completions. Nearest preceding RD_PTR to PP:
9.10–9.38 ms. No held error/underflow worker, one reset entry. Correct
held hash. Four 9c replies then count 8 rejected on 0A; not panel proof.
Timed TWRP return and paired restore; both original partition hashes matched.

Frame completions prewrite/postwrite/sent/held = 2/17/17/17. Last at
2.339 s, before the script requested brightness. The panel defers 29
until first nonzero brightness; actual command delivery not established.
No new frame after that request. Test the ordering before more link changes.

### Post-brightness redraw — 799a003607e6

Identical compressed kernel to EOT run. Redraw the same four bands once
10 s after sent, then hold 50 s. BusyBox test verifies draw/sent/draw,
content and failure paths. Manifest and ZIP boot hashes verified.
Require held counts greater than sent and unchanged expected digest.
Bands appearing only after redraw implicate sequencing; if counts advance
without bands, a missing post-on redraw alone is insufficient. No increase
means inconclusive. Do not treat transient green as a successful update.

### Redraw run 1 — 23 December 2026

User saw boot logo → thin grey line → completely black. No four bands.
Capture: capture-799a003607e6/run1.log. Frame completions by snapshot:
2 / 17 / 17 / 32. Frame 17 completed at 2.341 s; frames 18–32 at
15.171–15.400 s. Held CTL/PP/frame counts 32/32/32. Expected 10,444,800-byte
digest at sent and held. Trigger 80001044, EOT 0, error and underflow
workers 0, reset entries 1. Four identical 9c replies, then count 8 rejected
for 0A. Timed recovery returned to TWRP; paired restore and original boot
and DTBO hashes verified.

A missing post-brightness redraw alone is insufficient. Completion does
not prove panel receipt. Do not repeat this timing test. The existing
16 immediate after-start DSI samples exclude the entire redraw. Next
distinguish DSI activity during the transfer from DPU completion: target
the redraw interval between CTL IRQ and PP done, not another idle snapshot.

### In-transfer DSI window — 2a6e35ce7823, run 1

Realme logo then black, no line or bands. [Saved run index](saved-runs.txt)
generated by [offline analyzer](index-runs.py); raw capture retained in
kernel-out/capture-2a6e35ce7823/run1.log. 600/600 samples valid. All 11
redraw CTL IRQ → PP done intervals contained eight busy samples each:
STATUS0=5 and FIFO=00001010, versus idle 0/11111010. 88/150 busy samples
during redraw. Counts 2/16/16/27, expected held digest, no held workers,
one reset entry. Four 9c replies then 0A rejected. DSI MDP activity is
confirmed, not packet correctness or panel acceptance. Do not repeat for
busy evidence. Next investigate command association and panel link framing
offline before another hardware change.

Timed TWRP return, one final restore, original boot and DTBO hashes and
Android 14 boot completion verified. [Batch procedure](../README.md#consecutive-display-diagnostics-in-twrp)
supports exact hash transitions; ZIP generation verified offline only.

### Command FIFO completion — d0feae160e91 (tested)

The 4.14 dsi-staging/dsi_ctrl.c non-deferred path calls reset_cmd_fifo
after the completion wait for both memory and FIFO submissions.
dsi_catalog.c binds dsi_ctrl_hw_cmn_reset_cmd_fifo. Both vendor trees
define physical TPG_DMA_FIFO_RESET at 0x1ec; 6G adds 4 to the base.
The [host change](../../../drivers/gpu/drm/msm/dsi/dsi_host.c#L1934)
disables command TPG and pulses logical 0x1e8 for 1 us only for completed,
triggered RMX1931 panel command-mode DMA. It deliberately does not reset
after timeouts or touch passive samplers. FIFO_PULSES counts issued
sequences, not hardware acknowledgements. No controller soft reset added.

Four prior runs (fill, EOT, redraw, window) returned the same raw
219c001e on 0C after clear. Compare per-command headers, counts, held
digest, busy periods and visual output. Distinct replies alone are not
display success. If pulses are present but the replies and screen remain
unchanged, do not repeat the pulse test. Investigate command source
delivery separately. Host guard/write-order mock, build, existing tests,
seven package hashes and both boot payloads passed.

### FIFO run 1 — 23 December 2026

User reported Realme logo → thin grey line → black; no bands.
capture-d0feae160e91/run1.log: 53 FIFO pulses issued before held-end reads,
with 1e8 high/low writes visible in trace. Completions 2/16/16/28.
600 valid samples; 94 of 158 redraw samples MDP busy, covering all 12
CTL-to-PP intervals. Expected held digest, no error/underflow workers.
0C/05/0F/0E returned 219c001e with count 4, 0A the same word with count 8
(rejected), unchanged from the window run. The pulse alone fixes neither
symptom. No repeat. Distinguish memory-backed request delivery from reply
handling before changing panel settings. Timed recovery and paired restore
succeeded; both original partition hashes verified.

### Held-end direct FIFO source — f70aa37653ca, run 1

Logo and half-black/half-garbled line persisted, no complete blackout,
no bands. FIFO intervention starts only after held; it cannot explain
the preceding visual difference. 2/16/16/28 completions. Sent end marker
missing but three sent counts agree and sent/held digests match. All 600
samples valid, 93/160 busy in redraw, covering all 12 intervals.

Both embedded words issued (80370001, a006000c), FIFO selection 30006
read back twice and cleared to zero. Maximum-return completed; 0C timed
out (-110), count zero, STATUS0=13 hex. No later reads attempted.
The memory-backed c2a22b6634eb run had the same 0C timeout and status;
the same f3378eb321d5 image also varied between timeout and 9c across
boots. No evidence that changing source fixes command association.
Do not extend FIFO to initialization. Next compare lane/PHY and BTA
status before timeout cleanup against a successful transaction; avoid
drawing link conclusions from the post-cleanup status alone.

Timed TWRP return, paired restore, both original hashes and Android 14
boot completion verified. See [index](saved-runs.txt) and [FIFO mock](../check-fifo-source.py).
