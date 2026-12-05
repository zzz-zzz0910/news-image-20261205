#!/usr/bin/env python3
"""news-image-20261205 v2 entry.

Sums up the world's news of Saturday 5 December 2026 in one image.
The image is the image.png beside this file: a zoned front page with
30 dated stories (10 each in Conflict & Security, Politics & Economy,
and Tech / Society / Sport), every story carrying its source.

The program copies image.png to the output directory as entry.png.
It takes no network and is fully deterministic: the same input bytes
always produce the same output bytes, so two runs write identical
files. The copy is verified byte-for-byte with sha256 before the
program reports success.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    src = Path(__file__).resolve().parent / "image.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    shutil.copyfile(src, dst)
    assert sha256_file(src) == sha256_file(dst), "copy is not byte-identical"
    print("main.py: wrote %s (%d bytes)" % (dst, dst.stat().st_size), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
