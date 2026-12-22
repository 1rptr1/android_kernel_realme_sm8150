# Two-mixer split candidate: four findings — 2026-12-22

Source-only investigation and compiled candidate. **Not flashed.** Android
14 remains the last verified installed system. The request also explicitly
asks for review of the diff/findings before flashing; this document is that
handoff. Visible four grey bands are the success criterion; no line/black
does not count as success.

## Review follow-up: seam and REC1 visibility

The split call is in `dpu_crtc_atomic_check`, after resource assignment and
`_dpu_crtc_check_and_setup_lm_bounds`, inside its visible-plane loop before
performance validation. It is not the earlier DRM plane-check callback.
Therefore the first-modeset seam comes from newly assigned LM bounds, not
from old/unassigned plane-check state. Two new CRTC-state software fields
save that check's mixer count/seam. `dpu_crtc_atomic_begin` logs them once per
enabled CRTC commit alongside the active count/seam, with timestamp and
`check_point=post-resource-assignment`. Speculative/test-only checks do not
emit that commit line. USB replay retains the line (one-shot replay timing
still limits visibility of later commits).

Added passive SmartDMA-capable SSPP range 0x160..0x17c, kind5, which includes:

| Offset | Register |
| --- | --- |
| 0x160 | REC1 OUT_SIZE |
| 0x164 | REC1 OUT_XY (absolute destination X) |
| 0x168 | REC1 SRC_XY |
| 0x16c | REC1 SRC_SIZE |
| 0x170 | MULTIRECT_OPMODE |
| 0x174 | REC1 SRC_FORMAT |
| 0x178 | REC1 UNPACK_PATTERN |
| 0x17c | REC1 SRC_OP_MODE |

The same bounded reader supplies kick and live/held snapshots. Existing CTL
sampling already includes EXT3 at 0xa0/0xa4 (kind7); the earlier shortened
excerpts omitted it, not the actual reader. No duplicate CTL reads were added.
There are no new hardware writes in this diagnostic sampling. Successful
future snapshots must have `overflow=0`; inactive-pipe REC1 words may be stale.
These diagnostics add overhead but do not change the panel intervention or
recovery sequence. The only functional candidate change remains the gated
split; REC1 reads, software check metadata, commit log and replay filtering
are explicitly diagnostic additions requested in review.

## 1. Actual timing of the 0/10/50/100 ms series

Important correction: `dsi_trace_series_start()` runs in host power-on before
stream setup and reset, not at the first CTL start. The sample labels are
targets relative to that origin. `kick_ns` is initially zero and later names
the first command-DMA trigger (panel initialization), not the first pixel
CTL start. No requested 0/10/50/100 ms series after the first pixel CTL kick
was captured. Do not relabel these as post-frame measurements.

Below, delta is to the earliest nonzero logged command-DMA `kick_ns` in that
run. Values are raw hex; bit7 is CMD_MDP underflow, bit10 is CMD_DMA underflow.
The source events below are from the three unchanged raw run logs cited in
[hardware report](hardware-runs-20261222.md).

| Run / visual | Target ms | Sample ns | Delta DMA-kick ms | Status | FIFO | Interrupt | bit7 / bit10 |
| --- | ---: | ---: | ---: | --- | --- | --- | --- |
| 1 persistent line/logo | 0 | 1128888072 | -94.208906 | 00000000 | 99991390 | 00000500 | 1 / 0 |
| 1 | 10 | 1152210728 | -70.886250 | 00000000 | 11111010 | 02000200 | 0 / 0 |
| 1 | 50 | 1184022655 | -39.074323 | 00000000 | 11111010 | 02000200 | 0 / 0 |
| 1 | 100 | 1236030572 | +12.933594 | 00000000 | 11111010 | 02000200 | 0 / 0 |
| 2 brief line then black | 0 | 791018124 | -92.151979 | 00000005 | 88881390 | 00000500 | 1 / 0 |
| 2 | 10 | 812604322 | -70.565781 | 00000000 | 11111010 | 02000200 | 0 / 0 |
| 2 | 50 | 848099166 | -35.070937 | 00000000 | 11111010 | 02000200 | 0 / 0 |
| 2 | 100 | 896037864 | +12.867761 | 00000000 | 11111010 | 02000200 | 0 / 0 |
| 3 no line | 0 | 764706666 | -95.820000 | 00000005 | 88881390 | 00000500 | 1 / 0 |
| 3 | 10 | 788505572 | -72.021094 | 00000000 | 11111010 | 02000200 | 0 / 0 |
| 3 | 50 | 820015833 | -40.510833 | 00000000 | 11111010 | 02000200 | 0 / 0 |
| 3 | 100 | 872023489 | +11.496823 | 00000000 | 11111010 | 02000200 | 0 / 0 |

First DMA-trigger ns: 1223096978 / 883170103 / 860526666.
First CTL-start sample ns: 1436259947 / 1096315624 / 1060399478.
Relative to first CTL start, the four deltas in ms are respectively:

- Run 1: -307.371875, -284.049219, -252.237292, -200.229375.
- Run 2: -305.297500, -283.711302, -248.216458, -200.277760.
- Run 3: -295.692812, -271.893906, -240.383645, -188.375989.

Bit7 is set in the pre-reset startup sample in all three runs, but clear in
the later three startup samples and all retained immediate CTL samples.
Bit10 is never set in this series. This does not show whether either bit
sets later after a pixel kick. Worker counters remain separate evidence.

## 2. Android 14 clock/vote attempt: no result

Exact command attempted (ADB serial pinned):

```sh
adb -s a946c58b shell 'dumpsys power | grep -E "mWakefulness=|Display Power"; su -c "cat /sys/kernel/debug/clk/clk_summary | grep -i mdp; find /sys/kernel/debug/dri -maxdepth 5 -iname \"*core_perf*\""'
```

Output included `mWakefulness=Dozing` and
`/system/bin/sh: su: inaccessible or not found`, exit 127. No root/debugfs
clock or core_perf value was obtained. Per the requested exception, screen-on
and animation sampling were skipped rather than changing root or waking the
phone without useful debugfs access. No 4.14/6.18 vote comparison is claimed.

## 3. Route table, raw words and source rectangles

Compared local downstream `sde_hw_ctl.c:sspp_reg_cfg_tbl` and
`sde_hw_mdss.h:enum sde_sspp` with this tree's
`dpu_hw_ctl.c:ctl_blend_config` and `dpu_hw_mdss.h:enum dpu_sspp`.
Common IDs 1..12 and their fields agree. Cursor/newer DMA IDs do not all
agree, so do not apply this mapping blindly to every enum. This verifies the
available source tables, not a binary-level proof of the saved kernel build.

Register indices 0/1/2/3 mean LAYER/EXT1/EXT2/EXT3, offsets for LM0
0x000/0x040/0x070/0x0a0, with +4 for LM1. LAYER border is bit24.
Rect0 fields in LAYER use three bits plus the stated EXT1 high bit; other
fields have four bits. Zero means unstaged. Code n means stage enum n-1;
code2 is enum1, DPU/SDE_STAGE_0, the first blend stage (not BASE).

| Pipe / common ID | Rect0 field | EXT1 high bit | Rect1 field |
| --- | --- | --- | --- |
| VIG0 / 1 | LAYER[2:0] | 0 | EXT3[3:0] |
| VIG1 / 2 | LAYER[5:3] | 2 | EXT3[7:4] |
| VIG2 / 3 | LAYER[8:6] | 4 | EXT3[11:8] |
| VIG3 / 4 | LAYER[28:26] | 6 | EXT3[15:12] |
| RGB0 / 5 | LAYER[11:9] | 8 | unavailable |
| RGB1 / 6 | LAYER[14:12] | 10 | unavailable |
| RGB2 / 7 | LAYER[17:15] | 12 | unavailable |
| RGB3 / 8 | LAYER[31:29] | 14 | unavailable |
| DMA0 / 9 | LAYER[20:18] | 16 | EXT2[11:8] |
| DMA1 / 10 | LAYER[23:21] | 18 | EXT2[15:12] |
| DMA2 / 11 | EXT2[3:0] | none | EXT2[19:16] |
| DMA3 / 12 | EXT2[7:4] | none | EXT2[23:20] |

Source offset 0x000 holds height/width, 0x008 holds source Y/X, and 0x010
holds destination Y/X. Downstream capture explicitly adds src_blk.base;
upstream source block is at SSPP base. Both report source-relative offsets.

4.14 source: `capture-21c360884542-routing-20261221T123620Z/sspp-mixer-routing.txt`.
Each listed word set occurs on both mixers at CTL id1:

| Snapshot | LAYER / EXT1 / EXT2 / EXT3 | Decode |
| --- | --- | --- |
| kick slots0/1, first start before/after | 01000000 / 00000000 / 00000022 / 00000000 | DMA2/id11 + DMA3/id12, rect0, code2/STAGE_0. |
| kick slots2/3, second start before/after | 01000000 / 00000000 / 00000000 / 00000000 | Border only; none of the common pipe fields staged. |
| kick slots4/5, third start before/after | same as slots2/3 | Same: do not infer active pipes from stale SSPP dimensions. |
| live read | 09b80080 / 00000000 / 00345634 / 00000000 | Complex UI staging, decoded below; not the grey pattern workload. |

**Correction:** EXT2=0x22 does not occur at every kernel-owned kick sample.
Do not describe all later kicks as preserving this two-DMA staging.

ID11 source-X is present: slots0..5 all have source XY `0x0000021c`:
X=540, Y=0. Source size `0x0960021c`: 540x2400; destination XY also X=540.
ID12 source/destination XY are 0,0 with the same 540x2400 size. Both have
stride `0x1100` (4352). Thus the IDs' left/right assignment is opposite to
assuming ID11 is the left half. VIG0/1 IDs1/2 are not staged in those words.

The 4.14 live UI read on both mixers stages:

| Pipe | Code / stage enum | Rect0 source (x,y,w,h) |
| --- | --- | --- |
| VIG2/id3 | 2 / 1 (STAGE_0) | 1110,224,1009,4486 |
| VIG3/id4 | 2 / 1 (STAGE_0) | 101,224,1009,4486 |
| DMA0/id9 rect0 and rect1 | 6 / 5 (STAGE_4) | rect0: 0,0,540,84 |
| DMA1/id10 rect0 and rect1 | 5 / 4 (STAGE_3) | rect0: 0,0,540,84 |
| DMA2/id11 rect0 and rect1 | 4 / 3 (STAGE_2) | rect0: 0,0,540,2400 |
| DMA3/id12 rect0 and rect1 | 3 / 2 (STAGE_1) | rect0: 0,0,540,84 |

Rect1 geometry was not captured: its staged code cannot supply that missing
rectangle. Raw rectangle registers are not proof of buffer ownership or
uninterrupted delivery, and the live UI may use scaling unlike the pattern.

6.18 held words in the three runs: each mixer at CTL id1 has
`01000002 / 00000000 / 00000000 / 00000000`. Decode: VIG0/id1 rect0,
code2/STAGE_0 on both LM0 and LM1; no rect1 staged. Source and destination
XY `0x00000000`, size `0x09600438` = 1080x2400, stride `0x1100`.

Reproduce the common-field decode with [script](decode-common-routes.py):

```sh
python3 tools/rmx1931/review/decode-common-routes.py 0x01000000 0 0x22 0
python3 tools/rmx1931/review/decode-common-routes.py 0x01000002 0 0 0
python3 tools/rmx1931/review/decode-common-routes.py 0x09b80080 0 0x00345634 0
```

## 4. Existing second-pipe path and minimal candidate

`dpu_plane_try_multirect_parallel()` assigns `r_pipe->sspp = pipe->sspp`,
left RECT_0/right RECT_1, PARALLEL mode. It does not reserve another SSPP.
The physical-plane atomic path returns E2BIG if multirect is unsupported.
Only virtual-plane resource assignment can fall back to reserving a second
SSPP. Virtual planes default false here; the held words confirm a solo VIG0.
Do not claim this candidate allocates two separate DMA pipes like 4.14.

The existing split condition only covers max line width/core clock, so it
does not split this 1080-wide plane at the 540-pixel mixer boundary. Mixer
assignment and lm_bounds occur later in CRTC checking, after initial plane
checking. The candidate therefore runs after those bounds exist and before
CRTC performance validation, not by guessing two mixers during plane checks.

Candidate scope: RMX1931 compatible only, physical-plane path only, exactly
two assigned mixers, visible linear RGB, unscaled, integer-source, ROTATE_0,
crossing the real LM0 boundary, with no already-existing source split.
It divides source/destination rectangles at that seam and uses the existing
multirect setup plus normal SSPP validation. Unsupported cases retain the
old path; a failed multirect validation rejects the atomic state, without
silently allocating an unowned second hardware pipe. Other boards, one
mixer, virtual planes, YUV, tiled/UBWC, fractional, rotated/scaled and
non-crossing planes are not changed by this experiment.

For the full-screen diagnostic, the intended rectangles are left
(0,0,540,2400) and right (540,0,540,2400) on VIG0 rect0/rect1. Expected
staging adds VIG0 rect1 code2 in EXT3, i.e. `EXT3=0x2`, while LAYER remains
`0x01000002`. Actual programming must be verified in a later approved run.
This isolates the mixer-boundary split using existing second-rectangle
plumbing; using two separate SSPPs would be an additional change.

No DSI packet/PPS, clock policy, error/reset handler, diagnostic read order,
or display-init/panel-read control flow was changed by the candidate.
Diagnostics now add REC1 visibility and commit-log replay, with their known
limitations and overhead.

## Review deliverables

- [Candidate-only diff](mixer-boundary-split.patch).
- [Latest build log](build-split-rec1.log).
- [Package list](split-package.md).

Build and package checks passed; no new flash was performed. Existing host
observer/report edits from the prior hardware test are unrelated local
changes and are excluded from the candidate-only kernel diff.
