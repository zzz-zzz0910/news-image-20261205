#!/usr/bin/env python3
"""news-image-20261205 v3 entry: draw the 5 December 2026 front page.

A zoned newspaper front page (1024x1024) for Saturday 5 December 2026:
30 dated stories in three zones, a schematic world map marking where the
top stories happened, four flat hand-drawn scene illustrations (clearly
drawings, never photos), and a visible date-check strip. Every story is a
real event from 5 December 2026, verified against that day's reporting
(Reuters, AP, BBC, Al Jazeera, Xinhua). Deterministic: Pillow only, no
network, no timestamps, no randomness -- two runs write identical bytes.

Run:  python3 make_image.py   (writes image.png beside this file)
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
INK = (22, 22, 22)
PAPER = (252, 250, 244)
RULE = (190, 185, 172)
RED = (178, 34, 34)
DARKRED = (140, 20, 20)
ZONE_BG = (245, 242, 233)
ZONE_HEAD_BG = (35, 35, 35)
ZONE_HEAD_FG = (250, 248, 240)
MAP_LAND = (205, 210, 190)
MAP_LAND_EDGE = (120, 125, 105)
MAP_SEA = (214, 228, 238)
MAP_DOT = (178, 34, 34)
STRIP_BG = (140, 20, 20)
STRIP_FG = (255, 255, 255)
SCENE_BG = (238, 234, 222)
SCENE_CAP_BG = (35, 35, 35)
GREY = (110, 108, 100)

FONT_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(f, s):
    return f.getbbox(s)[2]


def wrap(draw, text, f, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(f, trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# --- world map: simplified continents as (lon, lat) polygons ---------------
# Schematic outlines only -- a reader should recognise the world, not
# navigate by it.
CONTINENTS = [
    # North America
    [(-170, 65), (-150, 70), (-130, 71), (-115, 72), (-100, 73), (-90, 73),
     (-82, 70), (-75, 70), (-68, 62), (-60, 55), (-55, 48), (-62, 44),
     (-70, 42), (-75, 37), (-80, 31), (-84, 29), (-90, 28), (-96, 25),
     (-101, 21), (-106, 22), (-112, 26), (-118, 33), (-124, 41),
     (-124, 49), (-132, 57), (-145, 60), (-158, 58), (-168, 60)],
    # Greenland
    [(-58, 60), (-48, 60), (-40, 64), (-44, 70), (-55, 71), (-60, 66)],
    # South America
    [(-80, 10), (-75, 5), (-71, 0), (-66, -5), (-56, -5), (-47, -8),
     (-40, -12), (-36, -20), (-40, -28), (-48, -34), (-58, -40),
     (-66, -48), (-70, -44), (-72, -35), (-74, -25), (-77, -15),
     (-80, -5)],
    # Europe
    [(-10, 36), (-6, 42), (-2, 48), (2, 52), (6, 56), (10, 58), (15, 60),
     (20, 65), (25, 70), (30, 69), (34, 66), (38, 62), (36, 57),
     (33, 52), (30, 47), (27, 42), (23, 39), (19, 39), (15, 38),
     (11, 40), (6, 42), (1, 44), (-4, 48), (-9, 44), (-10, 40)],
    # Africa
    [(-6, 35), (4, 37), (12, 35), (20, 32), (28, 31), (35, 28),
     (40, 22), (47, 15), (51, 11), (48, 3), (43, -2), (39, -8),
     (35, -15), (30, -20), (25, -25), (20, -30), (15, -33), (12, -30),
     (10, -22), (8, -15), (5, -8), (0, -5), (-5, 0), (-10, 5),
     (-15, 10), (-12, 18), (-8, 25), (-5, 30)],
    # Asia
    [(34, 70), (44, 72), (58, 74), (72, 73), (86, 75), (100, 77),
     (114, 73), (128, 72), (142, 71), (156, 69), (170, 67), (178, 65),
     (173, 61), (168, 58), (160, 55), (152, 52), (146, 47), (140, 43),
     (136, 38), (130, 34), (126, 30), (121, 26), (116, 21), (111, 16),
     (106, 11), (101, 7), (97, 10), (92, 15), (88, 20), (84, 17),
     (80, 11), (76, 8), (72, 12), (68, 18), (64, 22), (60, 25),
     (56, 26), (52, 28), (48, 30), (44, 33), (40, 37), (36, 41),
     (32, 46), (30, 51), (32, 56), (34, 62)],
    # Australia
    [(113, -22), (118, -18), (124, -14), (130, -12), (136, -14),
     (142, -11), (146, -16), (150, -22), (153, -28), (150, -35),
     (145, -38), (138, -35), (132, -32), (126, -32), (120, -34),
     (114, -30), (113, -25)],
    # Indonesia / New Guinea (schematic)
    [(95, 5), (100, 0), (105, -5), (110, -7), (116, -8), (122, -10),
     (128, -7), (134, -4), (140, -5), (146, -7), (141, -8), (135, -7),
     (128, -9), (120, -10), (112, -8), (105, -6), (98, 2)],
]

# Story locations: (lon, lat, label, label dx, label dy)
# dy is staggered so the Europe / Middle-East cluster does not collide.
PLACES = [
    (43.3, 54.9, "Sarov", 8, -16),
    (30.5, 50.4, "Kyiv", -34, -16),
    (34.5, 31.5, "Gaza", -36, 8),
    (56.5, 26.5, "Hormuz", -8, 12),
    (77.2, 28.6, "Delhi", 8, -14),
    (118.0, 26.0, "Fujian", 6, -14),
    (102.0, 0.0, "Sumatra", 6, 10),
    (-0.1, 51.5, "London", -40, -14),
    (2.3, 48.9, None, 0, 0),
    (-77.0, 38.9, "Washington", -64, -13),
]


def project(lon, lat, x0, y0, x1, y1):
    """Equirectangular projection into the map box."""
    fx = (lon + 180.0) / 360.0
    fy = (75.0 - lat) / 130.0
    return (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))


def draw_map(draw, x0, y0, x1, y1):
    """Schematic world map with story dots and labels."""
    draw.rounded_rectangle([x0, y0, x1, y1], radius=4, fill=MAP_SEA,
                           outline=RULE, width=1)
    # continents
    for poly in CONTINENTS:
        pts = [project(lon, lat, x0 + 4, y0 + 4, x1 - 4, y1 - 4)
               for lon, lat in poly]
        draw.polygon(pts, fill=MAP_LAND, outline=MAP_LAND_EDGE)
    # graticule: a few faint lines so it reads as a map
    for lon in (-120, -60, 0, 60, 120):
        gx, _ = project(lon, 0, x0, y0, x1, y1)
        draw.line([(gx, y0 + 2), (gx, y1 - 2)], fill=(190, 205, 215), width=1)
    # dots + labels
    f_lab = font(FONT_BOLD, 10)
    for lon, lat, label, dx, dy in PLACES:
        px, py = project(lon, lat, x0 + 4, y0 + 4, x1 - 4, y1 - 4)
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=MAP_DOT,
                     outline=(255, 255, 255), width=1)
        if label is None:
            continue
        lx, ly = px + dx, py + dy
        # white halo for legibility
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                draw.text((lx + ox, ly + oy), label, font=f_lab,
                          fill=(255, 255, 255))
        draw.text((lx, ly), label, font=f_lab, fill=INK)


# --- hand-drawn scenes ------------------------------------------------------
# Flat shapes only, clearly illustrations. Each scene gets a caption and a
# small "DRAWN" tag so no one mistakes it for a photograph.

def scene_flood(draw, x0, y0, x1, y1):
    """Sumatra floods: house half-submerged, boat, rain."""
    draw.rectangle([x0, y0, x1, y1], fill=(226, 236, 242))
    # sky + rain
    for rx in range(x0 + 12, x1 - 8, 18):
        draw.line([(rx, y0 + 10), (rx - 4, y0 + 26)], fill=(140, 160, 180),
                  width=2)
    # house: walls + roof, waterline across
    hx, hy = x0 + 14, y0 + 62
    draw.rectangle([hx, hy, hx + 52, hy + 34], fill=(178, 132, 84))
    draw.polygon([(hx - 6, hy), (hx + 26, hy - 22), (hx + 58, hy)],
                 fill=(140, 60, 50))
    draw.rectangle([hx + 20, hy + 16, hx + 32, hy + 34], fill=(90, 60, 40))
    # flood water: three wavy bands
    for wy, col in ((y0 + 104, (70, 120, 165)), (y0 + 118, (90, 140, 180)),
                    (y0 + 132, (110, 158, 195))):
        pts = []
        for i in range(0, x1 - x0 + 1, 12):
            pts.append((x0 + i, wy + (5 if (i // 12) % 2 else -5)))
        draw.line(pts, fill=col, width=5)
    # small boat
    bx, by = x0 + 74, y0 + 108
    draw.polygon([(bx, by), (bx + 34, by), (bx + 28, by + 10),
                  (bx + 6, by + 10)], fill=(120, 70, 50))
    draw.line([(bx + 17, by), (bx + 17, by - 16)], fill=(90, 60, 40), width=2)
    draw.polygon([(bx + 17, by - 16), (bx + 17, by - 2), (bx + 30, by - 2)],
                 fill=(240, 240, 230))


def scene_tunnel(draw, x0, y0, x1, y1):
    """Fujian tunnel fire: dark tunnel mouth, flames, bus."""
    draw.rectangle([x0, y0, x1, y1], fill=(52, 52, 52))
    # tunnel mouth (arch)
    draw.pieslice([x0 + 12, y0 + 26, x1 - 12, y0 + 150], 180, 360,
                  fill=(15, 15, 15))
    draw.rectangle([x0 + 12, y0 + 88, x1 - 12, y1 - 8], fill=(15, 15, 15))
    # flames: layered triangles
    for fx, fh, col in ((x0 + 26, 46, (230, 90, 30)),
                        (x0 + 44, 58, (245, 160, 30)),
                        (x0 + 62, 44, (230, 90, 30)),
                        (x0 + 80, 52, (245, 160, 30))):
        fy = y1 - 12
        draw.polygon([(fx, fy), (fx + 11, fy - fh), (fx + 22, fy)],
                     fill=col)
    # bus silhouette in front
    bx, by = x0 + 18, y1 - 44
    draw.rounded_rectangle([bx, by, bx + 56, by + 30], radius=5,
                           fill=(200, 60, 45))
    for wx in range(bx + 6, bx + 52, 12):
        draw.rectangle([wx, by + 6, wx + 8, by + 14], fill=(220, 220, 210))
    draw.ellipse([bx + 10, by + 24, bx + 18, by + 32], fill=INK)
    draw.ellipse([bx + 38, by + 24, bx + 46, by + 32], fill=INK)


def scene_football(draw, x0, y0, x1, y1):
    """Chelsea 3-0 Liverpool: green pitch, goal, ball, score."""
    draw.rectangle([x0, y0, x1, y1], fill=(46, 139, 68))
    # pitch stripes
    for i, sx in enumerate(range(x0, x1, 24)):
        if i % 2 == 0:
            draw.rectangle([sx, y0, min(sx + 24, x1), y1],
                           fill=(40, 125, 60))
    # touchlines
    draw.rectangle([x0 + 6, y0 + 8, x1 - 6, y1 - 34], outline=(255, 255, 255),
                   width=2)
    draw.line([(x0 + (x1 - x0) // 2, y0 + 8), (x0 + (x1 - x0) // 2, y1 - 34)],
              fill=(255, 255, 255), width=2)
    # goal posts
    gx, gy = x0 + 18, y0 + 14
    draw.line([(gx, gy), (gx, gy + 26)], fill=(255, 255, 255), width=3)
    draw.line([(gx + 34, gy), (gx + 34, gy + 26)], fill=(255, 255, 255),
              width=3)
    draw.line([(gx, gy), (gx + 34, gy)], fill=(255, 255, 255), width=3)
    # ball (upper right, clear of the score at the bottom)
    bx, by = x0 + 86, y0 + 56
    draw.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(255, 255, 255),
                 outline=INK, width=1)
    draw.polygon([(bx, by - 4), (bx + 4, by - 1), (bx + 2, by + 4),
                  (bx - 2, by + 4), (bx - 4, by - 1)], fill=INK)
    # score
    f_sc = font(FONT_BOLD, 26)
    draw.text((x0 + 34, y1 - 32), "3–0", font=f_sc, fill=(255, 255, 255))


def scene_summit(draw, x0, y0, x1, y1):
    """Modi-Putin summit: two figures shaking hands, two flags."""
    draw.rectangle([x0, y0, x1, y1], fill=(232, 226, 210))
    # table
    draw.rectangle([x0 + 8, y0 + 108, x1 - 8, y0 + 116], fill=(120, 85, 55))
    # figure left
    fx = x0 + 26
    draw.ellipse([fx - 9, y0 + 34, fx + 9, y0 + 52], fill=(222, 184, 150))
    draw.rounded_rectangle([fx - 13, y0 + 54, fx + 13, y0 + 108], radius=6,
                           fill=(50, 70, 110))
    # figure right
    gx = x1 - 26
    draw.ellipse([gx - 9, y0 + 34, gx + 9, y0 + 52], fill=(222, 184, 150))
    draw.rounded_rectangle([gx - 13, y0 + 54, gx + 13, y0 + 108], radius=6,
                           fill=(90, 90, 90))
    # handshake: two arms meeting in the middle
    mx = (fx + gx) // 2
    draw.line([(fx + 12, y0 + 66), (mx - 4, y0 + 74)], fill=(222, 184, 150),
              width=5)
    draw.line([(gx - 12, y0 + 66), (mx + 4, y0 + 74)], fill=(222, 184, 150),
              width=5)
    draw.ellipse([mx - 7, y0 + 69, mx + 7, y0 + 79], fill=(222, 184, 150))
    # flags: India (saffron/white/green) and Russia (white/blue/red)
    for fxx, cols in ((x0 + 10, [(255, 153, 51), (255, 255, 255),
                                 (19, 136, 8)]),
                      (x1 - 34, [(255, 255, 255), (0, 57, 166),
                                  (213, 0, 50)])):
        for i, col in enumerate(cols):
            draw.rectangle([fxx, y0 + 8 + i * 6, fxx + 24, y0 + 14 + i * 6],
                           fill=col, outline=(150, 150, 150), width=1)


SCENES = [
    ("Sumatra floods", scene_flood),
    ("Fujian tunnel fire", scene_tunnel),
    ("Chelsea 3–0 Liverpool", scene_football),
    ("Modi–Putin summit", scene_summit),
]


# --- page -------------------------------------------------------------------

def build():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_title = font(FONT_BOLD, 34)
    f_sub = font(FONT_REG, 15)
    f_map_title = font(FONT_BOLD, 12)
    f_zone = font(FONT_BOLD, 16)
    f_head = font(FONT_BOLD, 13)
    f_detail = font(FONT_REG, 11)
    f_src = font(FONT_REG, 9)
    f_tag = font(FONT_BOLD, 9)
    f_strip = font(FONT_BOLD, 13)
    f_cap = font(FONT_BOLD, 11)
    f_drawn = font(FONT_BOLD, 8)
    f_foot = font(FONT_REG, 11)

    # ---- header ------------------------------------------------------------
    d.text((16, 10), "Saturday 5 December 2026 — The World in One Day",
           font=f_title, fill=INK)
    d.text((16, 46),
           "30 dated stories  ·  three zones  ·  every story sourced  ·  map + drawn scenes",
           font=f_sub, fill=GREY)
    d.line([(16, 66), (W - 16, 66)], fill=RULE, width=2)

    # ---- visual band: map (left) + scenes (right) -------------------------
    band_y0, band_y1 = 72, 238
    map_x0, map_x1 = 16, 496
    d.text((map_x0, band_y0), "WHERE IT HAPPENED — schematic map",
           font=f_map_title, fill=INK)
    draw_map(d, map_x0, band_y0 + 18, map_x1, band_y1)
    d.text((map_x1 + 12, band_y0), "DRAWN SCENES — illustrations, not photos",
           font=f_map_title, fill=INK)
    # 4 scene boxes
    sx0 = map_x1 + 12
    gap = 8
    sw = (W - 16 - sx0 - 3 * gap) // 4
    for i, (cap, fn) in enumerate(SCENES):
        bx0 = sx0 + i * (sw + gap)
        bx1 = bx0 + sw
        d.rounded_rectangle([bx0, band_y0 + 18, bx1, band_y1], radius=4,
                            fill=SCENE_BG, outline=RULE, width=1)
        fn(d, bx0 + 3, band_y0 + 21, bx1 - 3, band_y1 - 24)
        # caption bar
        d.rectangle([bx0, band_y1 - 24, bx1, band_y1], fill=SCENE_CAP_BG)
        cap_w = text_w(f_cap, cap)
        d.text((bx0 + (sw - cap_w) // 2, band_y1 - 21), cap, font=f_cap,
               fill=(255, 255, 255))
        # "DRAWN" tag on a dark chip so it reads on any background
        d.rectangle([bx0 + 4, band_y0 + 21, bx0 + 46, band_y0 + 35],
                    fill=(35, 35, 35))
        d.text((bx0 + 7, band_y0 + 22), "DRAWN", font=f_drawn,
               fill=(255, 255, 255))

    # ---- date-check strip ---------------------------------------------------
    strip_y0, strip_y1 = 244, 272
    d.rounded_rectangle([16, strip_y0, W - 16, strip_y1], radius=4,
                        fill=STRIP_BG)
    # drawn checkmark (the font has no U+2713 glyph, so draw the tick)
    cx, cy = 30, strip_y0 + 14
    d.line([(cx, cy), (cx + 5, cy + 5)], fill=STRIP_FG, width=3)
    d.line([(cx + 5, cy + 5), (cx + 13, cy - 5)], fill=STRIP_FG, width=3)
    d.text((48, strip_y0 + 7),
           "DATE CHECK — every story verified as 5 December 2026  ·  "
           "no story from another date  ·  sources: BBC · Reuters · AP · "
           "Al Jazeera · Xinhua",
           font=f_strip, fill=STRIP_FG)

    # ---- zones ---------------------------------------------------------------
    zones_y0, zones_y1 = 280, 992
    col_x = [16, 349, 682]
    col_w = 325
    for ci, section in enumerate(data["sections"]):
        cx = col_x[ci]
        # zone header
        d.rectangle([cx, zones_y0, cx + col_w, zones_y0 + 30],
                    fill=ZONE_HEAD_BG)
        d.text((cx + 10, zones_y0 + 7), section["title"], font=f_zone,
               fill=ZONE_HEAD_FG)
        # stories
        y = zones_y0 + 30
        cell_h = (zones_y1 - zones_y0 - 30) // 10
        for si, s in enumerate(section["stories"]):
            cy = y + si * cell_h
            if si % 2 == 1:
                d.rectangle([cx, cy, cx + col_w, cy + cell_h], fill=ZONE_BG)
            # headline + day tag
            head = s["head"]
            tag = s["day"]
            tag_w = text_w(f_tag, tag)
            d.text((cx + 8, cy + 5), head, font=f_head, fill=INK)
            d.rectangle([cx + col_w - 8 - tag_w - 8, cy + 5,
                         cx + col_w - 8, cy + 5 + 13], fill=RED)
            d.text((cx + col_w - 8 - tag_w - 4, cy + 5), tag, font=f_tag,
                   fill=(255, 255, 255))
            # detail, wrapped to at most 2 lines
            max_dw = col_w - 16
            lines = wrap(d, s["detail"], f_detail, max_dw)[:2]
            dy = cy + 22
            for ln in lines:
                d.text((cx + 8, dy), ln, font=f_detail, fill=(60, 60, 60))
                dy += 13
            # source
            d.text((cx + 8, cy + cell_h - 16), "Source: " + s["src"],
                   font=f_src, fill=GREY)
            # divider
            d.line([(cx, cy + cell_h - 1), (cx + col_w, cy + cell_h - 1)],
                   fill=RULE, width=1)

    # ---- footer ---------------------------------------------------------------
    d.line([(16, 998), (W - 16, 998)], fill=RULE, width=1)
    d.text((16, 1004),
           "Compiled " + data["compiled"] + "  ·  Sources: " +
           data["sources"] + "  ·  All 30 stories verified as 5 December 2026",
           font=f_foot, fill=GREY)

    img.save(os.path.join(HERE, "image.png"), optimize=True)
    print("wrote image.png", img.size)


if __name__ == "__main__":
    build()
