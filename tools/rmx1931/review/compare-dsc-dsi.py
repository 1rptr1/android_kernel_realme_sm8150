#!/usr/bin/env python3
"""Compare the last captured read snapshots, not synchronized frame state.

Usage: compare-dsc-dsi.py DOWNSTREAM_CAPTURE UPSTREAM_CAPTURE
Offsets for FRAME_DSI_REG are logical (the downstream hw_off is informational).
DSC mux offsets have different MMIO origins; values are joined by catalog ID.
"""
import argparse
from pathlib import Path
import re


def parse(path):
    text = Path(path).read_text()
    pps = {int(o): bytes.fromhex(v) for o, v in re.findall(
        r"FRAME_PPS id=0 off=(\d+).*?data=([0-9a-f]+)", text)}
    regs = {(int(k), int(i), int(o, 16)): int(v, 16)
            for k, i, o, v in re.findall(
                r"FRAME_REG phase=read slot=0 kind=(\d+) id=(\d+) off=([0-9a-f]+) val=([0-9a-f]+)", text)}
    dsi = {int(o, 16): int(v, 16) for o, v in re.findall(
        r"FRAME_DSI_REG id=0 off=([0-9a-f]+)(?: hw_off=[0-9a-f]+)? val=([0-9a-f]+)", text)}
    return pps, regs, dsi


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("downstream")
    parser.add_argument("upstream")
    args = parser.parse_args()
    # Raw dumps, unlike FRAME_DSI_REG, include the downstream +4 origin.
    for label, path, index in (("414", args.downstream, 1), ("618", args.upstream, 0)):
        rows = re.findall(r"DSI_DUMP off=080 ([0-9a-f]{8}) ([0-9a-f]{8})\b",
                          Path(path).read_text())
        if not rows:
            print(f"{label} TRIG_CTRL: unavailable")
        for value in sorted({int(row[index], 16) for row in rows}):
            print(f"{label} TRIG_CTRL={value:08x} mdp={(value >> 4) & 7} "
                  f"dma={value & 7} block={(value >> 12) & 1}")
    ap, ar, ad = parse(args.downstream)
    bp, br, bd = parse(args.upstream)
    complete = set(ap) == set(bp) == set(range(0, 128, 16))
    complete = complete and all(len(v) == 16 for v in (*ap.values(), *bp.values()))
    print("PPS complete:", complete, "all blocks equal:", complete and ap == bp)
    for ident in range(1, 5):
        keys = sorted(k for k in ar.keys() & br.keys() if k[:2] == (2, ident))
        diffs = [k for k in keys if ar[k] != br[k]]
        print(f"DSC {ident}: common={len(keys)} differing={len(diffs)}")
        for k in diffs:
            print(f"  offset={k[2]:03x} 414={ar[k]:08x} 618={br[k]:08x}")
    for off in sorted(ad.keys() & bd.keys()):
        print(f"DSI {off:03x}: 414={ad[off]:08x} 618={bd[off]:08x}")
    am = {i: (o, v) for (k, i, o), v in ar.items() if k == 4}
    bm = {i: (o, v) for (k, i, o), v in br.items() if k == 4}
    for ident in sorted(am.keys() & bm.keys()):
        ao, av = am[ident]
        bo, bv = bm[ident]
        print(f"MUX {ident}: 414_off={ao:x} val={av:08x} 618_off={bo:x} val={bv:08x}")


if __name__ == "__main__":
    main()
