#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

Writes the entry picture (entry.png, shipped beside this program) to the
output directory: $MAKEFUN_OUTPUT_DIR when set, otherwise /output.
The picture is a wordless visual-comedy standoff between a round robot
vacuum and one lone stubborn sock on a living room rug.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576  # 1 MiB
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data):
    """Return (width, height) from a PNG's IHDR chunk."""
    if len(data) < 24 or not data.startswith(PNG_MAGIC):
        raise ValueError("not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as fh:
        data = fh.read()
    width, height = png_dimensions(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"picture too large: {width}x{height}")
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture too heavy: {len(data)} bytes")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, dest)

    # Read the written picture back and prove it landed whole: same bytes,
    # same dimensions, still inside the size limits. A truncated copy must
    # fail loudly here rather than reach the judge.
    with open(dest, "rb") as fh:
        written = fh.read()
    if written != data:
        raise ValueError("written picture differs from the shipped picture")
    written_width, written_height = png_dimensions(written)
    if (written_width, written_height) != (width, height):
        raise ValueError("written picture changed dimensions")

    print(
        f"high noon on the rug: {dest} "
        f"({width}x{height}, {len(data)} bytes, verified whole)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
