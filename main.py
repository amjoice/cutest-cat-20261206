#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

The picture is pre-rendered as entry.png (an AI-generated kitten
portrait, generated at build time). This program uses only the Python
standard library: it copies the pre-rendered image to the output
directory, byte for byte, so every run writes identical output with
no network and no third-party packages.

Outside the grader container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import sys


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
GATE_MAX_BYTES = 1_048_576


def checked_source(here: str) -> str:
    """Return the shipped picture path after verifying it is a whole PNG
    inside the gate's byte cap, so a damaged checkout fails loudly here
    instead of writing an invalid entry."""
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        raise FileNotFoundError(f"missing entry image: {src}")
    with open(src, "rb") as fh:
        head = fh.read(len(PNG_SIGNATURE))
    if head != PNG_SIGNATURE:
        raise ValueError("entry.png does not start with a PNG signature")
    size = os.path.getsize(src)
    if size > GATE_MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB gate")
    return src


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        src = checked_source(here)
    except (FileNotFoundError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        print("copied image size mismatch", file=sys.stderr)
        return 1
    print("wrote", dst, os.path.getsize(dst), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
