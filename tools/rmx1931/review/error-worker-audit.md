# Saved-capture error-worker audit — 2026-12-22

Searched the parent workspace's `kernel-out` log/text/JSON files and all
30 top-level `capture-*` directories recursively, using grep's binary-file
exclusion. Initial log/text/JSON search covered 571 files before the build
generated additional files. No `dsi_err_worker:.*status=` matches were found.
This includes saved full text as well as USB replay captures available there;
compressed archives, binary pstore records and other locations were not
decoded or claimed as searched.

Commands run from the kernel repository:

```sh
find ../kernel-out -type f \( -iname '*.log' -o -iname '*.txt' -o -iname '*.json' \) -print0 | xargs -0 grep -nH -I -E 'dsi_err_worker:.*status='
find ../kernel-out -maxdepth 1 -type d -name 'capture-*' -exec grep -rInI -E 'dsi_err_worker:.*status=' {} +
```

The previous init replay filter matched RMX1931 DSI trace prefixes and
selected clock/fault messages, but did not explicitly select this unprefixed
worker line. It could be dropped unless its surrounding log prefix happened
to match the generic DRM/fault condition. Replay is one-shot and kernel
printing is rate-limited as well. **No matches is inconclusive**, not proof
that no worker/reset occurred.

The source confirms `DSI_ERR_STATE_MDP_FIFO_UNDERFLOW` is `0x0008` and
`dsi_err_worker` calls `dsi_sw_reset` for that bit. Other reset call sites
exist for host power-on and disable. The new per-host software counters,
exported in every passive DSI frame snapshot, avoid relying only on log
retention: worker count, last error state and worker timestamp,
underflow-worker count, reset entry count and last reset-entry timestamp.
Last timestamps are not a complete event history and do not establish
first-frame causality on their own. No reset behavior was suppressed.
