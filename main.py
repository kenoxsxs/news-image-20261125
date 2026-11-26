#!/usr/bin/env python3
"""Entry point for the news-image-20261125 make.fun entry.

The artwork is rendered offline (see draw.py) and shipped in this repo as
entry.png. This script only copies that pre-rendered file, byte for byte,
into the directory named by the MAKEFUN_OUTPUT_DIR environment variable.

Before copying it checks that the source exists, that it starts with the
PNG signature, and that the picture is exactly 1024 by 1024 pixels
(dimensions read from the PNG IHDR chunk). After writing it reads the
output back and confirms an exact byte-for-byte match. Standard library
only: no third-party packages, no image handling, no network.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
WANT_WIDTH = 1024
WANT_HEIGHT = 1024


def run() -> int:
    base = Path(__file__).resolve().parent
    source = base / "entry.png"
    if not source.is_file():
        print("error: entry.png missing next to main.py", file=sys.stderr)
        return 1

    blob = source.read_bytes()
    if blob[:8] != PNG_MAGIC:
        print("error: entry.png does not start with a PNG signature",
              file=sys.stderr)
        return 1

    # IHDR follows the 8-byte signature: 4-byte length, 4-byte "IHDR",
    # then width and height as big-endian unsigned 32-bit ints.
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != (WANT_WIDTH, WANT_HEIGHT):
        print(f"error: entry.png is {width}x{height}, "
              f"expected {WANT_WIDTH}x{WANT_HEIGHT}", file=sys.stderr)
        return 1

    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not target_dir:
        print("error: MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1

    destination = Path(target_dir) / "entry.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(blob)

    back = destination.read_bytes()
    if back != blob:
        print("error: output entry.png differs from the source",
              file=sys.stderr)
        return 1

    digest = hashlib.sha256(blob).hexdigest()
    print(f"wrote {destination} ({len(blob)} bytes, sha256={digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
