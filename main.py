#!/usr/bin/env python3
"""Write the snowman beach ice-cream seller picture to the output dir.

The entry is one original square illustration, embedded in this
repository as entry.png: a snowman on his first day as a beach
ice-cream seller, bravely grinning and giving a thumbs-up under a
blazing sun while he drips into a puddle around his tiny cart.
This program validates the bounty gate (a whole PNG, exactly
1024 by 1024 pixels, at most 1 MiB) and copies the picture to
$MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png when that
variable is not set. Standard library only, no network, fully
deterministic: running it twice writes byte-identical output.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from a PNG's IHDR chunk."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk first")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_gate(data: bytes) -> None:
    """Fail loudly if the embedded picture breaks the gate."""
    if not data.endswith(b"IEND\xaeB`\x82"):
        raise ValueError("entry.png is truncated: no IEND chunk at the end")
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"entry.png is {len(data)} bytes, over the {MAX_BYTES}-byte cap"
        )
    width, height = png_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"entry.png is {width}x{height}, "
            f"not {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    data = source.read_bytes()
    check_gate(data)

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    shutil.copyfile(source, destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
