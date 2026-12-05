"""Render the v5 news image: a simple dense newspaper grid.

Layout (1024x1024, white):
  - Masthead: "THE WORLD IN ONE DAY" + "Saturday 5 December 2026",
    thick rule + thin rule.
  - 20 stories in a 2-column x 10-row grid. Each cell: red caps category,
    bold headline, 1-2 line detail, grey "Source - 5 Dec" line.
  - Footer: "All stories dated 5 December 2026 - Sources: ...".
No icons, no map, no scenes, no WHY IT MATTERS, no date-check strip.
Deterministic: fixed fonts, fixed layout, no randomness, no timestamps.
"""

import json
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
BG = (255, 255, 255)
INK = (20, 20, 20)
RED = (178, 34, 34)
GREY = (110, 110, 110)
LIGHT = (200, 200, 200)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render(out_path):
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    stories = data["stories"]
    assert len(stories) == 20, "v5 carries exactly 20 stories"

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    f_title = font(SERIF_BOLD, 44)
    f_date = font(SANS, 19)
    title = "THE WORLD IN ONE DAY"
    date = "Saturday 5 December 2026"
    d.text(((W - d.textlength(title, font=f_title)) / 2, 24),
           title, font=f_title, fill=INK)
    d.text(((W - d.textlength(date, font=f_date)) / 2, 76),
           date, font=f_date, fill=INK)
    d.rectangle([20, 100, 1004, 102], fill=INK)
    d.rectangle([20, 106, 1004, 107], fill=INK)

    # ---- Grid: 2 columns x 10 rows ----
    f_cat = font(SANS_BOLD, 12)
    f_head = font(SANS_BOLD, 19)
    f_det = font(SANS, 14)
    f_src = font(SANS, 12)
    col_x = [20, 532]
    col_w = 472
    top = 118
    row_h = 88

    # vertical gutter rule
    d.line([512, top, 512, 998], fill=LIGHT, width=1)

    for i, s in enumerate(stories):
        row, col = divmod(i, 2)
        x = col_x[col]
        y = top + row * row_h
        # category
        d.text((x, y), s["cat"], font=f_cat, fill=RED)
        # headline (single line; all heads fit 472px at 19px bold)
        head = s["head"]
        assert d.textlength(head, font=f_head) <= col_w, head
        d.text((x, y + 17), head, font=f_head, fill=INK)
        # detail, up to 2 lines
        lines = wrap(d, s["detail"], f_det, col_w)[:2]
        for j, ln in enumerate(lines):
            d.text((x, y + 42 + j * 18), ln, font=f_det, fill=INK)
        # source + date
        d.text((x, y + 72), s["src"] + "  -  " + s["day"],
               font=f_src, fill=GREY)
        # row separator (not after the last row)
        if row < 9:
            d.line([x, y + 84, x + col_w, y + 84], fill=LIGHT, width=1)

    # ---- Footer ----
    f_foot = font(SANS, 11)
    foot = ("All stories dated 5 December 2026  -  "
            "Sources: BBC, Reuters, AP, Al Jazeera, Xinhua")
    d.text(((W - d.textlength(foot, font=f_foot)) / 2, 1006),
           foot, font=f_foot, fill=GREY)

    img.save(out_path, "PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    render(os.path.join(HERE, "image.png"))
