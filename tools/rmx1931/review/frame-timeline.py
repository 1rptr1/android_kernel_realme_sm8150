#!/usr/bin/env python3
"""Merge repeated RMX1931 snapshots without treating callbacks as panel ACKs."""
import re
import sys
from pathlib import Path


def timeline(text):
    events = {}
    for name, ident, n, ns in re.findall(
            r'FRAME_EVENT event=(\w+) id=(\d+) n=(\d+) ns=(\d+) ', text):
        events[name, ident, int(n)] = (int(ns), '')
    for ident, n, ns, status in re.findall(
            r'CTL_KICK id=(\d+) kick=(\d+) ns=(\d+) status=([0-9a-f]{8}) ', text):
        events['after_start', ident, int(n)] = (int(ns), f'mdp_busy={int(status, 16) >> 2 & 1}')
    for key, (ns, detail) in sorted(events.items(), key=lambda item: item[1][0]):
        yield ns, *key, detail


if __name__ == '__main__':
    text = Path(sys.argv[1]).read_text(errors='replace')
    for offset in ('080', '0c8'):
        values = set(re.findall(rf'FRAME_DSI_REG id=0 off={offset} val=([0-9a-f]{{8}})', text))
        print(offset, sorted(values) or 'no live sample')
    print('monotonic_ns event block_id ordinal detail')
    for row in timeline(text):
        print(*row)
