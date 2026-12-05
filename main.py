#!/usr/bin/env python3
"""Entry program for the Cutest Cat Photo Contest.

At build time an AI image model produced the kitten portrait shipped
beside this file as entry.png (960x960, inside the 1024px / 1 MiB gate).
At run time there is nothing to compute: this script validates the
shipped PNG and copies it to the output folder unchanged, using only
the standard library and no network, so repeated runs are identical.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import sys
from pathlib import Path


PNG_MAGIC = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))
PNG_END = b"IEND\xaeB`\x82"
MAX_BYTES = 1024 * 1024


def load_picture(folder: Path) -> bytes:
    """Read the shipped portrait and refuse anything the gate would:
    a missing file, a non-PNG header, a truncated tail, or a payload
    over the byte cap. Failing here beats emitting an invalid entry."""
    path = folder / "entry.png"
    if not path.is_file():
        raise SystemExit(f"entry image not found: {path}")
    blob = path.read_bytes()
    if not blob.startswith(PNG_MAGIC):
        raise SystemExit("entry.png lacks the PNG magic header")
    if not blob.endswith(PNG_END):
        raise SystemExit("entry.png lacks the PNG IEND trailer")
    if len(blob) > MAX_BYTES:
        raise SystemExit(f"entry.png is {len(blob)} bytes, cap is {MAX_BYTES}")
    return blob


def main() -> int:
    here = Path(__file__).resolve().parent
    blob = load_picture(here)
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    target.write_bytes(blob)
    written = target.stat().st_size
    if written != len(blob):
        print(f"short write: {written} of {len(blob)} bytes", file=sys.stderr)
        return 1
    print(f"entry.png -> {target} ({written} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
