#!/usr/bin/env python3
"""Entry program for the make.fun News Image 4 Dec competition.

The front page itself is entry.png beside this file (1024x1024, rendered
by render.py in this repository). This program copies those bytes,
unchanged, into the output directory: $MAKEFUN_OUTPUT_DIR when set,
otherwise /output. Before copying it checks the PNG header and the
gate's size limits, so a broken image is refused instead of emitted.
Two runs always produce byte-identical output. No network.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_size(data):
    """(width, height) from the IHDR chunk, or None if not a PNG."""
    if len(data) < 24 or not data.startswith(PNG_MAGIC):
        return None
    if data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def main():
    with open(SRC, "rb") as fh:
        data = fh.read()

    problems = []
    if len(data) > MAX_BYTES:
        problems.append(
            f"entry.png is {len(data):,} bytes, over the {MAX_BYTES:,}-byte cap"
        )
    dims = png_size(data)
    if dims is None:
        problems.append("entry.png has no readable PNG header")
    elif dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        problems.append(
            f"entry.png is {dims[0]}x{dims[1]}, over the {MAX_SIDE}x{MAX_SIDE} cap"
        )
    if problems:
        for line in problems:
            print(line, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    print(dst, os.path.getsize(dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
