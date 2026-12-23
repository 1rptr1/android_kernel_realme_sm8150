#!/usr/bin/env python3
"""Summarize saved captures without a phone; never overwrite raw logs."""
import gzip
import hashlib
import sys
import re
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parents[4] / "kernel-out"
archived = "--archived" in sys.argv
if archived:
    root = Path(__file__).resolve().parent / "runs-20261223"
for path in sorted(root.glob("capture-*/run*.log.gz" if archived else "capture-*/run*.log")):
    raw = gzip.decompress(path.read_bytes()) if archived else path.read_bytes()
    text = raw.decode(errors="replace")
    phases = {}
    incomplete = []
    for section in re.split(r'FRAME_BEGIN phase=', text)[1:]:
        phase = section.split()[0]
        section, end, _ = section.partition("FRAME_END phase=" + phase)
        if not end:
            incomplete.append(phase)
        counts = re.findall(r'FRAME_COUNT id=1 ctl_start=(\d+) pp_done=(\d+) frame_done=(\d+)', section)
        if counts:
            phases[phase] = int(counts[-1][-1])
    if not phases:
        continue
    print(str(path.relative_to(root)).removesuffix(".gz"), hashlib.sha256(raw).hexdigest(), phases)
    if incomplete:
        print("Missing end marker, partial snapshot:", incomplete)
    samples = {int(n): (int(ns), int(valid), int(status, 16)) for n, ns, valid, status in
               re.findall(r'DSI_WINDOW n=(\d+) ns=(\d+) valid=([01]) status=([a-f0-9]{8}) fifo=', text)}
    if not samples:
        continue
    edges = [(kind, int(ns)) for kind, ns in re.findall(
        r'FRAME_EVENT event=(ctl_irq|pp_done) id=1 n=\d+ ns=(\d+) ', text) if int(ns) > 10**10]
    if not edges:
        print('No redraw IRQ timestamps')
        continue
    start, stop = min(t for _, t in edges), max(t for _, t in edges)
    window = [(t, s) for t, valid, s in samples.values() if valid and start <= t <= stop]
    print('samples', len(samples), 'valid', sum(v for _, v, _ in samples.values()),
          'redraw_ns', start, stop, 'in_redraw', len(window),
          'MDP_BUSY', sum(bool(s & 4) for _, s in window),
          'status', Counter(hex(s) for _, s in window))
    busy = [t for t, s in window if s & 4]
    pending = None
    intervals = []
    for kind, t in sorted(set(edges), key=lambda x: x[1]):
        if kind == 'ctl_irq':
            pending = t
        elif pending is not None:
            intervals.append(sum(pending <= x <= t for x in busy))
            pending = None
    print('busy samples per observed CTL-to-PP interval', intervals)
