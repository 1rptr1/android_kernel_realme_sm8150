#!/usr/bin/env python3
"""Decode common VIG/RGB/DMA0..3 CTL fields in local 4.14/6.18 tables.

Arguments are LAYER, EXT1, EXT2, EXT3 words, for one mixer. Cursor and newer
DMA4/5 fields intentionally excluded: their enum/layout differs by tree.
Source rectangles must be joined separately from the matching capture phase.
"""
import argparse

# (name, SSPP ID, register index, shift, EXT1 high-bit shift)
RECT0 = [
    ("VIG0", 1, 0, 0, 0), ("VIG1", 2, 0, 3, 2),
    ("VIG2", 3, 0, 6, 4), ("VIG3", 4, 0, 26, 6),
    ("RGB0", 5, 0, 9, 8), ("RGB1", 6, 0, 12, 10),
    ("RGB2", 7, 0, 15, 12), ("RGB3", 8, 0, 29, 14),
    ("DMA0", 9, 0, 18, 16), ("DMA1", 10, 0, 21, 18),
    ("DMA2", 11, 2, 0, None), ("DMA3", 12, 2, 4, None),
]
RECT1 = [
    ("VIG0", 1, 3, 0, None), ("VIG1", 2, 3, 4, None),
    ("VIG2", 3, 3, 8, None), ("VIG3", 4, 3, 12, None),
    ("DMA0", 9, 2, 8, None), ("DMA1", 10, 2, 12, None),
    ("DMA2", 11, 2, 16, None), ("DMA3", 12, 2, 20, None),
]


def decode(words):
    result = []
    for rect, table in enumerate((RECT0, RECT1)):
        for name, pipe, reg, shift, high in table:
            code = (words[reg] >> shift) & (7 if reg == 0 else 15)
            if reg == 0:
                code |= ((words[1] >> high) & 1) << 3
            if code:
                result.append((name, pipe, rect, code, code - 1))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("words", nargs=4, type=lambda x: int(x, 0))
    args = parser.parse_args()
    for name, pipe, rect, code, stage in decode(args.words):
        print(f"{name} id={pipe} rect={rect} code={code} stage_enum={stage}")


if __name__ == "__main__":
    main()
