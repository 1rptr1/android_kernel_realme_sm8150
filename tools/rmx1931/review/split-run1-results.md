# Split candidate hardware result — 2026-12-22

**Outcome: did not show four grey bands. Original Android 14 restored and
boot-complete.** One test boot, no additional experiment or behavior change.

## Image and preflight

Candidate boot SHA-256:
`1ee59db7c4c3b54bed2cd623844a8873f58fef3bb2ef35bdbe7848b60f91b631`.
Diagnostic ZIP: `7afad26001a533592fa0e7dd841a47e4cc217ccc1a9a4a2d9f7b1a1db9e1fd48`.
Paired restore ZIP: `cd4f3b09b9a332167ccc2c6ca05d95f53734fc7ee04e5d1537cd348b86fac298`.

The user asked to continue after publication of the review candidate; Codex
announced one split test, entered TWRP from restored Android 14, verified
TWRP 3.7.0_12-0/RMX1931L1, boot size 100663296, original boot and DTBO hashes,
and the exact transferred ZIP pair. Diagnostic installer readback and an
independent boot hash check passed. DTBO was not written.

## Visual evidence

User report during this run: “2mm grey gibberish band and it is staying with
realme logao”. The supplied photo shows a Realme logo and thin bright band,
not the four-band test pattern. Thickness and persistence are user-reported;
one still photo cannot establish duration or exact physical dimensions.
No film was supplied or reviewed. The photo is the chat attachment
`4590825b-b796-416c-8911-7d536ee4c109/Pasted Image.png`.

## The split was programmed in the sampled state

Captured SPLIT_COMMIT lines report checked and active mixer count 2, seam
540, check point after resource assignment. Thirteen such log lines were
retained by the one-shot replay. Commit messages and CTL starts are different
events and need not have one-to-one counts.

Held VIG0/id1 fields (source-relative offsets, raw hex):

| Offset | Meaning | Value | Decode |
| --- | --- | --- | --- |
| 0x000 | SRC_SIZE rect0 | 0960021c | 540x2400 |
| 0x008 | SRC_XY rect0 | 00000000 | x=0, y=0 |
| 0x00c | OUT_SIZE rect0 | 0960021c | 540x2400 |
| 0x010 | OUT_XY rect0 | 00000000 | x=0, y=0 |
| 0x014 / 0x018 | source addresses | 00002000 / 00002000 | Same base for the two rectangles; X differs. |
| 0x024 | paired strides | 11001100 | 4352 bytes each |
| 0x160 | OUT_SIZE REC1 | 0960021c | 540x2400 |
| 0x164 | OUT_XY REC1 | 0000021c | absolute x=540, y=0 |
| 0x168 | SRC_XY REC1 | 0000021c | x=540, y=0 |
| 0x16c | SRC_SIZE REC1 | 0960021c | 540x2400 |
| 0x170 | MULTIRECT_OPMODE | 00000003 | Both rectangles enabled, parallel mode |
| 0x174 | REC1 format | 000236ff | Raw format |
| 0x178 | REC1 unpack | 03020001 | Raw unpack |
| 0x17c | REC1 source opmode | 80000000 | Raw opmode |

CTL id1: LM0 LAYER 0x000 and LM1 LAYER 0x004 are `0x01000002`.
EXT3 0x0a0 and 0x0a4 are both `0x00000002`. Common field decode stages
VIG0 rect0 and rect1 at code2/STAGE_0 on both mixers. This verifies the
intended same-SSPP rectangle/staging configuration at the sampled times,
not downstream two-DMA equivalence or actual panel payload delivery.
Held snapshot: 978 words, limit 1536, overflow 0.

## Other measurements

- Held CTL starts/PP-done/frame-done callbacks: 14/14/14; 14 FIFO entries
  retained. All retained kick status/FIFO/interrupt words are respectively
  `00000000 / 11111010 / 02000200`. CMD_MDP and CMD_DMA underflow bits are
  clear in those immediate samples; delayed post-pixel-kick coverage is
  still absent, as documented in the prior findings.
- Worker count 0, underflow-worker count 0, last error 0; reset-entry count
  remains 1, last timestamp `742389062 ns`, through the passive snapshots.
- Held hardware MDP clock 200000000 Hz, software core vote 165201120 Hz,
  maximum 460000000 Hz. Exact first-kick hardware rate remains unavailable.
- Sent and held CPU framebuffer readback: 10444800 bytes, both SHA-256
  `af89422ad985859a38fe259fa5897ea8c902cfefac92f67060ca1b42aee924ba`.
  This is not device-side fetch proof.
- Final panel intervention attempted 0x0A: begin `66235026693 ns`, end
  `66559331432 ns`, return -110, length 0. Status changes 0x0 to 0x13;
  FIFO/interrupt remain `11111010 / 02000200`. No valid panel byte and no
  later commands attempted. Subsequent already-attempted aliases are not
  retries. Treat as inconclusive.

## Restoration and next boundary

Timed recovery returned to TWRP. Diagnostic boot and unchanged DTBO hashes
were reverified; the matching restore ZIP was re-transferred and verified.
Restore installer and independent readback matched original boot
`b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`
and original DTBO
`76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`.
After reboot ADB reported Android 14, sys.boot_completed=1, kernel
4.14.348-openela-perf+, boot animation stopped. Recovery success in this run
does not establish lock-independent recovery for a future stalled read.

The same-SSPP split alone did not meet the success criterion in this run.
It was not merely skipped or missing REC1 staging in the held capture.
Do not generalize this into a verdict about a separate-two-SSPP candidate.
No further code change or flash was made after this result.

Raw log in parent workspace:
`kernel-out/capture-1ee59db7c4c3-20261222-c3R05H/run1.log`, SHA-256
`3de1639a12dd913ade41887d680ab7ce16c7e7777b9ff022262a804fbfc341b8`.
[Measurement excerpts](split-run1-measurements.log) retain source timestamps,
phase delimiters, duplicate debugfs aliases, and raw REC1/staging words.
