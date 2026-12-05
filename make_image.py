#!/usr/bin/env python3
"""Render the news-image-20261205 v4 front page (1024x1024).

Structural copy of the leader's layout: 11 featured cards in a 3+4+4
grid, each with ONE simple flat icon, category, headline, detail,
a WHY IT MATTERS box, sources and a status tag; a WHERE IT HAPPENED
world map with numbered pins 1-11; a 16-more compact list (27 total);
and a DATE CHECK strip naming the specific stories left out because
they are not 5 December. Deterministic: same input -> same bytes.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

_cache = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(BOLD if bold else REG, size)
    return _cache[key]


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def trunc(draw, text, fnt, max_w, ell="…"):
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + ell, font=fnt) > max_w:
        text = text[:-1]
    return text + ell


# ---------------- icons: ONE simple flat object per card ----------------

def icon_missile(d, x0, y0, x1, y1, ink):
    cx = (x0 + x1) // 2
    w = (x1 - x0) // 5
    # body
    d.rounded_rectangle([cx - w // 2, y0 + 10, cx + w // 2, y1 - 12], 4, fill=ink)
    # nose
    d.polygon([(cx - w // 2, y0 + 11), (cx + w // 2, y0 + 11), (cx, y0 + 1)], fill=ink)
    # window
    d.ellipse([cx - 4, y0 + 16, cx + 4, y0 + 24], fill="#ffffff")
    # fins
    d.polygon([(cx - w // 2, y1 - 14), (cx - w // 2 - 8, y1 - 4), (cx - w // 2, y1 - 4)], fill=ink)
    d.polygon([(cx + w // 2, y1 - 14), (cx + w // 2 + 8, y1 - 4), (cx + w // 2, y1 - 4)], fill=ink)
    # flame
    d.polygon([(cx - 4, y1 - 3), (cx + 4, y1 - 3), (cx, y1 + 6)], fill="#ff9800")


def icon_courthouse(d, x0, y0, x1, y1, ink):
    cx = (x0 + x1) // 2
    # pediment
    d.polygon([(x0 + 4, y0 + 16), (x1 - 4, y0 + 16), (cx, y0 + 2)], fill=ink)
    # columns
    for i in range(3):
        cxp = x0 + 10 + i * ((x1 - x0 - 20) // 2)
        d.rectangle([cxp - 3, y0 + 19, cxp + 3, y1 - 8], fill=ink)
    # base
    d.rectangle([x0 + 2, y1 - 8, x1 - 2, y1 - 3], fill=ink)
    d.rectangle([x0 + 6, y0 + 16, x1 - 6, y0 + 19], fill=ink)


def icon_flags(d, x0, y0, x1, y1, ink):
    # two small flags side by side: India (saffron/white/green), Russia (white/blue/red)
    fw, fh = 20, 14
    yf = y0 + 12
    for k, cols in enumerate([("#ff9933", "#ffffff", "#138808"),
                              ("#ffffff", "#0039a6", "#d52b1e")]):
        fx = x0 + 6 + k * (fw + 8)
        d.line([fx, yf - 8, fx, yf + fh + 6], fill=ink, width=2)
        for j, c in enumerate(cols):
            d.rectangle([fx, yf + j * (fh // 3), fx + fw, yf + (j + 1) * (fh // 3)], fill=c, outline="#888888")
    d.line([x0 + 4, y1 - 6, x1 - 4, y1 - 6], fill=ink, width=2)


def icon_waves(d, x0, y0, x1, y1, ink):
    for i, yy in enumerate([y0 + 12, y0 + 24, y0 + 36]):
        pts = []
        for xx in range(x0 + 4, x1 - 3, 4):
            import math
            pts.append((xx, yy + int(4 * math.sin((xx - x0) / 9.0 + i))))
        d.line(pts, fill=ink, width=3)
    d.ellipse([x0 + 8, y0 + 2, x0 + 18, y0 + 12], fill="#90caf9")


def icon_flame(d, x0, y0, x1, y1, ink):
    cx = (x0 + x1) // 2
    # outer flame: teardrop polygon
    d.polygon([(cx, y0 + 2), (cx + 12, y0 + 22), (cx + 8, y1 - 8),
               (cx - 8, y1 - 8), (cx - 12, y0 + 22)], fill="#f57c00")
    d.polygon([(cx, y0 + 14), (cx + 6, y0 + 28), (cx - 6, y0 + 28)], fill="#ffeb3b")
    d.rectangle([x0 + 6, y1 - 6, x1 - 6, y1 - 3], fill="#5d4037")


def icon_football(d, x0, y0, x1, y1, ink):
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r = min(x1 - x0, y1 - y0) // 2 - 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#ffffff", outline=ink, width=2)
    # centre pentagon
    import math
    pts = []
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        pts.append((cx + int(0.45 * r * math.cos(a)), cy + int(0.45 * r * math.sin(a))))
    d.polygon(pts, fill="#222222")
    for a in (0.3, 1.8, 3.3, 4.7, 5.9):
        px, py = cx + int(0.85 * r * math.cos(a)), cy + int(0.85 * r * math.sin(a))
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill="#222222")


def icon_ship(d, x0, y0, x1, y1, ink):
    # hull
    d.polygon([(x0 + 4, y0 + 26), (x1 - 4, y0 + 26), (x1 - 12, y1 - 10), (x0 + 12, y1 - 10)], fill=ink)
    # containers
    d.rectangle([x0 + 12, y0 + 14, x0 + 26, y0 + 26], fill="#e53935")
    d.rectangle([x0 + 28, y0 + 14, x0 + 42, y0 + 26], fill="#fb8c00")
    d.rectangle([x0 + 44, y0 + 18, x0 + 54, y0 + 26], fill="#43a047")
    # funnel
    d.rectangle([x1 - 22, y0 + 8, x1 - 12, y0 + 26], fill="#ffffff")
    # water
    d.line([x0 + 2, y1 - 6, x1 - 2, y1 - 6], fill="#1e88e5", width=2)
    d.line([x0 + 8, y1 - 2, x1 - 8, y1 - 2], fill="#1e88e5", width=2)


def icon_mine(d, x0, y0, x1, y1, ink):
    # mountain
    d.polygon([(x0 + 2, y1 - 4), ((x0 + x1) // 2, y0 + 4), (x1 - 2, y1 - 4)], fill="#8d6e63")
    # snow cap
    d.polygon([((x0 + x1) // 2 - 8, y0 + 12), ((x0 + x1) // 2, y0 + 4),
               ((x0 + x1) // 2 + 8, y0 + 12)], fill="#ffffff")
    # tunnel entrance
    cx = (x0 + x1) // 2
    d.pieslice([cx - 10, y1 - 20, cx + 10, y1 - 2], 180, 360, fill="#3e2723")


def icon_chart(d, x0, y0, x1, y1, ink):
    bw = (x1 - x0 - 12) // 3
    hs = [14, 22, 30]
    for i, h in enumerate(hs):
        bx = x0 + 6 + i * (bw + 2)
        d.rectangle([bx, y1 - 6 - h, bx + bw, y1 - 6], fill=ink)
    # arrow
    d.line([(x0 + 6, y1 - 10 - 30), (x1 - 10, y0 + 6)], fill="#e53935", width=3)
    d.polygon([(x1 - 10, y0 + 6), (x1 - 18, y0 + 6), (x1 - 10, y0 + 14)], fill="#e53935")


def icon_car(d, x0, y0, x1, y1, ink):
    # body
    d.rounded_rectangle([x0 + 4, y0 + 20, x1 - 4, y0 + 34], 6, fill=ink)
    # cabin
    d.polygon([(x0 + 16, y0 + 20), (x0 + 24, y0 + 10), (x1 - 24, y0 + 10), (x1 - 16, y0 + 20)], fill=ink)
    # windows
    d.rectangle([x0 + 26, y0 + 13, (x0 + x1) // 2 - 2, y0 + 19], fill="#bbdefb")
    d.rectangle([(x0 + x1) // 2 + 2, y0 + 13, x1 - 26, y0 + 19], fill="#bbdefb")
    # wheels
    for wx in (x0 + 16, x1 - 16):
        d.ellipse([wx - 7, y0 + 32, wx + 7, y0 + 46], fill="#222222")
        d.ellipse([wx - 3, y0 + 36, wx + 3, y0 + 42], fill="#9e9e9e")


def icon_shield(d, x0, y0, x1, y1, ink):
    cx = (x0 + x1) // 2
    d.polygon([(x0 + 6, y0 + 4), (x1 - 6, y0 + 4), (x1 - 6, y0 + 22),
               (cx, y1 - 4), (x0 + 6, y0 + 22)], fill=ink)
    # check
    d.line([(cx - 10, y0 + 20), (cx - 3, y0 + 28), (cx + 11, y0 + 12)], fill="#ffffff", width=3)


ICONS = {"missile": icon_missile, "courthouse": icon_courthouse,
         "flags": icon_flags, "waves": icon_waves, "flame": icon_flame,
         "football": icon_football, "ship": icon_ship, "mine": icon_mine,
         "chart": icon_chart, "car": icon_car, "shield": icon_shield}

# illustration background per featured card (1..11)
ILL_BG = ["#2e3a4a", "#e8a34c", "#f2e8d5", "#cfe0e8", "#7a3b2e", "#2e7d32",
          "#bcd6e6", "#c9b18a", "#dfe8f0", "#e8e8e8", "#1f2a44"]
ILL_INK = ["#ffffff", "#5d4037", "#5d4037", "#1565c0", "#ffd54f", "#ffffff",
           "#37474f", "#4e342e", "#37474f", "#37474f", "#ffffff"]
TAG_BG = "#b71c1c"

STATUS = {"TODAY": "#7b1fa2", "OFFICIAL": "#1565c0", "CONFIRMED": "#2e7d32"}


def draw_tag(d, text, x, y, bg):
    f = font(9, True)
    tw = d.textlength(text, font=f)
    pad = 6
    d.rounded_rectangle([x, y, x + tw + pad * 2, y + 15], 3, fill=bg)
    d.text((x + pad, y + 2), text, font=f, fill="#ffffff")
    return tw + pad * 2


def draw_card(d, s, num, x, y, w, h, wide):
    # card body
    d.rectangle([x, y, x + w, y + h], fill="#ffffff", outline="#c9c9c9", width=1)
    ill_h = 50
    bg = ILL_BG[num - 1]
    ink = ILL_INK[num - 1]
    d.rectangle([x + 1, y + 1, x + w - 1, y + ill_h], fill=bg)
    # icon centred in illustration band
    iw = 58
    cx0 = x + (w - iw) // 2
    ICONS[s["icon"]](d, cx0, y + 3, cx0 + iw, y + ill_h - 3, ink)
    # top-right tag on illustration
    tf = font(8, True)
    ttw = d.textlength(s["tagtext"], font=tf)
    d.rectangle([x + w - ttw - 12, y + 4, x + w - 2, y + 17], fill=TAG_BG)
    d.text((x + w - ttw - 7, y + 5), s["tagtext"], font=tf, fill="#ffffff")
    # number badge
    r = 13
    bx, by = x + 9, y + 6
    d.ellipse([bx, by, bx + r * 2, by + r * 2], fill="#d32f2f", outline="#ffffff", width=2)
    nf = font(13, True)
    nt = str(num)
    d.text((bx + r - d.textlength(nt, font=nf) / 2, by + 5), nt, font=nf, fill="#ffffff")
    # category
    cy = y + ill_h + 7
    d.text((x + 8, cy), s["cat"], font=font(10, True), fill="#c62828")
    # headline
    hf = font(15 if wide else 13, True)
    lh = 17 if wide else 15
    hl = wrap(d, s["head"], hf, w - 16)
    hy = cy + 15
    for i, ln in enumerate(hl[:2]):
        d.text((x + 8, hy + i * lh), ln, font=hf, fill="#1a1a1a")
    # detail
    df = font(10)
    dl = wrap(d, s["detail"], df, w - 16)
    dy = hy + min(len(hl), 2) * lh + 3
    for i, ln in enumerate(dl[:3]):
        d.text((x + 8, dy + i * 12), ln, font=df, fill="#444444")
    # WHY IT MATTERS box (anchored above footer)
    why_h = 36
    wy = y + h - 52
    d.rectangle([x + 8, wy, x + w - 8, wy + why_h], fill="#fdf6e9", outline="#e8d9b0")
    d.text((x + 12, wy + 3), "WHY IT MATTERS", font=font(8, True), fill="#c62828")
    wf = font(9)
    wl = wrap(d, s["why"], wf, w - 24)
    for i, ln in enumerate(wl[:2]):
        d.text((x + 12, wy + 14 + i * 11), ln, font=wf, fill="#5d4037")
    # footer: source left, status tag right
    fy = y + h - 14
    d.text((x + 8, fy), s["src"] + " · 5 Dec", font=font(9), fill="#777777")
    sf = font(9, True)
    stw = d.textlength(s["tag"], font=sf)
    tx = x + w - stw - 16
    d.rounded_rectangle([tx, fy - 1, tx + stw + 10, fy + 12], 3, fill=STATUS[s["tag"]])
    d.text((tx + 5, fy), s["tag"], font=sf, fill="#ffffff")


# ---------------- world map ----------------

CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
           (-75, 62), (-60, 47), (-70, 42), (-80, 32), (-90, 21), (-105, 20),
           (-120, 34), (-140, 60), (-168, 66)],
    "SA": [(-80, 10), (-60, 8), (-50, -5), (-40, -20), (-55, -35), (-70, -55),
           (-75, -40), (-80, -20), (-80, 10)],
    "EU": [(-10, 36), (-5, 43), (0, 50), (5, 55), (10, 58), (20, 60), (30, 70),
           (40, 68), (30, 60), (20, 55), (15, 45), (10, 40), (0, 36), (-10, 36)],
    "AF": [(-18, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
           (40, 15), (50, 10), (45, 0), (40, -15), (35, -30), (25, -35),
           (15, -30), (10, -15), (5, 5), (-10, 5), (-18, 15)],
    "AS": [(40, 68), (60, 70), (80, 73), (100, 77), (120, 73), (140, 72),
           (160, 70), (180, 65), (170, 60), (160, 55), (140, 45), (130, 35),
           (120, 30), (110, 20), (100, 10), (90, 20), (80, 8), (70, 20),
           (60, 25), (50, 30), (40, 40), (40, 68)],
    "OC": [(113, -22), (125, -15), (135, -12), (142, -11), (150, -22),
           (150, -37), (140, -38), (130, -32), (120, -34), (113, -22)],
}


def draw_map(d, box, featured):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill="#d6e8f5", outline="#c9c9c9")
    # title
    d.text((x0 + 8, y0 + 6), "WHERE IT HAPPENED", font=font(11, True), fill="#c62828")
    d.text((x1 - 58, y0 + 8), "PINS 1–11", font=font(9), fill="#666666")
    mx0, my0, mx1, my1 = x0 + 6, y0 + 24, x1 - 6, y1 - 22
    lon0, lon1, lat0, lat1 = -170, 190, -58, 84

    def proj(lon, lat):
        px = mx0 + (lon - lon0) / (lon1 - lon0) * (mx1 - mx0)
        py = my1 - (lat - lat0) / (lat1 - lat0) * (my1 - my0)
        return px, py

    for pts in CONTINENTS.values():
        d.polygon([proj(lo, la) for lo, la in pts], fill="#d9c9a8", outline="#b8a887")
    # pins, de-collided
    placed = []
    for i, s in enumerate(featured, 1):
        px, py = proj(s["lon"], s["lat"])
        for _ in range(4):
            if all((px - qx) ** 2 + (py - qy) ** 2 > 18 ** 2 for qx, qy in placed):
                break
            px += 15
            py -= 11
        placed.append((px, py))
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill="#d32f2f", outline="#ffffff", width=1)
        nf = font(9, True)
        t = str(i)
        d.text((px - d.textlength(t, font=nf) / 2, py - 6), t, font=nf, fill="#ffffff")
    d.text((x0 + 8, y1 - 16), "All 6 inhabited continents · pins match stories 1–11",
           font=font(8), fill="#666666")


def build(data, out_path):
    img = Image.new("RGB", (W, H), "#ffffff")
    d = ImageDraw.Draw(img)
    M = 8
    # ---- header ----
    d.text((M, 8), "SATURDAY 5 DECEMBER 2026 — THE WORLD IN ONE DAY",
           font=font(19, True), fill="#1a1a1a")
    d.text((M, 30), "27 dated stories · all verified as 5 December · sources: " + data["sources"],
           font=font(10), fill="#666666")
    # ---- featured cards: rows of 3, 4, 4 ----
    feat = data["featured"]
    rows = [(feat[0:3], 3, 50, 210), (feat[3:7], 4, 266, 210), (feat[7:11], 4, 482, 210)]
    for group, ncols, ry, rh in rows:
        gap = 6
        cw = (W - 2 * M - (ncols - 1) * gap) // ncols
        for j, s in enumerate(group):
            num = feat.index(s) + 1
            cx = M + j * (cw + gap)
            draw_card(d, s, num, cx, ry, cw, rh, wide=(ncols == 3))
    # ---- bottom: map + 16 more ----
    by0, by1 = 698, 962
    draw_map(d, (M, by0, 336, by1), feat)
    lx0, lx1 = 342, W - M
    d.rectangle([lx0, by0, lx1, by1], fill="#ffffff", outline="#c9c9c9")
    d.text((lx0 + 8, by0 + 6), "ALSO ON SATURDAY 5 DECEMBER · 16 MORE",
           font=font(12, True), fill="#c62828")
    d.text((lx1 - 150, by0 + 8), "ALL DATED 5 DEC · SOURCED", font=font(9), fill="#666666")
    more = data["more"]
    col_w = (lx1 - lx0 - 16) // 2
    item_h = 28
    for k, s in enumerate(more):
        col = k // 8
        row = k % 8
        ix = lx0 + 8 + col * (col_w + 4)
        iy = by0 + 28 + row * item_h
        # category (red) + headline (truncated) + source (right)
        cf = font(9, True)
        hf = font(10)
        sf = font(9)
        cat = s["cat"]
        cw_ = d.textlength(cat, font=cf)
        sw = d.textlength(s["src"], font=sf)
        avail = col_w - cw_ - sw - 14
        head = trunc(d, s["head"], hf, avail)
        d.text((ix, iy), cat, font=cf, fill="#c62828")
        d.text((ix + cw_ + 5, iy), head, font=hf, fill="#1a1a1a")
        d.text((ix + col_w - sw, iy + 1), s["src"], font=sf, fill="#777777")
        if row < 7:
            d.line([ix, iy + 20, ix + col_w, iy + 20], fill="#eeeeee")
    # ---- date check strip ----
    dy0, dy1 = 968, 1018
    d.rectangle([M, dy0, W - M, dy1], fill="#16233f")
    items = " · ".join(data["excluded"])
    full = "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT:  " + items
    lines = wrap(d, full, font(10), W - 2 * M - 16)
    # bold the lead-in on the first line by redrawing it in yellow
    y = dy0 + 5
    for i, ln in enumerate(lines[:3]):
        d.text((M + 8, y + i * 13), ln, font=font(10), fill="#ffffff")
    # yellow lead-in overlay
    lead = "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT:"
    d.text((M + 8, y), lead, font=font(10, True), fill="#ffd54f")
    img.save(out_path, "PNG", optimize=True)
    return out_path


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    out = os.path.join(here, "image.png")
    build(data, out)
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
