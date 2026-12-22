# Mixer-boundary candidate package — review only

Final candidate directory in parent workspace:
`kernel-out/rmx1931-6.18-diagnostic/1ee59db7c4c3`.
This supersedes the earlier 0767b54ae154, 37383fd3acd7 and 0c6491b01372
builds. It adds REC1 sampling and per-commit check-seam logging/replay.

| File | SHA-256 |
| --- | --- |
| RMX1931-DIAG-6.18.zip | `7afad26001a533592fa0e7dd841a47e4cc217ccc1a9a4a2d9f7b1a1db9e1fd48` |
| RMX1931-RESTORE-4.14.zip | `cd4f3b09b9a332167ccc2c6ca05d95f53734fc7ee04e5d1537cd348b86fac298` |
| boot-diagnostic.img | `1ee59db7c4c3b54bed2cd623844a8873f58fef3bb2ef35bdbe7848b60f91b631` |

All seven SHA256SUMS entries passed. Restore boot payload independently
matches original `b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`.
Neither ZIP replaces DTBO. Only this directory's restore ZIP is paired with
this candidate diagnostic; the older counter-test restore will refuse it.

Built with `bash tools/rmx1931/check-display.sh --image`: ARM64 Image.gz and
modules built; panel sequence/PPS, pattern and replay-filter tests passed.
Editor diagnostics and whitespace checks passed for modified source.
No hardware run or successful four-band display is claimed.

Review [four findings](split-findings.md),
[candidate-only diff](mixer-boundary-split.patch) and
[latest build log](build-split-rec1.log). Unrelated host-observer/report edits from the
previous hardware tests are not in the candidate kernel diff and do not
change the initramfs. The only initramfs change here is replay retention of
the new SPLIT_COMMIT diagnostic; existing panel-read behavior is unchanged.

The split uses one SSPP with two parallel rectangles, not two separate DMA
SSPPs. This is an explicit remaining difference from the first downstream
kick pair. Timed recovery still goes through normal display shutdown; its
previous success does not make it lock-independent.

Not flashed: the same user request asks for diff/findings review before
the next test. Last verified device system remains restored Android 14.
