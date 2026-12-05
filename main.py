#!/usr/bin/env python3
"""news-image-20261205 v3 entry (Python 3.13, standard library only).

Sums up the world's news of Saturday 5 December 2026 in one image.
The image is the image.png beside this file: a zoned front page with
30 dated stories (10 each in Conflict & Security, Politics & Economy,
and Tech / Society / Sport), a schematic world map marking where the top
stories happened, four flat hand-drawn scene illustrations (clearly
drawings, never photographs), and a date-check strip.

The program copies image.png to /output/entry.png. It takes no network
and is fully deterministic: the same input bytes always produce the same
output bytes, so two runs write identical files. The copy is verified
byte-for-byte with a sha256 digest (see sha256_file below) so a truncated
or corrupted write fails loudly instead of shipping a bad entry.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import sys


def sha256_file(path):
    """Return the hex sha256 digest of a file, read in 1 MiB chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "image.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    assert sha256_file(src) == sha256_file(dst), "copy is not byte-identical"
    print(
        "main.py: wrote %s (%d bytes)" % (dst, os.path.getsize(dst)),
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
