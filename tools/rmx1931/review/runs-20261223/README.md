# RMX1931 display handoff — 23 December 2026

Read the [decision record](../display-plan.md) and [run index](../saved-runs.txt).
No run displayed the four bands. The final device state was verified original
Android 14, not the diagnostic kernel.

| Boot ID | Change | Visual observation |
|---|---|---|
| f0d40d68080c | Solid fill instead of normal fetch | Grey line then black |
| c2a22b6634eb | Normal pattern, software MDP trigger | Logo and line persisted |
| cb2bc62162d3 | Disable TX EOT append, IRQ timestamps | Brief green bottom line then black |
| 799a003607e6 | Same kernel, redraw after brightness | Grey line then black |
| 2a6e35ce7823 | Sample DSI during redraw | Black after logo |
| d0feae160e91 | Pulse command FIFO reset after successful DMA | Grey line then black |
| f70aa37653ca | Direct FIFO for held-end reads only | Logo with partly garbled line persisted |

Each folder contains a lossless serial capture and the original package
manifest (hashes for local build artifacts, not the log). No boot images,
restore ZIPs or partition backups are included. Build logs have the workspace
prefix normalized. The [fill patch](../fill.patch) records the retired override.
The current source corresponds to the final diagnostic, not every earlier build.

From the kernel root, run `python3 tools/rmx1931/review/index-runs.py --archived`.
Compare the uncompressed SHA-256 values with the index. Older December 22
entries in the index refer to earlier local captures. For the event timeline,
decompress a run with gzip -dc into a temporary file and pass its path to
[frame-timeline.py](../frame-timeline.py). Partial snapshots are marked;
do not infer a missing event from an incomplete serial section.

**Next investigation:** DSI was busy during every sampled redraw interval.
That does not prove panel acceptance. Compare lane and bus-turnaround state
before cleanup on successful versus timed-out reads. The FIFO read failed at
0x0C with status 0x13, also seen on memory DMA. Do not attribute the visual
difference to an intervention that ran only after the hold. Use the
[batch procedure](../../README.md#consecutive-display-diagnostics-in-twrp)
for subsequent tests; transition ZIP generation was tested offline only.
