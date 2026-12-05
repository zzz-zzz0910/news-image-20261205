#!/usr/bin/env python3
"""news-image-20261205 v5 entry (Python 3, standard library only).

Sums up the world's news of Saturday 5 December 2026 in one image.
The image is the image.png beside this file: a dense newspaper
front page with 20 dated stories, every story carrying its source
and dated 5 Dec.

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
    if not os.path.isfile(src):
        raise SystemExit("main.py: image.png not found next to main.py")
    if os.path.getsize(src) == 0:
        raise SystemExit("main.py: image.png is empty")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    src_hash = sha256_file(src)
    assert src_hash == sha256_file(dst), "copy is not byte-identical"
    print(
        "main.py: wrote %s (%d bytes, sha256 %s)"
        % (dst, os.path.getsize(dst), src_hash),
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
