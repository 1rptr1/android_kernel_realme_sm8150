# RMX1931 Android 17 / Linux 6.18 port

## Reference routing capture completed — 2026-12-21

Installed reference boot `21c360884542739d19bbb852499dbcd85af740d90a32f8fde742bafcd5142e5f`
once on device a946c58b. Independent boot readback passed; DTBO stayed
original. Run began at2026-12-21T12:36:20Z; per-file save times, sizes,
and SHA256 values are in the [manifest](../kernel-out/capture-21c360884542-routing-20261221T123620Z/file-manifest.json).
Reference Android reached boot-complete1 and boot animation stopped.

- [Early raw capture](../kernel-out/capture-21c360884542-routing-20261221T123620Z/4.14-capture.txt):65888 bytes,
  SHA256 `391b8c0052ec7578ec932de1cdb90ca40978918d27ff7e19319b6761f399c35d`.
- [Post-startup raw capture](../kernel-out/capture-21c360884542-routing-20261221T123620Z/4.14-capture-after-startup.txt):488768 bytes,
  SHA256 `a3352bf824264f8e3d49f0a31faa114d88c1e1047d5f63331e19e9d5f438b6ef`.
- [SSPP/mixer/routing extract](../kernel-out/capture-21c360884542-routing-20261221T123620Z/sspp-mixer-routing.txt),
  [sample completeness](../kernel-out/capture-21c360884542-routing-20261221T123620Z/sample-completeness.json).
  Seven samples each contain exactly914 FRAME_REG records matching their
  advertised word count; all report overflow=0,limit1536. Six kick samples
  cover before/after the first three captured kicks; one is a live read.
  Raw output also contains DSI_COLD, packet, write-ring, and dump records.
  This validates register-sample completeness, not every possible DSI event.

### Initial observations, not a root-cause conclusion

First kick sample: SSPP IDs1/2 have source/output sizes0x0960021c
(540×2400), source/output X offsets0 and540, stride0x10e0(4320),
format0x237ff, unpack0x03020001, and source address0x9d000000.
Mixer IDs1/2 opmodes are0x00000002 and0x80000002 respectively.
CTL_ROUTE ID1 has off000/off004=0x01000000 and
 off070/off074=0x00000022. These are captured IDs, not yet normalized
cross-kernel logical pipe names; decode routing before declaring activity.
The working reference's split geometry differs from the previously recorded
6.18 full-width setup. Different workloads and alpha/stride settings must
be accounted for; this alone does not establish the display failure cause.
No screen observation or recording has been supplied, so strip details
remain unknown. No6.18 boot was performed in this run.

### Rollback verified

Returned to TWRP and installed the paired restore. The installer verified
boot readback. The first independent ADB read returned `error: closed`;
this failure was retained, and a retry confirmed the original boot/DTBO
hashes. No repeat installation was needed. Pstore listing was empty.
[Successful partition readback](../kernel-out/capture-21c360884542-routing-20261221T123620Z/restored-partition-hashes-retry.txt).
[Restored startup](../kernel-out/capture-21c360884542-routing-20261221T123620Z/restored-startup.txt) reports Android14,
boot-complete1,kernel4.14.348-openela-perf+,boot animation stopped,
and touchpanel enumeration. This is enumeration, not a manual touch test.
[Rollback raw kernel capture](../kernel-out/capture-21c360884542-routing-20261221T123620Z/restored-4.14-capture.txt),
SHA256 `d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7`.
Final handset state: original Android14 booted, not TWRP.

Questions, answers, and proposed contributions belong in
[CONTRIBUTING.md](CONTRIBUTING.md). Keep this document for dated port
progress, evidence, test results, and remaining limitations.

## Contribution review (2026-12-21)

### Latest contribution plan review

The requested outcome-table additions and compact kick/read routing excerpts
are now in [CONTRIBUTING.md](CONTRIBUTING.md#plan-review--2026-12-21), including
pre-kick baselines, unexpected values, read side effects, separate MDP/DMA
underflow rows, left/right rows, multi-boot visual grouping, and the
read-versus-in-flight-frame distinction.

The saved4.14 reference samples are complete and preserved externally:
six kick samples plus one read sample,each914 words and914 register records,
all `overflow=0`. The left/right normalization is partial; catalog IDs and
register origins still block a complete DSC/PP/flush equivalence table.

The proposed6.18 panel/FIFO/clock instrumentation has **not** been written,
built,or flashed. Existing images and captures cannot answer those new
questions retroactively. A read-only implementation must use existing panel
locking and record command,phase,response bytes,and errors without adding
reset,stream-stop,FIFO-clear,interrupt-mask,timing,or routing writes.

The outcome table and authorization boundary are recorded in
[CONTRIBUTING.md](CONTRIBUTING.md#plan-review--2026-12-21). No plane-split
change is justified by the current comparison. The last handset test remains
rolled back to verified Android14.

### Left/right comparison follow-up

The completed 4.14 reference capture shows two active540×2400 SSPPs with
X offsets0 and540,stride4320,LM opmodes0x00000002 and0x80000002,
format0x237ff,and unpack0x03020001. The recorded6.18 held state shows a
1080×2400 source,stride4352,format0x236ff,unpack0x03020001,and opmode
0x80000000. This concrete geometry/format/stride difference supports a
split-chain comparison, but workloads and catalog IDs differ; it is not a
root-cause finding. No new plane split was applied.

The requested panel DCS readbacks and aligned per-kick FIFO/clock series
are absent from the saved reference run. Flush-mask, DSC, and pingpong
comparisons still require normalized IDs/origins before interpretation.
See the [offline comparison notes](CONTRIBUTING.md#left-right-comparison--offline-result).

### Live read-only preflight

ADB serial a946c58b reports recovery,RMX1931L1,TWRP3.7.0_12-0.
Boot partition size is100663296 bytes. Live `sha256sum` results:

```text
b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de  /dev/block/bootdevice/by-name/boot
76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a  /dev/block/bootdevice/by-name/dtbo
```

Both match the recorded originals. Fresh reference/restore ZIP CRC checks
pass; embedded boot payloads match21c360884542739d19bbb852499dbcd85af740d90a32f8fde742bafcd5142e5f
and the original boot hash respectively. Inspected installers enforce the
paired before/after hashes,original DTBO,device identity,TWRP,and boot size,
then verify boot readback after a write. Neither installer was executed.

No flash,reboot,or diagnostic boot occurred. This preflight does not supply
new routing evidence or demonstrate runtime rollback. Hardware recovery
readiness and screen recording remain to be confirmed before the no-timer
reference test. Earlier statements below describe earlier checks only.

### Follow-up offline verification

Independently decoded the source PPS: DSC1.1,8bpc,8bpp(128/16),
1080×2400,540×30 slices,540-byte chunk. Checked SSPP packing expressions
for0x236ff:4 components,tight packing,LSB alignment,4 bytes per pixel,
alpha disabled;0x03020001 unpacks to elements[1,0,2,3]. These are
source/recorded-value checks,not new hardware evidence.

The four entries in the local21c360884542 SHA256SUMS manifest all passed:
reference ZIP,paired restore ZIP,boot-reference.img,and config. No current
handset boot/DTBO readback or fresh ZIP-content inspection was performed.
Strip observations and working4.14 routing capture remain pending.
See the [contribution follow-up](CONTRIBUTING.md#q-001-follow-up-review--2026-12-21).
No flash,reboot,or device access occurred during these checks.

### Initial review

Reviewed the submitted discussion in [CONTRIBUTING.md, Q-001](CONTRIBUTING.md#q-001--display-strip-and-remaining-diagnostic-gaps)
against the current display writer, mixer source, and historical entries
in this document. Original contributor notes are preserved there.

- The writer uses runtime pitch and four 600-row grey bands. Pitch4352 is
  a recorded observation, not a hard-coded assumption.
- The d4bdae827581 table records13 successful damage calls and frame-DONE
  increasing from2 to15:13 additional completions,15 total.
- Counted faults remain1302 in the sampled windows; full-buffer mapping
  and device-side content delivery remain unproven.
- Mixer source explicitly uses LM_OP_MODE bit31 for the right mixer.
  Actual routing still needs comparison with the working reference.
- Per-frame DSI comparison and the new4.14 SSPP/mixer capture remain open.
- Strip vertical position and horizontal extent are unknown. Historical
  appearance reports vary by run (gibberish versus grey); user clarification
  was requested. Do not infer location from brightness alone.

This was a documentation/source review, not a fresh validation of raw
captures or PPS decoding. No device access, flash, reboot, new build, or
runtime test was performed. Proposed diagnostic order is recorded in Q-001,
not reported as completed work.

## User-reported device state (2026-12-21)

The user reports that the phone is in TWRP. This has not been independently
verified in this update. No device access, flashing, reboot, or test was
performed; earlier test results below remain historical evidence.

## Standing capture requirement (user instruction, 2026-12-19)

From now on, save a separate raw capture file for EVERY 4.14 and EVERY
6.18 diagnostic/reference boot, including failed or repeated attempts.
Do not overwrite previous captures or keep results only in chat.

- Use a unique run directory with UTC timestamp. Name the primary files
  4.14-capture.txt and 6.18-capture.txt for their respective runs.
- For 4.14, retain the complete diagnostic /proc/version output, including
  DSI_COLD, packet, write-ring and dump records when instrumented.
- For 6.18, retain the complete observer stdout/stderr, including USB
  snapshot, replayed records and TRACE_END when available. Start recording
  before reboot.
- Record kernel/build identity, exact test boot SHA-256, capture time,
  capture SHA-256, completeness/missing fields, and rollback verification.
- Link the actual capture file and its hash from every new test result
  in this port document. Keep raw capture separate from interpretation.
- If capture fails, retain available output/errors, mark it incomplete
  or missing, and do not describe the transfer as successful or failed
  without evidence. Never fabricate an empty "successful" capture.
- Each comparison must identify both the 4.14 and 6.18 capture paths and
  hashes. An existing reference may be reused with its build/run identity
  stated explicitly; this instruction does not require flashing both
  kernels every time or authorize an additional device test.

The manual capture blocks below follow these file names and write hashes.
No new handset test was performed to establish this logging requirement.

## Routing comparison build preparation (2026-12-20)

Matching6.18 LM/CTL routing fields and explicit overflow flag added;
[isolated6.18 patch](../kernel-out/frame-diag-work/618-mixer.patch) and
[compile log](../kernel-out/frame-diag-work/build-618-routing.log).
The DRM/MSM object build passes. No register writes, mask changes or
forced resume were added. Snapshot kind5 remains source-relative;
kinds6/7 are mixer/CTL-relative. Account for the downstream0x1000 MMIO
origin difference and semantic IDs when comparing.

[Catalog bounds check](../kernel-out/frame-diag-work/routing-bounds.json)
confirms8 SSPPs,6 mixers,6 CTLs and11 blend stages in the SM8150 source
catalog. Expected total914 words when the prior456-word block set is
present; capacity1536. All selected offsets fit the declared blocks.
Runtime catalog/word counts and overflow must still be verified in capture.

Full4.14 Image.gz rebuild completed using the existing running-config
output and LLVM17. Configuration SHA256 remains identical to working
c30773af8c66:39ebc9a9bf5cee4bd41d24d6f9d19d9552b546183c4409e46385eb85dce9e230.
[Full build log](../kernel-out/frame-diag-work/build-414-routing-image.log).
Build and package completed successfully. Linked kernel contains kind7 and
overflow markers; packager verified unchanged original Android ramdisk.
ZIP integrity and embedded reference/original-restore payloads independently
verified. [Immutable reference/restore pair](../kernel-out/rmx1931-414-reference/21c360884542/),
[package hashes](../kernel-out/frame-diag-work/package-414-routing.txt).
Reference boot SHA256:
21c360884542739d19bbb852499dbcd85af740d90a32f8fde742bafcd5142e5f.
Reference ZIP SHA256:
71b72d9bd108e43330fe741381cd5b564672b06ace6bdce21d3155a5bf531300.
Restore ZIP SHA256:
2ff377a777b1465d540df4fd39aa44553aab48bbd9703e72f4c3cb48849a0681.

This image collects source/mixer routing; it does not add the proposed
frame-versus-display-on event timeline, and6.18 whole-buffer mapping
coverage remains outstanding. Do not claim those gaps are closed. No device access or flash
is part of this preparation. This4.14 reference will have no90-second timer.

## Working4.14 SSPP/mixer instrumentation started (2026-12-20)

Confirmed the working reference instrumentation is in the HyperTeam tree,
not the other downstream checkout. Preserved its pre-change source and
added passive reads to the existing first-three-frame/live sampler:

| Kind | New evidence |
| --- | --- |
|5 SSPP | Source size/XY, output size/XY, four addresses, strides, format/unpack/opmode; offsets relative to catalog source sub-block |
|6 LM | Mixer opmode/output size and catalog-defined blend-stage control/alpha words |
|7 CTL_ROUTE | Layer assignment and three extension words for each catalog mixer, bounded to six |

Snapshot capacity increased768→1536 and overflow is explicitly reported.
Unused blocks can contain stale state: decode routing before calling a
source active. No MISR enable, IRQ mask, register writes or forced resume
added; extra read latency is still instrumentation overhead.

[Isolated patch](../kernel-out/frame-diag-work/414-sspp-mixer.patch),
[pre-change source](../kernel-out/frame-diag-work/414-pre-sspp-mixer-sde_kms.c),
[compile log](../kernel-out/frame-diag-work/build-414-sspp-mixer-object.log),
[status/hash](../kernel-out/frame-diag-work/414-sspp-mixer-status.json).
The modified sde_kms object compiled successfully using the existing
running-config build's recorded compiler command and LLVM17 toolchain.
This is **not yet a linked kernel/image or flash-ready package**.

Remaining before a reference boot: normalize matching6.18 routing fields,
validate snapshot bounds/IDs against this device's catalog, link/package
and verify the exact4.14 image/paired restore. Frame versus display-on event
timing instrumentation is not included in this patch yet. No phone access,
flash or reboot occurred in this preparation. Last verified handset state
remains restored Android14. Keep the4.14 no-timer recovery requirement.

## Full command-sequence and stride audit (2026-12-20)

User-requested order: offline content/stride and full DCS audit first,
then a new instrumented working4.14 SSPP/mixer reference and separately
identified6.18 content/row-pattern test. No hardware boot in this audit.

| Check | Result | Limit |
| --- | --- | --- |
| Pattern stride | Writer uses dd bs=pitch for each600-row band; pitch4352 includes32 padding bytes beyond1080×4. Host test verifies all10,444,800 bytes | Actual handset readback hash still needs a boot |
| Entire panel command tables | panel-data.py passes: all51 on packets,1 post-on packet and3 off packets match both saved stock DTBs, including type/order/payload/post-delay | Does not establish actual runtime scheduling or exact working-reference source provenance |
| DSC enable/PPS | on[0]=9d01, on[1]=9e plus128 PPS bytes; on[2]=11 then10ms delay |129 is DCS command plus PPS, not129 PPS bytes |
| Declared init delays | on[2]10ms, on[3]10ms, on[50]70ms | Host scheduling can extend delays |
| Display-on | post-on-backlight has29 with20ms post-delay, HS;6.18 sends through first nonzero backlight path; downstream dsi_display.c has need_power_on_backlight gating | Actual first-frame versus29 timing still needs event correlation |
| Memory-write commands |6.18 DSI_CMD_CFG1 programs2c/3c with insertion enabled; downstream dsi_ctrl_hw_cmn.c programs configured start/continue values, panel parser defaults2c/3c | Not standalone init packets; verify effective configured values and frame timing in references |

[Full indexed command audit](../kernel-out/frame-diag-work/full-command-audit.json),
[stock comparison/generator](tools/rmx1931/panel-data.py),
[pattern writer](tools/rmx1931/display-init),
[6.18 panel lifecycle](drivers/gpu/drm/panel/panel-samsung-sofef03f-m.c),
[downstream backlight sequencing](../android_kernel_realme_sm8150/drivers/gpu/drm/msm/dsi-staging/dsi_display.c).
The unusual stock off-sequence begins29 before28/10; it is preserved,
not silently “corrected” during this diagnostic.

**Interpretation:** damage-path failure, stride omission and newly counted
scanout faults are weakened for d4bdae827581. Whole-buffer fetch, CPU/device
visibility and panel acceptance remain unproven. A row-identifying test is
useful but not decisive by itself if the strip contains corrupted/compressed
output. Preserve the grey control; label the changed stimulus, publish its
row-colour legend/expected hash and use exactly the real pitch. Do not
replace all remaining checks with a row-pattern visual inference.

**Next preparation:** extend working4.14 instrumentation for active SSPP,
mixer/CTL routing and frame/display-on timing, and complete6.18 mapping
coverage plus readback capture. The4.14 reference has no diagnostic recovery
timer; prepare its paired rollback and hardware recovery path before any
install. No new reference image has been built or flash approved in this
entry. Android14 remains the last verified restored handset state.

## Offline content/cache follow-up (2026-12-20)

- [Framebuffer allocation](drivers/gpu/drm/msm/msm_fb.c) requests MSM_BO_WC for both stolen and fallback allocation. [Kernel mapping](drivers/gpu/drm/msm/msm_gem.c) selects pgprot_writecombine for that flag. No missing-cache-flush conclusion or cache-policy change is justified yet.
- [SSPP source](drivers/gpu/drm/msm/disp/dpu1/dpu_hw_sspp.c) defines opmode BIT31 as pixel-extension override, not UBWC. Observed source-format frame-format bits are linear; four-byte/four-component fields are consistent with the allocation, not proof of correct pixel delivery.
- The working 4.14 frame capture contains kinds0–4 only, with no SSPP/mixer baseline. A cross-kernel source-format/routing match has not been established.

[Display stimulus](tools/rmx1931/display-init) now prepares a bounded CPU
readback at sent and held: pitch×2400 bytes into a temporary RAM file,
SHA256 and explicit byte count, then deletion. At pitch4352 this is
10,444,800 bytes including padding. Existing grey-band bytes are unchanged.
[Expected content](../kernel-out/frame-diag-work/expected-grey-content.json).
The first host check found BusyBox lacks cksum; the probe now uses its
available sha256sum applet. [Host test](tools/rmx1931/check-pattern.py)
passes with independent Python SHA256 and length assertions in both phases.

**Source preparation only:** not present in immutable d4bdae827581, not
packaged or booted. Temporary RAM use and readback traffic add overhead;
keep the 90-second recovery bound. CPU content agreement cannot prove
DMA cache visibility or complete mapping coverage. Whole-buffer mapping
and working 4.14 active SSPP/mixer comparison remain outstanding. Bundle
those before another diagnostic boot; no flash in this follow-up.

## Fetch/damage diagnostic result — d4bdae827581 (2026-12-20)

User explicitly approved installation, timed recovery and restoration after
the initial approval block below. The diagnostic was installed and readback
verified; original DTBO remained unchanged. Observer started before reboot.
User observation: **approximately 2 mm grey line; Realme logo retained**.
No correct full pattern observed.

[Raw 6.18 capture](../kernel-out/capture-d4bdae827581-fetch-20261220T021135Z/6.18-capture.txt)
SHA256: bfefa279bd92f90d049415c33089da9106c73221f90ae75cc32f0d766d3a82d1.
[Phase analysis](../kernel-out/capture-d4bdae827581-fetch-20261220T021135Z/phase-analysis.json),
[install/verification log](../kernel-out/capture-d4bdae827581-fetch-20261220T021135Z/install.txt).
All four phase boundaries and held status captured (held report t=66.42).
Multiple DRM debugfs aliases produce repeated samples; do not sum them.

| Measurement | Before pattern | After pattern / sent / held |
| --- | --- | --- |
| Damage calls / skipped / successful / errors | 0 / 0 / 0 / 0 | 13 / 0 / 13 / 0 |
| CTL starts / PP-done / frame-DONE | 2 / 2 / 2 | 15 / 15 / 15 |
| SSPP SRC0 / cached framebuffer IOVA | 0x2000 | 0x2000 |
| MDSS counted faults | 1302 | 1302 |
| Last counted fault time / address | 0.792102655 s / 0x9d836400 | Unchanged |

Held SSPP source/output size is 0x09600438 (1080x2400), stride0x1100
(4352), format0x236ff, unpack0x03020001, opmode0x80000000.
Framebuffer91 has offset0, pitch4352, cached IOVA0x2000, dirty_refs2 and
prepare_count1. Active display domain matches expected; software translation
of0x2000 gives physical0x1040cf000 in CB7. FSR0x400 remains recorded, but
no additional counted faults appeared during these sampled windows.

**Interpretation:** the pattern write did produce damage commits and frame
callbacks. A missing damage flush is not the explanation for this run.
The start address, dimensions and pitch agree; this does not verify every
page, pixel content/cache visibility, SSPP format decoding or downstream
pixel delivery. No hardware translation or buffer CRC was measured.
Do not claim the retained FSR is a new fault or that scanout is fully proven.

**Next diagnostic design:** verify whole scanout-buffer mapping coverage and
actual pattern content/cache attributes; compare active SSPP format/unpack,
source geometry and mixer routing against the working 4.14 reference.
Keep IRQ masks, tearcheck and splash mapping unchanged while measuring.

Recovery transport initially timed out waiting for ADB. A later connection
check started the ADB daemon and found TWRP on USB1-12; this does not prove
when the handset entered recovery. Paired restoration is now proceeding;
Android boot verification remains pending until recorded below.

**Final rollback verification passed:** paired restore installer reported
verified boot write. Its first independent ADB read returned empty, so no
reboot was attempted until a repeated read confirmed both original hashes.
Android14 then booted: sys.boot_completed=1, bootanim=stopped,
kernel4.14.348-openela-perf+. No new touch interaction was measured.
[Restored hashes](../kernel-out/capture-d4bdae827581-fetch-20261220T021135Z/restored-hashes.txt),
[Android startup](../kernel-out/capture-d4bdae827581-fetch-20261220T021135Z/android-startup.txt),
[artifact hashes](../kernel-out/capture-d4bdae827581-fetch-20261220T021135Z/SHA256SUMS).
No second diagnostic boot was performed.


## Prepared fetch/damage diagnostic — d4bdae827581 (2026-12-20)

Built successfully with unchanged configuration and embedded board DTB.
The diagnostic adds passive SSPP source registers (kind5), SRC0 software
translation/fault snapshots in the active display domain, framebuffer
cached IOVA/offset/dirty references, DRM state, and damage call/skip/commit
result counters. These accompany prewrite/postwrite/sent/held captures.
Inactive SSPP values can be stale: identify active planes using DRM state.
A start-address translation is not a whole-buffer coverage or hardware
fetch proof. Samples/counters are sequential, not one atomic snapshot.
No ATOS, fault clearing, forced resume, mask, lane-map or tearcheck changes.

[Immutable diagnostic and paired restore](../kernel-out/rmx1931-6.18-diagnostic/d4bdae827581/),
[build log](../kernel-out/frame-diag-work/build-fetch-image.log),
[package hashes](../kernel-out/frame-diag-work/package-fetch.txt).
Boot SHA256: d4bdae827581cd67f4b6b29603c5aecf7898e619d9c3ad4777d9fc36efa932db.
Host pattern/error checks, panel helper checks, recovery-token/timer checks
and full Image.gz build passed. A host test parser needed updating to
select the existing multiline error-parser AWK rather than the newly
added DRM-state prefix AWK; rerun passed. Phone preflight reports TWRP
3.7.0_12-0 and exact original boot/DTBO hashes. No outcome yet.

**Installation blocked before execution:** automatic approval review rejected
the boot-partition write because separate explicit install approval was
required. No ZIP push/install or reboot from that rejected command ran.
Phone remains in the preflight TWRP state; no new raw diagnostic capture
exists and no restore is needed from this preparation pass.
[Attempt status](../kernel-out/capture-d4bdae827581-fetch-20261220T021135Z/status.json).
Next gate: user explicitly approves this boot-only diagnostic installation,
90-second recovery test and paired restoration. Recheck hashes at execution.


## Display continuation — damage-window instrumentation (2026-12-20)

Work continues in the existing tree at the user's request. No move, new
image build, flash or device boot was performed in this pass.

Source tracing confirms that [fbdev writes](drivers/gpu/drm/msm/msm_fbdev.c)
schedule damage handling, [MSM dirtyfb](drivers/gpu/drm/msm/msm_fb.c)
conditionally skips commits when its dirtyfb reference count is one, and
[DPU CRTC setup](drivers/gpu/drm/msm/disp/dpu1/dpu_crtc.c) supplies the
plane's needs_dirtyfb flag. This is a path to measure, not a proven bug.
The generic damage helper commits planes using that framebuffer; source
inspection alone does not establish that the displayed pattern arrived.

[Display stimulus](tools/rmx1931/display-init) now captures prewrite and
postwrite snapshots around the existing four-grey-band write, in addition
to sent and held. [RAM init](tools/rmx1931/init) replays those captures once
in phase order over serial. Kernel timestamps, not replay arrival times,
identify sampling time. Existing missing-debugfs errors remain explicit.

| Comparison | Interpretation limit |
| --- | --- |
| prewrite → postwrite counters | Commits may occur during the write; asynchronous damage can still be pending at postwrite |
| prewrite → sent counters | An increase supports activity during the stimulus window, but does not prove correct pixels or uniquely attribute every commit |
| sent → held counters | Shows later callback activity, not a continuous video refresh rate in command mode |
| No increase / missing sample | Investigate dirtyfb eligibility, damage-worker result and capture completeness before declaring a panel/link fault |

The extra snapshots are read-only but add timing overhead. Pattern bytes,
brightness, existing one-second settle, sixty-second hold and recovery
policy are unchanged. No interrupt masks, lane map, PLL, tearcheck or
vendor files changed. Host pattern/error-path checks pass, including all
four snapshot markers and explicit missing-debugfs reporting.

**Not ready for a new diagnostic boot yet:** bundle actual SSPP source
address/stride/size/format, framebuffer mapping identity, damage outcome
and MDSS fault-window evidence before packaging. Current snapshots still
lack those fields. Do not interpret frame completion as successful fetch
or panel rendering. Keep the four-grey-band control for this capture;
row-identifying colour stimulus remains a separate, labelled test.

## Phased roadmap and vendor dependency check (2026-12-20)

This is the user's requested tick-off plan, updated with measured status.
Only documentation and read-only vendor/firmware inventory were performed
in this pass. No module conversion, runtime register controls, new kernel
experiment, firmware load/copy package or flash has been started. Phone
remains in TWRP as found; all temporary read-only mounts were removed.
"A day or two" for Phase0 is an unverified planning estimate, not an ETA.
Phases2 and4 have no verified duration.

### Phase0 — fewer flashes / experiment infrastructure

- [x] Existing immutable diagnostic/restore packages, hash checks, per-boot captures,90-second recovery and rollback checks are available.
- [x] Host observer can pin the actual USB path, avoiding a stale matching gadget.
- [x] Read-only runtime frame snapshots already exist through debugfs; built-in drivers can expose debugfs too.
- [ ] Evaluate a module build for DRM/MSM, DPU, DSI/PHY and panel with their dependencies, initramfs load order and failure recovery.
- [ ] Add narrow RMX1931-only, validated runtime settings for tearcheck and similarly scoped experimental fields; no arbitrary MMIO interface and no interrupt-mask experiments.
- [ ] Serialize changes with the DRM/power lifecycle; do not write powered-off registers or change settings mid-transfer.
- [ ] Establish a reproducible panel/controller reset/reinitialization baseline between variants, with variant IDs, settings readback, event-counter deltas and timestamps.
- [ ] Script preflight → install verified package → observe → collect raw evidence/hashes → paired restore → independently verify hashes and Android startup; stop on uncertain writes or missing gates.
- [ ] Run one variable per variant, at least three repeats per variant. Multiple variants per boot are permitted only after state restoration/carry-over is understood.

Current configuration has MODULES=y and MODULE_UNLOAD=y but DRM_MSM=y
and the panel=y. [DRM/MSM Kconfig](drivers/gpu/drm/msm/Kconfig) is tristate;
that does not prove hot-unload/reprobe is safe on this board. Module support
is not the same as a tested module deployment. Keep USB/recovery independent
of display success. Do not delay the next passive fetch audit just to
force modularization if built-in instrumentation is sufficient.

**Gate:** one prepared image can exercise several named variants without
rebuilding, with complete isolation/evidence. **Not passed.** Three warm
variants are not three independent boots. Current90-second recovery cannot
fit several60-second holds: short diagnostic sweeps may fit, but longer
multi-variant sessions need a separately designed bounded recovery window;
do not silently disable or extend the existing timer.

### Phase1 — sustained display gate

- [x] Active/held6.18 and working4.14 DSC/PPS, CTL, pingpong and tearcheck evidence captured; limitations/normalization recorded below.
- [x] One isolated tearcheck candidate tested on three boots; no full bands, not promoted; default source restored.
- [ ] Capture actual framebuffer GEM/IOVA/backing identity and SSPP source address, stride, size and format; compare with DRM framebuffer1080x2400, pitch4352.
- [ ] Correlate MDSS domain/context-bank fault counts and last address/SID with active frame kicks, pattern writes, post-write commits and held state. Existing pre-command fault counts are not a scanout-window audit.
- [ ] Check translation of the actual scanout IOVA in its actual domain, not merely command page1000; retain mapping/route evidence and capture failures explicitly.
- [ ] Record display counters immediately before pattern write, after write/damage flush, after commit and at held. Existing boot totals do not show which commits contained the pattern.
- [ ] Confirm fbdev damage reaches DRM commit; identify source/destination buffers and any deferred shadow-buffer copy.
- [ ] Add a test-only row-identifying pattern:80 distinct30-line slice rows across2400 lines, with padding handled and a recorded colour/row legend.
- [ ] Keep the existing pattern as control. A changed initramfs pattern is a changed stimulus, not an entirely read-only experiment; the kernel telemetry can remain passive on that boot.
- [ ] Compute a software framebuffer CRC/content sample. Inspect mixer/MISR capability first; enabling a hardware CRC/MISR feature is not a passive read and must be explicitly separated/tagged.
- [ ] Diff matching phases against working4.14, account for clock rates/power/reset state, then make one evidence-driven candidate change.
- [ ] Design splash handoff separately: mapping lifetime, IOVA reservation, domain finalization and ordered teardown after DPU owns valid buffers. Do not bundle the mapping fix into telemetry.

**Gate:** a full visibly correct pattern held60 seconds on **3/3 independent
boots**. **Not passed:**695 trials were two logo/strip and one black;
software frame completion and matching PPS are not panel-rendering proof.

### Phase2 — usable minimal Linux kernel/userspace

- [x] RAM kernel/userspace, UFS, touchscreen and USB paths have prior evidence; this is not the full Phase2 gate.
- [ ] Bring up upstream MSM/A640 GPU using validated firmware and normal loader requirements.
- [ ] Bring up battery/charging and establish thermals before sustained GPU/radio load.
- [ ] Bring up WiFi and Bluetooth with board wiring, regulators, firmware and calibration mapping verified.
- [ ] Bring up remoteproc/QRTR and modem services; modem boot alone does not establish calls or mobile data.
- [ ] Bring up audio routes, clocks/DSP and userspace integration.
- [ ] Boot a minimal Linux userspace with a DRM test client rather than relying solely on fbdev.

[Current board source](arch/arm64/boot/dts/qcom/sm8150-realme-samurai.dts)
explicitly disables GPU/GMU, ADSP/CDSP/MPSS/SLPI, UART2 and WiFi while
unverified reference-board resources remain quiescent. These are real
remaining bring-up tasks, not features enabled merely by copying firmware.

**Gate:** minimal userspace with correct display, touch, GPU and USB.
Not passed. This is the smaller deliverable; reassess the full Android
port's feasibility here before committing to the much larger integration.

### Phase3 — vendor audit (started now; no flash)

- [x] Run the requested init/device-node grep against the actual vendor partition, not TWRP's vendor stub.
- [x] Inventory vendor lib64/hw and main/fragment VINTF declarations.
- [x] Inventory GPU firmware plus the fstab-identified modem/DSP and Bluetooth firmware partitions, read-only.
- [x] Record a provisional keep/replace/port classification and the framework FCM comparison below.
- [ ] Complete per-component node/ioctl/sysfs/RPC/source/ABI mapping, including ODM where relevant. An init grep is not an exhaustive dependency trace.
- [ ] Validate firmware versions, required complete image families, destination names/formats and redistribution conditions before building a firmware package.
- [ ] Select the exact Android17 ROM source and run its actual generated system/product/system_ext/vendor/ODM VINTF checks, including kernel requirements. No checkvintf pass is claimed.

**Gate:** exact component/firmware/ABI map and a reproducible compatibility
result for the selected ROM. Inventory is useful progress, not a passed
Android17 integration gate.

### Phase4 — Android17 userspace feasibility

- [ ] Choose and pin a ROM base; verify its Android version and device/build requirements.
- [ ] Integrate Mesa freedreno/turnip, a compatible buffer allocator/gralloc, and drm_hwcomposer or another validated DRM-oriented composer.
- [ ] Determine which open HALs can be reused, which need upgrades/ports, and which proprietary-dependent backends need replacements: audio, sensors, camera, radio, WiFi/BT and other services.
- [ ] Resolve the measured FCM5 versus inspected A17 framework-set mismatch through real interface/backend support, not a target-level number edit.
- [ ] Build an Android17 system image and boot it in an appropriate bounded test environment with logs.

**Gate:** system image builds and boots in that test setup. Not passed;
an emulator boot is not evidence that the RMX1931 vendor/hardware works.
Exact on-device integration still needs its own evidence and rollback.

### Phase5 — installation / daily usability

- [ ] Full verified data backup and a separate explicit go-ahead for a clean installation.
- [ ] Confirm image provenance, exact partition targets, firmware/vendor requirements and recovery/rollback before writing.
- [ ] Retain stock boot/DTBO and the Android14 fallback until the new system is daily-usable.

No clean-ROM flash, data wipe or installation approval is implied by this
roadmap update or by today's read-only audit.

### Phase3 measured results — actual vendor, not recovery's stub

[Complete evidence and manifests](../kernel-out/vendor-phase3-20261220T015027Z-BZO2vx/),
[raw three-command/full-VINTF output](../kernel-out/vendor-phase3-20261220T015027Z-BZO2vx/vendor-checks.txt),
[parsed inventory](../kernel-out/vendor-phase3-20261220T015027Z-BZO2vx/inventory-summary.json),
[keep/replace/port JSON](../kernel-out/vendor-phase3-20261220T015027Z-BZO2vx/keep-replace-port.json).
Actual vendor was mounted ext4 ro,noload (reported ro,norecovery); modem
and Bluetooth were mounted vfat ro,nosuid,nodev,noexec at temporary paths.
Automatic cleanup and final mount-table verification confirm all removed.
No firmware was copied into a runtime image, modified, loaded or flashed.

The requested commands were run equivalently under the actual read-only
mount root, leaving TWRP's /vendor stub alone:

```sh
# V is the temporary actual-vendor mount, not recovery's /vendor.
grep -rh "/dev/" "$V/etc/init" "$V"/ueventd*.rc
ls "$V/lib64/hw"
head -40 "$V/etc/vintf/manifest.xml"
```

Additional numbered/file-named grep and all VINTF fragments were retained.
The root ueventd glob had no matching file, recorded on stderr; do not
claim ueventd coverage. The audit found36 lib64/hw modules and46 distinct
/dev strings/patterns (including comments, sockets and cgroups—not46
proven required kernel drivers). It did not run Android HALs in recovery.

| Identity field | Observed value |
| --- | --- |
| Vendor build release / SDK |14 /34 |
| VINTF XML format version |8.0 |
| Device target FCM |**5** |
| Graphics | Composer HIDL2.4; mapper HIDL3/4; allocator HIDL3/4 |
| Audio / sensors / camera | Audio/effects HIDL6.0; sensors HIDL2.1; camera provider HIDL2.4 |
| Radio | IRadio HIDL1.5, radio.config1.1, plus vendor QTI/OPlus services |
| WiFi / BT | WiFi AIDL2, supplicant AIDL3, hostapd AIDL2; Bluetooth HIDL1.0 with Bluetooth-audio AIDL4 |

XML format8.0 and vendor SDK34 do **not** mean target FCM8. The actual
manifest says target-level5. The inspected [AOSP android17-release build rules](https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/android17-release/compatibility_matrices/Android.bp)
(blob e34fdcac3580aa9ce84873bba297efb240d36a87) normally select the set
7,8,202404,202504,202604. Target5 is outside that set: this vendor is not
a demonstrated drop-in A17 match. The exact ROM may differ; its generated
matrices and real interfaces still need checking. Merely increasing the
manifest target number does not supply missing HALs. [FCM lifecycle reference](https://source.android.com/docs/core/architecture/vintf/fcm).
[Machine-readable comparison](../kernel-out/vendor-phase3-20261220T015027Z-BZO2vx/framework-fcm-check.json).

### Provisional keep / replace / port map

| Piece | Proposed disposition | Evidence / remaining condition |
| --- | --- | --- |
| Existing firmware | Conditional keep | Preserve exact device/version/format and complete families; validate normal loader acceptance and redistribution before packaging |
| KGSL-dependent Adreno userspace | Replace for the chosen upstream-MSM path | Actual libgsl references KGSL; unchanged vendor GPU blobs are not proven compatible |
| Composer/gralloc/mapper/allocator | Port/rebuild source parts or replace with DRM-oriented stack | Actual HIDL modules/dependencies require a matching allocator/UAPI contract; do not label every HAL closed-source |
| Audio6.0 | Port/upgrade | Framework match plus actual ALSA/DSP route/backend required |
| Sensors2.1 | Conditional keep; port backend if needed | Verify framework allowance and SLPI/IIO/RPC implementation |
| Camera provider2.4/CamX | Port/replace; feasibility open | Camera kernel/ioctl/DSP/library dependencies not yet mapped; no working replacement established |
| Radio/RIL/QTI services | Port/revalidate | Init expects IPA/diag/legacy sockets; remoteproc/QRTR is not by itself a working Android RIL |
| WiFi AIDL / BT | Conditional reuse with ported integration | Verify framework versions, kernel driver/UART/serdev, firmware/NVM and profiles; do not replace solely because old |
| Fingerprint / haptics | Port/revalidate | Init references goodix_fp and aw8697_haptic; permissions alone cannot supply drivers |
| Init/cgroup policy | Port | Legacy stune/cpuset writes must match actual6.18 task-profile/cgroup layout |
|4.14 .ko modules | Replace/rebuild | Do not reuse4.14 modules on6.18 |
| Other HALs/platform services | Pending individual audit | No automatic keep/replace conclusion from names alone |

Concrete init references include /dev/ipa, /dev/diag, /dev/ttyHS0,
/dev/goodix_fp, /dev/aw8697_haptic and /dev/qseecom, plus legacy stune and
cpuset paths. These are userspace expectations, not proof of availability
on6.18; absence from this text grep does not mean a binary has no other
kernel dependencies. The previous libgsl KGSL-path evidence remains relevant.

### Firmware copy-candidate list — inventory only, not a firmware package

[A640 driver catalog](drivers/gpu/drm/msm/adreno/a6xx_catalog.c) requests
a630_sqe.fw and a640_gmu.bin, with a640_zap.mdt. The actual vendor contains
all six minimum candidate files below and their SHA256 values are saved
in [firmware/node provenance](../kernel-out/vendor-phase3-20261220T015027Z-BZO2vx/firmware-and-node-provenance.txt).
The [loader](drivers/gpu/drm/msm/adreno/adreno_gpu.c) checks qcom/ names
and a legacy location; final board-specific destinations must be verified.

| Subsystem | Observed candidate files | Packaging / validation still required |
| --- | --- | --- |
| A640 SQE / GMU | vendor/firmware/a630_sqe.fw; a640_gmu.bin | a630 SQE name is intentional for A640 in this source; do not substitute the also-present a630_gmu.bin |
| A640 ZAP | vendor/firmware/a640_zap.mdt plus a640_zap.b00, .b01, .b02 | Keep complete device-specific family; preserve ordinary loader validation and verify board/path requirements |
| ADSP/CDSP/SLPI/modem | Modem firmware partition image/adsp.mdt, cdsp.mdt, slpi.mdt, modem.mdt plus respective bNN segments | Inventory contains15/10/22/31 family files respectively; exact format/path mapping is pending |
| WiFi | Modem image/wlanmdsp.mbn and image/bdwlan.bin; vendor wlan configuration links | Determine upstream driver package format and board/calibration mapping before selecting copies |
| Bluetooth | Bluetooth image/crbtfw11.tlv, crbtfw20.tlv, crbtfw21.tlv; crnv11.bin, crnv20.bin, crnv21.bin and board variants; apbtfw/apnv families also present | Select by probed controller revision/board, not by filename guess |

[Complete modem/BT inventory](../kernel-out/vendor-phase3-20261220T015027Z-BZO2vx/firmware-partitions.txt)
and [DSP family list](../kernel-out/vendor-phase3-20261220T015027Z-BZO2vx/firmware-families.json)
are preserved. Vendor fstab identifies modem→firmware_mnt and
bluetooth→bt_firmware as vfat. The inherited MTP DTS requests
qcom/sm8150/{adsp,cdsp,slpi,modem}.mbn while installed files are split MDT
families. Those reference-board names are not validated RMX1931 package
names; do not just rename MDT files to MBN to satisfy a request. Current
board keeps those processors disabled pending a correct board/package map.
No persist/EFS calibration contents or user data were read or copied.

**Next actionable work:** Phase1's combined read-only fetch/damage-window
capture design can proceed alongside Phase3's offline source/interface
mapping. Phase0's multi-variant runtime harness is not yet implemented;
no new settings or firmware have been applied by this documentation pass.

## Vendor openness/source audit (2026-12-20; read-only)

**Finding: the installed vendor stack is mixed, not a verified fully
open-source/rebuildable vendor tree.** Do not equate the public kernel
source, publicly downloadable blobs, or a vendor NOTICE file with complete
source availability for every vendor library. Equally, do not call every
HAL proprietary merely because it lives on vendor or is an ELF binary.

The user reported TWRP mode. ADB verified serial a946c58b, RMX1931L1 and
TWRP 3.7.0_12-0. Recovery's existing /vendor was a small RAM-disk stub,
**not the installed vendor partition**. Actual by-name vendor resolved to
sda9 and was temporarily mounted separately as ext4 with ro,noload; the
kernel reported ro,norecovery. No journal replay or writable vendor mount
was requested. Selected identity/NOTICE/VINTF/graphics files were copied
for host-only inspection, never executed. The temporary mount was removed;
phone was left in TWRP as found. No boot, DTBO, ROM or kernel change/test.
Initial blkid utility was unavailable; filesystem type/read-only state was
confirmed by successful explicit ext4 mount and /proc/mounts instead.

[Audit evidence and SHA256SUMS](../kernel-out/vendor-openness-20261220T013829Z-GmP7Kd/),
[summary](../kernel-out/vendor-openness-20261220T013829Z-GmP7Kd/audit-summary.json),
[actual inventory](../kernel-out/vendor-openness-20261220T013829Z-GmP7Kd/vendor-inventory.txt),
[graphics classification](../kernel-out/vendor-openness-20261220T013829Z-GmP7Kd/graphics-classification.json)
and [ELF dependency/path evidence](../kernel-out/vendor-openness-20261220T013829Z-GmP7Kd/graphics-elf.txt)
retain findings separately from the original copied files. Local copied
sample hashes match the phone's read-only SHA256 output.

Actual vendor identity: samurai/RMX1931, release14, SDK34, platformmsmnile,
build date 2024-11-20. Its compatibility fingerprint includes Android11;
that fingerprint alone is not the vendor release—the explicit release/SDK
properties report14/34. Samples include Android34-target composer/SDM core
and Android30-target Adreno/extension ELF notes. These notes identify build
targets, not proof of Android17 or kernel6.18 compatibility.

| Component | Evidence / bounded conclusion |
| --- | --- |
| Kernel display/DSI and KGSL | Local [SDE source](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/sde/sde_kms.c), [KGSL source](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/msm/kgsl.c) and [COPYING](../android_kernel_realme_sm8150_hyperteam/COPYING) carry GPLv2 notices: source is available for these kernel pieces |
| Device configuration/extraction tooling | Public samurai device.mk and extract-files.sh have Apache-2.0 headers. They are source, but the extraction script copies listed binaries rather than rebuilding all vendor components |
| Qualcomm display userspace portions | Public display extension interface source has a BSD-3-Clause-style notice. Samurai device.mk lists hwcomposer.msmnile, gralloc.msmnile, mapper and allocator build targets. This establishes source-based parts exist, not exact rebuild provenance for every installed binary |
| Adreno GPU libraries and SDM extensions | Actual vendor contains prebuilt ELF libEGL_adreno.so, libgsl.so and libsdmextension.so; public proprietary extraction list includes these paths. Complete matching source/rebuildability was not established for these binaries |
| Other vendor firmware/HALs | Public extraction list includes camera/audio/firmware components; their individual source/license status was not exhaustively audited in this graphics-focused pass |

Important findings:

- Actual libgsl.so contains /dev/kgsl-3d0 and related KGSL device paths;
  libEGL_adreno.so depends on libgsl.so. This is evidence of the installed
  GPU stack's KGSL interface expectations, not a complete kernel ABI audit.
- Actual hwcomposer.msmnile.so depends on libsdmcore.so and related display
  libraries; libsdmcore.so depends on libdrm.so/libdrmutils.so. Thus neither
  "all graphics userspace is closed" nor "it cannot use any DRM interface"
  is justified. Matching upstream MSM UAPI/properties still needs checking.
- Installed libsdmextension.so SHA1 matches the public14.0 extraction pin
  e10d29f29b7a53b75369e58e8a165b2b86609f26. Installed libEGL_adreno.so and
  libgsl.so do **not** match that branch's pinned versions. Do not treat
  public14.0 as a byte-identical inventory of this installed vendor image.
- NOTICE contains Apache associations even for some prebuilt graphics
  files. This does not establish the complete binary's licensing or the
  availability of corresponding buildable source. Missing NOTICE entries
  likewise do not by themselves prove a binary is closed-source.

Public source evidence (exact Git blob SHAs retained in
[metadata](../kernel-out/vendor-openness-20261220T013829Z-GmP7Kd/public-source-evidence.json)):

- [Samurai proprietary-files.txt](https://github.com/crdroidandroid/android_device_realme_samurai/blob/14.0/proprietary-files.txt), blob41773b6835012f5dc08d2e6b00e91edc3000ad53: 1377 non-comment extraction entries, **not** unique files or a count of closed components.
- [Extraction script](https://github.com/crdroidandroid/android_device_realme_samurai/blob/14.0/extract-files.sh), blob7b65e6627fb03a8757a4f8857f8ce01dd38bb9e6.
- [Device build](https://github.com/crdroidandroid/android_device_realme_samurai/blob/14.0/device.mk), blob23b8f7adac92069a3a8a64fc8db67281fa45d0be.
- [Published Qualcomm display interface](https://github.com/LineageOS/android_hardware_qcom_display/blob/fd1cfe095f3cb4073f2ac6216e4d4457ba50f312/sdm/include/private/extension_interface.h), blob2e5bd49c28e23c44200e6f5f2477058f935852e5. This reference is not asserted to be the exact installed composer source revision.

Practical consequence: source-available kernel/config/display portions can
be adapted, but a full vendor update cannot be assumed to be a simple
rebuild. Establish exact source branches, blob provenance and kernel/API
compatibility per component before ROM integration. This audit does not
change the RAM-only display-test conclusion: Android vendor HALs are not
running in that initramfs test. No new flash is authorized by this audit.

## Current checkpoint: T1–T3 completed; Android14 restored (2026-12-19)

Read-only6.18 held capture and normalized working4.14 reference are now
complete; the detailed chronological record follows. User confirmed
Android normal, availability for three numbered repeats, and requested
all details be retained here. **All three candidate runs are complete and restored. Phone is on original Android14, not a test image.**
Observed candidate outcomes: retained logo/strip2/3, black1/3, full bands0/3. No clear causal rate-shift or display-success claim.

Candidate **695dec7e96e0**, [immutable image/paired ZIPs](../kernel-out/rmx1931-6.18-diagnostic/695dec7e96e0/):

| Artifact | SHA-256 |
| --- | --- |
| boot-diagnostic.img |695dec7e96e083ce75f9d639ca6f752edf7502cf981c5f8f9c168dcd5768e8ad |
| RMX1931-DIAG-6.18.zip |25c4f1e14f0742430c1ae291da0f568a91a55713bc3dfa14adc91ca5c819ba01 |
| RMX1931-RESTORE-4.14.zip |c538240fc6f380922eb3ba6256ef4e4bcc1873bb536be97e80afe50196ad4bb7 |

[Build log](../kernel-out/frame-diag-work/build-tearcheck.log),
[package manifest](../kernel-out/frame-diag-work/package-tearcheck.txt),
[candidate scope](../kernel-out/frame-diag-work/tearcheck-candidate.json),
and [exact isolated diff](../kernel-out/frame-diag-work/tearcheck-only.patch)
are saved. Config SHA6d3fd3b2... and embedded DTB SHA760de4f0... are
byte-identical to f90 and passive8220efde3fea. Instrumentation is unchanged
from the complete passive baseline. The only behavior change is the
board-gated tearcheck initialization pair: mode0, heightfff0. Threshold4/4
matches measured downstream non-qsync calculation; divider stays mode-derived.
External TE still connects through the existing post-kickoff callback.
PLL repair, DSC/PPS, lane-map default, clocks, IRQ masks, pattern,
brightness and90-second recovery timer are unchanged.

| Candidate run | User visual observation | Capture / restore status |
| --- | --- | --- |
| T1 | "realme logo along with half gibberish line of2mm stayed"; retained logo/strip, no full bands reported | Complete: held63.35s,14/14/14; stock hashes/Android14/touch restored and verified |
| T2 | Realme logo with approximately1mm gibberish strip; explicitly retained logo/strip | Complete: held63.33s,11/11/11; original hashes/Android14/touch restored after USB reconnection |
| T3 | Black screen after Realme logo (user report) | Complete: held63.34s,17/17/17; stock hashes/Android14/touch restored and verified |

T1 [raw capture](../kernel-out/capture-695dec7e96e0-T1-20261219T151405Z-hBaORl/6.18-capture.txt)
SHA-256 d7788db809749450cdb8d66ec5693884c04998a68571345527a7c45969644d4d.
Sent/held markers complete; held63.35s; starts/PP-done/frame-DONE14/14/14.
Heightfff0 and threshold4/4 observed at first kick and held. First-kick
sync is00180083: external TE is already connected by that sample, just
as in the working reference's kickoff samples. Source initializes mode0,
but existing autorefresh-disable/prepare paths can reconnect TE before
CTL start. **Do not claim this capture proves TE remained disconnected
until after trigger**, or silently add another sequencing change during
this immutable three-run batch. No post-setup/pre-prepare sample exists.

Live status frames/contact/max_contacts fields count touchscreen reports; they
are not the DPU frame counters. Use FRAME_COUNT for display commits.

T2 [raw capture](../kernel-out/capture-695dec7e96e0-T2-20261219T151754Z-Wb3YT3/6.18-capture.txt)
SHA-2560a1dec4dfbb2894654db82ea4913015fb05595c40ce1ddd6bb52f859db3625ca.
Sent/held markers complete; held63.33s; starts/PP-done/frame-DONE11/11/11.
All456-word samples complete, PPS matches, heightfff0 throughout.
Different totals from T1 are not a measured throughput/drop rate: these
are per-boot callback totals, not a fixed-count stimulus or panel ACKs.
User explicitly confirmed retained logo/strip, approximately1mm.

T2 recovery/transport checkpoint: host wait-for-recovery timed out; user
confirmed TWRP visible and cable connected. Unsandboxed USB still exposes
the old RMX1931-DIAG1d6b:0104 identity and ttyACM0, but ADB sees no device
and a7-second read-only serial probe is silent. Sandbox USB visibility
alone is not authoritative. This does not prove failure to boot TWRP.
[Transport note](../kernel-out/capture-695dec7e96e0-T2-20261219T151754Z-Wb3YT3/transport-note.txt)
records observations and missing restore verification. Asked for manual
TWRP Reboot→Recovery (not System) and USB reconnection. **No T3, no further
flash and no restoration-success claim until ADB/TWRP/hash gates return.**

T2 access subsequently returned on actual USB path1-11 after the user's
reconnection; ADB confirmed TWRP3.7.0_12-0, exact695 boot and original
DTBO. No host USB reset was issued. Paired restore installed; Android
verification is in progress. Host-only observer now supports --usb-path,
selecting the topology reported by adb devices -l and failing closed if
that path is absent, rather than choosing the other matching1-12 entry.
Two-device/missing-path selection checks and Python syntax check passed.
Default behavior remains compatible. **T3 kernel/image stays identical.**

T2 final recovery verification passed: independent original boot/DTBO hashes,
Android14 bootcomplete=1, stopped animation and touchpanel. The preceding
transport-pending paragraphs are the chronological incident record, not
the current device state.

T3 [raw capture](../kernel-out/capture-695dec7e96e0-T3-20261219T153033Z-AaLuy2/6.18-capture.txt)
SHA-25609f14c45a19877eba70580ecdda96bccf30c6e2b74ec6d5f8c34f5360c873e3f.
Sent/held markers complete; held63.34s; starts/PP-done/frame-DONE17/17/17.
The observer used the actual1-11 USB path; PPS and all456-word sample
bounds validate. Heightfff0 throughout. TWRP return and paired restore
completed without the T2 access interruption. Original boot/DTBO hashes,
Android14 bootcomplete=1, stopped animation and touchpanel all verified.
[Per-run analysis, exact user note, rollback capture and manifest](../kernel-out/capture-695dec7e96e0-T3-20261219T153033Z-AaLuy2/)
are retained, as for T1 and T2.

### Batch conclusion and default source

| Visually observed series | Black after logo | Retained logo/strip | Full bands |
| --- | --- | --- | --- |
| Historical f90 A1–A3 |2/3 |1/3 |0/3 |
| Historical bba B1–B3 |1/3 |2/3 |0/3 |
| Tearcheck695 T1–T3 |1/3 |2/3 |0/3 |

The two extra passive f90 derivatives are kept separate: one black report,
one transient-line report whose final state was not explicitly confirmed.
Do not silently pool these with retained-strip or sustained-black counts.
The historical comparison is not a matched randomized trial and has
different instrumentation; these small descriptive totals do **not**
establish a clear rate shift or rule out TE. Matching tearcheck height
has not produced sustained bands in this batch. Command DMA completion,
matching DSC/PPS and DPU frame-DONE are not proof the panel rendered the
intended pixels. The stable-scanout/Android17 UI gate remains unmet.

The trial is **not promoted**. Its immutable695 image, paired ZIPs,
[full trial source](../kernel-out/frame-diag-work/tearcheck-trial-phys-cmd.c)
and exact patch remain. Only our own tearcheck change was removed from
the default command-encoder source, verified byte-for-byte against the
saved pre-trial passive baseline. PLL reconciliation and passive telemetry
remain; legacy lane map is still default. [Default rebuild](../kernel-out/frame-diag-work/build-default-restored.log)
passed. No new default image was flashed and no Git reset/commit, ROM/data
wipe, DTBO change or interrupt-mask experiment occurred.

[Final normalized comparison](../kernel-out/frame-diag-work/comparison-final.json)
identifies both raw captures/hashes, active-kick DSC phase, separately
read stable DSI phase, exact PPS match and90/60Hz/MMIO-origin limitations.
Every one of the eight diagnostic/reference boots in this phase has a
unique directory, raw capture, identity/analysis, paired restore evidence
and checked SHA256SUMS; unbooted preparations are not counted as boots.

**Next evidence gap, not a new flash authorization:** validate the pixel
source/fetch and panel-facing transfer, not another blind IRQ/clock/TE
change. Existing fault accounting is pre-command, not a held-time audit
of new scanout-buffer reads. Before another candidate, compare the actual
SSPP/plane source address, stride/format, framebuffer content/mapping and
post-kick fault/underrun state against the working reference. If pursuing
TE sequencing specifically, sample immediately after tearcheck setup and
before prepare-for-kickoff; current kickoff samples already have TE on.
Keep splash retention/mapping separate. Any future efficacy claim needs
more matched baseline/candidate observations, not one successful-looking
logo/strip. No further test is running; the handset remains on rollback.

T1 height and “half line” wording are user estimates; neither duration nor
horizontal extent is independently calibrated. This outcome also occurred
on unchanged f90, so it does not establish improvement from tearcheck.

Every T run gets its own raw observer capture, UTC marker, user note,
analysis, reused4.14 reference identity/hash, paired restore/readback,
Android14/touch verification and SHA256SUMS. Observations are classified
separately as black, transient lines, retained logo/strip or sustained
full bands. Unknown final state stays unknown. Do not pool partial
observations into success or claim efficacy from one boot. Earlier A/B
visual outcomes were mixed; three candidate runs are an initial batch,
not a statistical guarantee. Extend matched observations if needed.

Unbooted reference preparations9b921fb62172/b9059d43a87a and unchanged
pretrial6.18 packageeaf24eef9259 are preserved but **not test results**.
Capture validation caught omitted registers, missing owner handle and
native-offset alignment before the behavior candidate. The assertion
that all *live*4.14 DSC words must match was rejected because a live
software-active read can return zero; active-kick history is the valid
programmed comparison, not an assumption that zero means DSC disabled.
The completed per-run captures and limitations below remain authoritative.

## Passive frame-state comparison: chronological capture record (2026-12-19)

The paragraphs below preserve the capture attempts in order; earlier
"pending/in progress" statements are historical. The current checkpoint
and final result above take precedence.

User-approved order: (1) capture f90-profile active/held state read-only,
(2) capture the same registers during working4.14 frames, (3) only then
prepare one isolated tearcheck-initialization candidate. **No tearcheck
behavior or interrupt mask has been changed in this phase.**

The instrumented f90-profile derivative is **2b567487c935**, not the
immutable f90 image itself. Config and embedded DTB match f90 byte-for-byte;
PLL repair remains, lane override remains absent. [Image/paired restore](../kernel-out/rmx1931-6.18-diagnostic/2b567487c935/).
Working-reference derivative **9b921fb62172** preserves the original Android
ramdisk and has no automatic recovery timer. [Reference/paired restore](../kernel-out/rmx1931-414-reference/9b921fb62172/).
[Build/package records](../kernel-out/frame-diag-work/) retain manifests.

Instrumentation adds bounded in-memory samples immediately before/after
the first three CTL starts and boot-local counts of CTL-start calls,
pingpong-done IRQ callbacks and frame-DONE callbacks. These are software
observations, not panel acknowledgements. Snapshot kinds: PP0, CTL1,
DSC2, INTF3, DSC output-mux4, with catalog IDs and offsets (not presumed
active block IDs). No counter enabling, status acknowledgement or register
writes are added. Reads add some execution time; “passive” does not mean
zero timing perturbation.

PP reads cover tear enable, sync configuration/height/write count,
initial value, interrupt count, threshold, start position, read/write
pointer IRQ positions, output/line counts, autorefresh and DSC mode.
Also capture INTF-based tearcheck, CTL top/flush/start/active routing,
DSC encoder/PPS-related and rate-control registers plus output mux, and
DSI stream control/totals and compression registers29c/2a4/2a8. Software
PPS is emitted as eight16-byte chunks;4.14 retains the actual pre-kick
message PPS similarly. Full PPS equality is not panel readback.

The6.18 RAM init reads a read-only debugfs endpoint at sent and held,
then replays both atomically published files over ACM before held status.
No force-resume: an inactive block is explicitly marked skipped. Kick
samples use the caller's existing active-power ownership. The4.14
reference extends its existing shell-readable proc-version hook because
normal Android shell has no root/debugfs access; it uses the existing
power-handle lock and skips inactive live MMIO instead of waking it.

Both kernels build; panel/packet helper checks, framebuffer pattern test
and shell syntax checks pass. The first passive run completed: user reported **black after Realme**.
[Raw capture](../kernel-out/capture-2b567487c935-held-20261219T145100Z-3W8lu2/6.18-capture.txt)
SHA-256 ce521a1707693ca9c15e19a60a1f393b3168d1723c4a7d07780901d818878fd6.
Both sent/held phase markers and live held at63.27s are present. At both
sent and held: CTL-start16, PP-done16, frame-DONE16 (catalog ID1).
Thus the software commit/frame completion path is exercised despite black
output; this is stronger than command-DMA completion, not panel readback.
Held DPU reads are powered,456 words per sample. DSC0/1 common mode3,
encoder003880ca, picture04380960, slice021c001e, chunk021c0000; output
mux0/1. Active INTF0 (catalog ID2) tear enable1, sync00180083,
height12f8, threshold00040004, start960, read-pointer961. DSI compression
2a4=3901,2a8=21c. These are observations awaiting the working baseline.

Validation found stream0 CTRL54 and MDP_CTRL2=1b4 missing from the held
list, although after-encoder stage retained04390039/00010006. They are
being added to both snapshot images; repeat once for complete held
coverage before any behavior change. Debugfs glob resolves three aliases:
three separately timestamped live reads, not three boots. Preserve all
raw data; do not conflate alias reads or reinterpret early PP zeros when
TE actually resides in INTF. Working4.14 comparison remains pending.

The complete passive repeat **8220efde3fea** adds54/1b4 reads without
behavior changes. [Raw6.18 capture](../kernel-out/capture-8220efde3fea-held-20261219T145531Z-O5sUxp/6.18-capture.txt)
SHA-256 e9ad716c32739fd404190599ec31404431529c290ab917d1548c4ef7e6bfdae7.
Sent/held markers complete, held63.12s, all samples powered; CTL-start15,
PP-done15, frame-DONE15 at both phases. Held DSI54=04390039,
58=09600168,1b4=00010006,2a4=00003901,2a8=0000021c.
All complete128-byte PPS records hash
 a5ee5bfb44d52ecb2ee24ac19741f667db6e4c8f78fd1a8d4bfa24f3cbdb2f4a.
User: **"I saw some lines for split second post real me logo"**;
classify as transient lines, not sustained logo/strip or scanout success.
Final screen was not explicitly confirmed in that message. Both passive
runs were restored with original hashes and Android14/touch verified.

Reference079a034904d6 supersedes the unbooted9b921fb62172/b9059d43a87a
packages: it includes54/1b4 and resolves the actual DRM power handle
rather than an unused copied clock-info field. [Final reference/restore](../kernel-out/rmx1931-414-reference/079a034904d6/).
It is now being captured, with no automatic timer; explicit recovery
and paired restore are required. No tearcheck candidate yet.

Working-reference079a034904d6 booted Android14 normally (user confirmed).
[First raw4.14 frame capture](../kernel-out/capture-079a034904d6-frame-20261219T145936Z-iEiDyx/4.14-capture.txt)
SHA-2566d1cfb2cf6ff5d8c0cd353ee569fafdffa9ab4970b360b20421fa41298c668ea;
[second read](../kernel-out/capture-079a034904d6-frame-20261219T145936Z-iEiDyx/4.14-capture-second.txt)
SHA-256e7ad53bb2a8a09b6cf1be71967dbba28cc1ea485fc891c362cea147246ee3f36.
Counts advanced632/631/631 to671/671/671 (start/PP-done/frame-DONE),
which is positive evidence of working transfers. All sampled DSC encoder
and rate-control words match6.18. PPS matches all128 bytes. Tearcheck
threshold4/4 and start960/read-pointer961 match. Live height differs:
4.14=fff0 versus6.18=12f8. Live sync divider58 versus83 is not directly
comparable: the4.14 display report says90Hz, while6.18 is fixed60Hz.
Catalog base offsets also differ by1000 due to MMIO origin; normalize
physical address/DSC ID rather than comparing mux offsets literally.

The reference DSI block still explicitly reported no-power-handle:
its controller drm_dev field is unused too. No skipped value is treated
as zero. The corrected reference **3f9758e9fa0d** passes the actual owning
KMS phandle directly to the passive reader. This reference is now being
captured before any behavior change.079 was restored and Android14,
original boot/DTBO and touch verified. User is available for three later
numbered tearcheck-candidate visual reports; no candidate is flashed yet.

Reference3f9758e9fa0d captured DSI with the owning KMS handle; raw capture
[86448e5a...](../kernel-out/capture-3f9758e9fa0d-frame-20261219T150354Z-PHDgmm/4.14-capture.txt)
and [second read](../kernel-out/capture-3f9758e9fa0d-frame-20261219T150354Z-PHDgmm/4.14-capture-second.txt)
retain the unmodified evidence. **Its DSI off fields are native4.14 offsets,
not normalized6.18 offsets.** Mainline advances its base by four bytes
(DSI_6G_REG_SHIFT); downstream retains the version word at offset0.
Validation caught this before interpreting differing DSI values or making
a tearcheck change. Re-label only in analysis: do not modify raw records.
Stream0 words at native58/5c already match04390039/09600168. Native2a8
is compression CTRL, not CTRL2; native2ac width and native1b8 MDP_CTRL2
were absent. A final passive reference corrects reads to normalized+4
and records both off and hw_off. DPU/PPS comparisons are unaffected.
This is capture repair, not a hardware hypothesis or a new behavior test.

### Same-register gate completed; isolated tearcheck candidate building

Final normalized reference **c30773af8c66**:
[first raw read](../kernel-out/capture-c30773af8c66-frame-20261219T150812Z-YOGI97/4.14-capture.txt)
SHA-2563cb842c52e99762855f6b1178f28141918b3a2e9ba57935b36a7d6b445d23bc1;
[second raw read](../kernel-out/capture-c30773af8c66-frame-20261219T150812Z-YOGI97/4.14-capture-second.txt)
SHA-25682b8e8eeec2c5a074e17428cfdbeae1766adf9be111355740958485c874741c9.
Frames advanced657/657/657 to695/695/695. Full startup/touch and original
boot/DTBO/Android14 restoration passed. Compare against the complete
8220efde3fea6.18 capture/hash above; do not substitute unnormalized3f data.

| Field / phase |6.18 f90-profile passive | Working4.14 normalized |
| --- | --- | --- |
| DSC encoder/rate-control words | DSC0/1 programmed at kick and held | Active-kick slot5 matches all captured DSC words |
| PPS |128 bytes, hash a5ee5bfb... | All128 bytes identical |
| Stream0 CTRL/TOTAL |04390039 /09600168 | Same in second read |
| MDP_CTRL2 |00010006 | Same in second read |
| Compression stream0 / width | CTRL low16=3901 / width low16=021c | Same; unused stream1 datatype fields differ |
| Tearcheck threshold/start/readptr |4/4,960,961 | Same |
| Tearcheck configured height |12f8 (2*vtotal) |fff0 after kernel configuration |
| Runtime divider |83, fixed60Hz |58, Android reports90Hz; do not copy divider |
| Frame completion |15/15/15 at held | Counts advance; totals are not comparable workloads |

The final reference first live DSI read caught a different/transitional
state; the second read has stable full-frame stream values. Live DSC words
in this final reference were zero even with the software power vote active,
while active-kick history is programmed and matches. **Software-active is
not proof every sub-block clock is on.** Do not conclude DSC was disabled
from that live zero read. No force-resume or counter enable was introduced.
Use the active-kick DSC sample and separately identified stable DSI sample;
these are not one atomic whole-display snapshot.

Only after this gate, the6.18 candidate changes RMX1931 tearcheck initial
mode1→0 and height2*vtotal→fff0. Divider remains mode-derived; threshold4
already equals the measured downstream non-qsync computed result. The
existing post-kickoff TE connection remains unchanged. This does not port
qsync/VRR machinery or claim that all downstream sequencing is identical.
[Exact isolated source diff](../kernel-out/frame-diag-work/tearcheck-only.patch).
Same passive instrumentation, DSC, PPS, lane map, clocks and interrupt
masks remain. Three numbered candidate runs are authorized/observable;
no visual result or rate-shift claim exists yet. A single changed screen
will not promote this candidate.

Interpretation gate: require complete phase markers, powered samples,
correct image identity and counters/route IDs before comparing values.
Static disabled counters remain inconclusive. If a held block is off,
report that limitation and use the active-kick evidence; do not silently
resume it or call missing registers zero. Restore original boot/DTBO and
verify Android14 after each diagnostic/reference before any candidate.

Tearcheck candidate remains gated on these captures. Repeats must use
matched instrumentation and classified visual outcomes across several
boots per candidate; one changed screen is not evidence. Compare black,
logo/strip and full-frame outcomes separately, with denominators and
uncertainty; extend sampling if outcomes overlap. Earlier A/B results
are mixed, not a stable lane-map distinction.

## Resume checkpoint and retained changes (2026-12-19)

At the user's pause, A2 had completed and been restored. B2's installer
had written the candidate in TWRP, but **B2 was never booted**. Its paired
restore was installed before leaving recovery; original boot/DTBO hashes
and Android14 boot_completed=1, stopped animation and touchpanel were
verified. [Cancelled B2 preparation](../kernel-out/capture-bba4982ebb94-B2-20261219T095401Z-c7gkTq/)
contains install/readback/restore evidence and a verified manifest, not
a fabricated6.18 capture. Do not count this as a B observation.

Completed filmed [A2 capture](../kernel-out/capture-f90dabe83419-A2-20261219T094949Z-N73czq/6.18-capture.txt)
SHA-256: d79b16eba1ab3b1211f8b95f866932b800da545eaccdb773a7045d6dc99f8ac7.
PLL restore and command DMA succeeded; software held at63.31s. The user
reported a gibberish strip/retained logo at15:20, about1.9mm, lasting
about2minutes. Pre-kick splash observations1461, command-page count0;
first/last fault ns990657916/1017686457, kick1110925103. Original boot,
DTBO and Android14 were restored/verified afterward. [A2 analysis,
user note and manifest](../kernel-out/capture-f90dabe83419-A2-20261219T094949Z-N73czq/)
preserve raw evidence separately from interpretation.

On resume at approximately14:18UTC, the handset again reported Android14,
kernel4.14.348-openela-perf+, boot_completed=1, animation stopped,
battery100%. User confirmed recording readiness again. Remaining filmed
order was **B2 (fresh directory), A3, B3** with the same immutable images; all are now complete.
Do not rerun A2 or overwrite the cancelled B2 directory.

### Resumed repeat series

B2 resumed in a fresh directory after the recording-ready confirmation;
the earlier cancelled install remains excluded from boot/run counts.
The several-hour break between A2 and B2 is recorded in UTC/local marks;
do not describe this as one uninterrupted tightly controlled A/B trial.

| Run | Profile | Result / user observation | Pre-kick splash observations |
| --- | --- | --- | --- |
| A2 (before pause) | A, f90 | DMA/held pass; user: logo plus approximately1.9mm gibberish strip, around15:20 |1461; first990657916 /last1017686457 ns |
| B2 (resumed) | B, bba | DMA/held pass; user: same strip/logo about19:51, blank then TWRP about19:52 |1104; first769591405 /last795257239 ns |
| A3 | A, f90 | DMA/held pass at63.05s; black after logo disappears, no gibberish strip |1518; first856444010 /last881651666 ns |
| B3 | B, bba | DMA/held pass at63.30s; user explicitly confirmed black after Realme logo disappears |1918; first718848906 /last743866197 ns |

For B2, final blanking coincides approximately with the recovery return;
do not label it an independent display dropout without finer timing.
A2 and B2 both show retained logo/strip, so that outcome is not unique
to the lane-map change. No full grey bands have been reported in either.
Clock receipt timestamps do not replace kernel-event timestamps.

Resumed [B2 raw6.18 capture](../kernel-out/capture-bba4982ebb94-B2-20261219T142005Z-i3Je2h/6.18-capture.txt),
SHA-256 c7903cfa26521292b691651ac17e7abb8786360faa15091cad88715c6919daed;
TRACE_END plus live held at63.05s retained. [Analysis, exact user note,
clock markers and manifest](../kernel-out/capture-bba4982ebb94-B2-20261219T142005Z-i3Je2h/)
are saved separately. Original boot/DTBO readback and Android14 startup,
stopped animation and touchpanel passed after B2. [4.14 rollback capture](../kernel-out/capture-bba4982ebb94-B2-20261219T142005Z-i3Je2h/4.14-capture.txt)
SHA-256 d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
The reused instrumented 4.14 reference remains553faa4ab731 below.

### Completed visual comparison and next diagnostic

| Profile | First visual run | Second visual run | Third visual run |
| --- | --- | --- | --- |
| A: PLL repair only | Blank after logo | Logo + strip | Black after logo; no strip |
| B: PLL repair + lane write | Logo + strip | Logo + strip until recovery return | Black after logo |

Both profiles vary: there is **no stable visual separation**, and no
full-frame grey bands were observed. Command DMA completion and software
held are not proof of panel scanout. The four requested additional repeats
are complete; do not repeat unchanged A/B boots merely to select a winner.

[A3 raw capture](../kernel-out/capture-f90dabe83419-A3-20261219T142434Z-ZjsSOJ/6.18-capture.txt)
SHA-256 ece5554a42601f888118537db3b380f307ebd4df50fb1cb30e084e85aaf113c1.
[B3 raw capture](../kernel-out/capture-bba4982ebb94-B3-20261219T142905Z-Ns7SiW/6.18-capture.txt)
SHA-256 3ba9e89c33434ea998be8b237245cecf3817346030f35d962a333296a1e4d1c9.
Original boot/DTBO hashes, Android14 boot completion, stopped animation
and touchpanel were verified after A3 and B3. Each directory keeps the exact user note, analysis, rollback capture and
SHA256SUMS. Reuse the instrumented4.14 reference below, explicitly labelled
as reused rather than claiming a new instrumented reference boot.

User also reports that working4.14 has about a one-second pause before
its splash/logo reloads. This is an approximate user observation, not an
instrumented timing measurement. A brief black transition alone is not
failure; the6.18 result here remained black without the requested bands.

**Next:** passive DPU/MDP snapshots on **both** profiles, at active frame
kick/encoder enable and held: INTF, CTL, pingpong, counter-enable state,
DSC/output routing and clock/power state. Guard reads against powered-off
hardware; report skipped samples explicitly. Do not force resume, enable
counters or change timing for this passive comparison. Static disabled
counters are inconclusive, not proof of a stall. Keep splash mapping and
retention as a separate track; leave interrupt masks untouched.

### Source/tool change ledger

| Retained change | Files / scope |
| --- | --- |
| RMX1931/SM8150 prepared-PLL reconciliation | [PHY lifecycle](drivers/gpu/drm/msm/dsi/phy/dsi_phy.c), [declaration](drivers/gpu/drm/msm/dsi/phy/dsi_phy.h), [7nm provider](drivers/gpu/drm/msm/dsi/phy/dsi_phy_7nm.c): after cached-state restore, reconcile software-on/hardware-off using existing prepare/lock/global-clock/RBUF sequence; propagate failure; no CCF-reference or rate change |
|6.18 bounded PHY snapshots/write history | [7nm PHY](drivers/gpu/drm/msm/dsi/phy/dsi_phy_7nm.c) and [host](drivers/gpu/drm/msm/dsi/dsi_host.c): common200/PLL260/lane280, pre-kick in-memory snapshot, post-wait report, bounds/validity/phase/root-address/overwrite metadata; print outside the write-ring spinlock |
| Actual command-buffer evidence | [Host](drivers/gpu/drm/msm/dsi/dsi_host.c): first CPU header bytes, GEM backing address/flags/protection and IOVA; existing active-domain software/CB route probes retained |
|6.18 reset observation only | [Panel](drivers/gpu/drm/panel/panel-samsung-sofef03f-m.c): wrap existing operations with timestamp, logical request, polarity, raw readback and result; no new reset toggle/order |
|4.14 reference instrumentation | [Controller](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_ctrl.c), [PHY v4](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_phy_hw_v4_0.c), [PLL](../android_kernel_realme_sm8150_hyperteam/drivers/clk/qcom/mdss/mdss-dsi-pll-7nm.c), [panel](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_panel.c):1024 bounded ordered records, mapped-range/GDSC checks, packet6 snapshot, separate PHY/controller classification, PLL alias normalization, existing reset readbacks and enable-call markers |
| Reference packaging checks | [Packager](tools/rmx1931/package-reference.py) requires stage/packet/PHY tags and preserves original Android ramdisk; reference has no90s return timer |
| Replay additions | [RAM init](tools/rmx1931/init) includes link/reset/buffer and clk/genpd cleanup records; no controller behavior change |
| Host observation | [Observer](tools/rmx1931/observe.py): optional --follow-status through held; expected disconnect handling; optional --utc host-read UTC/monotonic tags with kernel-event times kept separate. PTY checks passed; defaults retained |
| Temporary lane change removed from default source | [Host](drivers/gpu/drm/msm/dsi/dsi_host.c) retains legacy lane programming. The8421 candidate is preserved only in profile B packages/captures for A/B comparison; it is not declared ineffective or silently promoted |
| Passive frame/DSC/TE telemetry | [6.18 KMS](drivers/gpu/drm/msm/disp/dpu1/dpu_kms.c), [encoder](drivers/gpu/drm/msm/disp/dpu1/dpu_encoder.c), [command encoder](drivers/gpu/drm/msm/disp/dpu1/dpu_encoder_phys_cmd.c), [diagnostic API](drivers/gpu/drm/msm/rmx1931_frame_diag.h), [DSI host](drivers/gpu/drm/msm/dsi/dsi_host.c), [DSI declaration](drivers/gpu/drm/msm/dsi/dsi.h): bounded first-three-start history, independent callback counters, read-only sent/held endpoint, software PPS chunks and guarded DSI reads; software-power flag is not per-block clock proof |
| Working-reference passive comparison | [4.14 KMS](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/sde/sde_kms.c), [encoder](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/sde/sde_encoder.c), [command encoder](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/sde/sde_encoder_phys_cmd.c), [DSI controller](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_ctrl.c), [proc hook](../android_kernel_realme_sm8150_hyperteam/fs/proc/version.c): same offsets normalized to mainline, actual owner power handle, active-kick snapshots, captured message PPS and shell-readable evidence; never force clocks for reads |
| RAM snapshot transport | [Init](tools/rmx1931/init), [display stimulus](tools/rmx1931/display-init): read-only debugfs mount, atomic sent/held snapshot publication and serial replay before held status; [existing stimulus check](tools/rmx1931/check-pattern.py) adapted to temporary snapshot paths and passed |
| Host USB-path selection | [Observer](tools/rmx1931/observe.py) optional --usb-path pins actual topology; selection/missing-path and syntax checks passed, default remains compatible; host-only, does not change immutable test image |
| Isolated tearcheck trial removed from default | [Exact patch](../kernel-out/frame-diag-work/tearcheck-only.patch), [candidate metadata](../kernel-out/frame-diag-work/tearcheck-candidate.json), [baseline source copy](../kernel-out/frame-diag-work/f90-passive-phys-cmd-baseline.c): RMX1931-only initial mode0/heightfff0; other behavior unchanged; three-run batch unproven, source reverted, immutable candidate preserved |


Profile A remains f90dabe83419 (PLL repair only); profile B remains
bba4982ebb94 (PLL repair + lane write). Their package/restore hashes are
listed below. All raw captures remain unchanged and all test images are
preserved. Revert compile/display checks passed with PLL repair retained.
Earlier FDT/UFS/touch/DPU/SMMU diagnostics and other pre-existing worktree
edits remain; the full Git diff must not be described as newly created
by this phase. No Git commit/reset, ROM/data wipe, DTBO modification,
splash-mapping fix or interrupt-mask experiment was performed here.

## Current result: command transport repaired; full-frame scanout unresolved (2026-12-19)

Candidate f90dabe83419 exercised the prepared-PLL reconciliation and
cleared the first-command blocker in its first captured run. This is
not yet a verified Android UI boot or independently verified scanout.

### Offline mode/fault check and recorded A/B replication

Both trees configure **command mode**. The 6.18
[panel driver](drivers/gpu/drm/panel/panel-samsung-sofef03f-m.c) sets
mode_flags=MIPI_DSI_CLOCK_NON_CONTINUOUS without MIPI_DSI_MODE_VIDEO.
The working [4.14 panel DTS](../android_kernel_realme_sm8150_hyperteam/arch/arm64/boot/dts/qcom/dsi-panel-samsung-sofef03f-m-amoled-dsc-fhd-plus-90fps-cmd.dtsi)
explicitly sets qcom,mdss-dsi-panel-type="dsi_cmd_mode". A retained logo
therefore does not by itself prove continued host video scanout; retained
panel content is a plausible explanation, not a memory-readback result.

Both sources specify 1080x2400, physical size68x152mm, and DSC slice
height30 / width540 with two slices across. Using those dimensions,
2mm is about31.6 vertical lines; **30 lines are1.9mm**. The estimated
strip height is close to one DSC slice row. This is a measurement lead,
not proof of a DSC/FIFO/burst limit or a stalled transfer; obtain a
calibrated image/reference before treating the estimate as a line count.

Saved repaired-PLL fault accounting, before kickoff:

| Profile / run | Counted splash observations | First / last fault ns | Last fault before kick | Visual observation |
| --- | --- | --- | --- | --- |
| A=f90, first run | 0 | Not applicable: no counted observations | Not applicable | User did not observe |
| A=f90, visual repeat | 1865 (10 printed /1855 suppressed) | 727697760 /757021770 | 94.766ms | Blank after Realme |
| B=bba, lane repeat | 1911 (10 printed /1901 suppressed) | 784914270 /818576718 | 85.629ms | Logo retained, approximately2mm grey line |

The visually observed A and B fault counts are similar; B does not have
fewer. The unobserved A run also shows within-profile fault variability.
All three pre-kick command-page counts are0. These are domain-local
IRQ-level observations, not exact bus-request totals. Successful runs
have no after-timeout probe, so these counts are **not held-time fault
totals**. Missing printed fault messages in a replay do not override the
retained counters. Even a future difference in counts would not alone
exclude lane effects or prove splash handoff caused the visual result.

The user confirmed **recording ready** for two additional immutable-image
repeats of each profile. Planned order: A2, B2, A3, B3; restore and verify
original boot/DTBO and Android14 after every run. A already has two
hardware boots but only one visually observed; these new runs target
three visually observed runs per profile, not a false assertion that
the unobserved A boot supplied visual evidence. No splash-mapping,
clock-state instrumentation or new kernel change is bundled.

Host [observer](tools/rmx1931/observe.py) --follow-status --utc adds
host-read UTC and monotonic timestamps to each serial line and retains
live held status. Defaults and kernel images are unchanged. Kernel
event timestamps remain separate: most trace lines are replayed after
USB enumeration, so UTC receipt must not be called command-event time.
UTC/local reboot markers are saved for the filmed clock; local IST is
UTC+05:30. Any boot-time alignment derived from live status must retain
delivery/scheduling uncertainty and clock resolution. Do not assert
that a strip began at a specific command if that timing is unresolved.

After replication, take passive held-state INTF/CTL/pingpong,
counter-enable, framebuffer/DSC and clock/power snapshots on B if its
visual outcome is reproducible; otherwise compare both profiles.
Clock/power state at kickoff and splash retention remain separate open
tracks. Repeated visual association can strengthen the lane A/B lead,
not by itself establish the physical mechanism.

Filmed A2 user report: **"at15:20 the gibberish line1.9mm is there and
logo is still there till2mins"**. A2 is PLL-only f90, not the lane-map
candidate. Thus logo-plus-strip is not unique to B, and the earlier
blank-versus-logo observation is not a deterministic profile distinction.
The time, height and duration are reported approximations; no calibrated
video measurement has yet been made. Do not turn the supplied1.9mm
estimate into independent proof of a30-line DSC boundary.

| First candidate result | Captured evidence |
| --- | --- |
| PLL restored | DSI_PLL_RESTORE ret=0, PLL_CNTRL=1, status=51 (lock bit0), RBUF=1, CTRL_3=4 |
| DMA starts / signals completion | First-ms status OR=3 includes DMA_BUSY; INTR OR=02000203 includes DMA_DONE. First sample +1407 ns has status3/DONE; status clears by +4011 ns; IRQ acknowledgement observed by +262292 ns. These are sampling observations, not precise wire-transfer latency |
| First 9d packet | Actual header9d011580; completion wait=3 (>0), no DMA timeout |
| Panel/program pattern | All initialization/backlight operations accepted; panel=sent, framebuffer1080x2400, pitch4352, brightness128 |
| Pre-kick counted faults | 0 in this captured domain/window; do not generalize this to every future handoff or fault path |
| Visual observation | User did not observe the first run and explicitly requested the identical repeat |
| 60-second hold | Not captured in the first run: the observer exited at TRACE_END around29s. The USB descriptor is static after enumeration, so a descriptor-watch deadline without held does not prove failure |

First successful-command [6.18 capture](../kernel-out/capture-f90dabe83419-20261219T092507Z-1a3pEo/6.18-capture.txt),
UTC run 20261219T092507Z, SHA-256
1ea3ee10630d3d9a5da9b662822f90073e30d9185e3d959294d3b868a41e1b1b.
[Analysis, status observation and restore gates](../kernel-out/capture-f90dabe83419-20261219T092507Z-1a3pEo/)
retain the raw result and limitations. Original boot/DTBO hashes were
restored and Android 14 startup/touch verified before the requested repeat.
[4.14 rollback capture](../kernel-out/capture-f90dabe83419-20261219T092507Z-1a3pEo/4.14-capture.txt)
SHA-256 d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
Working instrumented 4.14 comparison remains the 553faa4ab731 capture
linked below; rollback /proc/version is not an instrumented reference.

The visual repeat uses the exact same boot image/package, not another
kernel change. Host-only [observer](tools/rmx1931/observe.py) now supports
--follow-status: retain TRACE_END, then keep the ACM stream open until
live panel=held or the existing90s deadline. It tolerates expected gadget
disconnect at timed recovery. A PTY check verified that sent/held records
after TRACE_END are retained. Default observer behavior is unchanged.
No GPIO, timer, brightness, kernel or initramfs change is bundled.

Next gate: user-visible steady grey bands plus the software hold record.
If commands succeed but the panel is black/garbled, investigate scanout
and panel behavior separately; do not return to the resolved first-packet
timeout or claim the full display/Android gate passed. The board-scoped
PLL fix remains a boot-stage candidate pending broader lifecycle review.

### Identical visual repeat: software held, no visible bands

The user requested the same image again after missing the first run.
Exact boot f90dabe83419d838d362ea042ebebb61579a56de2b5e413b0ed7be1240f0ab55
was reinstalled with unchanged DTBO; only the host observer used
--follow-status. PLL restore and first-packet completion reproduced.
Live serial records show panel=sent through t=60.15 and panel=held at
t=63.34, brightness128, framebuffer1080x2400 / pitch4352. This is a
software timer/API result, not proof of visible scanout.

**User observation:** "no bands"; clarified as "post realme screen a
blank screen". The visible-display gate FAILED. Do not label this a
working display or Android UI boot. Touch-event frame counts in the
status are touchscreen reports, not display-frame counters.

Raw [visual-repeat 6.18 capture](../kernel-out/capture-f90dabe83419-visual-20261219T093003Z-gqBomS/6.18-capture.txt),
UTC run 20261219T093003Z, SHA-256
55327b91019e0ff2b6ba81209580301d08b54379fed1ccee04946a9562d8fb9c.
TRACE_END is retained within the capture, followed by live status;
the final line is intentionally held rather than TRACE_END.
[User observation, parsed result and restore evidence](../kernel-out/capture-f90dabe83419-visual-20261219T093003Z-gqBomS/)
are separate from raw serial output. Original boot/DTBO hashes and
Android 14 startup/touch were verified after the repeat. Its separate
[4.14 rollback capture](../kernel-out/capture-f90dabe83419-visual-20261219T093003Z-gqBomS/4.14-capture.txt)
SHA-256 is d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
The instrumented 4.14 reference remains 553faa4ab731, linked below.

### Retained lane-map repeat on the repaired PLL baseline

Candidate bba4982ebb94 keeps the PLL repair and observation hooks exactly
as the working-command baseline, changing only the RMX1931 four-lane
default lane-map write from legacy0 to downstream8421. No brightness,
clock/rate, reset order, trigger, FIFO, mapping or interrupt-mask change
is bundled. This is the previously retained idle-state question, not a
claim that the busy-only 9616bdce3e09 experiment ruled lane mapping out.

| Repeat evidence | Decision |
| --- | --- |
| PLL remains locked, lane write/readback changes, pre-kick STATUS0=0, commands complete and bands become visible | Supports a separate lane-programming contribution; verify the visual/software hold gate before claiming scanout |
| Same idle/locked/command-complete state, lane readback matches reference, still blank | Idle-state candidate exercised but no demonstrated display benefit; remove only the lane-map addition and retain the independently supported PLL repair |
| Busy state, PLL failure, changed packet outcome or missing trace | Retain the exact state and avoid claiming an idle-state exclusion |

[Candidate pair](../kernel-out/rmx1931-6.18-diagnostic/bba4982ebb94/):
boot bba4982ebb942b439862267b034b087fec4d39c328da022f3dba63e7f5775cfd;
test ZIP fa36c997a102e3eedefad937434ede07218695cd7203caa6bc791db8c208a0b3;
restore ZIP 9c4d1c312ea1e3e587c6cb7b0522adf75d26e4c1001b26f0c20e916d688600f7.
[Build log](../kernel-out/rmx1931-pll-lane-repeat-build.log), display
checks, ZIP integrity and checksums passed; command-line fields, config
and DTB match f90dabe83419. Global ignore-unused/bypass flags are absent.
Live MDSS clock/power-state samples and MDP takeover comparison remain
open; successful command DMA does not by itself validate DPU scanout.

### Idle-state lane-map repeat result bba4982ebb94

| Evidence | Result | Meaning |
| --- | --- | --- |
| Repaired PLL | ret0, CTRL1, STATUS51, RBUF1, CTRL_3=4 | The PLL repair remained active |
| Lane map | Timestamped 0xac write8421; readback1 | Candidate exercised and matched working 4.14 readback |
| First kick | STATUS0=0, lane=1f1f, INTR02000202 | The explicitly requested idle-state case was captured, unlike the earlier busy-only test |
| DMA / buffer | DMA_BUSY/DONE observed; positive wait3; header9d011580; no DMA timeout | Command transport still completes |
| Software hold | panel=held at t=63.32, 1080x2400 / pitch4352 / brightness128 | API/timer hold passed; not visible scanout proof |
| User visual report | "2mm grey line with realme logo staying" | No full-frame grey bands. A retained logo/partial line does not establish correct DPU scanout or a causal lane-map improvement |

The user emphasized: **"but this time the boot logo stayed"**. Preserve
the A/B distinction; these are not visually identical failures:

| Profile | Observed screen after the Realme splash |
| --- | --- |
| f90dabe83419: PLL repair, legacy lane selector0 | Went blank after the Realme screen; no bands |
| bba4982ebb94: PLL repair + downstream lane write8421/readback1 | Realme logo stayed visible, with an approximately2mm grey line; no full-frame bands |

Both profiles completed command DMA and reached software held. The
observed difference keeps lane programming/handoff as an A/B lead;
do not summarize the repeat as "no change" or claim lane mapping is
ruled out. It also does not prove the retained logo is newly generated
by the 6.18 framebuffer. Future passive scanout measurements should
identify which of these two profiles is being measured, and compare
both if needed without silently stacking another behavior change.

Raw [idle lane-repeat 6.18 capture](../kernel-out/capture-bba4982ebb94-20261219T093600Z-rOPqfP/6.18-capture.txt),
UTC run 20261219T093600Z, SHA-256
90140d0ed766aa43f3c270d87858bfec97624d26a0ab17a63b8f9522b4e0a824.
[User report, parsed analysis and run evidence](../kernel-out/capture-bba4982ebb94-20261219T093600Z-rOPqfP/)
retain raw serial and chat observation separately. Working instrumented
4.14 reference remains 553faa4ab731, not a new 4.14 boot for this test.

The temporary lane-map addition was removed from the default source
pending scanout evidence, not declared ineffective or discarded as an
A/B comparison. Its exact candidate package and capture are retained.
The independently supported PLL repair remains. The partial-line/logo
observation may involve splash or scanout timing; do not claim that
cause from one visual report. The idle repeat is now exercised, so do
not relabel it as still missing or repeat unchanged merely to reproduce
an already retained result.

After this repeat, its paired restore passed independent original boot
and DTBO readback: b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de
and 76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a.
Android 14 boot_completed=1, stopped animation and touchpanel detection
were verified; pstore was empty. [4.14 rollback capture](../kernel-out/capture-bba4982ebb94-20261219T093600Z-rOPqfP/4.14-capture.txt)
SHA-256 d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
[Per-file manifest](../kernel-out/capture-bba4982ebb94-20261219T093600Z-rOPqfP/SHA256SUMS)
includes the separate user observation and final restore checks. The
lane-addition revert was [rebuilt and checked](../kernel-out/rmx1931-pll-lane-revert-check.log)
with the PLL repair retained; no additional image was flashed.

**Next measurement priority:** passive DPU/MDP INTF, CTL, pingpong,
framebuffer/DSC routing and counter-enable/state snapshots after encoder
enable and while the pattern is held, alongside the retained live MDSS
AHB/HF AXI/SF AXI/MDP clock and power-domain samples at kickoff. Compare
with a powered working 4.14 state. The earlier pre-transfer MDP snapshots
alone do not establish whether the new framebuffer ever scans out.

## Continuation build: PLL-retained passive DPU/DSI observation package (2026-12-19)

A continuation build was completed from the current PLL-retained,
lane-map-reverted source. The storage build passed and the display-enabled
package was created separately for passive scanout observation. It adds no
panel, lane, reset, trigger, FIFO, brightness or interrupt-mask behavior
change. The display package contains the existing observation-only DSI
series and MDP INTF/CTL/pingpong samples.

[Continuation display package](../kernel-out/rmx1931-6.18-diagnostic/2493abc3c75d/)
boot image SHA-256
2493abc3c75d1e252cee106d88c4194fde9b4995f094ec61e06df32765931d88.
Diagnostic ZIP SHA-256
ed3f4c900a4df2a324a9e0cadb1bc2d607b1e6d85137a02bd869dc145822fa92;
restore ZIP SHA-256
40164c3b4ea2ea7256d3d80ecfba7ea295385df2f66548806b470329e306a96b.
The display-package manifest is retained in the package directory.
[Continuation build log](../kernel-out/rmx1931-continue-build.log)
SHA-256 bc7837a267c9185fe1bd88b0c08ec2d190ba9ef16b7527c94e45d77f3c4a3a91.

No handset boot or visual result is claimed by this build. The next
hardware gate requires the standing capture procedure, exact boot-image
and restore verification, followed by passive live MDP/DSI held-state
evidence. If that repeat is performed, identify both the 4.14 and 6.18
capture paths and hashes and do not interpret retained splash content as
new framebuffer scanout without readback or an independently calibrated
frame comparison.
Keep splash-retention design separate and do not bundle another panel,
trigger, FIFO, brightness or interrupt-mask behavior change into that
observation. Old first-packet tests made with the PLL off do not by
themselves exclude a different effect on the newly reached scanout stage.

## Matched PHY finding: prepared PLL reset before first transfer (2026-12-19)

The matched observation pair establishes a specific hardware/software
state mismatch, not yet a proven complete display fix:

| Pre-kick register/state | Working 4.14 packet 6 | Failing 6.18 first packet |
| --- | --- | --- |
| PHY common PLL_CNTRL, 03c | 1 | 0 |
| PLL COMMON_STATUS_ONE, 1b0 | 51, lock bit0 set | 22, lock bit0 clear |
| PHY RBUF_CTRL, 01c | 1 | 0 |
| PHY CTRL_3, 030 | 4 | 0 |
| Software pll_on | Not added to reference header | 1 despite hardware-off state |
| Lane register arrays | All 160 words retained | All 160 words identical to 4.14 |
| Packet | Completes | Times out, busy state5 / lanes1f00 |

6.18 ordered writes show PLL_CNTRL=1 at ns=549699478, then PHY setup
writes PLL_CNTRL=0 at ns=782672499, RBUF_CTRL=0 at 782673801 and
CTRL_3=0 at 782681249. No subsequent PLL_CNTRL=1 occurs before
pre-kick snapshot ns=877015208 or kick ns=880527343. All 169 pre-kick
write records were retained, no overwrite, every virtual address
classified using captured block bases. This is not just a lock bit
sample taken before the PLL was supposed to start.

The [7nm PHY enable path](drivers/gpu/drm/msm/dsi/phy/dsi_phy_7nm.c)
explicitly clears PLL/RBUF/global control during programming. An early
clock-framework prepare has already set pll_on=true; later consumer
references need not invoke the provider's prepare again. The generic
[PHY enable path](drivers/gpu/drm/msm/dsi/phy/dsi_phy.c) restores cached
PLL configuration after PHY programming but does not reconcile this
already-prepared/hardware-off state. Which early consumer owns the
initial prepare is not yet independently traced.

Reset-call order also differs: 4.14's final reset-high precedes its
driver PHY-enable entry by 11.256 ms; 6.18's PHY-programming snapshot
ends at ns=783072760, before reset-high/low/high at 838097343,
844141301 and 855426405. This is a separate observation, not bundled
with a reset-order change. No waveform or previously-off PHY is implied.

### Matched observation b2953f95ca54 result

Raw [6.18 capture](../kernel-out/capture-b2953f95ca54-20261219T091829Z-VbSQi9/6.18-capture.txt),
UTC run 20261219T091829Z, SHA-256
73256351925529a74da2264cab85d0164f642a2eb42d805c778c17cd0dd9b7fe.
TRACE_END, both labelled snapshots, all 440 pre-kick register words,
reset events, 169 writes with dropped=0 and actual buffer data retained.
[Parsed comparison](../kernel-out/capture-b2953f95ca54-20261219T091829Z-VbSQi9/analysis.json)
keeps all raw register differences and ordered records, not only the
selected PLL fields. Working 4.14 input is
[553faa4ab731 packet-6 capture](../kernel-out/capture-553faa4ab731-20261219T091335Z-oGjAEP/4.14-capture-after-startup.txt),
SHA-256 b574d88279ff2f9b75e1f8b9493f9936f6446d614366a712561ea42124b30e3e.

Both reference/observation runs restored original boot/DTBO hashes and
verified Android 14 boot_completed=1, stopped boot animation and
touchpanel. The original-kernel rollback captures are separate:
[4.14 reference rollback](../kernel-out/capture-553faa4ab731-20261219T091335Z-oGjAEP/4.14-restored-capture.txt)
and [6.18 observation rollback](../kernel-out/capture-b2953f95ca54-20261219T091829Z-VbSQi9/4.14-capture.txt),
both SHA-256 d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
Both run directories contain verified per-file SHA256SUMS manifests.

### One candidate: reconcile the already-prepared PLL after PHY restore

The board-scoped candidate applies only to realme,rmx1931 and the 8150
7nm PHY configuration. After the existing generic PLL-state restore,
if software says pll_on but hardware PLL enable is clear, run the
provider's existing prepare sequence, including its lock poll, global
clock enable and resync buffer enable. Reconcile pll_on on failure and
propagate the error through existing PHY-enable cleanup. Do not add/drop
CCF references, force arbitrary rates, copy clock masks, reorder panel
reset, alter IRQ masks or bundle splash mapping. This is a boot-stage
candidate; broader clock-consumer ordering/lifecycle review remains.

| Candidate evidence | Interpretation / next step |
| --- | --- |
| Restore reports success, pre-kick PLL enable/lock/global/RBUF restored, and packet completes | Supports this lifecycle mismatch as a command blocker; check remaining panel sequence and sustained scanout, not just a bound framebuffer |
| Restore cannot lock / PHY enable fails | Retain error/state, restore; do not force the transfer or bypass the lock test |
| PLL state restored but packet still times out | A real state mismatch was corrected but is not sufficient; distinguish busy/idle result, keep the scanout-handoff track separate |
| Restore path or expected pre-kick snapshot absent | Coverage/guard inconclusive; do not claim the candidate exercised |

Candidate [package pair](../kernel-out/rmx1931-6.18-diagnostic/f90dabe83419/):
boot f90dabe83419d838d362ea042ebebb61579a56de2b5e413b0ed7be1240f0ab55;
test ZIP 19caf78183d75c5cc28323dc243e49bc3fbb9ce31fe56a09f848f55bed78d7f8;
restore ZIP 9a04d0166dc232662ba88a1abfef4e6e73a9c0c4c042bcced8b2b1b48f74ee6c.
[Build log](../kernel-out/rmx1931-prepared-pll-build.log), display checks,
package checksums and ZIP integrity passed. This candidate uses the
same observation hooks; no lane-map or global ignore-unused/bypass test.

The idle-state lane-map repeat and live MDSS branch/power-domain samples
remain pending. The new PLL snapshot does not close all clock/PM state
questions. Early MDP state and splash retention/mapping remain separate.

## Phase-matched PHY/link capture implementation (2026-12-19)

The pending PHY work below is now being executed as observation-only
reference captures. No lane-map, reset sequence, clock, power-domain,
trigger, FIFO or interrupt-mask setting is changed. Added MMIO/GPIO
reads and logging have observational timing overhead.

### Verified ranges and hooks

| Block | Physical start | Captured length | Bounds / format |
| --- | --- | --- | --- |
| PHY common | ae94400 | 200 | 128 32-bit words; within both implementations' mappings |
| PHY lanes | ae94600 | 280 | 160 words: all five 80-byte lane blocks, including the clock lane |
| PLL | ae94900 | 260 | 152 words; final row has eight words, not invented zero padding |

Lengths/offsets in this table are hexadecimal. The old 6.18 loops used
400 bytes for common and PLL, exceeding their declared 200/260 mapping
sizes, and only 200 of the 280 lane bytes. New captures use the actual
mapped bounds. Raw dumps retain DSI_PHY_DUMP / DSI_PLL_DUMP /
DSI_LANE_DUMP labels, block-relative offsets and values. A common snapshot
header identifies phase, timestamp, bounds and validity; partial rows are
explicitly shorter. Old raw captures are not rewritten.

4.14 changes:

- [Controller diagnostic storage](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_ctrl.c)
  retains up to 1024 ordered PHY/PLL/reset/enable records and freezes
  them at packet 6 pre-kick. Overflow is counted, not silently hidden.
- [PHY v4 wrapper](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_phy_hw_v4_0.c)
  logs PHY writes separately from controller writes. Previously the
  shared DSI_W32 hook could mix PHY offsets into the controller ring;
  do not reinterpret such old rows as proven controller-only traffic.
- [PLL wrapper](../android_kernel_realme_sm8150_hyperteam/drivers/clk/qcom/mdss/mdss-dsi-pll-7nm.c)
  covers its direct and regmap-callback writes, normalizing the second
  PHY virtual alias. It validates the live resource addresses/sizes.
  Packet-6 reads require the mapped GDSC power-on indication in this
  already-powered command path. No resource enable/resume is requested;
  resource_enable is recorded as bookkeeping, not used alone as a
  power-validity test. Invalid/unavailable capture is explicit.
- [Panel reset wrappers](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_panel.c)
  retain existing GPIO requests and readbacks without an extra toggle.
  Event block 0=PHY, 1=PLL, 2=reset set, 3=reset direction-output,
  4=PHY-enable entry, 5=PHY-enable exit. Reset record offset is GPIO
  number; value bit0=requested physical level, bit16=GPIO readback.

6.18 changes:

- [PHY capture](drivers/gpu/drm/msm/dsi/phy/dsi_phy_7nm.c) bounds the
  existing post-programming dump and adds a first-transfer pre-kick
  snapshot. It copies the write ring under a short lock and prints
  outside it, with total/overwritten counts and virtual-base metadata.
  Unmatched/unclassified write addresses must remain explicit.
- [Host hook](drivers/gpu/drm/msm/dsi/dsi_host.c) captures only after
  successful power-on/link-clock preparation and reports after the
  completion wait. There is no new pre-kick printk/deliberate delay.
- [Panel reset timestamps](drivers/gpu/drm/panel/panel-samsung-sofef03f-m.c)
  include logical request, active-low polarity, raw GPIO readback and
  operation result. GPIO readback is not independent oscilloscope proof
  of the waveform. [Replay](tools/rmx1931/init) includes the new records.

### 4.14 reference 553faa4ab731

Packet 6 completed (positive wait=20). The pre-kick snapshot is valid:
gdsc=f822f003, resource_enable=1, all 440 register words retained,
275 ordered records, dropped=0. PLL COMMON_STATUS_ONE at PLL offset 1b0
reads 51, including the lock bit used by the driver's own poll.
Reset final physical-high request/readback was ns=9487696453;
PHY-enable entry ns=9498952026: 11.256 ms later. These are driver-call
events; they do not prove the bootloader's PHY was previously off.

[Reference pair](../kernel-out/rmx1931-414-reference/553faa4ab731/):
boot 553faa4ab7314233ac85cc58f2d9608b4d653b4e4e6bf477b028cf18cd1c25bd;
test ZIP c9d763698f5755284ecdce210c9abf161259930c28cd2c8dfafcfc91068e8a2d;
restore ZIP 07ddcc338b97a5ab676bbe3bf38b34af12506229d2bc90525722637cc32dcfc3.
Config matches 680bc5b73b26 byte-for-byte; original Android ramdisk is
preserved. This reference has no automatic recovery timer.
[Build log](../kernel-out/rmx1931-phy414-build.log) passed, retaining the
same four modpost section mismatches as earlier full reference builds.

UTC run 20261219T091335Z:

- Early [4.14-capture.txt](../kernel-out/capture-553faa4ab731-20261219T091335Z-oGjAEP/4.14-capture.txt),
  SHA-256 db65227513c95b8d5f07cb953f794ef3cd6ccbfaf9843943e5c197764109d62e:
  splash-only, PHY capture pending; not the completed comparison input.
- Complete [4.14-capture-after-startup.txt](../kernel-out/capture-553faa4ab731-20261219T091335Z-oGjAEP/4.14-capture-after-startup.txt),
  SHA-256 b574d88279ff2f9b75e1f8b9493f9936f6446d614366a712561ea42124b30e3e.
  Reference Android 14 boot_completed=1, stopped animation and touchpanel
  were verified before returning to TWRP.
- [Parsed reference and restore evidence](../kernel-out/capture-553faa4ab731-20261219T091335Z-oGjAEP/)
  retain the register arrays and event chronology separately from raw.

### Prepared matched 6.18 observation b2953f95ca54

[Package pair](../kernel-out/rmx1931-6.18-diagnostic/b2953f95ca54/):
boot b2953f95ca5490112f3db940b9e5e0dc6ee3b45e36156c3d404387bee78a179b;
test ZIP 17ccb44fa64440db2137ba016a0e9c62acfe37c57c82e5a97d3ff47161f27f24;
restore ZIP fd7d01da1638ceeea364a83f6926ad9d3b09ee9619d3c22ced9a4c414d9d5f68.
Command-line fields, config and DTB match baseline 482797d9a143; neither
ignore-unused nor bypass overrides are present. [Build](../kernel-out/rmx1931-phy618-build.log),
display checks, package hashes, ZIP integrity and reset/link replay
verification passed. Interpret the first-transfer pre-kick snapshot,
not the separately labelled post-programming snapshot. Static register
differences or reset-call order alone do not prove the root cause.

## Remaining work and original PHY/takeover checklist (2026-12-19)

The original user-requested checklist is retained below for traceability.
Matched PHY/PLL/lane captures, ordered writes and reset timing have now
been collected as recorded above. The repaired-PLL idle lane-map repeat
has also been exercised without full-frame bands. Remaining priorities
are live clock/power state and MDP scanout/takeover evidence; do not
mistake the original requested checklist for a fresh set of unrun tests.

### PHY/link comparison — main evidence gap

| Priority | Requested item | Capture / interpretation requirement |
| --- | --- | --- |
| 1 | 4.14 PHY, PLL and lane dumps in the existing 6.18 format | Capture at packet 6 (9d 01) pre-kick. Retain block names, block-relative offsets, raw values, timestamps and phase labels. Validate exact dump ranges against each implementation before adding hooks; do not invent offsets or probe unpowered blocks |
| 2 | Ordered 4.14 PHY writes | Retain bounded timestamped writes with explicit overflow/completeness reporting. Compare enable/reset order and actual inter-write delays with 6.18, not only final values. Distinguish a splash path that skips programming from missing log coverage |
| 3 | Decode link-critical fields on both kernels | Review normalized DSI lane map 0xac and lane control 0xa8, PHY lane enables/timing, and PLL lock status. Keep controller-base normalization separate from PHY/PLL block offsets. Whether LP command progress waits for PLL lock is an unproven hypothesis |
| 4 | Panel reset ordering on both kernels | Record actual reset GPIO transitions, polarity/logical level and monotonic timestamps relative to PHY enable and packet 6. Observe the existing sequence; do not introduce additional reset toggles as instrumentation |

The 6.18 PHY/PLL/lane dumps and ordered PHY write log already exist, but
their current dump point is after PHY programming. Do not call that
automatically phase-matched to 4.14 packet 6 pre-kick. Preserve existing
captures and add a matching 6.18 snapshot only if needed for the comparison.
Packet 6 on 4.14 follows six earlier working messages; retain that caveat
when comparing it with 6.18's first transfer.

### Takeover state — separate track

- Keep splash mapping/stream retention, IOVA reservation and teardown
  design separate from the command-transfer investigation. It addresses
  observed scanout faults, not a proven explanation of the idle timeout.
- Compare early MDP INTF, CTL and pingpong state on 6.18 with 4.14 after
  splash detection. The earlier working 4.14 capture also recorded
  STATUS0=5 at splash detection; busy status alone is not a failure test.
- Align stages/timestamps and retain counter enable/validity information.
  Advancing counters are positive evidence; static disabled/unvalidated
  counters do not prove a stall. Retained sticky flags do not prove live
  underflow or continuing fault traffic.

### Retained follow-ups and execution status

| Pending item | Why still open | Evidence needed to close it |
| --- | --- | --- |
| Lane-map candidate repeat in the idle state — now exercised | 9616bdce3e09 was busy-only; bba4982ebb94 retained the PLL repair and captured idle STATUS0=0 / lane1f1f with changed lane readback | Commands and software hold succeeded, but user saw only a thin grey line with the logo. No full-frame benefit demonstrated; temporary lane addition removed. Retain both state-specific results rather than repeat automatically |
| Clock and power-domain state at kick | Cleanup timestamps and the combined ignore-unused test did not directly sample MDSS branch/domain state | Passive samples of AHB, HF/SF AXI and MDP core branch state plus relevant power-domain status at kick; distinguish hardware off/lock bits from software enable counts and runtime-PM bookkeeping. Preserve early/last-fault samples if safely obtainable, without sleeping clock APIs in the fault IRQ path or forcing a resume |

Clock cleanup ran before the observed fault burst, and skipping cleanup
did not fix the idle timeout. Neither observation closes the broader
live clock/power-state question. Do not repeat the same global-flag test
as a substitute for these state samples.

Future tests retain the existing gates: original boot/DTBO hashes,
appropriate recovery path and paired restore, observer before reboot,
separate raw 4.14/6.18 captures with SHA-256 and explicit completeness,
one behavior change per boot, then independent restore/startup checks.
Read-only additions can be bundled if their timing/side effects are
documented. No interrupt-mask experiment, brightness tuning or Android
ROM flash is added to this pending list.

## Command-buffer audit and isolated lane-map candidate (2026-12-19)

The source audit found WC GEM CPU mapping, IOMMU READ|WRITE permissions,
page cleaning before WC mapping, and a pre-trigger write barrier. No
evidence justified arbitrary cache flushes or changing the DMA address.

Observation build 482797d9a143 captured the CPU header without printk
before kick and reported it after the completion wait. No controller
programming changed; reading the WC bytes can still perturb timing.

| Actual buffer observation | Result | Meaning |
| --- | --- | --- |
| CPU-prepared header | 9d011580, length=4 | Matches working 4.14 actual header |
| First GEM SG physical address | 103e00000 | Matches active-domain software translation of IOVA1000 at pre-kick and timeout |
| GEM flags / IOMMU protection | flags=20000 (WC), prot=3 (READ|WRITE) | Expected allocation/protection request; not independent hardware permission/fetch validation |
| Fault observations | 1585 splash observations, unchanged through timeout; command-page count=0 | No new positive command-fetch fault evidence |
| DSI / fast poll | Idle STATUS0=0, lane=1f1f; 436 reads, no transition; first +2761 ns, max gap 2761 ns | First 9d still times out; no observed DMA_BUSY/DONE |

Raw [6.18 buffer capture](../kernel-out/capture-482797d9a143-20261219T085201Z-4KIqkj/6.18-capture.txt),
UTC run 20261219T085201Z, SHA-256
812170e12597c7c23e46d1be6a6303293cb72e7b577939d731b4ea49536f4718;
TRACE_END present. Boot SHA-256
482797d9a14363270fa39b3bf10f430fad329c02c58ee67d18982174ed13878e.
[Package pair](../kernel-out/rmx1931-6.18-diagnostic/482797d9a143/):
test ZIP 1be7fb807ab002d9e668f7173c150f11224b7c658cb3b1de0314e5720f88fedf;
restore ZIP f7759fb5b6f44836c0addac9d83d564924290cca642cf4343fdba994e9dd95bc.
[Build log](../kernel-out/rmx1931-buffer-audit-build.log). Command line,
config and DTB match the baseline; no ignore-unused/bypass overrides.
Its paired restore and independent original boot/DTBO hashes passed.
Android 14 reached boot_completed=1, stopped animation and touchpanel
detection. [Rollback 4.14 capture](../kernel-out/capture-482797d9a143-20261219T085201Z-4KIqkj/4.14-capture.txt)
SHA-256: d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
[Analysis and per-file manifest](../kernel-out/capture-482797d9a143-20261219T085201Z-4KIqkj/)
retain the raw capture and restore gates separately.

### Source-supported lane-map difference — not yet a proven cause

Working 4.14 raw 0xb0 (normalized 0xac) reads 1; 6.18 reads 0.
Downstream controller versions 2.2/2.3/2.4 select
[dsi_ctrl_hw_20_setup_lane_map](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_ctrl_hw_2_0.c),
which packs one-bit lane masks in four nibbles: identity becomes 8421.
6.18 [host setup](drivers/gpu/drm/msm/dsi/dsi_host.c) instead writes a
legacy enum selector, identity=0. Do not decode the downstream value
using the legacy enum and assume a physical 3012 wiring permutation.
The newer write can read back only 1; that discrepancy requires testing,
not an assertion that the board is physically miswired.

One candidate changes only that lane-map write to downstream identity
8421, restricted to realme,rmx1931, this panel, four lanes and default
mapping. All other devices/mappings retain the old path. No reset,
trigger, clocks, FIFO, mapping or interrupt-mask change is bundled.
The earlier full downstream soft-reset test 2ec186608f6e already failed;
do not repeat it. Buffer-observation instrumentation remains identical
between this candidate and its 482797d9a143 baseline.

| Candidate observation | Decision |
| --- | --- |
| Lane-map write/readback changes and packet/DMA completion appears | Positive evidence for lane programming; proceed to sustained scanout validation, not a successful Android-UI claim |
| Write/readback changes but the first packet still times out | No demonstrated fix; restore, remove the temporary candidate, and retain the failed result |
| Expected write/readback or trace missing | Coverage inconclusive; do not describe the candidate as tested |

Reuse [working 4.14 packet capture](../kernel-out/capture-680bc5b73b26-20261219T082332Z-u9m0AH/4.14-capture-after-startup.txt),
SHA-256 f6c93ccf451058fb954b9c9b9044c035cd551bd817a6d0fc2bc8d24f51582a4f.
The explicit candidate follows a measured register/source difference;
header/page agreement alone does not prove successful hardware fetch.

Candidate [package pair](../kernel-out/rmx1931-6.18-diagnostic/9616bdce3e09/):
boot 9616bdce3e09e6f4cddbedc965caf70618abad79954f1b4b9cd55e1e5aee128d;
test ZIP 39177379ddbc5d30d88a5309110116b90267cd5362474913b1b275d8781c805c;
restore ZIP 224ad1c6f45a4647e35efd802b262effc562dbb9fcb1578f324ac5c49417c970.
The final [build log](../kernel-out/rmx1931-lane-encoding-final-build.log)
includes a forced recompile after adding the RMX1931-only guard, avoiding
an edit/build race. The earlier b0066abfd953 preparation was not flashed.
Baseline header command-line fields, config and DTB match 482797d9a143;
no ignore-unused/bypass flags. Build/display checks, ZIP integrity and
package checksums passed before installation.

### Lane-map result — not a demonstrated fix; temporary change removed

| Measurement | 9616bdce3e09 result | Conclusion |
| --- | --- | --- |
| Write / readback | Timestamped normalized 0xac write=8421; pre/post dumps read 1 | Candidate took effect and readback matched working 4.14 |
| Buffer | header=9d011580, IOVA1000 → backing/SW-translation PA10282a000; prot=3 | Same correct header and checked-domain page agreement |
| State / packet | STATUS0=5, lane=1f00; first 9d returns -110 | Busy-state failure persists; this run does not establish the candidate's effect in the idle state |
| First-ms poll | 425 reads; first +2135 ns; max gap 29375 ns; status OR=5, INTR OR=02000702; no transition | No positive DMA start/completion observation |
| Fault accounting | 1336 splash observations, 10 printed/1326 suppressed; unchanged through timeout; command-page count=0 | No newly counted command-page fault evidence |
| Completeness | TRACE_END and write/readback/packet records retained | Tested, but not successful; do not leave the change installed or call lane wiring diagnosed |

Raw [lane-candidate 6.18 capture](../kernel-out/capture-9616bdce3e09-20261219T085754Z-qiqeBp/6.18-capture.txt),
UTC run 20261219T085754Z, SHA-256
0570261d9fd11d9d95544d553fca38451684636109b2cbd289f39870753ea9e3.
[Parsed analysis and run evidence](../kernel-out/capture-9616bdce3e09-20261219T085754Z-qiqeBp/)
retain the failed experiment separately. Working 4.14 reference/hash are
the matched packet capture above. No new instrumented 4.14 reference
was flashed for these two 6.18 tests.

The lane-map write was restored in source to the original legacy path;
the source/build tree was revalidated without packaging or flashing
another candidate. [Revert compile/display checks](../kernel-out/rmx1931-lane-revert-check.log)
passed. The failed candidate package remains immutable as
evidence, not a recommended boot image. Interrupt masks were untouched.
The display gate is still unmet: correct packet/page agreement and a
matched lane-map readback do not establish successful hardware transport.
Next compare verified PHY/link and takeover state rather than repeat
cache, unused-clock, trigger or IRQ-mask tests. The current pending list
above explicitly retains an isolated lane-map repeat that captures the
idle state; this busy-only result does not close that question.

The candidate's paired restore passed independent original boot/DTBO
readback: b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de
and 76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a.
Android 14 reached boot_completed=1, animation stopped and touchpanel
detection. Pstore was empty. Separate [4.14 rollback capture](../kernel-out/capture-9616bdce3e09-20261219T085754Z-qiqeBp/4.14-capture.txt)
SHA-256: d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
[Per-file manifest](../kernel-out/capture-9616bdce3e09-20261219T085754Z-qiqeBp/SHA256SUMS)
and parsed analysis were verified against retained raw files.

## Unused-clock / power-domain cleanup test (2026-12-19)

User hypothesis: unused-resource cleanup could gate bootloader-owned
display resources before the first panel command. This is distinct from
earlier clock-rate/trigger/FIFO tests; no interrupt masks are changed.

### Baseline and replay-only observation

Neither clk_ignore_unused nor pd_ignore_unused was present. Both header
command-line fields in efcad536530f match a906501d0d17 byte-for-byte:

```text
androidboot.boot_devices=soc/1d84000.ufshc androidboot.console=ttyMSM0 androidboot.hardware=qcom androidboot.usbcontroller=a600000.dwc3 kpti=off loop.max_part=7 lpm_levels.sleep_disabled=1 msm_rtb.filter=0x237 pm.sleep_mode=1 service_locator.enable=1 swiotlb=2048 cgroup_disable=pressure loglevel=7 printk.time=1 log_buf_len=1M
```

The [replay filter](tools/rmx1931/init) now includes clk: and genpd: in
its existing case-insensitive context expression. It retains both
"Disabling unused" and "Not disabling unused" messages and their original
kernel timestamps. Synthetic filter verification passed without duplicate
DSI_FAST lines. Only the initramfs replay filter changed: Image.gz,
config and board DTB are byte-identical. No kernel source change or new
clock-branch register sampling was included.

| Observation image efcad536530f | Recorded result | Meaning |
| --- | --- | --- |
| clk cleanup log | 0.400445 s: Disabling unused clocks | Cleanup ran before the counted splash faults, not in the last-fault-to-kick gap |
| genpd cleanup log | 0.400502 s: Disabling unused power domains | This is the queueing/log point, not proof when each domain actually powers off |
| Counted splash faults | 1171; first_ns=1057812291, last_ns=1078030676; 10 printed, 1161 suppressed | Fault activity continued after the cleanup messages; quiet interval alone does not identify gating |
| Kick and timeout | kick_ns=1179907968; STATUS0=5, lanes=1f00; packet 9d returns -110 | Busy failure reproduced |
| Counters through timeout | 1171 unchanged; command-page count=0 | No newly counted command-page faults in the checked domain |
| First-ms poll | 416 reads, status OR=5, INTR OR=02000702; no transitions | No observed DMA_BUSY/DONE, subject to existing IRQ/polling limits |
| Capture | TRACE_END present, both cleanup messages retained | Timestamp coverage complete for this question; actual branch clock state remains unmeasured |

Cleanup messages use printk time, whereas explicit ns fields use
ktime_get_ns; do not subtract the clocks as identical epochs. Their
ordering here is separated by more than 0.6 seconds. This does not
establish that a particular MDSS clock was gated. Earlier cleanup effects
and asynchronous domain-off work are not ruled out by these messages.

The source also distinguishes MDSS parent power from DPU encoder power:
DSI transfer preparation calls pm_runtime_resume_and_get on its device;
the MDSS runtime-resume path votes interconnect bandwidth and bulk-enables
iface/bus/nrt_bus/core (AHB, HF AXI, SF AXI, MDP). Encoder-enable timing
alone is therefore not proof those parent resources are unclaimed.
This is source evidence, not new live clock-state measurements.

### Separate command-line-only test and predeclared reading

Candidate 8d6ac9fb2acd adds exactly:

```text
clk_ignore_unused pd_ignore_unused
```

Its kernel and initramfs are exactly efcad536530f's. A byte comparison
proved only the header command line and unsigned payload digest differ.
No arm-smmu.disable_bypass=0 override is carried forward. Verify both
live "Not disabling unused" messages, not merely the image header.

| Result | Interpretation / next step |
| --- | --- |
| Packet completes or new DMA_BUSY/DONE appears, with both skip messages | Supports a dependency on combined unused-resource cleanup; not proof which clock/domain. Design proper ownership/votes, do not retain global ignore flags as the fix |
| Same timeout and no observed DMA start, with both skip messages | No support for these cleanup passes as a sufficient explanation in this run; does not rule out runtime clock/PM/interconnect faults or every clock issue. Resume command-buffer/address-space audit |
| Missing skip messages, incomplete trace, or mixed state/timing evidence | Inconclusive; preserve capture and repair coverage before interpretation |

SMR=84200800 means valid, mask=420, ID=800, matching 800/820/c00/c20;
the observed matching S2CR selects CB7. This narrows routing uncertainty
within that family but does not independently identify the command DMA
master. Matching sampled setup registers also does not prove all
controller/PHY/internal state is equivalent.

Observation [package pair](../kernel-out/rmx1931-6.18-diagnostic/efcad536530f/):
boot efcad536530fe55e46599de05758f173baa827ffa6a21772aa2ad24cc0e38e04;
test ZIP 65766ab4f51b8bef4119a2e4b0016837871178f8c29dc3940c01d240ad125ea0;
restore ZIP 3c35108480ec3e10424d697c47db7e1b929d9c0cc79cbebaf16defc7376bda4c.
Raw [6.18 capture](../kernel-out/capture-efcad536530f-20261219T083647Z-w69XMi/6.18-capture.txt),
UTC run 20261219T083647Z, SHA-256
2352de48d2d57295f2e86f6e671d112d0c7d4955b34b469baadd562c85e4a6a7.
Reuse working [4.14 packet capture](../kernel-out/capture-680bc5b73b26-20261219T082332Z-u9m0AH/4.14-capture-after-startup.txt),
SHA-256 f6c93ccf451058fb954b9c9b9044c035cd551bd817a6d0fc2bc8d24f51582a4f;
no new instrumented 4.14 reference is required for this test.

Observation-run paired restore passed independent original boot/DTBO
readback; Android 14 boot_completed=1, stopped animation and touchpanel
were verified before starting the separate flag test. Its
[4.14 rollback capture](../kernel-out/capture-efcad536530f-20261219T083647Z-w69XMi/4.14-capture.txt)
SHA-256 is d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7,
not a fresh instrumented reference. [Run manifest and analysis](../kernel-out/capture-efcad536530f-20261219T083647Z-w69XMi/)
retain the gate/readback/startup evidence. Pstore was empty.

Flag-test [package pair](../kernel-out/rmx1931-6.18-diagnostic/8d6ac9fb2acd/):
boot 8d6ac9fb2acd8643af7f128074c342e4346bd3c4eac354f282f22adde6bdb6ac;
test ZIP 6f3163a4ad8ffd150b199a4a81bda82e4261f6d5a84bd80046e6e34d2436b6a4;
restore ZIP fbd572fba73d7f691c3c29d1eb3a10f36407d2aca42c0c608606d62b5048f047.
The package metadata pins the efcad536530f baseline and exact reused
kernel/initramfs hashes. Both ZIP integrity checks and all package
checksums passed before flashing.

### Flag-test result: timeout persists with both cleanup passes skipped

| Measurement | 8d6ac9fb2acd result | Interpretation |
| --- | --- | --- |
| Live clock flag | 0.415905 s: clk: Not disabling unused clocks | clk_ignore_unused was consumed |
| Live genpd flag | 0.415920 s: genpd: Not disabling unused power domains | pd_ignore_unused was consumed |
| Four DSI samples | STATUS0=0, lane=1f1f throughout | Idle failure state; already seen without these flags, so do not attribute it to the change |
| First packet | 9d 01 returns -110; base/length=1000/4; DMA_CTRL=14000000 | Skipping cleanup did not resolve this packet timeout |
| First-ms poll | kick_ns=1130412447; 436 reads; first +1458 ns; max gap 2500 ns; status OR=0, INTR OR=02000702; no transitions | No observed DMA_BUSY/DONE, not proof the engine never started |
| Counted faults | 1630 splash observations; 10 printed, 1620 suppressed; first_ns=1012284739, last_ns=1044931353; count unchanged through timeout | Scanout fault history persists with cleanup skipped; command-page count remains 0 |
| Mapping / live bank | Active VM matches; IOVA1000 → PA104b15000; CB7 live FSR400 at both probes | Same checked-domain coverage/limitations; not a hardware fetch-success proof |
| Completeness | TRACE_END, both skip messages, four time samples, pre/post counters and fast poll present | Complete for this combined-flag question; direct branch-off-state snapshots were not added |

**Decision:** unused-clock/genpd cleanup suppression is not a sufficient
fix for the captured idle timeout. This does not rule out all clock,
runtime-PM, interconnect or display handoff issues. The busy-vs-idle change
between runs is not causal evidence because both states predate these
flags. No repeat or permanent global ignore flags are justified by this
result. Resume the command-buffer/publication and address-space audit;
keep masks, triggers, FIFO and brightness unchanged.

Raw [flag-test 6.18 capture](../kernel-out/capture-8d6ac9fb2acd-20261219T084047Z-3SkQKv/6.18-capture.txt),
UTC run 20261219T084047Z, SHA-256
d4db2a3a0117e2d4f3f85568ba7ca37d9b91d36b07664241fbedb17aee5e2b3b.
Its [analysis and run evidence](../kernel-out/capture-8d6ac9fb2acd-20261219T084047Z-3SkQKv/)
are separate from raw output. The reused instrumented 4.14 capture and
SHA-256 are the same matched reference identified above.

Flag-test paired restore passed independent original boot/DTBO readback:
b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de and
76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a.
Android 14 reached boot_completed=1, animation stopped, touchpanel
detected; pstore was empty. Neither global ignore flag is retained.
The separate [4.14 rollback capture](../kernel-out/capture-8d6ac9fb2acd-20261219T084047Z-3SkQKv/4.14-capture.txt)
SHA-256 is d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
The [run manifest](../kernel-out/capture-8d6ac9fb2acd-20261219T084047Z-3SkQKv/SHA256SUMS)
covers raw capture, parsed analysis, gates, restore and startup evidence.

## Latest packet-matched 4.14 / 6.18 comparison (2026-12-19)

**680bc5b73b26 reference completed successfully.** This closes the missing
4.14 DMA setup/trigger-write capture, not the display bug. No 6.18 boot
was repeated for this comparison, and interrupt masks were not changed.

The new 4.14 instrumentation retains the first eight packets separately:
prepared CPU-buffer header, length/flags, compression registers, and up
to 24 timestamped writes per packet through the completion wait. Every
packet retained seven writes with dropped=0. Hardware programming and
fault/completion handling are unchanged; sampling has timing overhead.
The existing rolling ring is not used to infer a packet's missing writes.

### Matched packet: type 0x15, payload 9d 01, LP, length 4

Offsets below are normalized to the 6.18 register view. 6.18 applies
DSI_6G_REG_SHIFT=4 to its mapped base; 4.14 uses the unshifted base.
Thus raw 4.14 0x3c/0x50/0x48/0x4c/0x90 correspond to normalized
0x38/0x4c/0x44/0x48/0x8c. Never subtract four from raw values or addresses.

| Item | Working 4.14 packet 6 | Saved 6.18 failing packet | Conclusion / next action |
| --- | --- | --- | --- |
| Prepared header | Actual CPU bytes 9d 01 15 80 | Same bytes expected from dsi_cmd_dma_add source; CPU bytes not captured | Packet format agrees by source; do not call the 6.18 header runtime-verified |
| DMA control, 0x38 | Writes 14000000 | Earlier setup write/readback 14000000; not rewritten per packet | Embedded/LP state agrees; no reason to change this value |
| FIFO control, 0x4c | Writes 00110000 | Writes 00110000 | Same watermark-control setup |
| DMA base, 0x44 | Writes ff3ff000 | Writes 00001000; active VM software translation exists | These are different allocations/IOVAs, not proof of an error; never copy the reference address |
| DMA length, 0x48 | Writes 4 | Writes 4 | Match. The old before-kick length=0 was sampled before this setup, not a zero-length kick |
| Trigger, 0x8c | Writes 1 | Writes 1 | Same software kick |
| Completion | Trigger ns=8864467234; IRQ acknowledgement 02000003 at +25261 ns, then 02000000; wait=20 (>0) | No DMA_BUSY/DMA_DONE transition observed in first-ms poll; timeout -110 | Positive completion evidence exists only on 4.14; absence in 6.18 remains bounded by polling/IRQ coverage |
| Before-kick state | STATUS0=0, lane=1f1f, INTR=02000002 | Idle run: 0/1f1f; busy run: 5/1f10; INTR=02000702 | Setup values alone do not explain both failure states; no IRQ-mask change |
| Trigger configuration | 80000044 | 80001004 in reused captures | Existing isolated trigger-match test already timed out; do not repeat it |
| Compression control, 0x2a4 | 39003901 | 00003901 | Stream0 fields agree. Difference 39000000 is datatype 0x39 in disabled stream1 (bit16=0), not an enabled second compressed stream |
| Compression width, 0x2a8 | 0000021c | 0000021c | Stream0 width agrees; no compression tweak justified by this difference |
| Length-write → trigger | 1302 ns | Busy capture: 2939687 ns | 6.18's intervening IOMMU probes/logging add diagnostic time; record the perturbation, not a demonstrated root cause |

The working packet still follows six earlier successful messages. This
is a packet-matched software/controller reference, NOT an identical
first-traffic or physical cold-power baseline. The successful first
packet in the same run also retained INTR status 0x500 before its kick.
Do not revive the claim that 0x500 alone proves an unusable controller.

**Next gate:** host-side DMA-master/address-space and command-buffer
publication audit against the working path, with actual 6.18 CPU-header
capture as a remaining observation gap. The working reference uses an
uncached GEM command buffer; 6.18 uses a WC GEM buffer and a KMS VM IOVA.
Both source paths contain a pre-trigger write barrier. Those allocation
differences are questions to trace, not permission to change cache mode,
copy an IOVA, add arbitrary barriers or install a splash mapping.
Actual command-master SID attribution remains unresolved; ATOS remains
unsupported in the saved 6.18 capability report. Select no new hardware
behavior change from the matching setup values alone. Stop here before
another flash; keep the splash-retention design as a separate issue.

### New reference artifacts and gates

- [Package pair](../kernel-out/rmx1931-414-reference/680bc5b73b26/):
  boot SHA-256 680bc5b73b26d76eefb1b4879ff97665f90c2372d10a1287889ae39ebffd4d74;
  reference ZIP f0546b8a439e62c80f1375af3cdde7be3030c20439e7e81bd9637c7e5728928c;
  restore ZIP c34676f450ee55e4bc7b5dbdfd1b984fb4a7c88c5d6ac58446371f25b9757d19.
- Config is byte-identical to 11f7ca7efd66; original Android ramdisk is
  preserved byte-for-byte. Full [build log](../kernel-out/rmx1931-packet414-build.log)
  retained; build passed with the same four modpost section mismatches
  present in the previous full reference build. Package/ZIP integrity
  checks passed. No 90-second recovery timer exists in this reference.
- Unique run directory UTC 20261219T082332Z. Early
  [4.14-capture.txt](../kernel-out/capture-680bc5b73b26-20261219T082332Z-u9m0AH/4.14-capture.txt)
  SHA-256 14157b3bf2c825c5dd4969bb29d26502216ae3938592e5c7cfadda48772e4391
  contains only splash detection because ADB arrived before host init.
  Retained unchanged and explicitly incomplete for packet comparison.
- Complete packet [4.14-capture-after-startup.txt](../kernel-out/capture-680bc5b73b26-20261219T082332Z-u9m0AH/4.14-capture-after-startup.txt)
  SHA-256 f6c93ccf451058fb954b9c9b9044c035cd551bd817a6d0fc2bc8d24f51582a4f.
  All eight packet records and their writes were retained. Reference
  Android 14 reached boot_completed=1, animation stopped, touchpanel
  detected; then returned to TWRP for its paired restore.
- Reused 6.18 [idle capture](../kernel-out/capture-f7fb757ca27e-20261219T045012Z-on80v2/6.18-capture.txt),
  SHA-256 54535c0b97c8d8b1d1756192873bb350a0023174c7b99a9122b168c9a732f1e1;
  [busy capture](../kernel-out/capture-a906501d0d17-20261219T045728Z-ZQ4YfH/6.18-capture.txt),
  SHA-256 eb57d7e3c73ff47d806b649df6f1d72574dfb192c97239b89fe8f0ffeb76bd24.
  No copied or fabricated new 6.18 capture is substituted for these runs.
- [Parsed analysis and raw run evidence](../kernel-out/capture-680bc5b73b26-20261219T082332Z-u9m0AH/)
  retain the normalized write sequence separately from untouched raw data.
- Paired restore passed independent readback: original boot
  b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de;
  unchanged DTBO 76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a.
  Restored Android 14 reached boot_completed=1, animation stopped and
  touchpanel detection. Pstore was empty. The separate
  [restored 4.14 capture](../kernel-out/capture-680bc5b73b26-20261219T082332Z-u9m0AH/4.14-restored-capture.txt)
  SHA-256 is d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
  All run files have a [SHA256SUMS manifest](../kernel-out/capture-680bc5b73b26-20261219T082332Z-u9m0AH/SHA256SUMS).

## Latest engine-start / translation results (2026-12-19)

Two diagnostic boots were captured. Neither fixed the first packet: 0x9d
still returned -110. No interrupt-mask, mapping, stream-stop, clock,
FIFO-clear or delayed-kick change was made. Both command-line fields and
config in both images match baseline 86ac90f35666; bypass=0 is absent.
Both live reports show bypass_disabled=1. Fault counting preserves the
existing report_iommu_fault result, acknowledgement and stall-response
tail (source comparison against HEAD passed).

### Observed results and next-step table

| Check | f7fb757ca27e: idle capture | a906501d0d17: corrected live-register capture | Interpretation / next step |
| --- | --- | --- | --- |
| Capture | TRACE_END present; live-register coverage incomplete | TRACE_END present; live CB and routes valid | Retain both raw captures; do not substitute the corrected run for the idle run |
| DSI state | STATUS0=0, lanes=1f1f | STATUS0=5, lanes=1f10 throughout four samples | Both idle and busy failure states retained; lane low bits are stop-state indications, not a direct HS detector |
| Fault accounting, pre-kick → timeout | 1567 → 1567; 10 printed, 1557 suppressed; all splash-range | 858 → 858; 10 printed, 848 suppressed; all splash-range | Ten printed records were a ratelimit artifact; these are IRQ-level observations, not a bus-transaction total |
| Command-page faults | 0 | 0 | No positive command-page fault evidence in the counted domain; actual DMA-master SID attribution remains unproven |
| Last counted fault vs kick | 954390728 vs 1045157343 ns (90.767 ms earlier) | 997613228 vs 1099919374 ns (102.306 ms earlier) | Neither counter rose around kick or through timeout; not evidence of continuing scanout faults at kick |
| Active domain and software mapping | Expected KMS VM matches active domain; 0x1000 → 0x1044d5000 | Same-domain match; 0x1000 → 0x1023e0000 | Software mapping exists in the submitted buffer's VM; does not prove hardware fetch, permissions, or DMA SID |
| Hardware stream routes | Skipped by incorrect power guard | SIDs 0x800/0xc20 each match index 5 once: SMR=84200800, S2CR=7 | Checked routes select translation, CB7; this is not independent attribution of the command DMA master |
| Live CB7 | live_valid=0; zero fields were placeholders | FSR=400, FAR=9d90b800, FSYNR=770021, SID=800, unchanged at both snapshots | FSR=0x400 is FORMAT=2 only, with no FSR_FAULT-mask bits; FAR/SID may be retained from the earlier acknowledged fault, not a fresh command fault |
| Hardware ATOS | Skipped; no query issued | requested=1, supported=0, attempted=0, ret=-95 after timeout | features=e87 lacks TRANS_OPS bit 5; stage=0 is S1. Unsupported in this driver/hardware capability report, not a successful translation or a failed fetch |
| First-ms engine poll | 436 reads; first +1354 ns; max gap 2552 ns; status OR=0, intr OR=2000702 | 417 reads; first +1406 ns; max gap 28177 ns; status OR=5, intr OR=2000702 | No DMA_BUSY bit 1 or DMA_DONE bit 0 observed; busy run's bits 0/2 are engine/MDP busy, not DMA busy. IRQ/preemption and acknowledgement limits prevent proving no start ever occurred |
| MDP counters | Static/disabled | Static/disabled | Inconclusive for scanout activity or stall; no counter enabling was bundled |
| First packet | 0x9d: -110 | 0x9d: -110 | Display gate remains unmet; no brightness or ROM-integration work |

The corrected image fixes a **measurement guard**, not the handoff.
When runtime PM is disabled, this SMMU's native probe keeps clocks on;
the original guard incorrectly treated that as powered down. The new
guard follows arm_smmu_rpm_get's always-on case and does not force a
runtime resume/reset. Corrected live report: pm_enabled=0, power_access=1.
Runtime-PM-enabled but inactive devices still skip the hardware reads.
The repeat repaired incomplete capture coverage, not a new mapping test.

Next: use the first-ms poll plus a matched 4.14 kick-level write/command
stream comparison, while keeping splash handoff as a separate design
problem. Do not claim that translation/fetch is ruled out: ATOS is
unsupported and the actual command-master SID is not independently
confirmed. Do not repeat bypass or interrupt-mask experiments. Review
the retention/mapping/IOVA-reservation/teardown design before any handoff
behavior change; a naive map-before-attach is not a candidate fix.

### Capture identity and integrity

- Idle run [6.18 capture](../kernel-out/capture-f7fb757ca27e-20261219T045012Z-on80v2/6.18-capture.txt),
  UTC run directory 20261219T045012Z; SHA-256
  54535c0b97c8d8b1d1756192873bb350a0023174c7b99a9122b168c9a732f1e1.
  Boot SHA-256 f7fb757ca27ec7bf48e14bd2b520b9f5856c38a1714756e6d75ebf6863d89995.
  [Analysis and per-file hashes](../kernel-out/capture-f7fb757ca27e-20261219T045012Z-on80v2/).
- Corrected run [6.18 capture](../kernel-out/capture-a906501d0d17-20261219T045728Z-ZQ4YfH/6.18-capture.txt),
  UTC run directory 20261219T045728Z; SHA-256
  eb57d7e3c73ff47d806b649df6f1d72574dfb192c97239b89fe8f0ffeb76bd24.
  [Package pair](../kernel-out/rmx1931-6.18-diagnostic/a906501d0d17/):
  boot a906501d0d173ddb6a8f2cd6518dfcd4997a60c47ecb236d8ca8408aa01c387d;
  diagnostic ZIP 22098fefb99a69517e907c104f918aa92068b7deb68d4035ea79adcc9613e39e;
  restore ZIP 27befe8ecb84bd5d00780fb1d81c1f3112b80f8673ee4b608c265dd8571bfc3b.
  [Build log](../kernel-out/rmx1931-fast-atos-pmfix-build.log).
  Image build checks, package hashes and ZIP integrity checks passed.
- Reused instrumented 4.14 reference: build 11f7ca7efd66,
  [raw capture](../kernel-out/rmx1931-414-reference/11f7ca7efd66/capture/proc-version.txt),
  SHA-256 d87f986e11e7106ce1083eb7453370fe634242ab9575adba3d279556c6470e7b.
  This is not a newly acquired cold reference.
- The separate [idle-run rollback capture](../kernel-out/capture-f7fb757ca27e-20261219T045012Z-on80v2/4.14-capture.txt)
  is original 4.14 /proc/version, SHA-256
  d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7,
  not an instrumented DSI trace. Original boot/DTBO hashes, Android 14
  boot_completed=1, stopped boot animation and touchpanel were verified.
- The [corrected-run rollback capture](../kernel-out/capture-a906501d0d17-20261219T045728Z-ZQ4YfH/4.14-capture.txt)
  is also original 4.14 /proc/version, with the same SHA-256
  d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
  Its paired restore completed; independent readback verified original
  boot b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de
  and unchanged DTBO 76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a.
  Android 14 reached boot_completed=1, boot animation stopped, touchpanel
  detected. Pstore was empty. [Analysis, startup checks and per-file hashes](../kernel-out/capture-a906501d0d17-20261219T045728Z-ZQ4YfH/)
  are retained alongside the untouched raw observer output.

## Engine-start / translation diagnostic: preflash checks and interpretation (2026-12-19)

The user requested one capture combining the observation probes with a
tight first-millisecond poll and a hardware translation check, using
baseline command-line settings and the usual restore gates.

Preflash checks:

- Compare the candidate boot header command line with 86ac90f35666,
  including its extra-command-line field. Do not carry forward the
  arm-smmu.disable_bypass=0 experiment. Config remains unchanged and
  ARM_SMMU_DISABLE_BYPASS_BY_DEFAULT=y. Confirm the live bypass boolean
  in IOMMU_PROBE when captured.
- A source comparison against HEAD verified that report_iommu_fault's
  return handling, FSR acknowledgement, IRQ returns and the existing
  stall/resume/terminate tail are unchanged. Counting does not return a
  fabricated handled response to hide faults.
- The software query uses the MMU of the same KMS VM used to pin the
  DSI command buffer, compares that domain with the device's active
  domain, and records hardware SMR/S2CR matches for 0x800 and 0xc20.
  These routing checks cover the observed MDSS selector, not independent
  proof of the DSI DMA master's AXI SID. Without master attribution,
  correct translation in this context cannot conclusively rule out a
  different DMA context or attribute a scanout fault to command fetch.

### Timing and diagnostic-side-effect boundaries

DSI_FAST reads STATUS0 and INTR_CTRL back-to-back until one millisecond
after the first trigger timestamp. It retains the first sample and up to
32 state transitions, aggregate status/intr OR values, read count,
maximum inter-read gap, last values, and dropped-transition count.
There is no printk inside the poll. IRQs are not deliberately masked;
if the caller has them masked, record skipped rather than extending that
state. A late start may yield zero reads; IRQ/preemption gaps are recorded.
IRQ acknowledgement can clear DMA_DONE before the next read, so absence
from the poll does not prove the engine never started. Use the existing
DSI IRQ trace as well.

The previous logger printed a full ring and dump while holding the DSI
IRQ lock. The new trigger path releases that lock immediately after
trigger, captures the tight poll, then prints. The write-ring logger now
copies under its short spinlock and prints outside it. This changes
diagnostic IRQ/print timing, not the hardware register configuration; it
is an explicit difference from the previous observation images. Dumps
are labelled before-dma-setup or after-fast-poll to avoid phase confusion.

ATOS is a hardware debug request, NOT a pure MMIO read. It writes ATS1PR
and polls ATSR for at most the existing 50-us helper limit. It is issued
only AFTER natural timeout statistics, live fault registers and software
translation have been sampled. No pre-kick ATOS request is issued, so it
cannot create a synthetic translation event in the engine-start window.
Raw PAR, return status, support/attempt flags and begin/end timestamps
are retained; unlike the generic helper, timeout/fault has no hidden
software-walk fallback. No clock resume is forced to perform it.
Post-query faults must not be attributed to the earlier DMA transfer.
The query is stage-1 privileged-read style, not a reproduction of every
attribute or path of an actual DSI bus request.

### Predeclared result table

| Observation | Supported meaning | Next step |
| --- | --- | --- |
| Actual command IOVA missing/faulting in the confirmed DMA context, with command-page fault observations near kick before ATOS | Positive command-fetch address-space evidence; mere timing overlap with splash faults is insufficient | Resolve buffer/domain/routing coverage before engine/PHY changes |
| SW/ATOS translation succeeds, no new counted faults in the sampled interval and live FSR clean | No positive translation-fault evidence on the checked context at those samples; does not prove a DMA request issued, SID attribution, permissions or successful fetch | Inspect DSI_FAST/IRQ evidence and matched 4.14 kick-level differences |
| Fault observations continue at splash addresses, command IOVA translates | Scanout handoff is a concrete separate issue; not by itself the idle command failure's explanation | Review the splash retention/mapping design; keep idle-path investigation open |
| Hardware routes disagree with the expected bank, active domain mismatch, or DMA SID is unknown/different | The queried domain/bank may not describe the actual command master | Establish SID/context attribution before drawing a negative mapping conclusion |
| DMA_BUSY or DMA_DONE is observed in fast poll or IRQ trace | Positive evidence of engine activity/completion signalling in that window | Follow the first transition and subsequent completion/link handling |
| No DMA activity seen, but poll has gaps, zero reads or IRQ acknowledgement races | No positive start observation, not proof that no start occurred | Correct coverage or compare with the 4.14 same-point trace |
| Missing counters/live registers/TRACE_END or unsupported ATOS | Coverage limited for the missing measurement; do not treat missing fields as zero | Fix capture/provider coverage; retain independent positive findings |

The user permits one repeat if the run catches the busy state and another
state is needed. Restore and verify after each run, with separate raw
capture directories. No mapping, stream-stop, FIFO-clear or delayed-kick
fix is bundled with this diagnostic. ATOS's explicit debug operation and
the logging/IRQ timing correction are not described as zero perturbation.

### Prepared capture image f7fb757ca27e

[Package pair](../kernel-out/rmx1931-6.18-diagnostic/f7fb757ca27e/).
Boot SHA-256:
f7fb757ca27ec7bf48e14bd2b520b9f5856c38a1714756e6d75ebf6863d89995.
Test ZIP: c011d3481c5c9ed87657be99c231cd4028c57fc0aa84b84dae935d1b2ec322b5.
Paired restore ZIP:
ae5ddc4a6130aae5ab92c045ef9f0416e0841ad8d9d318aa5c5683a5074d7c89.
The header command-line and extra-command-line fields match 86ac90f35666
byte-for-byte; bypass=0 is absent. Config is byte-identical. Final image
build/display checks, replay tests, checksum manifest and both ZIP
integrity checks passed. Source fault-response comparison passed.
Build log:
[fast-atos-final-build.log](../kernel-out/rmx1931-fast-atos-final-build.log).
The older f7dfbd46eb0d is not substituted for this augmented image.
Runtime results are recorded in the latest-results section above; this
prepared-image subsection is retained as the preflash record.

## Fault accounting, DMA-domain probes and handoff design (2026-12-19; host only)

### What the previous ten records actually establish

The generic context-fault handler uses a shared static ratelimit state:
DEFAULT_RATELIMIT_BURST=10 and DEFAULT_RATELIMIT_INTERVAL=5*HZ.
Only the human-readable report is gated; normal fault handling and FSR
acknowledgement continue. Therefore previous "ten faults" observations
mean ten retained printed fault reports, NOT a measured hardware total.
The legacy analysis.json field context_fault_count counts parsed log
records only. Existing raw files and their hashes are unchanged.

Neither saved 86ac90f35666 nor 1d3e09b4d840 capture contains a suppression
notice. For this callback, the standard arm_smmu_context_fault notice
would already match the arm_smmu replay rule. Its absence is still not
evidence of no suppression: lib/ratelimit.c emits the notice only when
a later callback rolls the interval forward. A short fault storm can
stop before that happens. The replay now also explicitly admits generic
"callbacks suppressed" and "output lines suppressed" messages.

Printed IOVAs lie in the splash scanout range, not the submitted command
IOVA 0x1000. They do not prove that command fetch succeeded or failed.
The earlier internal-FIFO timeout weakens a buffer-fetch-only explanation
but did not verify the actual packet path. Retain mapping/fetch and
command/link/trigger hypotheses for the idle-state failure.

### Read-only probes implemented for the next diagnostic

- Count valid context-fault handler observations before the log limiter
  for this board's MDSS/DPU paging domain. Record first/last observation
  time, IOVA and SID; separately count printed/suppressed unhandled
  reports, faults in the 0x1000 page, and splash-range observations.
  Counters do not ratelimit and do not print per new event.
- Bracket the existing explicit display iommu_attach_device call with
  timestamped IOMMU_ATTACH records; no attach ordering is changed.
- Immediately after DMA base/length setup but before trigger, and again
  after timeout, log IOMMU_PROBE and IOMMU_STATS. Compare the active domain
  for the actual MMU device with the domain used by the KMS VM.
- Snapshot the active domain's context bank (expected bank 7 from the
  prior runs, not blindly hardcoded): FSR, FAR, FSYNR0 and SID. Do not
  acknowledge, clear, resume or reset it. If runtime PM is enabled but
  inactive, report live_valid=0 instead of resuming hardware. The corrected
  provider handles the native always-on / runtime-PM-disabled case as
  described in the latest-results section.
- Walk the actual command IOVA in that domain's software page tables,
  serialized by the VM MMU mutex. Report table_ready and sw_phys, without
  calling the generic iommu_iova_to_phys path: this arm-smmu implementation
  may issue ATOS writes in that path. Also record the live disable_bypass
  boolean to avoid relying only on a long command-line record.

These are counts of IRQ-level observations, not an exact count of failing
bus transactions: hardware can coalesce faults or retain only one FAR,
and faults with no delivered IRQ cannot be counted here. The shared
ratelimiter can include other domains, but the new domain-local counters
identify this display domain's observations. First/last fields apply
through each probe, not necessarily through the whole 90-second boot.

A zero live FSR can reflect the existing handler's acknowledgement; use
the cumulative counters and timestamps. Snapshot counters and live
registers are not an atomic hardware-wide event record. A present
software mapping does not prove correct permissions, hardware S2CR/CB
selection, TLB contents, actual DMA requests or completed packet delivery.
No 0x1000-page fault observations does not prove successful command fetch.
Zero translation return is "no translation returned", with PA-zero
ambiguity retained; it is not a general permission test.

No new SMMU mapping, bypass setting, counter enable, stream stop, FIFO
clear, reset, clock-rate change or hardware ATOS query is added. Normal
driver fault acknowledgement remains unchanged. Diagnostic reads,
software locks and counters have overhead; no zero-perturbation claim.
These probes have not been exercised on the handset.

### Observation package f7dfbd46eb0d (host verified, NOT flashed)

[Package pair](../kernel-out/rmx1931-6.18-diagnostic/f7dfbd46eb0d/).

| File | SHA-256 |
| --- | --- |
| RMX1931-DIAG-6.18.zip | 137b96af1884e8c7ddc23629b29829539a2fb35a283245618a85969d6e652d82 |
| RMX1931-RESTORE-4.14.zip | 65b199c7891d5632d3b7b9623fb7780a6915d1ea670d20abf1a4a376b21e5756 |
| boot-diagnostic.img | f7dfbd46eb0d6982b51b9cb93f5e291d809926bef45b4315f68c249168481b78 |

Final image build, display packet/PPS/pattern checks, recovery token/timer
tests, replay-filter cases, ZIP integrity and the whole checksum manifest
passed. Config is byte-identical to 86ac90f35666; the board DTB hash is
unchanged. This uses normal bypass defaults, not the prior command-line
bypass experiment. No handset test, raw runtime capture or measured new
fault count is claimed. Intermediate host builds are superseded by this
folder; do not select a pair by filename alone.
Build log:
[iommu-observe-final-build.log](../kernel-out/rmx1931-iommu-observe-final-build.log).

Diagnostic interfaces:
[arm-smmu counter/snapshot implementation](drivers/iommu/arm/arm-smmu/arm-smmu.c),
[local diagnostic record](include/linux/arm-smmu-rmx1931-diag.h),
[MMU-domain probe](drivers/gpu/drm/msm/msm_iommu.c), and
[DSI pre-kick/timeout hooks](drivers/gpu/drm/msm/dsi/dsi_host.c).

Interpret the next raw records as follows:

| Record/result | Supported conclusion |
| --- | --- |
| active_matches_expected=0 or probe ret nonzero | Domain/provider identity or probe coverage needs resolution. Do not interpret zero-filled fields as hardware state. |
| table_ready=0 | No usable software page-table walk was available; zero phys is not an unmapped-page finding. |
| table_ready=1, nonzero sw_phys | A software translation exists for the actual command IOVA at that sample. This is not proof that a hardware fetch occurred or had permission. |
| live_valid=0 | Context registers were not read because safe active-power coverage was unavailable. |
| events/last_ns advance between pre-kick and timeout | Additional valid fault-handler observations occurred during the sampled interval, regardless of print suppression. These are handler timestamps, not exact bus-transaction timestamps. |
| dma_page_1000 increases | This domain observed faults in the command-IOVA page; correlate SID, CB and current DMA base before attributing a specific transfer. |
| only splash observations increase | Scanout-address fault evidence, not direct proof about command fetch at 0x1000. |
| events unchanged, FSR=0 | No new handler observation in that counter window; normal acknowledgement/IRQ delivery/coalescing still prevent claiming no hardware faults. |

Use manual route D for a separately requested future capture. Retain all
IOMMU_ATTACH, IOMMU_PROBE and IOMMU_STATS lines, actual timestamps and the
complete usual DSI/MDP replay. Do not disable ratelimiting globally or
add a mapping fix to that observational run.

### Handoff design on paper — NOT a mapping patch

Observed source order in 6.18:

1. arm_smmu_domain_alloc_paging allocates domain bookkeeping without
   page-table operations.
2. arm_smmu_attach_dev initializes the context and page tables, then
   installs S2CR_TYPE_TRANS for the device's stream selector.
3. msm_iommu_new returns the attached paging domain; KMS creates its
   normal DRM IOVA allocator. No splash identity mapping is installed
   in the inspected path.

Downstream order is not simply "map before attach": it sets EARLY_MAP=1
before attach, attaches, installs the one-to-one splash mapping with
IOMMU_READ | IOMMU_NOEXEC, then clears EARLY_MAP. That special driver
mode protects the attach-to-map interval. The upstream driver does not
provide that downstream attribute as a drop-in equivalent. Before domain
context initialization its map_pages path returns -ENODEV.

Design invariant: a live firmware display stream must never be switched
to an empty translated context. Physical splash reservation and IOVA
reservation are separate obligations.

| State | Required invariant / transition |
| --- | --- |
| Firmware owns display | Identify actual active MDSS routing, SMR/S2CR selector and old context ownership; retain the reserved splash buffer. Do not infer old bypass/translation solely from a fault IOVA. |
| Replacement context prepared | Create page-table/context resources without committing live display streams to them. This requires a reviewed internal prepare/commit mechanism or proven master quiescence; current generic attach cannot be treated as such a mechanism. Do not clobber a context still used by firmware. |
| Splash coverage ready | Derive and validate the board's 0x9d000000/0x02400000 region. Populate required identity coverage with read-only/no-execute permissions and complete the relevant visibility/TLB synchronization. Reserve that IOVA interval from DRM allocation under the VM's normal allocator locks. |
| Stream switch | Commit only the bound MDSS stream selector, 0x800/mask 0x420, to the populated context. The mask covers more IDs than the two observed fault SIDs; do not invent broader global bypass or update unrelated clients. |
| KMS takeover | Allocate/map normal buffers outside the retained IOVA reservation. Establish that display fetching is using those buffers and that the old firmware frame is no longer in flight; a disabled counter alone is not proof. |
| Firmware resources released | Unmap splash and release its IOVA reservation only after ownership/completion is established. Handle disable, unbind, suspend and error teardown without freeing an active fetch target. |

Before stream commit, any failure must unwind only newly prepared
resources and leave the valid old path intact. After stream commit,
failure recovery must quiesce fetching or restore a validated old route
before unmapping anything in use. An identity mapping of all RAM, global
bypass, or ordinary attach followed by a late splash map does not meet
this design.

Two alternatives remain for review, not simultaneous experimental
changes: (A) preserve the old route while preparing a populated replacement
and then commit it, or (B) prove/quiesce the relevant display master before
ordinary attach/map and restart under KMS ownership. The new probes and
attach timestamps are intended to locate the actual failure boundary
before selecting either. No retention or quiesce fix has been coded or
flashed in this review.

## Command-line bypass diagnostic, 1d3e09b4d840 (2026-12-19; tested and restored)

The user requested one isolated arm-smmu.disable_bypass=0 boot before any
retention/mapping fix. The verified baseline config has
CONFIG_ARM_SMMU_DISABLE_BYPASS_BY_DEFAULT=y.

Important source-level limit: disable_bypass controls initial/unattached
stream entries and unmatched-stream behavior (sCR0.USFCFG). It does not
turn an explicitly attached paging domain into bypass. The observed
faults were context faults on MDSS-matching SIDs in bank 7, not just
unknown-stream global faults. Qualcomm code already imports valid
firmware SMRs as bypass and gives sm8150-mdss an identity default domain;
KMS later explicitly attaches a new paging domain.

Therefore this parameter test probes an early unmatched/unattached
window. No change does NOT falsify a display mapping/handoff fault and
does not by itself justify returning to MDP stream-stop changes.

The downstream mapping comparison is confirmed in
[_sde_kms_splash_mem_get](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/sde/sde_kms.c):
it invokes one_to_one_map with iova=physical splash base, splash size,
IOMMU_READ | IOMMU_NOEXEC. During SDE address-space setup it retains
DOMAIN_ATTR_EARLY_MAP until splash mapping is installed, then disables
early-map mode. Copying only a late map call would not reproduce that
ordering; attach-before-map can itself expose a fault window.

### Predeclared interpretation

| Result | Interpretation |
| --- | --- |
| No retained MDSS faults, pre-transfer busy/lanes improve and 0x9d completes | Supports an early bypass-window dependency; still diagnostic, not a permanent global-bypass fix. |
| No retained faults and controller becomes idle, but packet still times out | Mapping/busy-state improvement plus the separate idle-state failure; retain both findings. |
| Same matched-context translation faults and timeout | Parameter did not repair translated display context coverage; mapping hypothesis remains viable. |
| Faults disappear but busy state does not improve, or samples are incomplete | Mixed/inconclusive result; do not claim a fixed handoff or a disproven SMMU cause. |

### Controlled package preparation

[1d3e09b4d840](../kernel-out/rmx1931-6.18-diagnostic/1d3e09b4d840/)
uses the exact 86ac90f35666 kernel and initramfs. No new kernel build or
config change. The packager first reproduced baseline boot byte-for-byte,
then verified the only differing byte ranges are the command-line header
and the resulting unsigned AVB payload digest. New flag is diagnostic
only and will be removed by the paired original boot restore.

Boot SHA-256:
1d3e09b4d84059f3622952d428514f3590d28bc8bd453592df8f4f17bbb4fa39.
Both ZIP integrity tests and the complete manifest passed.
Preparation metadata records the unchanged kernel/initramfs hashes.
Packager: [package-bypass-test.py](tools/rmx1931/package-bypass-test.py).
The handset outcome follows; package verification alone is not a result.

### Handset result and capture limitation

One boot was performed after 92% battery/TWRP/original-hash preflight.
Independent test boot and unchanged DTBO readback passed. The observer
was started before reboot and retained TRACE_END, all four DSI samples,
14 MDP block records per sample, and 20 DSI polls. No skipped/cancelled
series records. No additional behavior candidate or repeat was flashed.

Raw [6.18-capture.txt](../kernel-out/capture-1d3e09b4d840-20261219T042023Z-68LOqY/6.18-capture.txt):
SHA-256 828dcf58f61bdf2a005bb1d9494ed6f8fb0c4e0f316443dbca9d97da29731c21.
It contains 385 lines. Raw
[4.14-capture.txt](../kernel-out/capture-1d3e09b4d840-20261219T042023Z-68LOqY/4.14-capture.txt)
after original-kernel restore:
SHA-256 d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
This second file is rollback /proc/version, not a new instrumented reference.
The comparison baseline is the previous 86ac90f35666
[capture](../kernel-out/capture-86ac90f35666-20261219T041014Z-LrJd3G/6.18-capture.txt),
SHA-256 a15b7166d528d7b1e250e01fa50a6690a4de18591768a6753394dfcca1ad5fd9.
The existing instrumented 4.14 reference remains
[11f7ca7efd66](../kernel-out/rmx1931-414-reference/11f7ca7efd66/capture/proc-version.txt),
SHA-256 d87f986e11e7106ce1083eb7453370fe634242ab9575adba3d279556c6470e7b.

Ten printed context translation-fault reports were retained at log times 1.035257-1.035661 s,
before the first DSI series log at 1.065799 s. FSR=0x402, context bank=7,
SIDs=0x800/0xc20 still match MDSS. Fault IOVAs span 0x9d4b8200-0x9d573500.
The idle controller state therefore coexisted with MDSS translation faults.

| Target ms | Actual elapsed ms | Relative to kick ms | STATUS0 | FIFO | Lanes |
| --- | --- | --- | --- | --- | --- |
| 0 | 0.000 | -90.594 | 0 | 99991390 | 1f1f |
| 10 | 22.084 | -68.510 | 0 | 99991390 | 1f1f |
| 50 | 53.905 | -36.689 | 0 | 99991390 | 1f1f |
| 100 | 105.905 | +15.311 | 0 | 99991390 | 1f1f |

The first kick timestamp was 1148717499 ns. The 0x9d/0x01 command still
timed out without DMA_DONE; STATUS0=0, lane=1f1f, INTR_CTRL=02000702,
TRIG_CTRL=80001004 and DMA base/length=1000/4 were retained.
INTF and pingpong counters and their enable fields stayed zero, so
counter inactivity remains inconclusive. FIFO bit 7 remained set even
with idle status and stop-state lanes; it does not prove an active
underflow at that later sample.

The candidate boot image contains the requested flag, and its exact
readback was verified. However, the observer capped emitted lines at 512
characters, truncating the long kernel-command-line record before the
flag. The live module parameter value was not separately collected.
Thus series/fault capture is complete, but runtime flag verification is
incomplete. The command line saved in
[packaged-commandline.txt](../kernel-out/capture-1d3e09b4d840-20261219T042023Z-68LOqY/packaged-commandline.txt)
is from the host image header, not proof of the live parameter value.

The observer's output truncation was removed for future captures.
A host PTY test verified retention of a >700-character line containing
the flag and TRACE_END. Existing raw files were not rewritten and no
extra handset boot was performed for that logging correction.

Interpretation: not a pass, and not a clean "faults removed but idle
timeout remains" result. Matched-context faults remain; the state changed
from busy to idle between runs, but that variation already occurred in
earlier captures. Do not attribute it to this flag or infer that SMMU
faults are unrelated to the failure. Even with confirmed parameter
application, unmatched-stream bypass would not repair an attached
translated MDSS context.

### Rollback and next source comparison

Timed TWRP return succeeded; pstore was empty. The paired restore was
re-staged and installed. Independent readback matched original boot
b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de and
DTBO 76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a.
Android 14 reached boot-complete, boot animation stopped and touchpanel
was enumerated on 4.14.348-openela-perf+. No global bypass was retained.

Evidence directory:
[capture-1d3e09b4d840-20261219T042023Z-68LOqY](../kernel-out/capture-1d3e09b4d840-20261219T042023Z-68LOqY/),
including analysis.json, metadata.json, startup/readback logs and SHA256SUMS.

Next comparison remains the explicit MDSS paging-domain handoff and
downstream EARLY_MAP/splash mapping order, not a global bypass fix.
In this 6.18 arm-smmu implementation a paging domain's page-table ops
are initialized during attach; map_pages returns -ENODEV before those
ops exist. A naive "iommu_map before attach" call is not a drop-in fix.
Any narrow candidate must preserve/quiesce the display stream across
domain finalization and mapping installation, reserve the splash IOVA
range from new DRM allocations, and define teardown/ownership ordering.
None of those behavior changes was implemented or flashed in this test.

## Combined diagnostic result, 86ac90f35666 (2026-12-19; tested and restored)

The battery blocker below is resolved. TWRP preflight reported 91% and
both original boot/DTBO hashes matched. Package checksums passed, the
boot-only test was installed, and independent readback matched
86ac90f3566609773933d0d69ad3b197453a09011013920ee95754a48598eb77.
DTBO stayed original. The observer was started before reboot.

### Capture files and provenance

Run directory:
[capture-86ac90f35666-20261219T041014Z-LrJd3G](../kernel-out/capture-86ac90f35666-20261219T041014Z-LrJd3G/).

- Complete raw [6.18-capture.txt](../kernel-out/capture-86ac90f35666-20261219T041014Z-LrJd3G/6.18-capture.txt):
  SHA-256 a15b7166d528d7b1e250e01fa50a6690a4de18591768a6753394dfcca1ad5fd9.
- Restored original kernel's raw [4.14-capture.txt](../kernel-out/capture-86ac90f35666-20261219T041014Z-LrJd3G/4.14-capture.txt):
  SHA-256 d067536a664fdfe08bbbb08ce8dbe133cbd686d0d9579be336ed7918201860d7.
  This is /proc/version after rollback, NOT a new instrumented DSI reference.
- Reused instrumented 4.14 reference:
  [11f7ca7efd66 proc-version.txt](../kernel-out/rmx1931-414-reference/11f7ca7efd66/capture/proc-version.txt),
  SHA-256 d87f986e11e7106ce1083eb7453370fe634242ab9575adba3d279556c6470e7b.
- [analysis.json](../kernel-out/capture-86ac90f35666-20261219T041014Z-LrJd3G/analysis.json),
  [metadata.json](../kernel-out/capture-86ac90f35666-20261219T041014Z-LrJd3G/metadata.json),
  [restored-startup.txt](../kernel-out/capture-86ac90f35666-20261219T041014Z-LrJd3G/restored-startup.txt)
  and [SHA256SUMS](../kernel-out/capture-86ac90f35666-20261219T041014Z-LrJd3G/SHA256SUMS).

Completeness: 381 raw lines, TRACE_END, all four DSI samples, 14 MDP block
records per sample (2 INTF, 6 CTL, 6 pingpong), and 20 transfer polls.
No skipped/cancelled series records. This describes capture coverage,
not proof that the counters were enabled or all hardware was functional.

### Positive finding: MDSS-matching SMMU translation faults

Ten printed unhandled context-fault reports were retained from 15000000.iommu at kernel
log times 0.776525-0.776916 s, before the first DSI series log at 0.802654 s.
They have FSR=0x402, context bank 7, and fault IOVAs from 0x9d006000 to
0x9d0ded00, numerically within the reserved splash range.
FSR has the translation-fault bit set according to arm-smmu.h.
IOVA location does not by itself prove the physical backing translation.

CBFRSYNRA SID fields are 0x800 and 0xc20. The compiled test DTB gives MDSS
the apps_smmu stream selector 0x800 with mask 0x420; both observed SIDs
match that selector. These are display-associated fault records, not
merely an unrelated IOMMU error elsewhere in the boot.

This is concrete mapping/takeover-fault evidence. It is not yet proof of
which attachment/reset operation lost the mapping or that correcting it
will also fix the separately observed idle-state timeout.

### Time series and transfer result

The first-kick monotonic timestamp was 885382812 ns, 90.431 ms after
the series origin. Use actual timestamps, not target labels:

| Target ms | Actual elapsed ms | Relative to kick ms | STATUS0 | FIFO | Lanes |
| --- | --- | --- | --- | --- | --- |
| 0 | 0.000 | -90.431 | 5 | 88881390 | 1f00 |
| 10 | 21.253 | -69.178 | 5 | 88881390 | 1f00 |
| 50 | 57.076 | -33.355 | 5 | 88881390 | 1f00 |
| 100 | 105.081 | +14.650 | 5 | 88881390 | 1f00 |

Thus three samples were before kickoff and the fourth was inside the
wait window. Kick used DMA base 0x1000, length 4. All 20 polls retained
STATUS0=5 and lane=1f00. The 0x9d/0x01 command timed out again with no
DMA_DONE or DSI/MDSS handler entry in the existing trace.

All observed INTF frame/line counts, counter-enable and timing-engine
enable fields were zero. All pingpong counts, tear-enable and autorefresh
fields were zero. CTL1 retained top=0x20000, flush=0, start=0 and
intf_active=2. Static disabled counters cannot prove a stalled frame,
and do not satisfy the "advancing counter" criterion for stopping MDP.
The FIFO MDP-underflow flag was present; no acknowledgement was added.
The descriptor's touch fault=none field is not a statement that SMMU
faults were absent.

Classification against the user's table: positive SMMU fault row, with
busy-state DSI observations; counter activity remains inconclusive.
This was not an idle-state run, so the optional one-repeat allowance was
not used. No counter-enable, FIFO clear, delayed kick, stream stop or
mapping change was flashed.

### Verified rollback and next investigation

Automatic return reached TWRP; pstore was empty. The paired original boot
restore was installed and independent readback matched:

- boot b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de
- DTBO 76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a

Android 14 reached boot-complete on 4.14.348-openela-perf+, boot animation
stopped and touchpanel was enumerated. The handset was left in restored
Android, not in the diagnostic.

Next prioritize MDSS translation handoff rather than changing DSI timing.
Offline source review confirms sm8150-mdss is already in the Qualcomm
identity-default-domain client table; adding that compatible is not a fix.
The KMS path subsequently allocates and attaches an explicit paging domain
via msm_kms_init_vm -> msm_iommu_disp_new -> msm_iommu_new. Its transition
and splash IOVA coverage are the concrete next comparison points.
Exact fault ordering relative to that attach is not yet bracketed by
logs. Establish the lost mapping/ownership boundary before selecting a
narrow retention or quiesce candidate; do not globally bypass the SMMU
or treat the idle-state DMA failure as solved.

## Earlier bundled-test preflight (2026-12-19): blocked at 3%, no flash

Historical failed preflight, superseded by the charged test above.

The user requested testing 86ac90f35666, with one same-build repeat if
the idle state is captured. Host package checksums and ZIP integrity
passed. The connected a946c58b was already in TWRP 3.7.0_12-0.
Independent readback matched both original boot and DTBO hashes.

Battery capacity was only 3%. TWRP reported Charging, USB online and
USB current_max=500000 (500 mA). Voltage was 3721000 microvolts.
No partition write, diagnostic boot, new 4.14/6.18 runtime capture or
restore cycle was attempted. The phone was left in TWRP charging.
Preflight evidence is not a diagnostic-transfer result.

Saved evidence:
[preflight.txt](../kernel-out/capture-86ac90f35666-20261219T033801Z-JiFUSi/preflight.txt),
[battery.txt](../kernel-out/capture-86ac90f35666-20261219T033801Z-JiFUSi/battery.txt),
[metadata.json](../kernel-out/capture-86ac90f35666-20261219T033801Z-JiFUSi/metadata.json)
and [SHA256SUMS](../kernel-out/capture-86ac90f35666-20261219T033801Z-JiFUSi/SHA256SUMS).
No empty runtime capture file was manufactured.

Resume the same authorized test after charging and a fresh battery/device/
stock-hash preflight. Start the observer before reboot, retain the raw
6.18 capture and hash, then restore and verify Android 14. Interpret
samples by actual kickoff correlation; static counters remain
inconclusive. If the complete capture shows the idle failure state,
the user authorized one repeat with the same build and a separate
timestamped capture, with rollback verification after each attempt.
Do not substitute a stream-stop, counter-enable or delayed-kick change.

## Current checkpoint (2026-12-18)

Historical checkpoint: see the combined diagnostic result above for the
latest handset outcome. The following source review and preparation notes
predate that test.

The initial-state 4.14 reference (11f7ca7efd66) has now been installed,
captured, and restored on the RMX1931. Android 14 reached boot-complete,
touchpanel was enumerated, and both original boot/DTBO hashes matched after
rollback. The successful cold reference disproves 0x500 as a universal
failure indicator but establishes concrete pre-kick differences with 6.18.

6.18 diagnostic userspace boots; first panel command 0x9d/0x01 still
times out. Interrupt status 0x500 is a difference to investigate, not a
proven cause. Prior experiments reduce hypotheses; they do not prove
all DMA/link/clock/IRQ paths work. Fastboot boot is not a verified
fallback on this handset (it rejected the command). Keep the hardware
recovery path and paired original boot restore.

Read-only stage tracing completed (3a5b0185470d); live ACM access works.
The earliest safe sample, after host link clocks but before timing/stream
programming, already contains 0x500. This is not a bootloader-time
snapshot. STATUS0 is zero, including at the observed DMA timeout.
The initial-state 4.14 reference is verified on hardware:
11f7ca7efd66. Resume from the comparison result below, not another
6.18 IRQ/clock/reset experiment. Do not infer a busy command engine
merely from interrupt status 0x500.
Android 17 package provenance/ABI remains unverified; no ROM integration
flash is authorized by these diagnostic tests.

## Splash/SMMU hypothesis checks (2026-12-19; offline only)

### Combined fault replay and DSI/MDP time series (2026-12-19)

User requested bundling the fault replay with time-series MDP sampling.
Do not flash 2ffcde98f724 separately; it remains unflashed. The combined
source adds no stream-stop, reset, trigger, IRQ-mask, clock-rate or
bandwidth changes, and does not acknowledge/clear FIFO status.

The series targets elapsed times 0, 10, 50 and 100 ms from the first safe
clocked DSI host point, before timing/stream programming. Delayed work uses
deadlines relative to that origin, not cumulative delays. Sample 0 runs
at the origin; subsequent samples serialize against DSI power-off and
record a skipped sample rather than reading unpowered link registers.
DPU access uses a transient runtime-PM reference only if already active;
it does not resume the DPU or enable counters.

The first transfer is NOT held back for 100 ms. Real timestamps,
target_ms, elapsed_us and the first DMA kick timestamp are recorded.
The ordinary host-init mutex can delay the nominal 10 ms sample.
Scheduler delays and tracing overhead are possible; no exact scheduling
or zero timing perturbation is claimed. Classify each record by its
actual timestamp relative to kickoff. A post-kick sample is not evidence
of pre-kick state. This origin is after earlier platform power/clock/
SMMU actions, not an observation before all takeover operations.

Records:

- DSI_SERIES: STATUS0, FIFO_STATUS, lane status and INTR_CTRL, plus times
  and kickoff marker. No new write to FIFO_STATUS is performed.
- MDP_SERIES for each catalog DSI INTF: timing-engine enable, configuration,
  counter-enable register, frame and line count, with INTF/controller ID.
- MDP_SERIES for each CTL: top/routing, flush, start and INTF-active values.
- MDP_SERIES for each pingpong: tear enable, interrupt-count value,
  output-line/line count and autorefresh state.

All blocks are identified by SM8150 catalog ID; active DSI0 routing still
has to be established from the records. They are sequential register
reads, not an atomic hardware-wide snapshot. The replay retains both
series types together with the SMMU/display fault and DSI kick/poll logs.

Interpretation:

- Advancing enabled counters support activity in the corresponding
  timing block, not necessarily successful pixel-buffer reads.
- Frozen counters plus STATUS0=5 are insufficient alone to prove a
  stalled frame: check counter enable, routing, command-mode behavior,
  gating, resets and possible counter alias/wrap.
- A zero or changing busy register does not prove all earlier flags were
  stale, nor does it establish the independent idle-state failure cause.
- XML lists FIFO status bit names but does not state W1C access semantics.
  Existing error-handler source acknowledges status by writing it back;
  that is relevant implementation evidence, not a reason to add a clear
  to this read-only comparison. A later clear/re-sample test must be
  identified as state-changing. Reassertion demonstrates recurrence,
  not by itself a permanently unfinished frame.

At preparation no device test or runtime capture existed for this series.
The subsequent 86ac90f35666 test and raw files are recorded above.
The standing per-run raw-capture requirement remains in force.

#### Combined package: 86ac90f35666 (host verification; handset result above)

Preferred next combined diagnostic:
[86ac90f35666](../kernel-out/rmx1931-6.18-diagnostic/86ac90f35666/).
The standalone fault-replay package 2ffcde98f724 remains unflashed.
The intermediate combined build 5778553a53c1 is superseded by the final
power-off lifecycle check; it also was not flashed.

| File | SHA-256 |
| --- | --- |
| RMX1931-DIAG-6.18.zip | aecb94af12666d67a16ac17d7f25eb2515419bf165bdceb8280fbaf887eb27f1 |
| RMX1931-RESTORE-4.14.zip | ae2f28166782ce88c701ccf26754903f2324bdad4c79c3f846cd12237f92e717 |
| boot-diagnostic.img | 86ac90f3566609773933d0d69ad3b197453a09011013920ee95754a48598eb77 |

Build/display checks, replay-filter cases, recovery token/timer tests,
ZIP integrity and every packaged SHA256SUM passed. Config is byte-for-byte
identical to e7203c469921; the board DTB hash is unchanged. Hardware timing
and completeness were unverified at preparation; see the result above
for the subsequent capture. Counter validity remains subject to enables
and active routing.
Build log: [series final build](../kernel-out/rmx1931-series-final-build.log).

Sampling work is drained before host destruction or power-off. If power
goes off before completion, a DSI_SERIES cancelled=power-off record marks
the next omitted sample; do not interpret missing samples as frozen
counters. Delayed work does not deliberately postpone kickoff, but reads,
logging and transient PM references have observational overhead.

When a combined device test is requested, use manual route C below with
the paired restore from this same folder and the timed RAM-only recovery.
Retain the complete 6.18-capture.txt, its hash, all four sample groups or
their explicit skipped/cancelled records, actual timestamps, fault logs,
kick/poll records and TRACE_END. Compare against the identified existing
4.14 reference without claiming it contains the still-missing matched
per-transfer write window. Do not add FIFO acknowledgement or stream-stop
to the same boot.

### Captures to share and compare

- Latest completed 6.18 enhanced capture:
  [observer.log](../kernel-out/rmx1931-logging-enhanced/observer.log),
  SHA-256 ad9e0eb57bc10e04ff9a206ff332c74652c1652de008cc30303234386d778c35.
  Includes the actual base/length/trigger writes and dump through 0x2ff;
  DSI_KICK/DSI_POLL were omitted by that package's replay filter.
- Working 4.14 initial-state and packet capture:
  [proc-version.txt](../kernel-out/rmx1931-414-reference/11f7ca7efd66/capture/proc-version.txt).
  SHA-256 d87f986e11e7106ce1083eb7453370fe634242ab9575adba3d279556c6470e7b.
  This is the existing reference, not a newly collected transfer-write dump.

### Findings and limits

The stock overlay-applied tree reserves splash at base 0x9d000000,
size 0x02400000 (36 MiB), ending at exclusive address 0x9f400000.
The compiled 6.18 board DTB in e7203c469921 has the same fixed reservation.
[Board memory description](arch/arm64/boot/dts/qcom/sm8150-realme-samurai-memory.dtsi)
combines overlapping splash/display-dump reservations into one node.
The FDT import code checks coverage of fixed vendor carveouts. Therefore
a missing fixed splash reservation is not supported by this offline
comparison. Reservation alone does not establish buffer contents,
display ownership or survival of its IOMMU mapping.

[Qualcomm SMMU code](drivers/iommu/arm/arm-smmu/arm-smmu-qcom.c)
imports valid firmware SMRs and initializes their software S2CR state as
bypass entries. That is not proof the display SID/context and effective
translations survive the entire takeover. The generic "preserved boot
mappings" path using IORT RMR entries is a different path; do not equate
it with a verified device-tree display handoff.

Additional inference limits:

- Cleared stop-state bits mean LP-11 stop-state is not reported; they do
  not by themselves prove HS transmission or identify the producer.
- MDP underflow can be retained historical status; together with busy
  flags it suggests an investigation, not proof of a permanently
  starving stream that can never finish.
- A clear DMA-underflow bit does not prove a successful DMA fetch.
- Lack of XML bitfields does not prove error-mask bit 10 is reserved.
- Both busy and idle 6.18 states fail, so fixing only inherited MDP
  activity cannot yet be presented as the complete solution.

### Fault replay widened and host-verified

The diagnostic init replay now includes all arm-smmu/arm_smmu and IOMMU
records, plus DPU/MDSS/DRM fault, underrun, underflow, error, failure and
timeout messages. It retains existing DSI kick/poll/write/dump records
without duplicate emission. Kernel timestamps are preserved.
This is one-shot replay of retained boot logs, not continuous full dmesg.
Missing fault messages do not prove absence of faults or working fault IRQs.

Synthetic filter checks verified SMMU context/probe records, display
errors, kick/poll retention, duplicate suppression and exclusion of
unrelated touch input. Shell syntax checks passed.

Prepared package:
[2ffcde98f724](../kernel-out/rmx1931-6.18-diagnostic/2ffcde98f724/).
Boot SHA-256:
2ffcde98f724f1d43bf6a1d1e51b8bd441e93573804e2277483f92a0813439a0.
Both ZIP integrity checks and all packaged checksums passed.
Kernel Image.gz hash remains
7c60e7767a892760865399b96acdeb2908171d4f4c985499ffd590b536dd28ab,
identical to e7203c469921. Board DTB/config are unchanged.
Only initramfs replay changed; no register behavior changed.
This package has NOT been installed or booted. No new runtime capture,
fault finding or rollback result is claimed.

### Early MDP-side observation still to implement

Historical plan: the combined series above now samples the clocked
pre-transfer window. The separate pre/post-MMU-init snapshot described
below has NOT been implemented by that series.

Use a clocked, runtime-PM-active DPU sampling point, not arbitrary
unpowered MMIO reads. A candidate point is in dpu_kms_hw_init after
runtime resume/catalog selection and before _dpu_kms_mmu_init, with a
second snapshot after it and correlation against the DSI first-packet
timestamp. This occurs after some earlier platform power/clock actions,
so it cannot capture every takeover transition.

Use SM8150 catalog bases to identify the relevant blocks and retain raw
INTF timing-engine/config state, CTL start/flush state and pingpong
autorefresh/line counters. CTL_START alone is not proof of a running frame;
an INTF timing-engine bit alone may not describe command-mode activity.
Resolve active routing before attributing a block's state to DSI0.
The existing hardware helpers provide register definitions; no such new
MDP snapshot or stream-stop behavior was implemented in this review.

Next compare complete fault/kick/poll evidence and matched 4.14 transfer
logging before selecting a stream-stop change. Keep busy and idle failure
states separate, and apply the standing per-run raw-capture requirement.

## Initial-state 4.14 reference result, 11f7ca7efd66

### What was prepared

Added bounded, read-only register snapshots to the existing instrumented
HyperTeam 4.14 reference source. No splash, reset, command-stream, IRQ-mask
or panel-command behavior was changed for this reference:

- Splash detection, including the bootloader splash flag.
- Before/after host initialization, including whether splash handling
  skips hardware programming.
- Before/after the public controller soft-reset path, if called.
- Before the first message and before the first DMA kickoff.

Each stage is retained once for DSI0, with a monotonic nanosecond timestamp,
and exposed through the existing diagnostic output in /proc/version.
Register fields include INTR_CTRL, STATUS0, CTRL, command MDP control,
MDP_CTRL2, both command streams/totals, trigger and clock control.
An absent stage is not evidence that hardware failed: that path may not
be called during splash takeover. The stage label "cold" means initial
kernel takeover before earlier panel traffic, not a verified physical
power-cycle or a pre-kernel snapshot.

Source changes:

- [4.14 controller trace](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_ctrl.c)
- [4.14 splash-detection hook](../android_kernel_realme_sm8150_hyperteam/drivers/gpu/drm/msm/dsi-staging/dsi_display.c)
- [Reference packager](tools/rmx1931/package-reference.py)

The source comparison also identifies a specific field to compare:
6.18 changes CMD_CFG0 from 00100008 to 00000008 during controller setup,
clearing INTERLEAVE_MAX from 1 to 0. Downstream can retain bootloader
programming when splash is active. This is a candidate difference, not
evidence that changing interleave will fix the first packet. Do not
change it until the working initial-state reference is collected.

### Build and package verification

The full 4.14 image build completed with the saved running-config build
tree and workspace Clang 17. A final incremental rebuild added timestamps.
The packager verified the pinned original boot image and preserved its
Android ramdisk byte-for-byte, while retaining the saved stock base DTB.
Both ZIPs passed integrity tests and all manifest checksums passed.
Compilation and whitespace checks passed; the handset reference result is
recorded below.

Package folder:
[11f7ca7efd66](../kernel-out/rmx1931-414-reference/11f7ca7efd66/).

| File | SHA-256 |
| --- | --- |
| RMX1931-REFERENCE-4.14.zip | 9ec30e76b7c4e09ddc17c6096e7e6e57ad4c060565e6afac34c5daa0905dc29a |
| RMX1931-RESTORE-4.14.zip | 6a319a2eeecb639e6323324707e8ba4ab53cf0dfd413ffcc771f95ec4186e7d5 |
| boot-reference.img | 11f7ca7efd6654b22d8e3dddcc5424dc7d727836b329023be5f74a62b9338ed3 |
| config | 39ebc9a9bf5cee4bd41d24d6f9d19d9552b546183c4409e46385eb85dce9e230 |

Build logs:
[full build](../kernel-out/rmx1931-cold414-build.log) and
[timestamp rebuild](../kernel-out/rmx1931-cold414-timestamp-build.log).

### Exact resume sequence

The handset test has completed and the stock Android 14 kernel was restored.

**Important difference from 6.18:** this reference uses Android's original
ramdisk and has NO automatic 90-second TWRP-return timer. It is not the
RAM-only diagnostic. Plan an ADB return to recovery after collection,
with the existing hardware recovery path and paired restore available.
Do not claim that the 6.18 timer protects this reference boot. If timed
RAM-only operation is required, this package does not meet that condition.

1. Confirm the exact RMX1931 handset and sufficient battery, then enter
   TWRP. Verify original boot and DTBO hashes before installing anything:
   boot b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de;
   DTBO 76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a.
2. Install only RMX1931-REFERENCE-4.14.zip from the folder above. Its
   installer pins both original hashes and writes boot only. Independently
   confirm reference boot readback equals 11f7ca7efd6654b22d8e3dddcc5424dc7d727836b329023be5f74a62b9338ed3.
3. Reboot System once. Use a bounded ADB wait; capture /proc/version as
   soon as available, then confirm Android startup. Retained stages do
   not require a screen wake, brightness adjustment or manual panel test.
   Save the complete DSI_COLD and existing packet records on the host.
4. Return to TWRP, inspect pstore before another reboot, install the paired
   RMX1931-RESTORE-4.14.zip and verify both original partition hashes.
   Confirm Android 14 boot-complete, stopped boot animation and touch
   enumeration. If the reference fails to reach ADB, use recovery to
   restore; do not leave the reference installed or repeat an unlogged boot.
5. Compare the earliest 4.14 record and first-message/kick state against
   the [6.18 stage trace](../kernel-out/rmx1931-stages-serial.log).
   Stop at the first supported divergence; document it before selecting
   a single behavior change for any subsequent boot.

### Interpretation gates

| Reference result | Meaning / next action |
| --- | --- |
| 4.14 also starts with 0x500 and successfully transfers | 0x500 is not unique to the failing 6.18 state; do not treat it alone as the cause. Compare the transition to the first successful packet. |
| 4.14 clears/changes it before the first packet | Identify the exact captured stage and intervening operations. Do not assume the difference requires an IRQ-mask change. |
| 4.14 retains INTERLEAVE_MAX=1 through the successful first packet while 6.18 clears it | A concrete command-configuration difference is established; assess one panel-scoped candidate change, without changing clocks, triggers, masks or reset in the same test. |
| Earliest splash/host stages absent or no retained trace | Initial-state comparison remains incomplete. Correct capture coverage before changing controller behavior. |

### 4.14 handset result

The 11f7ca7efd66 boot reached Android boot-complete and touchpanel
enumeration. Pstore was empty. The reference boot/DTBO readback was
11f7ca7efd6654b22d8e3dddcc5424dc7d727836b329023be5f74a62b9338ed3 and
76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a. The
paired restore passed independent readback; restored Android 14 used
4.14.348-openela-perf+ and touchpanel was enumerated.

The capture is retained at
[capture/proc-version.txt](../kernel-out/rmx1931-414-reference/11f7ca7efd66/capture/proc-version.txt).

- Splash detection retained `0x500`, with STATUS0=0x00000005.
- Before host initialization retained `0x500`, with STATUS0=0.
- 4.14 changed INTR_CTRL to `0x02000000` after host initialization.
- After the normal soft-reset path, CMD_CFG0 was `0x00000008`;
  both streams/totals were programmed and TRIG_CTRL was `0x80000044`.
- Before the first 4.14 message, INTR_CTRL was `0x02000500`;
  before the first kick it was `0x02000502`.
- The successful 4.14 `0x9d,0x01` pre-kick state was
  INTR_CTRL=`0x02000002`, TRIG_CTRL=`0x80000044`, DMA length=0.
  After the wait INTR_CTRL=`0x02000000` and DMA length=4.

This proves `0x500` can exist in a working cold boot state and that the
working 4.14 transfer changes to `0x02000002` at first-kick/kick completion.
The 6.18 comparison remains the next source comparison: preserve its
first-transfer timing and determine the first supported operation that
accounts for `0x02000702` versus `0x02000002`, without changing clocks,
triggers, reset, IRQ masks or command configuration in the same test.

Android 17 integration and clean flashing remain outside this next test.
The PixelOS package/version/kernel claims remain unverified.

### Isolated MDP trigger candidate, bda705a0d7fd (handset tested, inconclusive)

The 6.18 host setup was changed on RMX1931 only to set
`DSI_TRIG_CTRL_MDP_TRIGGER(TRIGGER_SW)`, matching the successful 4.14
pre-kick state. The DMA software trigger, frame-gating behavior, clocks,
reset, IRQ masks and command configuration were unchanged.

Package pair:
`../kernel-out/rmx1931-6.18-diagnostic/bda705a0d7fd/`.
Candidate boot SHA-256:
`bda705a0d7fd3c9ac7f894bcf4431d0b26f501ea654bb863447b9f8b8f4a9500`.
Host package/checksum/ZIP verification passed. TWRP confirmed stock
boot/DTBO preflight, exact candidate boot readback and unchanged DTBO.

The candidate returned to TWRP without visible pstore records. No USB
snapshot or `/dev/ttyACM*` trace was captured, so it does not establish
whether `0x9d/0x01` succeeded or timed out. Do not interpret the recovery
return as a pass or a failure of this trigger change.

The paired restore was re-staged after TWRP reboot and installed
successfully. Independent readback confirmed boot
`b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de` and
DTBO `76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`.
Android 14 reached boot-complete on `4.14.348-openela-perf+` and touchpanel
was enumerated.

## Host-only DSI offset audit

### Capture review and decoding corrections (2026-12-19)

The latest 6.18 enhanced capture already retains transfer writes at host
offsets 0x44/0x48/0x8c (1000/4/1), and its dump extends through 0x2ff.
Thus the earlier missing-kick and missing-DSC gaps are not descriptions
of the latest 6.18 capture. The current 4.14 full-dump hook still stops
at 0x1ff. Its rolling 256-entry write ring is exported at /proc/version
read time, not frozen per packet; missing transfer writes in that export
do not prove the hardware writes did not happen.

Before a new 4.14 reference test, retain a bounded per-transfer record
covering DMA control, base, length and the actual software-trigger write.
Keep the trigger event separate from a before-kick register readback.
Freeze or copy the relevant write window so later display traffic cannot
overwrite it. Extend the matching 4.14 dump to 0x2ff and label the sample
phase. Compare the same 0x9d/0x01 transaction, LP mode and memory/FIFO
route; do not compare only the first splash/brightness message.
No behavior change or new handset test is established by this review.

Verified XML decoding:

| Observation | Supported interpretation |
| --- | --- |
| STATUS0=0x5 | Command engine busy (bit 0) and command MDP busy (bit 2). DMA busy (bit 1) is clear. |
| LANE_STATUS=0x1f00 | Stop-state bits 0-4 are all clear, including clock-lane stop-state bit 4. Bits 8-12 are all ULPS_ACTIVE_NOT flags, not stop-state bits. |
| LANE_STATUS=0x1f1f | All five stop-state bits and all five ULPS_ACTIVE_NOT flags are set. |
| FIFO low 0x1310 versus 0x1010 | Difference 0x300: command-DMA read/write watermark-reached bits 8 and 9. These are not themselves DMA-underflow indicators. |
| FIFO low 0x1390 versus 0x1010 | Difference 0x380: the two watermark flags plus command-MDP FIFO underflow bit 7. Command-DMA underflow is bit 10, not bit 7. |
| ERR_INT_MASK0 13ff3fe0 written, 13ff3be0 read | XOR difference 0x400 (bit 10). XML declares this register without bitfields, so it does not establish this bit's hardware semantics, writability or whether this readback is normal. Compare downstream at the same phase; do not call it a status bit without evidence. |

Busy/non-stop and idle/stop-state 6.18 runs both time out. Therefore an
in-flight MDP stream is a hypothesis for the busy state, not a complete
explanation of the common transfer failure. Earlier inherited DMA values
ffd00000/8 and trigger readback 1 are not the enhanced run's submitted
1000/4/1 transfer. Preserve phase labels and compare 4.14 before setup,
after DMA setup, trigger event and completion. A trigger readback alone
does not prove a new kick.

The first register-offset audit compared every common `REG_DSI_*` offset in
the 4.14 downstream `dsi.xml.h` with the 6.18 generated `dsi.xml.h`.
The 35 common register offsets all match exactly. In particular:

| Register | 4.14 offset | 6.18 offset | Result |
|---|---:|---:|---|
| CTRL | 0x00000000 | 0x00000000 | Match |
| STATUS0 | 0x00000004 | 0x00000004 | Match |
| CMD_DMA_CTRL | 0x00000038 | 0x00000038 | Match |
| CMD_CFG0 | 0x0000003c | 0x0000003c | Match |
| DMA_BASE | 0x00000044 | 0x00000044 | Match |
| DMA_LEN | 0x00000048 | 0x00000048 | Match |
| TRIG_CTRL | 0x00000080 | 0x00000080 | Match |
| TRIG_DMA | 0x0000008c | 0x0000008c | Match |
| INTR_CTRL | 0x0000010c | 0x0000010c | Match |
| RESET | 0x00000114 | 0x00000114 | Match |

The 6.18 host adds a DMA FIFO control register at 0x0000004c; this is the
register previously verified separately as the corrected downstream
watermark/FIFO offset. The core trigger and DMA kickoff offsets are not
wrong in 6.18. The weak bda705a0d7fd MDP-trigger source change was removed
and will not be reused.

Conclusion: offset correction is not the supported next flash experiment.
The next useful offline work is an ordered DSI register-write log comparing
4.14 and 6.18 from host initialization through the first packet. The
write-only trigger register is now verified only in terms of offset, not
its value semantics or handoff timing.

## Ordered DSI/PHY write and dump logging

The 6.18 display target now has bounded read-only instrumentation:

- DSI0 writes are retained in a 256-entry ring with timestamp, offset and value.
- A full DSI0 0x000-0x1ff dump is generated immediately at the first-kick stage.
- 7nm PHY writes are retained in a 256-entry ring with timestamp, virtual address
  and value.
- The PHY common, PLL and lane blocks are dumped once after 7nm PHY programming.
- The existing initramfs replay forwards matching ring/dump lines over the
  diagnostic ttyGS0/ttyACM path.

No write value or write ordering is changed by the instrumentation.

The 6.18 logging package is host-built and packaged at
`../kernel-out/rmx1931-6.18-diagnostic/8a50d45ca3ee/`.
Boot SHA-256:
`8a50d45ca3eebb0ff659fd3af5ef15d0d2532e1ed88fcca18426cdc226377db0`.
Both ZIP archives and package SHA256SUMS passed the first host verification.

The 4.14 source now has matching host-side write-ring and DSI0 dump hooks
through `DSI_W32`/`DSI_GEN_W32` and the existing first-kick trace. The
instrumented 4.14 image is not yet built: its older cross-build needs an
ARM64 integrated-assembler setup before an image can be produced safely.
This must be resolved and host-validated before another 4.14 handset flash.

### Logging boot result, 8a50d45ca3ee (handset tested, capture inconclusive)

The 6.18 write/dump logging package was installed once with exact boot and
stock DTBO readback. The host observer was started before reboot and saved
its output under `../kernel-out/rmx1931-logging-bda/`.

The observer exposed live ACM replay, but the replay stopped after 60 boot
lines and did not retain DSI stage/write/dump records. It returned no usable
DSI ring or full-dump evidence. No panel lines or grey bands were confirmed
or denied from this capture.

The diagnostic returned to TWRP and the logging boot remained candidate-
only. Pushing the paired restore was required again because TWRP's `/tmp`
is cleared across reboot. Independent readback confirmed stock boot
`b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de` and
stock DTBO `76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`.
Android 14 reached `sys.boot_completed=1` and stock kernel
`4.14.348-openela-perf+` was running after rollback.

This run does not establish a missing write, an incorrect PHY value or a
trigger/encoder ordering fault.

### Logging replay correction

The host observer and initramfs replay are now corrected:

- The observer no longer stops after 60 matching lines.
- It no longer returns because a USB configuration snapshot appeared first.
- It continues reading ttyACM until `TRACE_END` or the bounded 90-second host
  deadline.
- The initramfs replay explicitly filters for `DSI_STAGE`, `DSI DMA timeout`,
  `DSI_WRITE`, `DSI_DUMP`, `DSI_PHY_`, `DSI_PLL_` and `DSI_LANE_`.

This is replay/tooling correction only. No kernel register behavior or
handset partition changed. The corrected observer must be host-tested and,
if a real ttyACM run is available, used before any new logging handset boot.

The corrected replay package is host-verified at
`../kernel-out/rmx1931-6.18-diagnostic/903e5fd80bc5/`.
Boot SHA-256:
`903e5fd80bc57da217b06d5c4404fb340862d8a6775d9e609138d1db8a47a1b6`.
Both ZIPs and every packaged SHA256SUM passed. It has not been flashed.

### Complete 6.18 DSI write/dump capture, 903e5fd80bc5 (handset tested)

The corrected replay package was flashed once and the host observer captured
the complete ring/dump stream. Full capture:
`../kernel-out/rmx1931-logging-corrected/observer-replay.log`.
SHA-256:
`69a38de72f5250abceb46b0b02e952c217f7e780ec54666e30a5909d78d3c9ff`.

The capture established a concrete state difference earlier than the timeout:

- From before host programming onward, 6.18 STATUS0 was `0x00000005`
  (CMD_MODE_ENGINE_BUSY and CMD_MODE_MDP_BUSY; CMD_MODE_DMA_BUSY is clear).
- Before first transfer, STATUS0 remained `0x00000005`.
- The timeout again reported STATUS0 `0x00000005`, INTR_CTRL
  `0x02000702`, TRIG_CTRL `0x80001004`, and lane/clock mismatch state.
- Earlier 6.18 stage traces sometimes showed STATUS0=0; this run is a new
  direct capture and supersedes the hypothesis that STATUS0 is always zero.

The ordered DSI write sequence reached controller setup and first transfer
without a missing core register offset. It wrote:

- DMA control `0x38 = 0x14000000`
- command configuration `0x3c = 0x00000008`
- stream0 `0x54 = 0x04390039`
- stream0 total `0x58 = 0x09600168`
- trigger `0x80 = 0x80001004`
- interrupt mask `0x10c = 0x02000702`
- controller `0x000 = 0x000001f5` immediately before kickoff

The full pre-kick dump retained the following major state:

```text
DSI CTRL=1f5 STATUS0=5 FIFO=88881390 CLK_STATUS=8037c3
TRIG_CTRL=80001004 INTR_CTRL=02000702 CMD_CFG0=00000008
```

This is new evidence, not a successful fix. STATUS0=5 was already present
in the first boot stage in this run, so it does not demonstrate a failed
DMA kickoff by itself. It may be inherited bootloader state or command
engine occupancy. The 4.14 working cold trace was STATUS0=0 before its
first message and at its successful `0x9d/0x01` transfer.

The diagnostic returned to TWRP. The restore pair was re-staged and
installed; stock boot and DTBO hashes matched exactly. Android 14 reached
boot-complete with the stock kernel and touchpanel enumeration.

## Enhanced transfer-write and poll capture, 0c15ee34a77a

The 6.18 logging source now adds transfer-specific evidence:

- Explicit `DSI_KICK` record after DMA base/length setup and before/around the
  software trigger, including DMA control, status, interrupt, lane and FIFO.
- Replays the complete bounded DSI write ring after the transfer trigger.
- Polls STATUS0, INTR_CTRL, lane status and FIFO status every 10 ms during
  the 200 ms DMA wait.
- Extends the full DSI dump from `0x1ff` to `0x2ff`, covering DSC/compression
  offsets written at `0x2a4` and `0x2a8`.

No behavior change, reset, MDP stream change, encoder delay or trigger value
is included.

Package pair:
`../kernel-out/rmx1931-6.18-diagnostic/0c15ee34a77a/`.
Boot SHA-256:
`0c15ee34a77aa01525564bf62fa2ace9cb42f87d89e4f0807023a4dbb8355cc3`.
Both ZIPs and every SHA256SUM passed host verification. It has not been flashed.

XML decoding from the capture:

- LANE_STATUS=0x1f00 means all five stop-state bits 0-4 are clear.
  Bits 8-12 are ULPS_ACTIVE_NOT, not stop-state. Clock-lane stop-state
  is bit 4. The value 0x1f1f reports all five stop-state bits set.
- `FIFO_STATUS` bit 7 is CMD MDP FIFO underflow, bits 8-9 are command-DMA read
  and write watermark reached, and bits 10-31 cover additional FIFOs.
- ERR_INT_MASK0 is at host-relative offset 0x108, not a value of 0x108.
  The 13ff3fe0-to-13ff3be0 readback difference is bit 10. XML provides no
  bitfield definitions for this mask register, so that bit's semantics
  and the reason it does not read back as written remain unverified.
- 6.18 before-kick state retained DMA base `0xffd00000`, DMA length `8`,
  and trigger readback `0x1`; these require 4.14 same-point capture to
  determine whether they are normal.

The 4.14 splash cleanup path only transfers engine-state state and runs splash
resource cleanup; it does not directly prove that the MDP stream is stopped.
Stopping the MDP stream remains a hypothesis, not a finding, and is gated on
a 4.14 write/dump comparison.

### Enhanced 6.18 capture, 0c15ee34a77a (handset tested)

The enhanced package was installed once and captured a complete 6.18 write
ring/dump. Full replay:
`../kernel-out/rmx1931-logging-enhanced/observer.log`.
SHA-256:
`ad9e0eb57bc10e04ff9a206ff332c74652c1652de008cc30303234386d778c35`.

The first transfer's own writes were captured:

- DMA FIFO control `0x4c = 0x00110000`
- DMA base `0x44 = 0x00001000`
- DMA length `0x48 = 0x00000004`
- software DMA trigger `0x8c = 0x00000001`
- controller and interrupt state remained as before

The 6.18 pre-kick/full dump differed from the earlier 4.14 cold snapshot:

- STATUS0 `0x00000000` in this run, lane status `0x00001f1f`
- FIFO_STATUS `0x11111310`
- CLK_STATUS `0x2343`
- TRIG_CTRL `0x80001004`
- DMA base/length readback `0x1000/4`

At timeout:

- STATUS0 remained `0x00000000`
- INTR_CTRL remained `0x02000702`
- lane status remained `0x1f1f`
- FIFO_STATUS `0x11111310`
- TRIG_CTRL `0x80001004`
- DMA_DONE and DMA busy were not latched

The package did not retain `DSI_KICK` or `DSI_POLL` replay because the
initramfs filter omitted those labels. The write/dump and timeout evidence
remain usable. The replay filter was corrected to include both labels, and
follow-up package `e7203c469921` is host-verified but not flashed.

Follow-up pair:
`../kernel-out/rmx1931-6.18-diagnostic/e7203c469921/`.
Boot SHA-256:
`e7203c469921c6a6c88d0ebc2c90d885eafd7d240f8f89f5208f2ff0ab9a58be`.

## Manual commands: install test kernels and restore crDroid boot

These are Linux Bash commands for this workstation and handset, not
commands executed by this documentation update. The prepared test
ZIPs below replace boot only; neither is a full Android ROM installer.
Run one numbered block at a time and inspect its result. A rejected
device-operation request remains rejected until a new test is requested.
Do not paste more than one route selection or both capture blocks.

### 1. Start a dedicated Bash shell and define the exact device/paths

Run the following in a new Bash terminal. The strict shell settings stop
on a failed command; reopen Bash and repeat setup if it exits. Recovery
and restore remain possible even if a host command fails.

```bash
set -euo pipefail
RMX_WORKSPACE=/run/media/rptr/Common/rom_development
RMX_SERIAL=a946c58b
RMX_ORIGINAL_BOOT=b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de
RMX_ORIGINAL_DTBO=76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a
RMX_BACKUP="$RMX_WORKSPACE/kernel-out/rmx1931_reference/preflash-2026-12-14"
RMX_LOG_DIR=$(mktemp -d "$RMX_WORKSPACE/kernel-out/manual-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")

rmx1931_adb() {
    command adb -s "$RMX_SERIAL" "$@"
}

rmx1931_require_recovery() {
    local rmx_attempt
    timeout 180 adb -s "$RMX_SERIAL" wait-for-recovery || return 1
    # TWRP's installer can briefly disconnect ADB after returning success.
    for rmx_attempt in {1..15}; do
        if timeout 5 adb -s "$RMX_SERIAL" shell '
            set -e
            test -n "$(getprop ro.twrp.version)"
            case "$(getprop ro.product.device)" in
                RMX1931L1|RMX1931|samurai) ;;
                *) exit 1 ;;
            esac
            test "$(blockdev --getsize64 /dev/block/bootdevice/by-name/boot)" = 100663296
            test "$(blockdev --getsize64 /dev/block/bootdevice/by-name/dtbo)" = 25165824
        ' >/dev/null 2>&1; then
            return 0
        fi
        sleep 1
    done
    printf 'Expected RMX1931 TWRP not available. Do not write partitions.\n' >&2
    return 1
}

rmx1931_assert_partition_hash() {
    local rmx_partition="$1" rmx_expected="$2" rmx_actual
    case "$rmx_partition" in boot|dtbo) ;; *) return 1 ;; esac
    rmx_actual=$(timeout 15 adb -s "$RMX_SERIAL" shell sha256sum \
        "/dev/block/bootdevice/by-name/$rmx_partition" |
        tr -d '\r' | awk 'NR == 1 {print $1}') || return 1
    if [[ "$rmx_actual" != "$rmx_expected" ]]; then
        printf '%s hash mismatch: expected %s; got %s\n' \
            "$rmx_partition" "$rmx_expected" "$rmx_actual" >&2
        return 1
    fi
    printf '%s SHA-256 verified: %s\n' "$rmx_partition" "$rmx_actual"
}

command adb devices -l
test "$(sha256sum "$RMX_BACKUP/boot.img" | awk '{print $1}')" = "$RMX_ORIGINAL_BOOT"
test "$(sha256sum "$RMX_BACKUP/dtbo.img" | awk '{print $1}')" = "$RMX_ORIGINAL_DTBO"
```

The host backup is the saved working crDroid 14 boot/DTBO pair. It is not
a factory firmware bundle or a backup of system, vendor or personal data.

### 2. Select ONE matching test/restore pair

**Route A — next intended test: initial-state 4.14 reference.**
This starts Android 14 with the instrumented 4.14 kernel. No automatic
recovery timer is present. Use capture block 5A.

```bash
RMX_PAIR="$RMX_WORKSPACE/kernel-out/rmx1931-414-reference/11f7ca7efd66"
RMX_TEST_ZIP=RMX1931-REFERENCE-4.14.zip
RMX_EXPECTED_TEST_BOOT=11f7ca7efd6654b22d8e3dddcc5424dc7d727836b329023be5f74a62b9338ed3
```

**Route B — existing, already tested 6.18 read-only stage diagnostic.**
Use only when a repeat of that trace is intended, not as the next new
experiment. It boots RAM-only diagnostic userspace, not Android, and
requests TWRP 90 seconds after diagnostic init starts. Use block 5B.

```bash
RMX_PAIR="$RMX_WORKSPACE/kernel-out/rmx1931-6.18-diagnostic/3a5b0185470d"
RMX_TEST_ZIP=RMX1931-DIAG-6.18.zip
RMX_EXPECTED_TEST_BOOT=3a5b0185470dfe68fa99051b268d36e8ef57b41ddf36ae5dc40a7f725e65b95e
```

**Route C — combined DSI/MDP time series plus fault replay, tested once
with complete capture and verified rollback.** Select this instead of the standalone
fault-replay package when the new diagnostic boot is requested. Use the
same timed RAM-only capture block 5B and paired restore block 6.

```bash
RMX_PAIR="$RMX_WORKSPACE/kernel-out/rmx1931-6.18-diagnostic/86ac90f35666"
RMX_TEST_ZIP=RMX1931-DIAG-6.18.zip
RMX_EXPECTED_TEST_BOOT=86ac90f3566609773933d0d69ad3b197453a09011013920ee95754a48598eb77
```

**Route D — rate-independent fault accounting and DMA-domain probes.**
Host verified only; not yet flashed. Use only when this new observation
test is requested, with capture block 5B and restore block 6.

```bash
RMX_PAIR="$RMX_WORKSPACE/kernel-out/rmx1931-6.18-diagnostic/f7dfbd46eb0d"
RMX_TEST_ZIP=RMX1931-DIAG-6.18.zip
RMX_EXPECTED_TEST_BOOT=f7dfbd46eb0d6982b51b9cb93f5e291d809926bef45b4315f68c249168481b78
```

Each folder contains a file named RMX1931-RESTORE-4.14.zip, but their
accepted test-image hashes differ. Always use the restore ZIP from the
same RMX_PAIR folder as the test. Do not select a ZIP by filename alone.

### 3. Verify packages and enter TWRP

```bash
(cd "$RMX_PAIR" && sha256sum -c SHA256SUMS)
unzip -t "$RMX_PAIR/$RMX_TEST_ZIP"
unzip -t "$RMX_PAIR/RMX1931-RESTORE-4.14.zip"
rmx1931_adb shell 'getprop ro.product.device; dumpsys battery | grep level'
```

If Android is currently running, enter recovery with:

```bash
rmx1931_adb reboot recovery
```

If already in TWRP, skip that reboot. Then independently verify the
original partition hashes. A mismatch is a stop, not a reason to bypass
the installer's checks.

```bash
rmx1931_require_recovery
rmx1931_adb shell 'getprop ro.twrp.version; df -h /tmp'
rmx1931_assert_partition_hash boot "$RMX_ORIGINAL_BOOT"
rmx1931_assert_partition_hash dtbo "$RMX_ORIGINAL_DTBO"
```

### 4. Install the selected boot-only test and verify readback

Use recovery tmpfs, not encrypted or unavailable /sdcard storage.
Keep the local paired restore and raw backups available.

```bash
rmx1931_adb push "$RMX_PAIR/$RMX_TEST_ZIP" /tmp/rmx1931-test.zip
rmx1931_adb push "$RMX_PAIR/RMX1931-RESTORE-4.14.zip" /tmp/rmx1931-restore.zip
rmx1931_adb shell twrp install /tmp/rmx1931-test.zip
rmx1931_require_recovery
rmx1931_assert_partition_hash boot "$RMX_EXPECTED_TEST_BOOT"
rmx1931_assert_partition_hash dtbo "$RMX_ORIGINAL_DTBO"
```

Do not reboot if installation or either readback check fails. If ADB
disconnects briefly after the installer, repeat the recovery/readback
block after reconnection; do not immediately reinstall or reboot.
Files in /tmp disappear on reboot, so the restore will be pushed again.

### 5A. Boot and capture the 4.14 reference — Route A only

```bash
rmx1931_adb reboot
timeout 120 adb -s "$RMX_SERIAL" wait-for-device
rmx1931_adb shell cat /proc/version > "$RMX_LOG_DIR/4.14-capture.txt" 2>&1
cat "$RMX_LOG_DIR/4.14-capture.txt"
sha256sum "$RMX_LOG_DIR/4.14-capture.txt" | tee "$RMX_LOG_DIR/4.14-capture.sha256"
timeout 150 adb -s "$RMX_SERIAL" shell '
    until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
    getprop sys.boot_completed
    uname -r
    getprop init.svc.bootanim
' | tee "$RMX_LOG_DIR/reference-startup.txt"
rmx1931_adb reboot recovery
rmx1931_require_recovery
```

Look for DSI_COLD records as well as the existing packet records. Missing
records mean capture is incomplete, not that the registers were zero.
If a bounded wait fails, do not repeat the test boot: return through the
known hardware recovery path and restore using block 6. Route A has no
automatic timer and is not protected by Route B's return mechanism.

### 5B. Boot and collect the 6.18 serial trace — Route B, C or D only

Start the observer before reboot so its one-shot retained trace is read.
The installed diagnostic-only uaccess rule permits the active desktop
user to open the ACM node; this is not an ADB diagnostic image.

```bash
python3 -u "$RMX_WORKSPACE/android_kernel_common_android17_6.18/tools/rmx1931/observe.py" \
    > "$RMX_LOG_DIR/6.18-capture.txt" 2>&1 &
RMX_OBSERVER_PID=$!
rmx1931_adb reboot
if ! wait "$RMX_OBSERVER_PID"; then
    printf 'Observer did not complete; retain its output and continue to recovery.\n'
fi
cat "$RMX_LOG_DIR/6.18-capture.txt"
sha256sum "$RMX_LOG_DIR/6.18-capture.txt" | tee "$RMX_LOG_DIR/6.18-capture.sha256"
rmx1931_require_recovery
```

Expect TRACE_END for a complete stage trace. A USB descriptor alone is
not a complete serial capture. Confirm TWRP actually returned; do not
reboot System from TWRP until the original kernel has been restored.
If automatic return fails, use the known hardware recovery path. Do not
use fastboot boot as a fallback: that command was rejected on this phone.

### 6. Collect pstore, restore the paired original boot, and verify

This block also works when starting directly in TWRP after a failed test:
repeat setup block 1 and select the exact installed test's pair in block 2.
Do not run block 3's original-boot preflight when the test is still installed.

```bash
rmx1931_require_recovery
rmx1931_adb shell '
    mount -t pstore -o ro pstore /sys/fs/pstore 2>/dev/null || true
    ls -l /sys/fs/pstore
'
if ! rmx1931_adb pull /sys/fs/pstore "$RMX_LOG_DIR/pstore"; then
    printf 'pstore copy unavailable; record this and continue restoring boot.\n'
fi
rmx1931_adb push "$RMX_PAIR/RMX1931-RESTORE-4.14.zip" /tmp/rmx1931-restore.zip
rmx1931_adb shell twrp install /tmp/rmx1931-restore.zip
rmx1931_require_recovery
rmx1931_assert_partition_hash boot "$RMX_ORIGINAL_BOOT"
rmx1931_assert_partition_hash dtbo "$RMX_ORIGINAL_DTBO"
rmx1931_adb reboot
timeout 150 adb -s "$RMX_SERIAL" wait-for-device shell '
    until [ "$(getprop sys.boot_completed)" = 1 ] &&
          [ "$(getprop init.svc.bootanim)" = stopped ]; do
        sleep 2
    done
    getprop ro.build.version.release
    getprop sys.boot_completed
    uname -r
    getprop init.svc.bootanim
    dumpsys input | grep -i touchpanel
' | tee "$RMX_LOG_DIR/restored-startup.txt"
```

Expected: Android 14, boot-complete 1, kernel 4.14.348-openela-perf+,
boot animation stopped and touchpanel enumerated. If startup fails after
verified partition restore, retain logs and diagnose it; do not assume
that another diagnostic flash will repair Android.

### 7. Emergency raw restore in TWRP — interrupted boot write only

Normally use the paired ZIP. For an interrupted/corrupt boot write that
the paired restore refuses, this writes the pinned saved original boot.
It does not override an unexplained mismatch with a valid different
installation. Re-run setup block 1 first if this is a new terminal.

```bash
rmx1931_require_recovery
test "$(sha256sum "$RMX_BACKUP/boot.img" | awk '{print $1}')" = "$RMX_ORIGINAL_BOOT"
rmx1931_assert_partition_hash dtbo "$RMX_ORIGINAL_DTBO"
rmx1931_adb push "$RMX_BACKUP/boot.img" /tmp/rmx1931-original-boot.img
test "$(rmx1931_adb shell sha256sum /tmp/rmx1931-original-boot.img |
    tr -d '\r' | awk '{print $1}')" = "$RMX_ORIGINAL_BOOT"
rmx1931_adb shell '
    set -e
    dd if=/tmp/rmx1931-original-boot.img of=/dev/block/bootdevice/by-name/boot bs=1048576
    sync
'
rmx1931_assert_partition_hash boot "$RMX_ORIGINAL_BOOT"
rmx1931_assert_partition_hash dtbo "$RMX_ORIGINAL_DTBO"
```

Only after both hashes match, reboot and run the startup-verification
portion of block 6. These boot-only tests never require a DTBO write.
If DTBO has changed, stop this workflow and establish why before restoring
it. Do not wipe data, format partitions or flash recovery/vbmeta as part
of these kernel tests.

### Full Android ROM flashing is a separate, currently unspecified workflow

No verified Android 17 ROM ZIP or matching install procedure is present.
The prepared reference/diagnostic/restore ZIPs above must not be described
as Android 17 ROMs. Full-ROM commands cannot be filled in reliably until
the exact package, provenance, target partitions, firmware requirements,
vendor/module ABI and recovery procedure are audited. Generic wipe,
format, system/vendor or vbmeta commands would invent those requirements.

The saved boot/DTBO pair alone cannot roll back a full ROM installation.
A full-ROM runbook needs the package-specific instructions and suitable
system/vendor/data recovery backups, followed by the separate clean-flash
go-ahead already described in TC-19/TC-20. No full ROM flash was performed
or scheduled by this documentation update.

## Read-only stage trace, 3a5b0185470d (handset tested)

Installed a narrowly matched diagnostic-gadget uaccess rule on the Linux
host. The re-enumerated ttyACM0 ACL grants rptr read/write without root.
The existing ACM stream only carried summaries; added a one-shot,
filtered kernel-log replay for DSI_STAGE and DMA-timeout records, keeping
kernel timestamps. The observer adds host monotonic receipt times and
reads through TRACE_END rather than stopping after five lines.
No touch coordinates or unfiltered kernel logs are transmitted.

Failed IRQ/reset behavior experiments are removed. This build adds only
bounded register reads and trace output to the existing baseline.
Host display checks, recovery-token/timer tests, compilation, checksums,
ZIP integrity and TWRP boot readback passed.

| Kernel time (s) | Stage | INTR_CTRL | STATUS0 | CTRL |
| --- | --- | --- | --- | --- |
| 1.040217 | Before host timing/stream programming | 00000500 | 00000000 | 000001f5 |
| 1.040280 | After stream setup | 00000500 | 00000000 | 000001f5 |
| 1.063786 | After ordinary soft reset | 00000500 | 00000000 | 000001f5 |
| 1.063835 | After controller setup | 02000500 | 00000000 | 000001f1 |
| 1.063867 | Before engine enable | 02000500 | 00000000 | 000001f1 |
| 1.063896 | After engine enable | 02000700 | 00000000 | 000001f5 |
| 1.131631 | Before first transfer | 02000702 | 00000000 | 000001f5 |
| 1.368668 | After encoder enable | 02000700 | 00000000 | 000001f5 |

The first timeout at 1.337109 s also reported STATUS0=0 and no DMA_DONE.
Therefore the current trace does not support the claim of STATUS0=0x5
or a busy MDP engine. First transfer precedes encoder enable in this run.
The inherited CTRL already has controller and command mode enabled.
Stream0 is 04390039 / 09600168 throughout; stream1 is zero. CMD_CFG0
changes from 00100008 to 00000008 during controller setup.

First divergence is already at the earliest safe host snapshot. Do not
blame stream setup or encoder enable for first creating 0x500 in this
trace. It remains possible that earlier clock/power/PHY actions matter.
The older 4.14 trace follows earlier traffic, so no identical cold
comparison has been established. Continuous splash remains a hypothesis,
not a diagnosed cause: downstream dsi_ctrl_host_init skips lane/host/
command-stream programming when splash is active, and the display code
adopts bootloader engine state. Upstream currently initializes afresh.
This is the next source-level comparison, not permission for a new flash.

Raw trace: ../kernel-out/rmx1931-stages-serial.log.
Package pair: ../kernel-out/rmx1931-6.18-diagnostic/3a5b0185470d/.
Timed recovery returned to TWRP; pstore was empty. The initial bounded
host wait expired before recovery enumeration; a fresh device-state
check confirmed TWRP, without another diagnostic boot or forced reset.
Paired restore and independent original boot/DTBO hashes passed.
Android 14 reached boot-complete on 4.14.348-openela-perf+, boot animation
stopped, and dumpsys input enumerated touchpanel. Stopped device tests
after the earliest-stage divergence; no candidate handoff change flashed.

## Downstream soft-reset comparison, 2ec186608f6e (handset tested)

This experiment was already running when read-only tracing was requested.
It temporarily matched downstream SM8150: disable all controller/engine
enables, force dynamic clocks, assert reset for 1 microsecond, restore
clocks and controller. No IRQ-mask experiment. Host checks, package
hashes and TWRP readback passed.

    RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=reset,0,0,0,0,0,11,0,2000702,2000702,500,500 return=90s

The last two fields are interrupt readbacks before and after reset.
0x500 was already present before reset and persisted. First command
still timed out. This reset sequence alone did not fix it; it has been
removed from source. Timed TWRP return succeeded, pstore was empty,
and paired restore plus independent original boot/DTBO hashes passed.
Android boot-complete and stopped boot animation were confirmed on
4.14.348-openela-perf+; a follow-up input-service query listed touchpanel.
Package pair: ../kernel-out/rmx1931-6.18-diagnostic/2ec186608f6e/.

## Command-frame IRQ isolation, ad62f222d19d (handset tested)

Compared the 6.18 register definitions with the downstream interrupt
status and enable functions: 0x700 comprises frame status
bits 8 and 10, plus command-frame enable bit 9. It is not three enables.
The SOFEF03F-M-only kickoff experiment clears enable bit 9 and writes
ones to frame-status bits 8 and 10, following downstream acknowledgement
semantics. DMA/error enables and the panel/clock/trigger sequence remain
unchanged. USB appends the pre-trigger interrupt readback.

Build/display checks, ZIP integrity and checksums passed. TWRP boot
readback matched ad62f222d19d2778004a36ffdd7663807a5cebb2dfec5674d065817e41c5c1bd.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=mask,0,0,0,0,0,11,0,2000502,2000502 return=90s
```

The enable cleared, but status bits 0x500 persisted before and after
kickoff. Thus the register did NOT reach the working 4.14 value
0x02000002, and this does not rule out the underlying frame-engine state.
No MDSS/DSI IRQ entries or DMA completion were observed. Disabling the
command-frame IRQ alone did not fix the transfer. Next compare the
controller initialization/reset and command-stream setup that produces
the persistent status, rather than interpreting those bits as enables.

Timed recovery succeeded and pstore was empty. Paired restore and
independent readback matched both original boot/DTBO hashes.
Android reported boot-complete on 4.14.348-openela-perf+, boot animation
stopped, and dumpsys input enumerated touchpanel.
Package pair: ../kernel-out/rmx1931-6.18-diagnostic/ad62f222d19d/.

## MDSS parent IRQ diagnostic, 197f874271d7 (handset tested)

The RMX1931-only trace brackets the DSI command with MDSS IRQ counters
and raw parent pending snapshots. On timeout USB reports
`dma=parent,<entries>,<dsi-seen>,<dispatched>,<pending-before>,<pending-after>,<enabled-mask>,<child-entries>,<dsi-intr>`.
The first three fields and child entries are decimal counts; masks are
hex. The DSI0 child is bit 4 on this board. Check the enabled mask before
interpreting an all-zero parent record. A successful domain dispatch is
not by itself proof that the DSI handler ran; compare child entries.
Panel commands, clocks and trigger settings are unchanged.

Pair: `../kernel-out/rmx1931-6.18-diagnostic/197f874271d7/`.
Boot SHA-256:
`197f874271d72df13df646038d0a5b3d7eff714ea917053664836330e3f1c5da`.
Host display tests, ZIP integrity, and all package checksums passed.
TWRP readback matched. USB reported:

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=parent,0,0,0,0,0,11,0,2000702 return=90s
```

DSI0 was enabled (0x11 includes bit 4), but neither pending snapshot
showed it and neither handler ran. DMA_DONE bit 0 was clear at timeout.
No evidence of a dropped domain dispatch. Next compare the extra 0x700
interrupt bits against working 4.14 before kickoff; distinguish status
from enables before changing masks. Timed TWRP return succeeded, pstore
was empty, and paired restore matched both original hashes. Android 14
boot completed on 4.14.348-openela-perf+; dumpsys input listed touchpanel.

## 6.18 pre-trigger and IRQ capture, cdac16a3bb7e

The diagnostic sampled the controller after DMA address and length were
programmed but before the software trigger. It counted DSI IRQ handler
entries and retained their raw interrupt bits before acknowledgment.
Display host tests, ZIP integrity, hashes and TWRP readback passed.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=pre,1f5,2000702,0,1f1f,23f,2343,0,0 return=90s
```

The pre-trigger fields are CTRL, INTR_CTRL, STATUS0, LANE_STATUS,
CLK_CTRL, CLK_STATUS, IRQ entry count, and OR of IRQ status. All of the
sampled non-interrupt values matched the working 4.14 `0x9d` pre-kick
record. INTR_CTRL was `0x02000702` on 6.18 versus `0x02000002` on 4.14.
No DSI handler entry was seen during the 6.18 transfer window. This does
not distinguish missing hardware completion from an interrupt that was
never delivered. Check the preexisting command-MDP interrupt bits and
the MDSS parent IRQ path before another display boot.
Automatic TWRP return and paired restore passed, with no visible pstore
entries. Both original hashes matched; crDroid Android 14 reached
boot-complete with the stock kernel and all three touch devices.

## Matched downstream trigger settings, 5a5db12bd842

The diagnostic used software MDP and DMA triggers with frame gating clear
for SOFEF03F-M command mode, reproducing the working 4.14 trigger register.
Host display checks, package verification and TWRP readback passed.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=0,2000702,5,1f00,88881390,8037c3,0,80000044,1,4,4,19200000 return=90s
```

Matching `TRIG_CTRL` was not sufficient to complete `0x9d`. At timeout
the command engine and command MDP still reported busy and DMA-done was
not latched. The temporary trigger change was removed from source. A
useful next comparison is the 6.18 controller state immediately before
kickoff and IRQ status at handler entry, against the retained 4.14 trace;
the current timeout snapshot alone cannot show when the states diverge.
Automatic TWRP return and the paired restore succeeded. Both stock hashes
matched; crDroid Android 14 reached boot-complete with the original kernel
and all three touch devices. No pstore records were visible.

## Working 4.14 panel initialization captured

An instrumented 4.14 boot retained the first eight non-deferred DSI
writes in RAM and exposed them through the existing shell-readable
`/proc/version` node. The first six were splash/brightness and
panel-off traffic; the final two captured the same initialization
commands that the 6.18 diagnostic attempts. Both completed with a
positive wait result. Diagnostic boot SHA-256:
`e126bffe523d3aac5fe7ad577de2f10035a5076c9607b21a798f2f97f5f3dedf`.

```text
DSI 6 before-kick type=15 data=9d,01 n=2 lp=1 wait=0 ctrl=1f5 intr=2000002 status=0 lane=1f1f fifo=11111010 clkctrl=23f clk=2343 timeout=0 phy=88888 trig=80000044 len=0
DSI 6 after-wait type=15 data=9d,01 n=2 lp=1 wait=20 ctrl=1f5 intr=2000000 status=0 lane=1f1f fifo=11111010 clkctrl=23f clk=2343 timeout=0 phy=88888 trig=80000044 len=4
DSI 7 before-kick type=39 data=9e,11 n=129 lp=1 wait=0 ctrl=1f5 intr=2000002 status=0 lane=1f1f fifo=11111010 clkctrl=23f clk=2343 timeout=0 phy=88888 trig=80000044 len=4
DSI 7 after-wait type=39 data=9e,11 n=129 lp=1 wait=20 ctrl=1f5 intr=2000000 status=0 lane=1f1f fifo=11111010 clkctrl=23f clk=2343 timeout=0 phy=88888 trig=80000044 len=88
```

Working 4.14 used `TRIG_CTRL=0x80000044`: MDP trigger field 4 (software),
DMA trigger field 4 (software), frame-gate bit clear. The failing 6.18
used `0x80001004`; the earlier isolated frame-gate-off experiment still
used `0x80000004`, with MDP trigger field zero. This makes the MDP trigger
selection a concrete next comparison, not yet a proven cause. The
reference was obtained after earlier working panel traffic, not from an
identical cold controller state.
After the reference test, TWRP restored only the original boot image;
boot and DTBO hashes both matched. The original Dec 13 crDroid Android
14 build reached boot-complete with all three touch devices.

**Rollback baseline: crDroid Android 14.** The initial host-only instruction was to prepare a
source-only 4.14 trace of the exact `0x9d 0x01` LP transfer and compile-check
it on the host. Treat any instrumented image as untested on hardware.

The HyperTeam 4.14 reference source now logs controller, PHY/lane,
interrupt, FIFO, clock, trigger and DMA length registers immediately
before kickoff and after the completion wait for the LP DCS short write
`0x9d 0x01`. The trace only reads registers; the normal transfer and
error recovery are unchanged. The modified object compiled using the
saved Clang 17 invocation from the matching running-config build.
The initial source-only pass did not build or install a boot image.

For the subsequent authorized boot check, the full instrumented 4.14
kernel built successfully. A temporary image preserved the original
ramdisk and appended board DTB. SHA-256:
`fbcafea2bf574db672f3e30e82a432bd14d452dc24162091df65452ae66f126b`.
TWRP verified the original boot and DTBO before entering Fastboot.
Fastboot downloaded the image into RAM but rejected the `boot` command
with `unknown command`. No partitions were flashed and the trace itself
has not been collected on hardware.
Normal reboot returned to the installed crDroid Android 14 kernel (original
Dec 13 build stamp), with `sys.boot_completed=1` and all three touch devices.

### Authorized 4.14 reference boot

A later one-boot test added tracefs output alongside printk and rebuilt
the 4.14 reference kernel. Boot image SHA-256:
`7a4574acb7e672d5d8912f5c1914e1455e4fe6846b00615029dfb554767c5b2b`.
Only boot was written, after checking the original boot and DTBO hashes
in TWRP. Both diagnostic boot and unchanged DTBO passed readback. The
instrumented Dec 18 build reached boot-complete with SurfaceFlinger running.
No matching `0x9d` trace was visible via tracefs or kernel logcat; screen-wake
tracing showed DSI IRQ entries but no packet trace. TWRP pstore was empty.
This does not distinguish lost logs, a different active panel command
sequence, or an overly narrow match. Before reflashing, make the trace
record the first actual DSI writes and retain them in a retrievable buffer.

The original boot image was restored in TWRP; both original partition
hashes matched. The Dec 13 crDroid build again reached boot-complete and
registered all three touch devices. No Android 17 ROM was flashed.

## Working 4.14 display reference: screen-wake IRQ trace

On the running crDroid Android 14 user build (`4.14.348-openela-perf+`),
an eight-second `atrace irq` capture spanning screen sleep/wake recorded
84 entries for `dsi_ctrl` (IRQ 553) and six for `display_rsc`.
The first captured DSI entry was at boot uptime 128.348485 s. This proves
the DSI IRQ handler runs during a working stock wake, but IRQ entry events
do not report the controller status bits or identify the `0x9d` transfer.
Tracing and the IRQ event toggles were confirmed off afterward; no
partitions were changed.

The exact first-packet register trace is still missing: shell access was
denied for the SDE event controls and dmesg, DRM debugfs was unavailable
and the running configuration disables function tracing. A purpose-built
4.14 reference kernel with bounded register snapshots around the first
write is the next way to obtain it without treating a wake IRQ as DMA
completion. The downstream transfer code already distinguishes an IRQ
timeout with DMA-done latched from one without; 6.18 snapshots so far show
no latched DMA-done at timeout, so copying the downstream fallback alone
would not explain those captures.

## Controller-enable clock bracketing, 6c06acae7a80 (handset tested)

The diagnostic temporarily applied the downstream dynamic clock force-on
mask around DSI controller enable, with write barriers and restoration of
the normal clock mask. Host display tests and package verification passed.
TWRP verified stock preflight and diagnostic boot with unchanged DTBO.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=0,2000702,0,1f1f,11111310,2343,0,80001004,1,4,4,19200000 return=90s
```

The tester saw a roughly 1 mm garbled line for a split second, then a black
screen. The first LP command still timed out. The temporary clock change
was removed from source. Rather than repeating clock toggles, obtain a
working 4.14 reference trace around the same first transfer (controller,
PHY, interrupt and command register state), if accessible, and compare it
with 6.18 before choosing another flash experiment.
Automatic TWRP return and the paired restore succeeded. No pstore records
were visible and ACM access was denied. Both stock hashes matched after
rollback; crDroid Android 14 reached boot-complete on
`4.14.348-openela-perf+` with all three stock touch input devices.

## Non-continuous clock lane, 60fec397645c (handset tested)

The stock SOFEF03F-M profile does not request forced HS clocking. This
diagnostic set `MIPI_DSI_CLOCK_NON_CONTINUOUS` so the 6.18 host does not
force the clock lane to HS at controller enable. The 19.2 MHz escape clock,
panel commands and brightness were unchanged. Host display tests and
packages passed; TWRP verified stock preflight and diagnostic readback
with DTBO unchanged.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=0,2000702,5,1f00,88881390,8037c3,0,80001004,1,4,4,19200000 return=90s
```

The first LP command still timed out. No independent visual result was
reported for this run. The downstream PHY wake-up hook in this tree is a
no-op, but downstream brackets controller enable with a dynamic clock
force-on mask and barriers. Compare the exact clock-control bits and
bring-up ordering rather than repeating the continuous-clock test.
Automatic TWRP return and the paired restore succeeded. Pstore was empty
and live ACM access was denied. Both original hashes matched, and crDroid
Android 14 reached boot-complete with its stock kernel and touch devices.

## LP escape-clock check, 730977e58ce2 (handset tested)

The stock panel settings specify low-power initialization; the 4.14 panel
driver requests a 19.2 MHz escape clock. This diagnostic explicitly set that
rate in the embedded display tree without changing the stock DTBO partition
or the panel command sequence. Host display checks, ZIPs and package hashes
passed, as did stock preflight and diagnostic partition readback.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=0,2000702,0,1f1f,99991390,2343,0,80001004,1,4,4,19200000 return=90s
```

The final field confirms 19.2 MHz at timeout; the first command still
failed. Clock-rate readback does not prove an LP transition occurred.
Compare downstream PHY wake-up and command-engine sequencing before
another hardware run. The brief line seen on earlier runs could be a
splash handoff artifact; it has not been causally linked to the timeout.
TWRP returned automatically, pstore had no visible records and live ACM
access was denied. The paired restore succeeded; both original hashes
matched on readback, and crDroid Android 14 booted on `4.14.348-openela-perf+`
with all three stock touch input devices registered.

## Internal FIFO isolation test, 5b873e774dc0 (handset tested)

This diagnostic routed only the RMX1931 LP short write `0x9d 0x01` through
the controller's internal FIFO, bypassing the external command-buffer
fetch. The comparison also corrected the DMA FIFO control offset: the
downstream raw `0x50` register is `0x4c` relative to the 6G host base
already shifted by four bytes. Build, panel checks and package hashes
passed. TWRP verified stock preflight and diagnostic boot with unchanged DTBO.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=0,2000702,0,1f1f,11111310,2343,0,80001004,2,4,4 return=90s
```

The `2` in the address-check field marks the FIFO route. The first packet
still timed out and the tester saw neither the line nor the grey bands.
An external command-buffer fetch problem is less likely to explain the
timeout by itself. The FIFO experiment was removed from source; the
register-offset correction was retained. Next compare the shared LP link,
PHY and trigger/IRQ sequence. This test did not verify whether the packet
reached the panel.
Automatic TWRP return and the paired restore succeeded. No pstore entries
were visible; live ACM access was denied. Both stock hashes matched after
rollback, and crDroid Android 14 booted on `4.14.348-openela-perf+` with
all three stock touch devices registered.

## Transfer clock and DMA readback, ea615580701b (handset tested)

Transfer preparation now checks runtime PM, link-clock rate setting and
link-clock enable before triggering DMA. Timeout tracing includes whether
the programmed DMA address matched and the observed/expected lengths.
Host display tests and package hashes passed; TWRP verified the stock
preflight and diagnostic boot with unchanged DTBO.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=0,2000702,5,1f00,1310,8037c3,0,80001004,1,4,4 return=90s
```

The tester saw neither a garbled line nor grey bands. The first short
DCS packet still timed out. PM and link-clock APIs returned success,
the DMA address matched and length readback was 4 bytes as expected for
the short command header. Frame gating was back at its original setting.
The trace verifies register programming, not that DMA fetched the buffer
or that the PHY transmitted the packet. Next compare DMA buffer mapping,
interconnect votes and software-trigger behavior against the working
downstream path. Do not infer display improvement from the absent line.
TWRP returned automatically and no pstore entries were visible. Live ACM
access remained denied. Both stock hashes matched after the paired restore,
and crDroid Android 14 reached boot-complete with the stock kernel and
touch devices.

## Command-mode frame-gating test, 432388e14ca8 (handset tested)

Temporarily cleared `BLOCK_DMA_WITHIN_FRAME` during RMX1931 command-mode
transfers. Host display checks, ZIP integrity and package hashes passed.
TWRP verified stock preflight and the exact diagnostic boot, with DTBO
unchanged. USB captured:

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=0,2000702,0,1f1f,99991390,2343,0,80000004 return=90s
```

The last field is `TRIG_CTRL`: `0x80000004` confirms bit 12 was clear at
timeout. The first panel packet still timed out, so bypassing this gate
was not sufficient. The tester saw a roughly 2 mm garbled line after the
Realme logo, about half green, visible for a split second. No grey-band
pass was observed. The temporary bypass was removed from source after
the test; trigger-register tracing was retained.
The timer returned to TWRP, no pstore records were visible, and host ACM
access was denied. The paired restore verified its write; both original
partition hashes matched on readback. crDroid Android 14 booted on
`4.14.348-openela-perf+` with all three stock touch input devices.

Next, verify DMA setup readback and the LP transfer path, including the
clock-enable return values currently ignored by transfer preparation.
Do not repeat the frame-gating test or change brightness to diagnose the
first-packet timeout.

## Downstream DMA kickoff comparison, 457809a70c8d (handset tested)

The 4.14 embedded command path disables the DMA FIFO read/write watermarks
and orders address/length writes before the software trigger. This diagnostic
matched those details (watermark quirk scoped to RMX1931). No panel packets,
brightness or timing changed. Host display checks and package hashes passed;
TWRP verified stock preflight and diagnostic boot with unchanged DTBO.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=0,2000702,5,1f00,1310,8037c3,0 return=90s
```

The tester again saw a garbled line after the Realme splash. The first
packet still timed out. Unlike the previous idle snapshot, controller
status `0x5` reports command engine and command MDP busy, but not DMA
busy; lane status shows no stop-state bits set and all lanes not in ULPS.
DMA-done was still enabled but not latched. This is a state difference,
not proof that the FIFO change fixed transfer or that any packet reached
the panel. Compare command-MDP activity and DMA-in-frame gating with the
downstream pre-panel kickoff before another packet or brightness test.
Automatic recovery returned to TWRP; pstore was empty and host ACM access
was denied. The paired restore succeeded and independent readback verified
both original partition hashes. crDroid Android 14 reached boot-complete on
`4.14.348-openela-perf+` with all three stock touch input devices registered.

Current priority: resolve the first DSI initialization transfer before
retesting brightness or integrating crDroid Android 17. Keep the verified
crDroid Android 14 boot as rollback. For the next diagnostic, compare
software trigger, DMA address/length, controller enable and LP link clocks
with the 4.14 implementation; distinguish an unstarted transfer from
one whose completion was cleared before the timeout snapshot.

## Display DMA timeout capture, f3df0f3ba8c7 (handset tested)

Boot SHA-256:
`f3df0f3ba8c7c65520cb692bb190512d52ce923d25feec4a698980f9a634ce62`.
Host checks and both ZIPs passed. TWRP verified stock hashes before install
and the exact diagnostic boot with unchanged DTBO afterward.

```text
RMX1931 ufs=bound p=light:pkt0-9d:-110 dma=0,2000702,0,1f1f,99991390,2343,0 return=90s
```

DMA fields: done bit, interrupt, controller status, lane status, FIFO,
clock status, hardware timeout status. At the software timeout, DMA-done
was enabled but not latched; the controller did not report busy and all
lanes reported stop state and not in ULPS. The hardware timeout register
was zero. This snapshot does not establish whether DMA ever started or
whether its status was cleared before sampling. Compare the trigger,
controller-enable and link-clock setup with the working 4.14 path before
changing panel packets or brightness.

Live ACM permission was denied. TWRP returned automatically; no pstore
entries were visible. The paired restore ZIP installed, both original
partition hashes matched, and crDroid Android 14 reached
`sys.boot_completed=1` with the original kernel and all three touch devices.

## Display preparation trace, 75f9790c0184 (host verified)

The next boot-only display diagnostic identifies DSC, VDDIO, LAB, VCI,
mode GPIO, reset and init-packet preparation failures. The existing packet
index is retained when available. No timings, panel commands or brightness
levels changed. The device should show four grey bands at 60 Hz; observe
whether they appear and whether they persist for 60 seconds. Capture USB
panel status, then restore the paired crDroid Android 14 boot image.

Pair: `../kernel-out/rmx1931-6.18-diagnostic/75f9790c0184/`.
Boot SHA-256:
`75f9790c0184c4c5a7a09a0b65f4559ac63d2c41e070066f3cc92cb7aa485a9d`.
Display kernel build, DSC/packet checks, framebuffer pattern tests, ZIP
integrity and package checksums passed.

Handset result: the tester saw a roughly 0.5 mm garbled line on the Realme
boot logo, followed by a black screen; no four-band pattern was observed.
USB captured `p=light:pkt0-9d:-110`: the first panel initialization
packet, DCS `0x9d 0x01`, timed out before display-on or brightness.
The host waits for command DMA completion; this result does not distinguish
a stalled transfer from an unobserved completion IRQ. Capture DSI interrupt
and lane/controller state at that timeout before changing panel commands.
Live ACM could not be opened and no pstore entries were visible in TWRP.

Stock preflight and diagnostic readback hashes matched; DTBO stayed stock.
The timer returned to TWRP, the paired restore installed successfully, and
independent readback matched both original partition hashes. crDroid Android
14 reached `sys.boot_completed=1` on `4.14.348-openela-perf+` with the
three stock touch input devices registered.

## crDroid as an Android 17 source-port target

The [crDroid platform](https://github.com/crdroidandroid/android/tree/17.0)
has a `17.0` branch. The upstream [samurai device
tree](https://github.com/crdroidandroid/android_device_realme_samurai/tree/9bd93cb6c939de843ffeb9525ca3710aee905e7b)
advertised only `14.0` when checked; the [samurai release
directory](https://sourceforge.net/projects/crdroid/files/samurai/) lists
only the Android 14 release series. Target Android 17 as a source port,
not as an existing samurai ZIP or another device's build.

The Android 14 BoardConfig is a concrete starting point: it builds
`Image.gz-dtb` from `kernel/realme/sm8150`, uses separate DTBO and 4096-byte
boot pages, and declares 96 MiB boot, 24 MiB DTBO and separate System and
Vendor image sizes. It includes a proprietary vendor BoardConfig. Preserve
the handset's proven boot layout while auditing which build assumptions,
vendor blobs, init rules, HALs, and kernel interfaces need adaptation for
17.0 and 6.18. In particular, don't reuse 4.14 kernel modules with 6.18.
Kernel scanout can still be tested independently of the ROM target.

## Android 17 offline audit and display checkpoint (2026-12-18)

The `v2.1.17` PixelOS candidate named below is not in the workspace, and
the exact upstream release could not be authenticated from that version
label. Treat its previously noted kernel/version and install instructions
as unverified until the actual release and ZIPs are available. Do not
substitute a similarly named GSI or another device's PixelOS build.

Read-only baseline from the running handset:

- `RMX1931L1`, Android 14, vendor SDK 34, `4.14.348-openela-perf+`.
- No boot slot suffix; physical `boot`, `dtbo`, `system` and `vendor`
  by-name entries. No `vendor_boot` or `super` by-name entries were
  visible. A ZIP named VendorBoot is not proof of its actual write target.
- Current vendor declares Qualcomm HIDL Composer 2.4 and display config
  2.0, and ships QTI mapper and allocator components. Stock Android exposes
  DRM card and render nodes. Matching node names alone does not establish
  Qualcomm graphics ioctl or userspace compatibility with the 6.18 stack.

With the exact ZIPs, audit checksums, installer targets, device/firmware
assertions, boot image format, kernel release, module vermagic/load lists
and vendor graphics declarations before any integration attempt. No handset
partitions were changed during this audit.

Display can advance independently of the ROM audit. The next useful kernel
display test is sustained output with stage evidence: distinguish DSC,
supplies/reset, initialization packets and a later unprepare. The earlier
`light:ready:-11` occurred before either display-on or brightness was
transmitted, so repeating brightness tuning cannot diagnose that result.
Only after stable kernel scanout is shown does Android UI bring-up test
the Composer/allocator/mapper path. Neither milestone has a verified ETA.

## Read-only vendor filesystem, 6af671b92a5d (2026-12-18)

**Pass.** Android 14 identified the physical `vendor` partition as ext4
and supplied a reference SHA-256 for its 14,559-byte VINTF manifest.
The 6.18 initramfs located `PARTNAME=vendor` on the SM8150 UFS host,
mounted it with `ro,noload,nodev,nosuid,noexec` (no journal replay),
hashed `etc/vintf/manifest.xml`, and successfully unmounted it. SHA-256
matched the Android 14 reference:
`0e77da0155620ddd225a3cb84bf58a2896388c89310c8decbf794bc85537450d`.
No userdata was accessed by the probe.

```text
RMX1931 stage=init-complete t=24.67 acm=waiting ufs=bound d=6 io=pass return=90s
```

Pair: `../kernel-out/rmx1931-6.18-diagnostic/6af671b92a5d/`.
Boot SHA-256:
`6af671b92a5da3b81e749cf028f5b14cb4cf37d71a25e2418f66669ed48d2fd0`.
Stock boot and DTBO matched preflight; diagnostic boot and unchanged DTBO
matched independent post-install readback. Both ZIPs and payload hashes
passed host checks. Live serial access remained denied.
The timer returned to TWRP and no pstore entries were visible. The paired
restore ZIP verified its write, both stock hashes matched on readback,
and Android 14 reached `sys.boot_completed=1` on `4.14.348-openela-perf+`
with all three stock touch input devices registered.

This verifies a read-only ext4 mount and file read on the existing vendor
partition. It does not validate Android 17 userspace, AVB/dm-verity, vendor
HALs, or module ABI. The next integration step is an offline audit of the
exact Android 17 ROM and its kernel/vendor dependencies, not a ROM flash.

## Full-partition UFS read, 87d728d3a3c2 (2026-12-18)

**Pass.** The Linux 6.18 initramfs identified the stock DTBO partition on
the SM8150 UFS host, verified its size (49,152 sectors, 24 MiB), and hashed
the entire block device. SHA-256 matched the saved stock image:
`76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`.
The checksum command used a 12-second timeout. No UFS mounts or writes
were performed by the probe.

```text
RMX1931 stage=init-complete t=24.70 acm=waiting ufs=bound d=6 io=pass return=90s
```

The USB timestamp is boot uptime at enumeration, not read latency. Live
ACM access remained denied. This verifies a 24 MiB sequential read, not
write behavior, random I/O, or Android filesystem compatibility. A useful
next storage test is read-only filesystem access to a verified stock
non-userdata partition, not another DTBO checksum.

Pair: `../kernel-out/rmx1931-6.18-diagnostic/87d728d3a3c2/`.
Boot SHA-256:
`87d728d3a3c22f6c15b516c489a4dcaf31082a8eac35c6c07506306cc15b5bb6`.
Both ZIPs and packaged hashes passed host verification. In TWRP both stock
hashes passed preflight, and diagnostic boot and unchanged DTBO passed
post-install readback.
The recovery timer returned to TWRP, with no pstore entries visible. The
paired restore ZIP verified its write and both original partition hashes
matched independently. Android 14 reached `sys.boot_completed=1` on
`4.14.348-openela-perf+` with all three stock touch devices registered.

## TC-05: bounded UFS read, f54e4049a05e (2026-12-18)

**Pass.** With no touch or display interaction, Linux 6.18 initramfs read
exactly 4096 bytes from offset zero of the `dtbo` partition on the SM8150
UFS host. The probe matched the saved stock sample's SHA-256:
`ccc3926c4ccdeb9aa5b2ddce07d7503c7c231bf6a2a9772127d8c239f1676cc3`.
The test made no UFS writes and did not mount any filesystem from UFS.

```text
RMX1931 stage=init-complete t=24.70 acm=waiting ufs=bound d=6 io=pass return=90s
```

Pair: `../kernel-out/rmx1931-6.18-diagnostic/f54e4049a05e/`.
Boot SHA-256:
`f54e4049a05e7c9a19100e78d56b863501107dcff0a037c4c98dad5fe332eb86`.
Stock boot and DTBO passed preflight hashes; diagnostic boot and unchanged
DTBO passed preboot readback. Live ACM access remained denied. TWRP returned
automatically and no pstore entries were visible. The paired restore ZIP
verified its write, and both stock hashes matched independent readback.
Android 14 reached `sys.boot_completed=1` on `4.14.348-openela-perf+`,
with all three stock touch input devices registered.

This proves one bounded read, not sustained I/O or Android filesystem
compatibility. Do not repeat the same read as a substitute for either.

## USB snapshot correction, 1528b60006b2 (host verified)

The `0e38b5a93ce8` run reached init, but its descriptor fell back to
the legacy touch-only format. The replacement keeps stage, boot uptime,
ACM setup state and the recovery marker in the descriptor. Normal counter
sizes also fit the touch counters, pstore state and disk count. The host
observer accepts both formats. ACM setup state is not proof of host access.
No kernel, DTB or display packet changed relative to the previous package.

Pair: `../kernel-out/rmx1931-6.18-diagnostic/1528b60006b2/`.
Diagnostic boot SHA-256:
`1528b60006b22b7600fceea223213c94e52bb226e1a0ff528aa8217fdfa0e782`.
Host touch/recovery tests and package verification passed. The supervised
touch run also passed:

```text
RMX1931 stage=init-complete t=24.73 acm=waiting c=seen e=none n=246 m=3 r=54 ps=empty d=6 return=90s
```

This confirms live contact, at least two simultaneous contacts, and slot
releases. It does not verify coordinate accuracy or suspend/resume. Six UFS
disks enumerated; no storage read was tested. Host ACM access was denied and
no pstore records were visible in TWRP after automatic return.

Stock boot and DTBO hashes matched before install and after rollback; the
diagnostic hash matched before the test boot and DTBO stayed stock. The
paired restore ZIP was re-staged under TWRP `/tmp` after recovery returned.
Android 14 reached `sys.boot_completed=1` on `4.14.348-openela-perf+`;
`touchpanel`, `touchpanel_kpd` and `touchpanel_ps` registered.

TC-05 was subsequently run and passed (see above). No repeat touch run is
needed for the same aggregate checks.

## Observability diagnostic package, 0e38b5a93ce8 (built 2026-12-18)

The next diagnostic keeps the known-good storage, touch and recovery paths and
adds only boot-failure observability. The RMX1931 platform fragment now makes
the Qualcomm GENI serial console, earlycon, printk, kallsyms and unrestricted
dmesg configuration explicit. The board DT enables `stdout-path` instead of
deleting it. The initramfs mounts pstore when available and reports a
timestamped boot stage, serial state and pstore state in both live status and
the compact USB snapshot. No display packet or panel behavior was changed.

Host validation passed:

- Touch parser: identity, status, I2C, frame/release counters and recovery.
- Recovery helper: fixed token, invalid input rejection and timer request.
- Both diagnostic and restore ZIP archives passed `unzip -t`.
- `SHA256SUMS` passed for every packaged payload.

Package directory: `../kernel-out/rmx1931-6.18-diagnostic/0e38b5a93ce8/`.

- Diagnostic boot SHA-256:
  `0e38b5a93ce8d19d842048c3c45bac22c2188c6925f68cdefa05eb8bdf4dfb45`
- Diagnostic ZIP SHA-256:
  `ef8ca7c28140145f914b0390bcfe2e87b3fe82be6dfc0d5b6c81e5a6cdfd20d2`
- Restore ZIP SHA-256:
  `5d706fa7c093ad4e7ffc896e66fabaacc83a7051b6566a26ec8774cca12cb675`

The phone was confirmed in TWRP before this package was prepared. The next
hardware action is TC-01: verify the current boot and DTBO hashes against the
saved stock values, then install only this exact diagnostic ZIP. Boot with no
touch or display interaction and capture the first stage/serial/pstore/USB
result. Restore with the paired ZIP and verify Android 14 before any further
diagnostic or Android 17 work.

### Supervised no-interaction result

TC-01 and TC-02 passed. Before install, TWRP read the saved stock boot and
DTBO hashes. The diagnostic boot readback matched
`0e38b5a93ce8d19d842048c3c45bac22c2188c6925f68cdefa05eb8bdf4dfb45` and DTBO
remained stock. The phone reached USB diagnostic init with:

```text
RMX1931 ufs=bound sensor=bound touch=present c=unseen e=none n=0 m=0 r=0 return=90s
```

Serial enumeration reached `/dev/ttyACM0`, but host read access was denied, so
the serial result is unavailable. The fixed-token early recovery request was
also denied for the same device permission; the built-in 90-second timer
returned the phone to TWRP. The paired restore ZIP was installed from TWRP's
unencrypted `/tmp`, and the original boot and DTBO hashes matched exactly.
Android 14 then reached `sys.boot_completed=1`, reported
`4.14.348-openela-perf+`, and exposed `touchpanel`, `touchpanel_ps`, and
`touchpanel_kpd`.

This run did not test touch contacts or display behavior by design. Next step:
one supervised touch-only run using the same package, requiring
`c=seen`, `n>0`, `m>=2`, and `r>0`; do not add display changes to that run.

## Brightness tracing, ab240a756ce6 (tested 2026-12-17)

Tester reported no grey bands. Snapshot:
`RMX1931 ufs=bound sensor=bound touch=present c=seen e=none n=185 m=2 r=42 p=light:ready:-11 return=90s`.
The readiness check rejected level 128 with EAGAIN before either display-on
or brightness transfer. Investigate prepare failure or subsequent unprepare;
this result does not demonstrate a failed 0x51 transfer.
Follow-up reboot lighting test: brief grey lines appeared during the reboot,
but subsequent testing showed no grey lines. The panel lighting was also
fixed.
Automatic return to TWRP succeeded. Pstore was empty and live serial access
was denied. The paired recovery restore did not change the diagnostic boot
partition, so the original boot image was restored directly by Fastboot.
Boot image `b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`
was written successfully; DTBO remained stock. Android reached
`sys.boot_completed=1` on `4.14.348-openela-perf+`.

Pair: `../kernel-out/rmx1931-6.18-diagnostic/ab240a756ce6/`. Both drivers
encode level 128 as 51 00 80. No command or timing changes. Capture
`p=light:<stage>:<errno>` (ready, 29 display-on, 51 brightness) or
`light:unknown` if no matching kernel message. The previous light status
alone does not establish which command failed. Host tests, full display build,
package checksums, both boot payload hashes and embedded timer checked.

## Recovery/display diagnostic revision, 60014fa00dcf (2026-12-17)

Supervised run completed with the paired files under
`../kernel-out/rmx1931-6.18-diagnostic/60014fa00dcf/`.

- The recovery helper calls `sync()` before Linux `RESTART2("recovery")`.
- The timer retries the recovery-target request every 3 seconds if the
  restart path returns. `CONFIG_REBOOT_MODE=y` is explicit and the embedded
  PM8150 PON node retains `mode-recovery=1`.
- The display diagnostic keeps the four-band pattern and brightness 128/1023
  active for 60 seconds instead of intentionally dimming to zero. Live status
  includes framebuffer name, size, bits, stride and brightness; the compact
  USB snapshot retains panel state and the `return=90s` marker.
- Host touch, recovery, display-pattern, panel-data and package checksum tests
  passed. TWRP verified both diagnostic and restore writes.
- Diagnostic ZIP SHA-256:
  `f25f16ba5ec7dd850ee72cf43cc6cd576143c457e22883a4188afe833bfe32d0`
- Restore ZIP SHA-256:
  `09d8dbf62761118ed878dddbefc423481aff773f851f9ee58f2584435e33624b`

USB snapshot: `RMX1931 ufs=bound sensor=bound touch=present c=seen e=none n=310 m=2 r=54 p=light return=90s`.
The tester saw all four grey bands disappear immediately. This build has
no scheduled dim; sustained output failed. The exact cause is unknown.
Two simultaneous contacts and slot releases confirmed. The brightness write
failed before the hold started. Serial access denied; pstore empty. Capture
driver error and panel readiness before repeating. TWRP was detected about
109 seconds after the reboot command. Original boot and DTBO hashes matched
after rollback. Left in TWRP 3.7.0_12-0; Android startup not tested this run.
The previous 7db14927f212 ramdisk lacked the timer and USB recovery helper.

## Local build e72fd186f6cc (2026-12-16)

**Host build and recovery-payload verification passed; supervised handset
test completed and Android 14 was restored (2026-12-16).**

- The diagnostic init requests TWRP recovery 90 seconds after init starts and
  retries every 3 seconds if reboot returns. A fixed USB token can request an
  earlier recovery reboot.
- The package embeds and verifies the PM8150 recovery mode and the static
  AArch64 reboot helper. Host tests passed for valid/invalid tokens and the
  timer path.
- Touchscreen host tests passed, including strict/non-strict identity, status,
  I2C, empty/single/ten-slot, release, bounds and frame-error cases.
- Diagnostic package:
  `../kernel-out/rmx1931-6.18-diagnostic/e72fd186f6cc/`
- Boot image SHA-256:
  `e72fd186f6cc107aa211ab926ab14bbd444102ee6821f43b4d22b2d0ad3f95c6`
- Restore ZIP SHA-256:
  `4992589236da4d8c3690802501c686e4e55aaf41b54e29f01c40120116f1c86f`
- Both diagnostic and restore TWRP ZIP archives passed `unzip -t`, and all
  recorded payload hashes passed `sha256sum -c SHA256SUMS`.

Before installation, TWRP 3.7.0_12-0 identified `RMX1931L1`; current boot and
DTBO hashes matched the saved stock images. The diagnostic installer wrote
boot only and its readback matched the package hash.

- USB snapshot: `ufs=bound disks=6 i2c=bound sensor=bound touch=present
  contact=unseen fault=none return=90s`. No live serial samples were available
  because the host lacked read access to `/dev/ttyACM0`. `contact=unseen` is
  inconclusive; no touch contact was verified in this run.
- TWRP eventually re-enumerated, but the host's 150-second
  `adb wait-for-device` expired before the subsequent check found it. The
  automatic recovery path did return to TWRP, but its timing was not confirmed
  to meet the advertised 90-second deadline. Keep hardware-key recovery
  available and measure this timing on the next run.
- The paired restore ZIP was installed in TWRP. Readback matched original boot
  `b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de` and
  unchanged DTBO
  `76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`.
  Android 14 completed boot, stopped boot animation, ran
  `4.14.348-openela-perf+`, and registered the `touchpanel` input device.
- This was a RAM-only diagnostic, not an Android 17 boot test. Matching
  Android 17 ROM/modules remain necessary for Android 17 boot testing.

### Repeat touch test, 2026-12-16

The tester tapped the screen during the first 20 seconds of diagnostic init.
The USB snapshot reported:

```text
RMX1931 ufs=bound disks=6 i2c=bound sensor=bound touch=present contact=seen fault=none return=90s
```

This confirms the S3706 driver decoded at least one active, in-range contact
on the diagnostic kernel. The device returned to TWRP. The matching
`RMX1931-RESTORE-4.14.zip` was installed; boot and DTBO hashes matched the
saved originals. Android 14 then reached `sys.boot_completed=1`, stopped
boot animation, and reported `4.14.348-openela-perf+`. The `touchpanel`,
`touchpanel_ps`, and `touchpanel_kpd` input devices were present.

The host did not have read access to `/dev/ttyACM0`, so no live serial samples
or precise recovery-return timing were captured. The diagnostic USB snapshot
was available; its contact status is conclusive for basic touch detection.

### Aggregate touch telemetry follow-up

The `00ba13ea81cc` diagnostic booted on the phone and reached init. Its USB
snapshot showed `ufs=bound sensor=bound touch=present`, but the compact
aggregate fields were blank because the fallback read unset shell variables.
Contact, multitouch, and release results from this run are inconclusive.
TWRP was present on a subsequent check; precise return latency was not
measured. The paired restore ZIP was installed, original boot and DTBO hashes
were confirmed in TWRP, and Android 14 reached `sys.boot_completed=1` on
`4.14.348-openela-perf+`.

The local fix derives both detailed and compact fields from the same parsed
report. Host touch/parser/recovery tests, the S3706 object compile, kernel
build, ZIP integrity checks, and `SHA256SUMS` verification pass.

- Corrected, paired package:
  `../kernel-out/rmx1931-6.18-diagnostic/5a17ec1c7741/`
- Diagnostic boot SHA-256:
  `5a17ec1c7741b0f363f44e0347e55f5d342e88be3ca46f39ac5c887ef23c809e`
- The corrected package has **not** been installed on the phone. The next
  supervised run should use taps/lifts followed by a two-finger contact/lift;
  verify `max_contacts>=2` and a nonzero release count. The automatic TWRP
  return and paired 4.14 restore procedure remain mandatory.
- `releases` counts slot transitions and forced slot flushes after a frame
  error or suspend; it is not a direct count of physical gestures. If needed
  for the USB descriptor limit, the snapshot shortens the field names to
  `c` (contact), `e` (fault), `n` (frames), `m` (max contacts), and `r`
  (releases), while retaining `return=90s`.

## Next session handoff (2026-12-17)

The phone was restored to Android 14 and verified boot-complete after the
`00ba13ea81cc` diagnostic run. Original boot and DTBO hashes matched in TWRP.
Do not repeat already-proven checks without a specific new question:

- 6.18 RAM diagnostic reaches init; UFS binds and enumerates six disks.
- The S3706 input binds; an earlier run recorded `contact=seen`, confirming
  basic contact detection.
- Static display build `9c06f94ef6c4` showed four grey bands on repeat.
  Display build `7db14927f212` did not confirm them; compare changes rather
  than simply repeating the same display test.

### Current course correction: recover the first unknown kernel failure

The primary aim is no longer repeated display validation. The first objective
is to obtain a consistent Linux 6.18 boot transition and identify the earliest
real hardware or kernel failure. Previous work proved more limited than a
full port:

- Linux 6.18 reached init in a RAM diagnostic.
- UFS bound and enumerated six disks.
- RMI4/S3706 touch input bound; contact, dual-contact and release telemetry
  passed in separate runs.
- TWRP recovery return and the paired Android 14 restore procedure work.
- Panel power-up and lighting were observed, but sustained grey-band output
  remains unresolved.
- A display-only success does not prove UFS, suspend, Android userspace,
  modules, graphics, or Android 17 boot readiness.
- Some 6.18 boots stalled without serial or pstore evidence. Stalls therefore
  cannot yet identify their root cause.

Do not repeat the same panel/brightness sequence with only a visual check.
Fix the missing observability first.

### Next build requirements

Build one fresh diagnostic with no optional display behavior changes. It should
add only the instrumentation needed to locate the first failure:

- Keep a human-readable kernel configuration snapshot and exact boot hash.
- Retain the known-good 6.18 UFS host, PHY and clock configuration changes.
- Retain the known-good RMX1931 touch bring-up for telemetry comparison.
- Enable the strongest practical early console:
  `CONFIG_SERIAL_MSM_GENI_CONSOLE`,
  `CONFIG_MSM_GENI_SE`, and full quiet-consoles-off behavior.
- Enable crash data and boot diagnostics:
  `CONFIG_PSTORE`, `CONFIG_PSTORE_RAM`, `CONFIG_PSTORE_CONSOLE`,
  `CONFIG_PSTORE_PMSG`, and ramoops reserved memory.
- Enable panic/crash diagnostics that are already supported:
  `CONFIG_PRINTK`, `CONFIG_KALLSYMS`, `CONFIG_KALLSYMS_ALL`,
  `CONFIG_DMESG_RESTRICT=n`, and an emergency reboot or recovery watchdog.
- Do not enable KASAN, CFI, or shadow-call changes merely to repeat a boot.
  Instrument the smallest stable configuration and keep every unrelated
  subsystem at its known state.
- Include a compact USB boot-stage snapshot. Report the earliest stable stage
  separately: bootloader handoff, init, UFS bound, touch bound, rootfs mounted,
  init complete, or stalled stage.
- The snapshot must retain a timestamp or monotonic counter and a serial
  capture status. `light`, `panel`, and `touch` fields must not obscure the
  kernel boot stage.

If serial access remains unavailable, the build should preserve a bounded
kernel log ring in RAM and expose it as an initramfs USB snapshot or artifact.
The diagnostic must not depend on `/data`, MTP, or Android userspace for
recovery logs.

### Mandatory boot-stage test

Before installing, verify:

1. The phone is in TWRP.
2. The current boot hash equals the saved stock
   `b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`.
3. The DTBO hash equals the saved stock
   `76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`.

Record the exact diagnostic boot hash and DTBO hash again after flashing.
Do not proceed after a mismatch.

Run one boot with no touch taps and no display packet changes. Capture the
first result:

- Boot stalls before init: retain the serial/pstore/USB boot-stage evidence.
- Boot reaches init: test UFS enumeration and touch only.
- UFS fails: fix UFS host/PHY/clock dependencies before testing touch or display.
- Touch fails: fix I2C/IRQ/reset/supply and compare against the exact RMX1931
  S3706 DTBO properties.
- Touch passes: fix only the next measured subsystem.
- Display behavior changes: capture the DSI/DRM panel readiness state and
  kernel command stage. Do not interpret an absent grey-band result as proof
  of a failed 0x51 brightness command.

Stop after the first divergence. A repeat test is useful only if it has the
same fault and a different capture point. Do not repeat a passing test merely
to produce the same result.

### Root-cause order

Fix dependencies in this order:

1. **Reliable boot entry**: handoff, clock, interrupt, timer, serial, panic,
   ramoops and reboot recovery.
2. **Storage**: UFS host, PHY, GCC clocks, regulators and reset dependencies.
3. **Core platform**: PM8150 supplies, reboot/PON mode, IRQs and board clocks.
4. **Input**: S3706 I2C, reset, supplies, IRQ and frame telemetry.
5. **Display**: DSI mode, DPHY, DSC/PPS, DSI panel pre-enable/enable,
   unprepare/prepare ordering, backlight and `0x51` timing.
6. **Android userspace**: modules, surfaceflinger, DRM clients, vendor services,
   init properties and ROM ABI compatibility.

Do not work on Android 17 modules or ROM integration while this boot sequence
is not repeatable. Do not copy the 4.14 OPlus touch stack or vendor modules
without checking a matching 6.18 ABI.

### Restore and verification gate

After every diagnostic:

1. Wait for TWRP, then install the restore ZIP paired with the exact build.
2. If direct TWRP install is unavailable, use Fastboot to restore only the
   stock boot image, with the DTBO already independently verified.
3. Verify boot SHA-256 equals the saved original.
4. Verify DTBO SHA-256 equals the saved original.
5. Reboot Android and require `sys.boot_completed=1`.
6. Confirm kernel `4.14.348-openela-perf+` and the `touchpanel` input service.
7. Record the diagnostic build hash, restore result, boot hash, DTBO hash,
   serial/pstore result and USB snapshot.

Never leave the phone on a diagnostic boot if its next Android 17 integration
step has not been selected.

### Android 17 advancement gate

Proceed from a RAM-only diagnostic to Android 17 integration only after:

- The same 6.18 kernel boots consistently to init.
- UFS binds and is readable through more than a RAM test.
- Touch and IRQ handling remain stable through enough frames and releases.
- A serial or pstore capture identifies each remaining failure.
- The exact Android 17 ROM, vendor, DTB/DTBO, modules and ABI are identified.
- Vendor modules and proprietary HAL/device interfaces are audited.
- Full data backup, package hashes and partition targets are verified.
- A separate clean-flash decision is made explicitly.

No Android 17 ROM/System/Vendor flash is a substitute for this kernel gate.
It will not diagnose or repair a missing 6.18 UFS host, PM8150 supply or DSI
panel dependency.

### Hardware test cases

Run test cases in the order below. One diagnostic run may cover more than one
case only when the run has complete evidence for each case. Otherwise stop at
the first failed or inconclusive case and do not proceed to a later subsystem.

| ID | Precondition | Action | Pass result | Evidence | On failure |
| --- | --- | --- | --- | --- | --- |
| TC-01 | TWRP visible; stock boot/DTBO saved | Verify boot and DTBO SHA-256 against the saved originals | Boot `b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`; DTBO `76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a` | Hash readback; TWRP screenshot optional | Stop. Restore or identify the mismatch before flashing |
| TC-02 | TC-01 passed | Install one exact host-verified diagnostic ZIP | Installer reports success and writes the exact boot payload hash | ZIP SHA-256, boot image SHA-256, installer log | Stop and retain the package/installer evidence |
| TC-03 | TC-02 passed | Boot with no touch/display interaction | Diagnostic reaches init and reports a stable boot stage | Serial log, pstore, ramoops, USB stage snapshot | Stop at earliest stall; do not test later features |
| TC-04 | TC-03 reaches init | Wait for storage probe | UFS host and PHY bind; six storage disks are visible | `/proc` or initramfs UFS/USB snapshot, kernel log | Fix UFS GCC/host/PHY/reset before touch/display |
| TC-05 | TC-04 passed | Read storage with initramfs tools and verify one bounded I/O operation | One read succeeds without timeout or data corruption | Storage error log and readback hash/count | Stop; fix UFS/clock/power/reset |
| TC-06 | TC-03 reaches init | Verify S3706 I2C probe and IRQ binding | Controller binds at `0x20`; reset GPIO 54 and IRQ GPIO 122 are active | I2C/device/IRQ log | Fix transport/power/reset/IRQ before touch frames |
| TC-07 | TC-06 passed | Tap and lift one finger, then repeat | One contact is decoded and slot release occurs | `c=seen`, nonzero frame count, nonzero releases | Stop; capture I2C/frame/IRQ evidence |
| TC-08 | TC-07 passed | Hold two simultaneous contacts, then lift | At least two contacts are retained; release count increases | `m>=2`, `c=seen`, frame and release counters | Do not proceed if contact or slot state is inconclusive |
| TC-09 | TC-08 passed | Repeat touch test for five consecutive frames | No stale, stuck, or invalid coordinates | Detailed frame/slot telemetry | Fix frame parsing or IRQ handling |
| TC-10 | TC-03 reaches init | Initialize DSI/DRM panel and print full preparation state | Panel enters prepared/enabled state without a readiness timeout | DSI/DRM/PMIC log and USB panel state | Stop; fix panel power, PHY or prepare sequencing |
| TC-11 | TC-10 passed | Write four grey bands and hold them for at least 60 seconds | Four bands remain visible; no scheduled dimming occurs | Photo/video plus panel/backlight state | Capture kernel stage for DSI or backlight failures |
| TC-12 | TC-11 passed | Request brightness 128/1023 and repeat across three boots | Brightness command succeeds or fails with one reproducible stage/status | `p=light:<stage>:<errno>`; serial/pstore log | Capture prepare/transfer/unprepare result; do not guess |
| TC-13 | TC-12 yields a readiness result | Validate DSI display-on command and panel brightness command independently | Display-on and brightness each have one explicit success or kernel error | Exact stage, errno and command log | Fix the first failing stage only |
| TC-14 | TC-13 passed | Repeat boot lighting test once | Brief reboot lines may occur, but subsequent sustained result is stable | Before/during/after reboot photos; USB snapshot | Stop if lines are persistent or worsen; investigate timing |
| TC-15 | TC-03 through TC-14 are complete | Request TWRP recovery and confirm timer/fixed-token behavior | TWRP returns within the measured budget and timer retries safely | Recovery log; `return=90s`; TWRP timestamp | Stop and preserve recovery log if return fails |
| TC-16 | TC-15 passed | Install the paired restore ZIP | Boot partition and DTBO are unchanged or return to original hashes | Restore installer log; boot/DTBO readback | Stop and restore manually; do not leave a diagnostic |
| TC-17 | TC-16 passed | Boot stock Android | `sys.boot_completed=1`, boot animation stops, stock kernel loads | ADB properties, `uname -r`, input service | Stop and restore/verify before another diagnostic |
| TC-18 | TC-17 passed | Verify stock touch service and kernel | `touchpanel` input exists; kernel is `4.14.348-openela-perf+` | `getevent`, input service/listing, `uname -r` | Restore stock baseline and record mismatch |
| TC-19 | TC-17 passed, Android 17 sources identified | Audit ROM/vendor/modules/ABI; do not flash | Package and partition targets match the exact RMX1931 device | ZIP contents, firmware requirements, module/vermagic lists | Stop until package provenance and ABI are confirmed |
| TC-20 | TC-19 passed; kernel gate passed | Perform a separate, explicitly approved clean Android 17 integration | Android 17 kernel reaches a measurable boot stage and no vendor ABI conflict appears | Serial/pstore, boot log, UFS, DRM and module evidence | Stop; restore stock and correct the first failed dependency |

### Test execution log template

Record every run with the following fields. Use `N/A` only when the case has
not reached that stage; never use it for missing evidence.

```text
Date/time:
Diagnostic build:
Diagnostic package SHA-256:
Diagnostic boot SHA-256:
Diagnostic DTBO SHA-256:
Stock boot SHA-256 before:
Stock DTBO SHA-256 before:
Test cases completed:
First failed/inconclusive case:
Boot stage:
UFS state:
Touch state:
Panel/backlight state:
Contact count:
Max contacts:
Frame count:
Release count:
Brightness stage:
Brightness errno:
Recovery return time:
Pstore result:
Serial result:
USB snapshot:
Restore method:
Restore SHA-256:
Stock boot SHA-256 after:
Stock DTBO SHA-256 after:
Android boot_completed:
Kernel:
Input devices:
Next action:
Stop reason:
```

### Test evidence rules

- A missing field is an inconclusive test, not a pass.
- A visual result is not sufficient for a panel or brightness pass.
- A bound device is not sufficient to prove working I/O.
- UFS enumeration is not sufficient to prove data integrity.
- A contact frame is not sufficient to prove accurate, repeatable multitouch.
- A successful display build is not sufficient to prove the hardware sequence.
- `panel=light` alone does not identify whether display-on or brightness failed.
- A pstore containing no entries does not prove that no fault occurred.
- A serial log must include timestamps or a monotonic boot stage.
- The next test must be one root-cause step, not a broad repeated flash.

### Finish the 6.18 hardware checks

1. Verify the phone is in TWRP and current boot/DTBO hashes match the saved
   originals before any install.
2. The corrected `5a17ec1c7741` package is host-tested but has not been
   installed. Use one supervised touch run: tap/lift, two-finger contact/lift,
   then tap/lift. Require `contact=seen`, nonzero `frames`, `max_contacts>=2`,
   and nonzero `releases`. If fields are blank or absent, stop and diagnose
   capture; do not repeat the flash.
3. Wait for TWRP, install the restore ZIP paired with that exact build, verify
   original boot/DTBO hashes, and confirm Android 14 reaches
   `sys.boot_completed=1`.
4. Record any further hardware cases that the RAM diagnostic actually
   supports. Android-only devices/features cannot be validated by this
   initramfs.

### Prepare Android 17 integration (offline first)

- Inspect the XDA PixelOS `v2.1.17` VendorBoot/System ZIPs, installer write
  targets, hashes, firmware check, and partition assumptions before flashing.
- The earlier Linux `4.14.356` release claim is unverified: the exact ZIPs
  are absent and provenance is unauthenticated. This is not a confirmed
  Android 17 boot path. Do not reuse 4.14 modules with 6.18.
- The linked public repo has release artifacts and documentation, not the
  full ROM build tree. Obtain/identify the Android 17 device, vendor and
  proprietary sources, then check kernel/module ABI and boot/vendor interface.
- No Android 17 clean flash until package audit, full data backup, and a
  separate explicit go-ahead. Its documented first-time install wipes
  System, Vendor and Data.

## Touchscreen validation matrix and source inventory

This section is the working source-of-truth for touchscreen bring-up across
RMX1931 and other local SM8150/Realme kernels. The rules are:

- A working 4.14 driver is a hardware reference, not a source drop-in.
- A successful I2C probe proves transport only.
- A successful RMI core probe proves discovery only.
- A successful S3706 frame proves basic multitouch, not accuracy or suspend
  correctness.
- A firmware or board mismatch must be visible in diagnostics and must never
  be hidden by synthetic function IDs or synthetic coordinates.

### Local sources

| Source | Use |
| --- | --- |
| `android_kernel_realme_sm8150/drivers/input/touchscreen/oppo_touchscreen/Synaptics/S3706/` | 4.14 RMX1931 OPlus/S3706 reference: reset, supplies, F12/F01/F34 discovery, page data, touch and gesture behavior |
| `android_kernel_realme_sm8150_hyperteam/` | Secondary 4.14/Lineage kernel reference for downstream touch and SM8150 GPIO/regulator compatibility |
| `android_kernel_common_android17_6.18/drivers/input/rmi4/` | 6.18 generic RMI4 transport and Function 12 reference |
| `android_kernel_common_android17_6.18/drivers/input/touchscreen/rmx1931-s3706.c` | 6.18 hardware-specific S3706-family bring-up driver |
| `kernel-out/rmx1931_reference/touchscreen-overlay-reference.txt` | Recovered RMX1931 I2C address, GPIO, supply and panel properties |

The 4.14 and 6.18 implementations are intentionally independent. The 4.14
OPlus stack contains firmware management and gesture features that are outside
the first 6.18 port. Firmware flashing remains disabled until a separate
signed/testable update path is established.

### RMX1931 known hardware reference

- Controller: Synaptics S3706
- I2C address: `0x20`
- I2C controller: `qupv3_se17_i2c`
- IRQ: TLMM GPIO 122, active-low
- Reset: TLMM GPIO 54, active-low
- VDD: PM8150 L17, 3.0 V
- VIO: PM8150L GPIO5 fixed 1.8 V
- Panel: 1080 x 2400
- Axis maxima used by the 6.18 driver: X 1079, Y 2399
- Slots: 10
- Expected firmware: `0xcc183013`
- Page-zero layout: F12 `49 00 13 08`, F01 `2a 21 0d 06`,
  F34 `22 00 0c 00`, limits `37 04 5f 09`

These values are only strict checks for the verified RMX1931 board. Other
boards should provide their own DT axes/slots and enable strict identity only
after the same values are measured from that exact controller.

### Validation cases

| Case | Pass condition | Diagnostic |
| --- | --- | --- |
| Supply and reset | VDD/VIO bind, reset sequence completes, no startup read failure | `sensor=unbound`, `fault=startup` |
| I2C transport | Address and repeated-start/read/write complete | `sensor=unbound`, `fault=i2c` |
| Page-zero scan | Page select succeeds and real PDT/function bases are observed | `fault=pdt`, `pdt=` |
| Strict RMX1931 identity | F12/F01/F34/limits/firmware match | `ENODEV` on mismatch |
| Non-strict S3706-family | Identity mismatch does not block a board with verified DT | Probe continues; mismatch logged |
| Status/flash state | No programming, CRC, or over-low error state | `fault=status` |
| IRQ binding | Threaded IRQ requests and is enabled | `fault=irq` |
| Input registration | Named input device and ABS_MT properties exist | `touch=absent/present` |
| Empty frame | Attention mask zero produces MT release frame | No stale slots |
| Single touch | One slot reports X/Y/pressure | `contact=seen` |
| Sparse slots | Non-contiguous attention masks map to correct slots | No coordinate shifts |
| Ten slots | All 10 configured slots can be active | Maximum slot coverage |
| Release | Active mask becomes zero and slot states are dropped | No stuck finger |
| Aggregate counters | Frames, peak contacts and slot releases are summarized | `frames`, `max_contacts`, `releases` |
| Out-of-range coordinate | Coordinates outside DT maxima are rejected | No false MT state |
| Zero object | Object is not reported active | No false coordinate |
| Repeated I2C frame error | IRQ reports error and frame remains recoverable | `fault=frame` |
| Suspend | IRQ disabled and supplies/reset left in a defined state | No wake storm |
| Resume | Supplies, reset, configure, IRQ re-enable recover | Repeated suspend/resume |
| Warm boot | Controller already initialized; probe is repeatable | No double reset storm |
| Cold boot | Initial supply voltage and reset timing are repeatable | Capture boot log |
| Runtime PM | Suspend/resume does not leave stale wake sources | Repeat with USB and charger |
| Gesture wake | OPlus gesture input remains out of scope until Android integration exists | Separate feature phase |
| Firmware update | No flashing or compatibility substitution | Disabled until signed test matrix |

DT properties supported by `rmx1931-s3706.c`:

- `synaptics,slots`: contact slot count, default 10
- `synaptics,x-max`: maximum X coordinate, default 1079
- `synaptics,y-max`: maximum Y coordinate, default 2399
- `synaptics,strict-identity`: enable RMX1931 exact-layout checks

The generic Synaptics compatible should be used for a new board only after
I2C, reset, IRQ, VDD/VIO and coordinate properties are verified. Do not reuse
RMX1931 GPIO numbers or the strict identity flag for a different phone.

### 4.14 issue/fix backlog

The bootable 4.14 kernel is the recovery and reference source, but it is not
automatically clean. Review these areas rather than copying vendor code blindly:

1. Use the 4.14 S3706 reset and gesture behavior as evidence, not executable truth.
2. Replace or isolate error-prone firmware-update paths before enabling updates.
3. Classify the many OPlus touch debug/proc/sysfs entries and remove duplicates.
4. Separate gesture wake, fingerprint/health zones, firmware checks and basic IRQ
   reporting into testable states.
5. Reproduce suspend/resume, IRQ storm, reset recovery and double probe behavior.
6. Compare running logs against the exact DT/firmware/board ID of every phone.
7. Do not enable `disable_dbgfs.sh` changes or other unrelated 4.14 fixes in a
   shared touchscreen patch.

Each fix should record the phone model, board ID, firmware ID, DT node, kernel
release, result and rollback SHA-256 before it is merged.

## Eighth display diagnostic, 7db14927f212 (tested 2026-12-16)

TWRP verified the original boot and unchanged DTBO before installation.
Linux 6.18.39 reached USB. The tester saw a black screen and a white band
around the transition to recovery; the intended four grey bands were
unconfirmed. The diagnostic snapshot reported `panel=light`, UFS bound, and
the touch input present, but contact unseen. On a subsequent boot the user
reported a logo followed by a grey/green horizontal bar and black screen;
the snapshot then reported `contact=seen`. Android 14 was restored and
verified. Full notes are in the local
[Codex recovery README](../codex/12/13/01a26f8a-3152-7421-95e0-d250c95ec0d0/rmx1931-recovery/README.md)
and `RMX1931-display-7db14927f212.md`.

Both TWRP ZIPs are in `../kernel-out/rmx1931-6.18-diagnostic/7db14927f212/`.
Boot SHA-256 is `7db14927f212ee9a644ffd0b18d86fe94cdeec54d88255cab4f26dfe6a5e7594`.
The full 6.18.39 ARM64 build produced Image.gz and 109 modules. Installer
guards, ZIP payloads, AVB hash, board and ramdisk were verified.

The dedicated display tree adds the DSI0 endpoint and Samsung SOFEF03F_M
driver. Fixed 60 Hz only, four lanes at 1107 Mbps each, reset GPIO 6,
TE 8, VCI 25, mode 152, PM8150 L14 and shared L17. DRM's DSC helper
reproduced all 128 stock bytes offline. The driver checks them again
before panel power-up. The test writes four grey bands, requests brightness
128/1023 and holds it for 60 seconds while reporting framebuffer metadata.
Host BusyBox passed the simulated pattern and rejection checks. Hardware
link timing, actual illumination for this build, and continued touch and UFS
operation need testing.
Error GPIO 49, 90 Hz, GPU, and Android userspace remain outside this test.

The earlier static display handoff `9c06f94ef6c4` did reach `panel=sent`;
the Codex handoff records four visible bands on its repeat run. Dimming
remained unresolved. That is a valid visual result for that specific static
display build. It does not establish that the later interactive `76c519e4081e`
or display diagnostic `7db14927f212` rendered the pattern; those runs showed
black screens or unconfirmed bands. The touch-only telemetry diagnostic is a
separate image and does not test display output.

## Seventh diagnostic, first contact on 6.18 (2026-12-15)

**Android 14 restored and verified.** TWRP 3.7.0_12-0 confirmed boot
readback. The USB session ended after the installer completed. A second
readback matched the original boot and DTBO SHA-256 values. Android reported
4.14.348-openela-perf+, boot complete, animation stopped and touchpanel
registered. Pstore was empty.

Tested boot SHA-256
`8ba7e6a29adf71a5aa046bdc4fd63c31c2a0c366fffb1f4d332d7590fa29e10b`.
Saved the USB configuration snapshot in
`../kernel-out/rmx1931-6.18-diagnostic/8ba7e6a29adf/usb-snapshot-8ba7e6a29adf.txt`.
No live serial samples were available.

```text
RMX1931 ufs=bound disks=6 i2c=bound sensor=bound touch=present contact=seen fault=none
```

The S3706 driver bound, registered the input device and decoded at least
one active, in-range contact during the supervised test. This is the
first hardware evidence of touch on 6.18. The diagnostic publishes no
coordinates or event stream. Accuracy, simultaneous contacts, release,
suspend/resume and Android input integration still require testing.

### Display work, local compile checks only

TWRP /proc/devinfo/lcd identified Samsung SOFEF03F_M (samsung1024).
Recovery bound dsi_samsung_fhd_plus_dsc_cmd_90fps_display. The panel at
the other end of /soc/qcom,dsi-display@25 uses four lanes, command mode,
1080 × 2400, 60 and 90 Hz. Both saved vendor trees agree on the 51
initialization packets per mode. The DSC PPS specifies 540 × 30 slices,
540 bytes per slice, two slices in one packet. The 4.14 calculation
uses a DCS word count of 1081. The 6.18 host assumed one slice per packet.

The local MSM change selects two slices only on RMX1931 with
compatible `samsung,sofef03f-m` and the exact command-mode geometry.
Generic modes retain one slice. Verify with
`python3 tools/rmx1931/check-panel.py` and
`bash tools/rmx1931/check-display.sh`. The latter builds the display clock
object and MSM driver directory under `../kernel-out/android17-display/`.
The SM8150 display clock uses SM_DISPCC_8250 and the PHY uses DSI_7NM_PHY.
The tested touch config still has DRM_MSM disabled. No display image
was flashed or tested.

## Sixth diagnostic, c9038d9d9d95 (2026-12-15)

**Android 14 restored.** TWRP verified the original boot image after
the test and both boot and DTBO SHA-256 matched the backups. ADB
reported 4.14.348-openela-perf+, boot complete, animation stopped and
touchpanel registered.

USB configuration snapshot saved in
`../kernel-out/rmx1931-6.18-diagnostic/c9038d9d9d95/usb-snapshot-c9038d9d9d95.txt`.
No live serial samples or pstore entries were available.

```text
RMX1931 ufs=b disks=6 i2c=b sensor=b core=u f12=a touch=a fault=no-f01 map=yyyyy/yyyyy pdt=00----/00----/00----
```

All three four-byte descriptor reads, screen limits and firmware ID
matched the working TWRP S3706 driver twice. The generic RMI4 scan
still stopped on a zero function number. The I2C transport works for
the vendor reads. Generic discovery did not create an input device.

### Touch driver build details, 8ba7e6a29adf (tested above)

The generic RMI I2C source is back at the base revision. The RMX1931
board selects a new built-in `drivers/input/touchscreen/rmx1931-s3706.c`.
It verifies the five known values before enabling normal operation and
touch interrupts. The threaded handler checks the attention mask, reads
eight bytes per slot through the highest active slot, and reports up to
ten contacts. Gesture wake, fingerprint integration and firmware updates
are outside this basic driver. Suspend/resume remains unverified.
This RAM-only image cannot boot Android.

Use both ZIPs from `../kernel-out/rmx1931-6.18-diagnostic/8ba7e6a29adf/`.
The intermediate dcc0a1fc0eac image has an obsolete init. Its replacement
includes the contact report. Host tests in `test-host.sh` exercise the
actual frame parser and configuration functions with mocked hardware
plus five USB status cases. Run the script from the kernel source root.
The kernel build log is `../kernel-out/android17-storage-s3706-driver.log`.
Both ZIPs, boot payloads, device tree, init and salted AVB hash passed checks.

For a supervised boot, ask the tester to tap the middle of the screen
repeatedly during the first 20 seconds of the boot logo. USB publishes
the snapshot after about 24 seconds in init. Look for sensor=bound,
touch=present and contact=seen. This shows a decoded contact only.
Return to TWRP and restore the paired original boot, then recheck hashes
and Android startup.

## Fifth diagnostic, function IDs 7fbbc5dae36d (2026-12-15)

**Android 14 restored.** TWRP verified the boot write. Independent boot
and DTBO SHA-256 checks matched the preflash originals. Android reported
`4.14.348-openela-perf+`, boot complete, animation stopped, and touchpanel
in the input service. No firmware was flashed to the touchscreen.

USB snapshot saved under
`../kernel-out/rmx1931-6.18-diagnostic/7fbbc5dae36d/usb-snapshot-7fbbc5dae36d.txt`.
No serial samples or pstore logs were available.

```text
RMX1931 ufs=b disks=6 i2c=b sensor=b core=u f12=a touch=a fault=no-f01 id=000000n/000000n pdt=00----/00----/00----
```

The three function ID bytes were individually zero both times, 200 ms apart.
The four-byte read at 0xe3 contained at least one nonzero byte both times.
These results weaken the six-byte transfer length and short startup delay
hypotheses. They do not establish whether the four-byte data are valid.

### Reference from working TWRP on this handset

Recovery reported synaptics-s3706 at 6-0020, SY_SAMSUNG, firmware
0xcc183013. The 4.14 S3706 probe log and corresponding driver source give
the following page-zero values in query, command, control and data order.

| Function | Address | Four bytes (hex) |
| --- | --- | --- |
| F12 | 0xdd | 49 00 13 08 |
| F01 | 0xe3 | 2a 21 0d 06 |
| F34 | 0xe9 | 22 00 0c 00 |

The coordinate maxima are 1079 and 2399, little endian at 0x13. The
firmware ID is big endian at 0x0c. Recovery did not report the separate
function number bytes, so their expected values remain unverified.

### Comparison build c9038d9d9d95

See `../kernel-out/rmx1931-6.18-diagnostic/c9038d9d9d95/`. The new sample
compares all three four-byte sequences in vendor order, then only on a
complete match compares the coordinate limits and firmware ID. The output
`map=yyyyy/yyyyy` would confirm all five comparisons twice. See the tool
README for other codes. The diagnostic does not override RMI discovery.
If all values match but F01 is still absent, evaluate a device-specific
input driver using the verified vendor layout. If they differ, investigate
the I2C data path before treating the reference layout as valid on 6.18.

The build log is `../kernel-out/android17-storage-s3706-map.log`.
Six simulated USB status cases passed. Both ZIP payloads, embedded board,
ramdisk, AVB image hash and installer guards were verified locally.

## Fourth diagnostic, reset build 594e11408e9f (2026-12-15)

**Android 14 restored.** TWRP verified the original boot write. ADB
disconnected after the installer finished, so independent SHA-256
readback was repeated after reconnection. Both boot and DTBO matched
the original backups. ADB confirmed kernel `4.14.348-openela-perf+`,
boot completed, animation stopped and `touchpanel` registered.

Saved `../kernel-out/rmx1931-6.18-diagnostic/594e11408e9f/usb-snapshot-594e11408e9f.txt`
from the USB configuration string. No live serial samples or pstore logs.

```text
RMX1931 ufs=bound disks=6 i2c=bound sensor=bound core=unbound f12=absent touch=absent fault=no-f01 pdt=00----/00----/00----
```

The first function number at 0xe9 + 5 was zero in each of the three
page-zero scans. The RMI core treats zero as an end marker. The dashes
mean it did not proceed to 0xe3 and 0xdd on that page. Only the function
byte is known. This does not establish that the entire read was zero.
Ordered power and reset alone did not resolve the failure.

### Function ID diagnostic build details, 7fbbc5dae36d

In `../kernel-out/rmx1931-6.18-diagnostic/7fbbc5dae36d/`, both ZIPs
passed checksums, installer and payload checks. The boot image contains
the new code, embedded tree, diagnostic init and vendor base. The paired
restore payload matches the original backup. Build log is
`../kernel-out/android17-storage-s3706-ids.log`. Six simulated snapshots
passed, including error, delayed readiness and successful discovery cases.

After selecting page zero, read 0xee, 0xe8 and 0xe2 as single bytes, then
read four bytes at 0xe3 as in the vendor driver. Repeat after 200 ms.
No function IDs are synthesized or substituted into the normal scan.
The `id=` field reports the two samples. The expected function numbers
are 340112, followed by n for any nonzero F01 base byte or z for all zero.
Compare with `pdt=` to decide whether to focus on startup timing or
transfer length. A zero ID alone does not prove a hardware fault.

## Third diagnostic, boot 574f95e2aa27 (2026-12-15)

**Android 14 restored and verified.** The phone returned to TWRP by hardware
keys. Pstore was empty. The matching recovery ZIP in /cache restored boot.
Boot and DTBO SHA-256 matched the preflash pair. ADB reported
`4.14.348-openela-perf+`, boot complete, animation stopped, and Android's
input service listed `touchpanel`.

The 6.18 diagnostic USB snapshot is in
`../kernel-out/rmx1931-6.18-diagnostic/574f95e2aa27/usb-snapshot-574f95e2aa27.txt`.

```text
RMX1931 ufs=bound disks=6 i2c=bound sensor=bound core=unbound f12=absent touch=absent fault=no-f01
```

The I2C transport registered. During function discovery, `rmi_init_functions()`
reached the missing F01 check and tore down its function list. This explains
why core and input registration failed. It does not prove F12 was missing
from the controller or that the controller needs new firmware.

### S3706 reset test, local build 594e11408e9f

The 4.14 S3706 driver enables VDD followed by VIO, waits 10 ms, releases
reset, then waits 80 ms. The previous 6.18 image configured reset high before
power and used parallel bulk regulator enable. The RMX1931-specific I2C
path now starts GPIO54 low, requests active-low reset, sequences VDD then
VIO, uses the fixed regulator's 10 ms delay, releases reset and retains
the 80 ms startup wait. See the fourth diagnostic above for the result.

The kernel logs only function numbers from the existing six-byte reads
at 0xe9, 0xe3 and 0xdd on page zero. The expected order from the 4.14
driver is F34, F01, F12. The USB snapshot reports three scans under
`pdt=`. A normal sequence could be `3401--/340112/340112`. A pair of
dashes indicates a read that was not observed. If F01 disappears after
the first scan, investigate the software reset and settling time. If the
first scan is empty, examine controller readiness and I2C reads before
attempting any F12 changes.

Built Image.gz, board DTB and 109 modules. No warnings in
`../kernel-out/android17-storage-s3706-reset.log`. Four BusyBox fixture
cases passed, including empty and valid scans. Verified ZIP payloads,
boot hash guards, embedded tree, initramfs, stock base and AVB hash.
The tested pair lives in `../kernel-out/rmx1931-6.18-diagnostic/594e11408e9f/`.
Use only the restore ZIP in that folder for that boot image.

## Second diagnostic, boot faa6f65b05d9 (2026-12-14)

**Original boot restored.** TWRP showed an empty pstore on return.
The original boot and DTBO SHA-256 hashes both matched after recovery.
TWRP shared storage was locked. The matched restore
is `/cache/RMX1931-RESTORE-4.14-faa6f65b05d9.zip` with SHA-256
`5a0ec1412194a51e86608701dbeff60e21a9e90650cbac0920ab160cb4f70eca`.
The host copy is in `../kernel-out/rmx1931-6.18-diagnostic/faa6f65b05d9/`.
Do not use the 3aedc481 restore ZIP for this test.

TWRP verified the diagnostic boot readback. DTBO stayed original.
The USB configuration snapshot saved in `usb-snapshot-faa6f65b05d9.txt`
in that directory reported the following about 12 seconds into init.

```text
RMX1931 ufs=bound disks=6 i2c=bound sensor=bound f12=absent touch=absent page_err=none
```

No live serial samples were available. The I2C transport completed a
successful page-zero write and registered its RMI child. In this tree
`rmi_register_transport_device()` returns after device registration,
even if the child driver failed to probe. The F12 device was absent at
snapshot time. A later error can tear down earlier function devices.
The evidence does not identify the failed stage or establish touch events.
The next local init adds RMI core binding and a short error classification
to distinguish descriptor table reads, missing F01, IRQ and other errors.
It is packaged separately under `../kernel-out/rmx1931-6.18-diagnostic/574f95e2aa27/`.
The new init was checked against five simulated cases, and both ZIPs and
their boot payloads were checked locally. This unflashed build keeps the
same kernel and board tree, changing only diagnostic reporting.

## Device state after the first successful diagnostic (2026-12-14)

The phone is back on Android 14. After the test TWRP 3.7.0_12-0 had no
pstore entries. It installed the matched restore ZIP and verified the write.
Independent SHA-256 readback matched the original boot and DTBO backups.
ADB reported `4.14.348-openela-perf+`, `sys.boot_completed=1` and
`init.svc.bootanim=stopped`.

Five identical status samples are saved in
`../kernel-out/rmx1931-6.18-diagnostic/serial-3aedc481.txt`.

```text
RMX1931 6.18.39-4k-g17b650a4e41b-dirty board=Realme X2 Pro (RMX1931) ufs=bound disks=6 touch=absent usb=configured
```

This confirms the native board handoff, Linux userspace, UFS driver binding,
six enumerated SCSI disks and USB. The first input-name check found no
matching device. Filesystems, touch events, display, GPU, Android userspace
and ROM compatibility are still unverified on 6.18. No data partition was
mounted by the diagnostic.

### Touchscreen diagnostic build details

The new boot SHA-256 is
`faa6f65b05d9687d651f99bdcef5b2c0ecdddf98ffa08856831f0b12af64c6c7`.
Keep the ZIPs in `../kernel-out/rmx1931-6.18-diagnostic/faa6f65b05d9/`
together. The earlier 3aedc481 restore ZIP will reject this boot image.
Both new ZIPs passed archive, hash, installer and payload checks. The new
restore payload matches the original 96 MiB boot backup byte for byte.
The first diagnostic pair remains in the parent directory.

- The saved overlay uses phandle 0x4c7 for PM8150 L17 (ldoa17). It
  requests 3,000,000 µV. The 4.14 OPlus driver explicitly drives PM8150L
  GPIO5 high to enable 1.8 V, despite the raw flag in the overlay.
  GPIO122 now uses level-low IRQ based on 0x2008. GPIO54 stays deasserted
  high via pinctrl. The 6.18 RMI I2C driver does not pulse reset at power-up.
  If page select fails, compare supply order and the 10 ms wait before
  reset release followed by 80 ms startup in the S3706 vendor driver.
- The new init reports the I2C controller at c80000, sensor at 0x20,
  RMI F12 binding, input name and the last page-select failure code. A USB
  configuration snapshot after about 12 s offers a fallback when the host
  has no ttyACM read access. BusyBox simulation covered absent controller,
  page timeout and bound F12 with input. See the hardware snapshot above.
- Run `python3 tools/rmx1931/observe.py` for a supervised boot. Collect
  pstore if available on returning to TWRP, then restore from this build's
  paired ZIP. Recheck both hashes and Android startup.

## Diagnostic boot milestone (2026-12-14)

The third image reached a RAM-only init program and enumerated the USB CDC
ACM device `RMX1931 kernel diagnostic`. USB enumeration here requires the
init script to run. This is the first positive proof of userspace startup
with the new kernel. It does not establish Android compatibility.

- The handset reported DTB and DTBO index 0, SM8150 revision 2.2, board
  ID 8/0 and project 19781. Both vendor overlays agree with MTP's UFS
  regulators (PM8150 L10/L9/S4 and PM8150 L5 plus PM8150L L3 for the PHY)
  and active-low UFS_RESET. The second overlay adds SDX50M reservations
  and is outside the scope of the new handoff.
- Built the kernel and 109 modules with LLVM 17, normal warning settings,
  CFI, shadow call stack and hardware tag KASAN. The build includes the
  SM8150 clock, PHY, UFS, interconnect, SMMU, PMIC, thermal, USB and
  pstore drivers. No external modules are required by the diagnostic init.
- The boot image keeps the original appended downstream base and original
  DTBO. The opt-in `CONFIG_RMX1931_VENDOR_FDT` path prepares a separate
  6.18 board tree in memory, checks fixed carveouts and imports bootloader
  RAM, chosen properties and reserve entries before the OF scan. This is
  a device-specific development kernel. The [community boot-chain notes](https://github.com/hmhmdcy/realme-x2-pro-edk2/blob/main/README.md)
  and [board reference](https://github.com/hmhmdcy/realme-x2-pro-edk2/blob/main/linux-port/dts/sm8150-samurai.dts)
  provided context. This build uses no EDK2 payload or logdump partition.
- TWRP reported the vendor 4096-byte devinfo allocation. The diagnostic
  reserves the full 4 MiB, with the first 0x1bf000 bytes assigned to
  ramoops to reproduce 4.14's dump and console offsets.
- Build with `bash tools/rmx1931/build.sh`. Host monitor is
  `python3 tools/rmx1931/observe.py`. Local files are in
  `../kernel-out/rmx1931-6.18-diagnostic/`. TWRP verified the boot partition
  hash `3aedc481aae2ef48367e9116c8eccd925f8a71f34e4992d015a3bfc02c637242`.
  DTBO readback matched the original. The paired recovery archive is
  `/sdcard/RMX1931-RESTORE-4.14-3aedc481.zip`. Never overwrite the host
  rollback pair during a hardware run.

## Starting point

- Work branch: `rmx1931-android17`
- Base tag: `android17-6.18-2026-12_r1`
- Base commit: `17b650a4e41bcd55cf8ae2502bf4cb410fd0452c`
- Kernel version: Linux 6.18.39
- Source: AOSP `kernel/common`

This branch is isolated from the existing 4.14 source and its recovery ZIP. The old 4.14 image remains the known bootable fallback.

## Device support found so far

The 6.18 tree has the Qualcomm SM8150 platform code and upstream board files for the HDK, MTP, Surface Duo, and Sony Xperia. It does not have an RMX1931 or Realme X2 Pro board description. The old device tree has a `samurai_defconfig`, but no matching RMX1931 DTS/DTSI files were found under its `arch/arm64/boot/dts` directory. The 4.14 defconfig and vendor drivers cannot be treated as a ready-made 6.18 configuration or module set.

## Port milestones

1. Derive an Android 17 GKI configuration plus an RMX1931 device fragment from actual boot requirements.
2. Port or replace the device tree and overlays for the phone using its verified hardware description.
3. Identify which 4.14 vendor drivers must be replaced by 6.18 in-tree drivers and which can be rebuilt as compatible vendor modules.
4. Build the kernel and matching modules, check the boot image layout and module ABI, then package a recovery ZIP.
5. Test the image on the phone before treating it as a usable kernel for an Android 17 ROM.

## Build environment

Host build tools and `libdw-dev` were installed on 2026-12-14. GKI configuration succeeds with the workspace LLVM 17 toolchain and system GCC for host utilities. The RMX1931 touch fragment has been merged into `../kernel-out/android17-gki/.config`, and Kconfig retained the requested RMI4, SM8150, SPMI, regulator, I2C, and GPI DMA symbols. The kernel `Image.gz`, full arm64 `dtbs` target, and `modules` all build successfully.

## Initial driver port inventory

The legacy `samurai_defconfig` enables several Qualcomm downstream and OPlus-specific areas that need individual review before any source is copied:

- Touch input: `TOUCHPANEL_OPPO`, Synaptics S3706, and touch IRQ QoS.
- Display and media: downstream SDE/MDSS logging and rotator options, MSM VIDC, and NPU support.
- Power/platform: downstream QPNP display regulators, PMIC and haptics support, bus scaling, subsystem restart, and Qualcomm messaging/services.
- Connectivity: downstream NFC NQ, Bluetooth power, and the phone's WLAN stack/modules.

The 6.18 tree has upstream SM8150 and DRM/MSM platform code, but the legacy symbol list is not itself a compatibility map. Each required function needs to be matched to an upstream driver, a separately rebuilt vendor module, or a source port. Android GKI also means the device configuration and vendor module ABI must be planned together.

## Configuration comparison

A preliminary exact-name scan found 259 enabled symbols from the old `samurai_defconfig` that do not exist under the same Kconfig name in 6.18. This is a triage list, not a list of confirmed missing features: upstream symbols may have different names, features may be built in by default, or downstream features may have been removed. See `../android17_kernel_symbol_gaps.txt` for the full list. The next pass must classify each phone-required item against the actual source and the device's running modules.

## First feature: touchscreen reference

Read from the connected RMX1931 running the known-good 4.14 kernel:

- Android identifies it as product `RMX1931L1`, model `RMX1931`, board `msmnile`, build device `samurai`.
- The built kernel config enables `TOUCHPANEL_OPPO`, `TOUCHPANEL_SYNAPTICS`, and `TOUCHPANEL_SYNAPTICS_S3706`; the separate upstream Synaptics DSX option is disabled.
- The live input device is named `touchpanel`, is a direct input device, and reports a 10-slot multitouch range with X 0–1079 and Y 0–2399.
- The old S3706 driver and OPlus touch framework are under `drivers/input/touchscreen/oppo_touchscreen/`.

This identified the touchscreen feature. TWRP later provided the device DTBO, so we have its hardware properties. The lowest-risk first attempt is to use the 6.18 in-tree Synaptics RMI4 driver for basic touch, then add OPlus-specific behavior only if the Android ROM needs it.

### Touchscreen hardware values recovered from the phone

I copied the `boot` and `dtbo` partitions read-only while TWRP was running. The running TWRP base tree reports `qcom,sm8150-mtp`, so it is generic; the phone-specific data is in DTBO overlay entry 0. Its touch node is `synaptics19081@20` with `compatible = "synaptics-s3706"`:

- I2C address: `0x20`; overlay targets the SM8150 GENI I2C bus `qupv3_se17_i2c`.
- IRQ GPIO: TLMM GPIO 122 (`irq-gpio` flags `0x2008`); interrupt specifier is GPIO 122, flags 0.
- Reset GPIO: TLMM GPIO 54 (flags `1`).
- Supplies: `vdd_2v8-supply` and an `enable1v8_gpio` reference to PM8150L GPIO5.
- Panel/display maxima: 1080 × 2400; 15 TX and 34 RX; 10 contacts.
- Panel identifies as S3706, `tp_type = 8`.

The exact DTBO blobs and pre-test partition backups are retained under `kernel-out/rmx1931_reference/`. I extracted the 503,898-byte base DTB from the saved boot image to `kernel-out/rmx1931_reference/stock-base-from-boot.dtb`. The original DTBO entry 0 applies successfully to this stock base. The saved originals were used to restore the phone after the first 6.18 test did not boot.


## OnePlus reference and first touch config

The upstream Linux device tree for OnePlus 6 uses the in-tree `syna,rmi4-i2c` driver with an S3706B controller at I2C address `0x20` and Function 12. That supports reusing 6.18's existing RMI4/F12 path as our first RMX1931 touch bring-up rather than copying the approximately 18,000 lines of OPlus touch framework and chip driver. The OnePlus touchscreen GPIOs and rails are different, so only the driver model is shared; RMX1931 electrical settings come from our own DTBO. The Android 17 tree already includes RMI4 core, I2C transport, and F12 support.

A first device config fragment is now at `arch/arm64/configs/rmx1931_touch.fragment`. It enables the SM8150 pin controller, Qualcomm SPMI PMIC GPIO/regulator stack, GENI I2C/GPI DMA path, input events, and in-tree RMI4 I2C/F12 support. The fragment has been merged into the generated GKI config and all requested symbols remained enabled after Kconfig resolution.

### Touchscreen first-pass implementation

- Added `arch/arm64/configs/rmx1931_touch.fragment` to enable GENI I2C, Qualcomm GPI DMA, and the in-tree Synaptics RMI4 I2C/F12 driver.
- Added `arch/arm64/boot/dts/qcom/sm8150-realme-samurai.dts`, based on the 6.18 SM8150 MTP board and the phone-specific values recovered from its DTBO. The initial version used I2C17 address `0x20`, GPIO122 falling-edge IRQ, GPIO54 reset, PM8150 L17 supply, PM8150L GPIO5 active-low 1.8 V enable and RMI F12. See the updated polarity, IRQ and timing above.
- Registered the MTP-based prototype DTB in `arch/arm64/boot/dts/qcom/Makefile` and enabled `-@` for its output.
- Compiled the prototype as part of the full `dtbs` build. It is **not compatible with the phone's stock DTBO**: that overlay needs 152 external labels, 144 of which are absent from the upstream MTP-based tree. `fdtoverlay` therefore fails with `FDT_ERR_NOTFOUND`. The prototype DTB is not used by the recovery package.

The OnePlus example is being used only as evidence that S3706-family hardware can use RMI4/F12. The OnePlus board wiring is different and was not copied.

### First kernel build and recovery package

- Built `Image.gz`, all arm64 device trees, and configured modules with the merged GKI + RMX1931 touch config using workspace LLVM 17 and GCC 15 host tools.
- Kernel image: `../kernel-out/android17-gki/arch/arm64/boot/Image.gz` (15 MiB). RMX1931 DTB: `../kernel-out/android17-gki/arch/arm64/boot/dts/qcom/sm8150-realme-samurai.dtb` (92 KiB). The GENI I2C source change compiled as part of this build.
- Built 109 `.ko` files. These are not installed by the first recovery ZIP; the Android ROM will need matching modules for any modular drivers it uses.
- Extracted the stock base DTB from the saved boot image. All 152 external symbols required by the phone's DTBO entry 0 resolve against it. Both stock DTBO entries apply successfully to this base.
- Patched copies of both DTBO entries so `synaptics19081@20` binds to `syna,rmi4-i2c`, with F01/F12 child nodes, the phone's GPIO122 IRQ/GPIO54 reset, its PM8150 L17 supply, and a fixed 1.8 V regulator on PM8150L GPIO5. The merged result from the two patched entries applies successfully to the saved stock base and contains the RMI4 node and regulator.
- Repacked a 24 MiB test DTBO image with the original two entry records and patched overlay blobs. The original 24 MiB DTBO image is retained beside it as `dtbo-from-twrp.img` and also included in the ZIP as `dtbo-stock.img`.
- Created `../kernel-out/Realme_X2_Pro_RMX1931_Android17_6.18.39_RMI4_test.zip` from the existing RMX1931 AnyKernel3 installer. Its kernel image uses the extracted stock base DTB (not the MTP prototype), and its installer checks the DTBO block path before writing boot and DTBO. The ZIP contains the stock DTBO for recovery and passes `unzip -t`.
- Created `../kernel-out/Realme_X2_Pro_RMX1931_Restore_Stock_DTBO.zip`, which restores only the saved stock DTBO from TWRP.
- The package was installed through TWRP on 2026-12-14. Readback confirmed that the boot image contained the exact `Image.gz-dtb` bytes from the ZIP and that the flashed DTBO matched `dtbo-rmi4-test.img` byte-for-byte. The phone stalled at the boot logo and did not complete Android startup.
- Restored both the pre-test boot and DTBO images from `kernel-out/rmx1931_reference/preflash-2026-12-14/`. Readback matched both backups byte-for-byte. Android then booted with `sys.boot_completed=1`, release `14`, and kernel `4.14.348-openela-perf+`.
- The boot failure cause has not been diagnosed. The test ZIP does not install its 109 built `.ko` modules, and it was tested against the phone's existing Android 14/vendor image rather than a matching Android 17 ROM and module set. Do not repeat the same flash as a boot test until the image, device tree, and required module/ROM compatibility are reviewed.

### Follow-up diagnosis (2026-12-14)

- After rollback, the phone is online and reports Android 14 / vendor API 34, `sys.boot_completed=1`, and `4.14.348-openela-perf+`.
- The failing 6.18 `.config` had generic UFS platform support but did **not** enable `CONFIG_SCSI_UFS_QCOM`. The device's SM8150 base tree uses `qcom,sm8150-ufshc` / `qcom,ufshc`; the 6.18 tree contains the Qualcomm UFS variant driver. Missing it is a concrete boot-critical configuration gap and a plausible reason Android could not mount storage, but the boot-logo hang alone does not prove it was the only cause.
- The legacy 4.14 device config also enables downstream Android hardware drivers absent from the first GKI config, including `QCOM_KGSL`, `MSM_VIDC_V4L2`, `IPA3`, `RMNET_IPA3`, and OPlus S3706 touch. The 6.18 config has the in-tree RMI4 touch path, but the old Android 14 vendor stack and its 4.14-specific drivers/modules are not a valid compatibility target for this GKI build.
- The stock base DTB contains a `ramoops` reserved-memory node. The GKI config already has `PSTORE_RAM` and pstore console support, but Android's unprivileged ADB shell could not read `/sys/fs/pstore`; no failed-boot dump has been collected.
- Added `CONFIG_SCSI_UFS_QCOM=y` to `arch/arm64/configs/rmx1931_touch.fragment` and merged it into `../kernel-out/android17-gki/.config`. No new ZIP was made or flashed. The attempted incremental `Image.gz modules` rebuild stopped because Clang treated existing frame-size warnings in `crypto/ecc.c:vli_mmod_fast` and `fs/coredump.c:vfs_coredump` as errors (`-Werror=frame-larger-than`, 2048-byte limit). Log: `../kernel-out/android17-gki-ufs-rebuild.log`. Resume by checking the earlier successful build flags and reproduce them for the rebuild, then confirm `CONFIG_SCSI_UFS_QCOM=y` and that the Qualcomm UFS driver is linked into the kernel.
- Next boot investigation should use a kernel/image paired with the intended Android 17 ROM and matching modules. If another controlled test is later approved, arrange access to ramoops/serial logs first; do not treat the initial logo hang as a diagnosed kernel panic.

### UFS-enabled rebuild follow-up (2026-12-14)

- Resumed after shutdown; the `Common` volume was unmounted and was mounted again before work continued.
- Rebuilt `Image.gz` and modules with the workspace LLVM 17 toolchain after synchronizing Kconfig for Clang. The command used `KCFLAGS=-Wno-error=frame-larger-than` so existing stack-frame warnings remained visible without stopping this local build; source and saved config do not disable those warnings.
- Build completed. `CONFIG_SCSI_UFS_QCOM=y`, `kernel/drivers/ufs/host/ufs-qcom.ko` is listed in `modules.builtin`, and `ufs_qcom_probe` / `ufs_qcom_init` are present in `vmlinux`.
- New compressed kernel: `../kernel-out/android17-gki/arch/arm64/boot/Image.gz`, 29,104,361 bytes, SHA-256 `05f75bf09484910daffa9e13a0fd74060d14c85898c63aa5860a25a8f53bbf1f`. Build log: `../kernel-out/android17-gki-ufs-rebuild.log`.
- TWRP was connected during this resume. `/sys/fs/pstore` was empty. No new recovery ZIP was made and nothing was flashed. The previous failing ZIP remains unchanged.
- Remaining device support is incomplete: the first config did not port the legacy Qualcomm KGSL/display stack, MSM video, IPA/RMNET, or the OPlus touch framework. The S3706 in-tree RMI4 path and Qualcomm UFS are only parts of the port; Android 14 vendor compatibility and Android 17 ROM/module pairing remain unverified.

### Second boot failure and verified recovery (2026-12-14)

- The subsequent boot-only UFS diagnostic ZIP was installed through TWRP. Its kernel payload matched the readback and the DTBO stayed original. The phone stalled at the boot screen again. The diagnostic boot partition SHA-256 was `d0d689b05ba1e3a8bfd38b664bcfd0649b8e575b96a18f266944b2f01d1d943d`. Both 6.18 ZIPs have now failed on this phone.
- On the next recovery entry, pstore was mounted and ramoops registered at `0xb7e00000` but there were no entries or `/proc/last_kmsg`. The point of failure remains unknown.
- TWRP could not see the staged backup under `/sdcard`. Copied `../kernel-out/rmx1931_reference/preflash-2026-12-14/boot.img` to recovery tmpfs, verified the SHA-256 and target, and restored boot alone. Boot readback matched `b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`. DTBO still matched `76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`. Android 14 reported `sys.boot_completed=1`, boot animation stopped, kernel `4.14.348-openela-perf+`.

### Storage dependencies and device tree review

- Applying each original overlay separately to the saved base enables the UFS host at `1d84000` and its PHY at `1d87000`. The host driver requests `ufsphy` in `drivers/ufs/host/ufs-qcom.c`. The diagnostic config omitted the QMP PHY and Qualcomm clock framework. The stock PHY and clock nodes use `qcom,ufs-phy-qmp-v4` and `qcom,gcc-sm8150-v2`. The corresponding 6.18 drivers match `qcom,sm8150-qmp-ufs-phy` and `qcom,gcc-sm8150`. These are concrete storage blockers. They do not establish how far the kernel ran.
- The diagnostic config also drifted to generic KASAN with CFI and shadow call stack disabled. For a separate local build, used the same LLVM 17 settings for `gki_defconfig`, merged `rmx1931_touch.fragment` and `rmx1931_storage.fragment`, then ran `olddefconfig` under LLVM. Output in `../kernel-out/android17-storage` retains hardware tag KASAN, CFI, shadow call stack and all 15 requested storage settings built in.
- Seven driver objects compiled with normal warning settings. See `../kernel-out/android17-storage-objects.log`. No full image or ZIP was produced from this configuration.
- Next local work should map the board's actual UFS supplies, reset, clocks, power domains and IOMMU to the 6.18 SM8150 description and resolve the bootloader overlay handoff. Merely renaming the compatible strings would leave different clock IDs, reset names and resource layouts. Arrange early boot diagnostics before another device attempt.

### GENI I2C probe retry

The community Realme X2 Pro Linux port reports that the S3706 controller did not probe until Qualcomm GENI I2C GPI DMA initialization could retry when the DMA provider was not ready. I carried that narrow behavior into `drivers/i2c/busses/i2c-qcom-geni.c`: when a device has a `dmas` property but requesting its TX or RX channel returns `-ENODEV`, return `-EPROBE_DEFER` so the driver can retry after provider registration. This source change compiled in the full kernel build; runtime behavior has not been checked on the phone.
What the 4.14 excerpts show

Every sampled state uses 540-wide pipes. In the kick samples there are two groups, both 540 wide by 2400 high: IDs 1 and 2 (stride 4320, source X offsets 0 and 540), and IDs 11 and 12 (stride 4352). In the live read, which is Android's UI, the sources are again 540 wide (0x021c), and the right mixer carries bit 31 (0x8000003e). So even once the kernel owns the buffer, 4.14 gives each mixer its own half-width pipe. The 6.18 setup, one 1080-wide pipe feeding both mixers, is the difference.
Stride isn't a lead. 4.14's own pipes use stride 0x1100 (4352), the same padded stride as 6.18. The format word differs only in the alpha-fetch bit (0x237ff against 0x236ff), which is expected from different frame buffers and not relevant to a grey pattern.

Caveats

I'm assuming IDs 1 and 2 are VIG0 and VIG1 and IDs 11 and 12 are DMA2 and DMA3, going by the enum order in this tree. The 4.14 numbering isn't normalized, so treat that as likely, not verified.
I haven't decoded which pipes are active. The kick-sample route word 0x01000000 and the live word 0x09b80080 need decoding with the downstream layer map. Have Codex do that before declaring any pipe active.
Android's UI layout is not the kernel's grey pattern, and downstream SDE splits at the mixer boundary by design. None of this shows that a single pipe across two mixers is invalid on this hardware.

Next
The source-only read-only patch is still next. One idea to ask Codex to assess, given your complaint about so many flashes: add the mixer-boundary split as a runtime switch (default off) that the initramfs can turn on before the pattern write. That would let the same image run the read-only measurements and the split test in separate boots, with no reflash between them. Whether the split can be switched on safely at runtime, without a full modeset, is not something I've checked. Codex would need to evaluate it.

## Review of the latest routing note — 2026-12-21

The historical port record is intact above; the latest note is appended,
not a replacement. Its main observation is supported: kick samples contain
540-pixel-wide source records for IDs1/2 and11/12, and the live read has
540-pixel-wide nonzero source records for IDs11/12. The live read is a
different UI state, however: ID12 reports `0x0054021c` (84 high × 540 wide),
not a full-screen 2400-high source.

Two qualifications are required:

- 4.14 does **not** use one stride everywhere. IDs1/2 in the kick samples
  use `0x10e0` (4320), while IDs11/12 use `0x1100` (4352), which matches
  the recorded 6.18 padded stride. Therefore stride is not ruled out by
  the comparison; it is simply not a single uniform difference.
- `0x237ff` versus `0x236ff` differs by the alpha-fetch bit for the selected
  comparable fields, but IDs11/12 also carry frame-format/fetch bits in
  `0x800237ff` and use a different unpack value. Compare the same logical
  pipe and workload before calling the format difference irrelevant.

The route words `0x01000000` and `0x09b80080` remain undecoded against the
downstream layer map. They support further investigation but do not by
themselves prove which physical SSPP is active or prove that a single
full-width 6.18 source is invalid.

## Source-only diagnostic implementation — 2026-12-21

Frame samples report the core performance vote, maximum core clock, and MDP
`core` clock rate. Existing DSI FIFO/interrupt sampling remains a first-kick
0/10/50/100 ms series; per-kick coverage is not complete.

Correction after source review: the DCS helper was removed. It bypassed the
command mutex, and normal DCS transfer preparation changes link clocks,
DSI_CTRL, and CMD_DMA_DONE interrupt masking. It cannot be described as a
passive no-write diagnostic. First-frame/end-of-hold panel reads remain
outstanding. See [CONTRIBUTING.md](./CONTRIBUTING.md) for current limitations.

The local Clang 17 toolchain exists under `../toolchain/rootfs`; the earlier
missing-toolchain conclusion was incorrect. The project display compile and
functional checks now pass via `bash tools/rmx1931/check-display.sh`. No new
boot image or restore ZIP was generated and no flash was performed.

User-reported observations (not correlated to an identified run): the strip
changes position between boots, stays fixed during a hold, appears on the
right half, and contains TV-static-like dots. No cause is inferred from this
uncorrelated report.

## End-of-hold intervention and bounded kick capture — 2026-12-22

Supersedes the earlier deferred-DCS status. The implementation retains the
first 16 per-host CTL-start status/FIFO/interrupt samples and exposes them in
passive frame snapshots. Full chain snapshots still cover the first three
starts and process-context phase reads; no routing or plane-split change is
included. Sampling overhead exists and a CTL start is not proof of payload
delivery or panel acknowledgement.

The separate `rmx1931_panel_read` endpoint performs one fail-fast sequence of
`0x0A`, `0x0E`, `0x0F`, `0x05` per active host per boot. It uses host device
and command mutex trylocks and records each attempted command's result and
before/after DSI words. Initramfs invokes it only after saving the held
snapshot, with a five-second userspace timeout. Normal transfer control,
interrupt, readback and clock writes are explicitly an intervention. The
independent 90-second recovery process is unchanged. A userspace timeout
cannot guarantee cancellation of a blocked kernel operation.

Exact first-kick hardware clock rate is not collected in the CTL hook:
clock-framework queries may sleep. Kick software votes are recorded; live
phase snapshots collect the hardware rate and label validity explicitly.
See [CONTRIBUTING.md](./CONTRIBUTING.md) for the pre-test interpretation table.
No hardware test or flash is implied by this implementation.
