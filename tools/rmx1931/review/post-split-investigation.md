# Post-split source investigation — 2026-12-22

No device access, code-behavior change, new image, or flash in this step.
The last verified device state is restored Android 14. The failed same-SSPP
split does not establish whether a two-separate-SSPP change would work.

## 1. DSC/PPS and DSI configuration comparison

Inputs in parent workspace:

- `kernel-out/capture-21c360884542-routing-20261221T123620Z/4.14-capture-after-startup.txt`
- `kernel-out/capture-1ee59db7c4c3-20261222-c3R05H/run1.log`

Use the later downstream capture, not the earlier splash-state DSI snapshot.
[Comparison script](compare-dsc-dsi.py) joins the last live/read records by
catalog ID and logical offset. These snapshots are not time-synchronized or
equivalent workloads: downstream Android UI versus upstream test pattern.

```sh
python3 tools/rmx1931/review/compare-dsc-dsi.py \
  ../kernel-out/capture-21c360884542-routing-20261221T123620Z/4.14-capture-after-startup.txt \
  ../kernel-out/capture-1ee59db7c4c3-20261222-c3R05H/run1.log
```

All eight PPS blocks (128 bytes) match exactly. Downstream source is a
captured submitted PPS message and upstream source is packed software DSC
configuration, so equality is not proof that either complete message reached
the panel. All 296 common DSC words match: 74 words each for IDs1..4.
IDs1/2 are configured; IDs3/4 are zero in the compared samples.

| DSC logical offset | Meaning | IDs1/2 in both kernels |
| --- | --- | --- |
| 000 | COMMON_MODE | 00000003 |
| 004 | ENC | 003880ca |
| 008 | PICTURE | 04380960 (1080x2400) |
| 00c | SLICE | 021c001e (540x30) |
| 010 | CHUNK_SIZE | 021c0000 (540 bytes) |

Mux selectors by DSC ID match: 0,1,7,7. Their apparent offset difference is
an MMIO-origin difference, not a different physical mux: downstream base
0xae00000 plus 0x82800..0x8280c equals upstream base 0xae01000 plus
0x81800..0x8180c. The base addresses are present in each tree's SM8150 DTS.

DSI logical offsets below already account for downstream physical +4:

| Offset / register | Later 4.14 | 6.18 split held | Interpretation |
| --- | --- | --- | --- |
| 010 DMA_CTRL | 31211101 | 31211101 | Matches |
| 03c CMD_CFG0 | 00000008 | 00000008 | Interleave zero in both later snapshots |
| 054 STREAM0_CTRL | 04390039 | 04390039 | WC=1081, datatype 0x39, VC=0 |
| 058 STREAM0_TOTAL | 09600168 | 09600168 | 2400 lines, 360 compressed pixel clocks |
| 05c STREAM1_CTRL | 04390039 | 00000000 | Downstream programs a duplicate stream descriptor |
| 060 STREAM1_TOTAL | 09600168 | 00000000 | Same difference |
| 1b4 MDP_CTRL2 | 00010006 | 00010006 | Matches |
| 29c VIDEO_COMPRESSION_CTRL | 00000b00 | 00000b00 | Matches; command-mode workload |
| 2a4 CMD_COMPRESSION_CTRL | 39003901 | 00003901 | Stream0 identical; stream1 datatype differs |
| 2a8 CMD_COMPRESSION_CTRL2 | 0000021c | 0000021c | Stream0 slice width 540, stream1 width zero |

The early downstream snapshot had CMD_CFG0=0x00100008 (interleave 1), but
the later kernel-owned snapshot and downstream panel parser use zero. It is
not a confirmed persistent configuration mismatch and is not proposed as a
fix. Likewise, 0x39003901 does **not** have STREAM1_EN bit16 set. The
downstream `dsi_ctrl_hw_cmn_setup_cmd_stream` writes the stream descriptor to
both stream registers unconditionally. Nonzero stream1 fields alone do not
prove that a second active pixel stream is required. Do not copy them blindly.

Other differences are live status/masks: STATUS0 5/0, FIFO 0x1010/0x11111010,
lane status 0x1f00/0x1f1f, trigger 1/0, interrupt 0x02000000/0x02000200.
These are different sampled workloads/states, not automatically wrong
configuration. The comparison narrows the search; it does not prove that the
DSC output stream or lane payload is correct.

## 2. Why repeated 0x9c is still unvalidated

Source path in upstream: host command mutex → manager prepare → RX helper →
maximum-return-size TX → readback clear → DCS-read TX → readback registers →
short-response parser. The TX packet builder takes the requested command
from the message each time; there is no software shortcut intentionally
returning the prior 0x0A byte. TX uses a WC GEM buffer and a publication
barrier before trigger. This does not by itself validate device visibility.

Both trees clear readback using value 1 then 0 with barriers. Upstream
logical RDBK_DATA_CTRL=0x1d0 maps to downstream physical 0x1d4 (+4); data
registers likewise align at upstream 0x68/downstream 0x6c. A simple register
offset mismatch is therefore not established.

Two receive-path weaknesses are confirmed by source:

1. Upstream `dsi_cmd_dma_rx` uses the requested packet size to infer read
   length and never validates the RDBK_DATA_CTRL hardware byte count. The
   downstream common reader checks the count and rejects zero. DMA-done
   alone is not a complete freshness check for panel data.
2. Upstream's temporary `u8 reg[16]` is not initialized; for a one-byte read,
   only one 32-bit register is filled but the copy loop copies 16 bytes.
   The one-byte short-response parser consumes the initialized header/byte
   within the first four bytes, so this defect is not sufficient evidence
   that it caused the repeated `0x9c`. It does invalidate trusting the extra
   copied bytes and should be addressed separately with bounded parsing.

No raw readback header/count was captured per command, so stale hardware,
unexpected response association, or another transaction issue cannot yet be
distinguished. Existing logs are insufficient to declare any of the four
responses a healthy-panel verdict. Run 1 timeout remains inconclusive.

Recommended next diagnostic proposal: retain the once-last intervention,
record raw readback control/count and header words before/after each command,
permute command order, and include 0x0C or a documented panel ID register as
a contrasting read. Validate response datatype, channel, count and length.
Do not assume a generic pixel-format/ID byte is known for this panel without
checking its configuration. Keep that validation separate from a geometry
or resource-allocation experiment. No such code change is implemented here.

## 3. A real two-SSPP candidate is not one more multirect flag

Current physical planes have fixed hardware identities. The late split helper
uses that physical VIG0, and the existing parallel helper intentionally sets
both rectangles' SSPP pointers equal. Merely picking another pointer bypasses
ownership/reservation and could collide with a different plane.

The existing virtual-plane path has resource-managed allocation:

- KMS creates virtual planes only when `dpu_use_virtual_planes` is selected.
- CRTC resource assignment releases/re-reserves SSPPs for its plane set.
- `dpu_plane_virtual_assign_resources` reserves the first SSPP, then tries
  parallel multirect, reserving a second SSPP only if multirect is rejected.
- `dpu_rm_reserve_sspp` prefers DMA for unscaled RGB, then RGB/VIG fallback.
  It does not guarantee DMA2/3 specifically; IDs must be captured and checked.

A proper candidate needs board-scoped virtual allocation, seam splitting
before that assignment with newly assigned two-mixer topology, and a
board-scoped decision to reserve separate SSPPs rather than prefer multirect.
That is a broader resource-policy change than the failed rectangle-only
candidate and needs review, modeset/rollback accounting and validation that
the two pointers/IDs differ. It should replace, not stack blindly on top of,
the physical-plane split helper. Changing unrelated boards or globally
enabling virtual planes is not a narrowly scoped fix.

## Recommended next step

Review the receive-validation diagnostic first; it is a smaller and more
interpretable next experiment than simultaneously changing allocation,
geometry and panel read order. Keep two-SSPP design as a separate candidate.
No new flash is justified solely by these source findings. The failed split
still establishes that REC1 and EXT3 were programmed, not why the panel
failed to show four bands.
