#!/usr/bin/env python3
"""news-image-20261205 v4 entry (Python 3.13, standard library only).

Sums up the world's news of Saturday 5 December 2026 in one image.
The image is the image.png beside this file: a front page in the
leader's structure — 11 featured cards with one flat icon each, a
world map with numbered pins, 16 more compact stories (27 total),
and a date-check strip naming the stories left out because they
are not 5 December. Every story is dated 5 Dec and sourced; the
three stories v2 wrongly dated (Sarov blast, F-16 Hormuz crash,
Gaza floods) are excluded and named in the date-check strip.

The program copies image.png to /output/entry.png. It takes no
network and is fully deterministic: the same input bytes always
produce the same output bytes, so two runs write identical files.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "image.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    def sha256(path):
        digest = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                digest.update(chunk)
        return digest.hexdigest()

    assert sha256(src) == sha256(dst), "copy is not byte-identical"
    print(
        "main.py: wrote %s (%d bytes)" % (dst, os.path.getsize(dst)),
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
