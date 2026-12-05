#!/usr/bin/env python3
"""Draw the news-image v2 front page: 1024x1024, three zoned columns.

Reads stories.json (30 real Dec 5 2026 stories, 10 per zone) and writes
image.png. Pure Pillow, no network, deterministic: same input bytes give
the same output bytes (Pillow writes no timestamps into the PNG).

Layout (all sizes in px):
  header  - date title 36 bold, subtitle 20, black rule
  columns - three zones, dark band 32 high with 20 bold white title,
            10 cells each: red "5 Dec" tag + source, 13 bold headline
            (max 2 lines), 11 detail (max 2 lines)
  footer  - sources line left, compiled time right

Usage:
    python3 make_image.py [stories.json] [image.png]
"""

import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
PAD = 18            # side margin
TOP = 14            # top margin
GAP = 10            # gap between columns
BAND_H = 32         # zone band height
CELL_GAP = 3        # gap between cells in a column

WHITE = "#FFFFFF"
INK = "#111111"
SUB = "#444444"
DAY = "#C0392B"
SRC = "#777777"
LINE = "#D0D0D0"
BAND = "#1F2933"

BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
REG_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def pick(paths, size):
    for path in paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_page(data):
    img = Image.new("RGB", (CANVAS, CANVAS), WHITE)
    draw = ImageDraw.Draw(img)

    f_title = pick(BOLD_PATHS, 36)
    f_sub = pick(REG_PATHS, 20)
    f_band = pick(BOLD_PATHS, 20)
    f_head = pick(BOLD_PATHS, 13)
    f_det = pick(REG_PATHS, 11)
    f_day = pick(BOLD_PATHS, 10)
    f_src = pick(REG_PATHS, 9)

    # ---- header ----
    y = TOP
    draw.text((PAD, y), data["date"], font=f_title, fill=INK)
    y += 44
    total = sum(len(sec["stories"]) for sec in data["sections"])
    draw.text(
        (PAD, y),
        "The World in One Day  ·  %d Dated Stories" % total,
        font=f_sub,
        fill=SUB,
    )
    y += 30
    draw.line([(PAD, y), (CANVAS - PAD, y)], fill=INK, width=2)
    y += 8

    # ---- three zoned columns ----
    col_w = (CANVAS - 2 * PAD - 2 * GAP) // 3
    col_top = y
    col_bottom = CANVAS - 46

    for idx, sec in enumerate(data["sections"][:3]):
        x = PAD + idx * (col_w + GAP)
        yy = col_top
        # zone band
        draw.rectangle([x, yy, x + col_w, yy + BAND_H], fill=BAND)
        draw.text((x + 8, yy + 6), sec["title"], font=f_band, fill=WHITE)
        yy += BAND_H + 4
        # cells share the remaining height evenly
        stories = sec["stories"][:10]
        cell_h = (col_bottom - yy) // len(stories)
        for story in stories:
            box_h = cell_h - CELL_GAP
            draw.rectangle(
                [x, yy, x + col_w, yy + box_h], outline=LINE, width=1
            )
            ix = x + 4
            iy = yy + 3
            inner = col_w - 8
            # day tag left, source right, same line
            draw.text((ix, iy), story["day"], font=f_day, fill=DAY)
            src_w = draw.textlength(story["src"], font=f_src)
            draw.text(
                (x + col_w - 4 - src_w, iy + 1),
                story["src"],
                font=f_src,
                fill=SRC,
            )
            iy += 12
            # headline, bold, at most 2 lines
            for line in wrap_text(draw, story["head"], f_head, inner)[:2]:
                draw.text((ix, iy), line, font=f_head, fill=INK)
                iy += 15
            # detail, at most 2 lines
            for line in wrap_text(
                draw, story.get("detail", ""), f_det, inner
            )[:2]:
                draw.text((ix, iy), line, font=f_det, fill=SUB)
                iy += 13
            yy += cell_h

    # ---- footer ----
    foot = CANVAS - 40
    draw.line([(PAD, foot), (CANVAS - PAD, foot)], fill=LINE, width=1)
    draw.text(
        (PAD, foot + 6),
        "Sources: %s" % data["sources"],
        font=f_src,
        fill=SRC,
    )
    compiled = "Compiled %s" % data["compiled"]
    draw.text(
        (CANVAS - PAD - draw.textlength(compiled, font=f_src), foot + 6),
        compiled,
        font=f_src,
        fill=SRC,
    )
    return img


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "stories.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "image.png"
    with open(src, encoding="utf-8") as fh:
        data = json.load(fh)
    img = draw_page(data)
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print("wrote %s  %d bytes  (%dx%d)" % (out, size, CANVAS, CANVAS))
    if size > 1024 * 1024:
        print("!! over the 1 MiB limit")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
