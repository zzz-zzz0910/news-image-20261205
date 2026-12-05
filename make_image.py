"""Render the 5 December 2026 world-news image (1024x1024).

Layout: white page, masthead with thick+thin rules, 20 stories in a
2-column x 10-row grid (red caps category, bold headline, 1-2 line
detail, grey source line), footer.

Font loading never hardcodes a path that must exist: it looks for
DejaVu in a directory given by FONT_DIR (if set) or a few standard
locations, and falls back to PIL's built-in default font when no
TrueType font is found, so rendering still succeeds in a sandbox
with no fonts installed.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
GUTTER = 28
COL_W = (W - MARGIN * 2 - GUTTER) // 2

RED = (178, 34, 34)
DARK = (20, 20, 20)
GREY = (105, 105, 105)

GRID_TOP = 132
CELL_H = 84
FOOTER_Y = 984


def _search_dirs():
    override = os.environ.get("FONT_DIR")
    if override:
        return [override]
    return [
        "/usr/share/fonts/truetype/dejavu",
        "/usr/share/fonts/TTF",
        os.path.expanduser("~/.fonts"),
    ]


def load_font(bold, size):
    """Return (font, is_default). Tries DejaVu first if present on disk."""
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for folder in _search_dirs():
        if not folder:
            continue
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            try:
                return ImageFont.truetype(path, size), False
            except Exception:
                continue
    return ImageFont.load_default(), True


def clean(text, is_default):
    """The built-in bitmap font lacks some glyphs; ASCII-ify for it."""
    if not is_default:
        return text
    return (
        text.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u00a3", "GBP ")
        .replace("\u2014", "-")
        .replace("\u2013", "-")
    )


def wrap(draw, text, font, max_w, max_lines):
    """Greedy word wrap to at most max_lines lines.

    When the text does not fit, the last line ends with an ellipsis.
    """
    words = text.split()
    lines = []
    cur = ""
    i = 0
    truncated = False
    while i < len(words):
        trial = (cur + " " + words[i]).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
            i += 1
        else:
            lines.append(cur)
            cur = ""
            if len(lines) == max_lines:
                truncated = True
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if truncated and lines:
        last = lines[-1]
        while last and draw.textlength(last + "...", font=font) > max_w:
            last = last.rsplit(" ", 1)[0] if " " in last else ""
        lines[-1] = last + "..."
    return lines


def render(stories_path=None):
    here = os.path.dirname(os.path.abspath(__file__))
    path = stories_path or os.path.join(here, "stories.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    stories = data["stories"][:20]
    date_line = data.get("date", "Saturday 5 December 2026")

    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)

    title_font, d1 = load_font(True, 52)
    sub_font, d2 = load_font(False, 25)
    cat_font, d3 = load_font(True, 13)
    head_font, d4 = load_font(True, 19)
    detail_font, d5 = load_font(False, 13)
    src_font, d6 = load_font(False, 12)
    foot_font, d7 = load_font(False, 15)
    is_default = any((d1, d2, d3, d4, d5, d6, d7))

    # ---- masthead ----
    title = clean("THE WORLD IN ONE DAY", is_default)
    tw = draw.textlength(title, font=title_font)
    draw.text(((W - tw) / 2, 22), title, font=title_font, fill=DARK)
    sub = clean(date_line, is_default)
    sw = draw.textlength(sub, font=sub_font)
    draw.text(((W - sw) / 2, 82), sub, font=sub_font, fill=DARK)
    draw.rectangle([MARGIN, 116, W - MARGIN, 120], fill=DARK)
    draw.rectangle([MARGIN, 124, W - MARGIN, 125], fill=DARK)

    # ---- story grid: 2 columns x 10 rows ----
    for idx, story in enumerate(stories):
        col = idx % 2
        row = idx // 2
        x = MARGIN + col * (COL_W + GUTTER)
        y = GRID_TOP + row * CELL_H

        cat = clean(story["cat"], is_default)
        draw.text((x, y + 1), cat, font=cat_font, fill=RED)

        head = clean(story["head"], is_default)
        head_lines = wrap(draw, head, head_font, COL_W, 2)
        hy = y + 16
        for line in head_lines:
            draw.text((x, hy), line, font=head_font, fill=DARK)
            hy += 20

        detail = clean(story["detail"], is_default)
        max_detail_lines = 2 if len(head_lines) == 1 else 1
        detail_lines = wrap(draw, detail, detail_font, COL_W, max_detail_lines)
        dy = hy + 2
        for line in detail_lines:
            draw.text((x, dy), line, font=detail_font, fill=DARK)
            dy += 14

        src = clean("%s - %s" % (story["src"], story["day"]), is_default)
        draw.text((x, y + CELL_H - 12), src, font=src_font, fill=GREY)

    # ---- footer ----
    foot = clean(
        "All stories dated 5 December 2026 - Sources: BBC, Reuters, AP, "
        "Al Jazeera, Xinhua",
        is_default,
    )
    fw = draw.textlength(foot, font=foot_font)
    draw.text(((W - fw) / 2, FOOTER_Y), foot, font=foot_font, fill=GREY)

    return img


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    render().save(os.path.join(here, "image.png"))
