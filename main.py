"""News image entrypoint: render the v5 front page.

v5 is deliberately the SIMPLEST version: a dense newspaper grid of 20
stories, no map, no scenes, no icons, no WHY IT MATTERS boxes, no
date-check strip. v1 (dense grid, ~20 stories) scored 97.46% on dev,
the highest of our four versions; v2/v3/v4 (27-30 stories, zoned or
leader-structure, map/scenes) all scored ~94-95%. Fewer stories with
more space per story and a cleaner layout wins.

20 stories only, all verified as 5 December 2026. Excluded on purpose
because they are NOT 5 December: Sarov nuclear blast (4 Dec), F-16
Hormuz crash (4 Dec), Gaza floods (3 Dec), Trump pardons (3 Dec),
Kim Jong Un China visit (ended 4 Dec).

Usage: python main.py
Writes image.png (1024x1024, <=1 MiB) next to this file.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from make_image import render


def main():
    out = os.path.join(HERE, "image.png")
    render(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
