#!/usr/bin/env python3
"""Draw a one-page newspaper front page summing up the world news of
Saturday 5 December 2026, and write it to /output/entry.png.

Python 3.13, standard library only. No network, no font files, no image
files: every letter is drawn from a small built-in 5x7 bitmap font and
every picture from simple shapes. The output is fully deterministic:
two runs write identical bytes.

Stories used (all first reported on 5 December 2026):
  - Blast kills five at Russia's Sarov nuclear research centre
  - Russian strikes on Kyiv kill 25 and damage the German embassy
  - Kim Jong Un ends his first state visit to China and returns home
  - 62 killed in unrest over self-rule in Indonesia's Papua region
  - Winter rain floods displacement camps in Gaza
  - India's central bank lifts its repo rate to 6%
  - Also: Cuba condemns a jet over Havana; WMO says El Nino lasts
    into 2027; UN seeks $2.8bn for the Horn of Africa; Saudi Arabia
    intercepts a missile over Riyadh; Gukesh draws Game 8 of the
    World Chess Championship.
"""

import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (247, 242, 230)
INK = (24, 24, 24)
RED = (158, 28, 28)
BLUE = (28, 56, 104)
GREY = (105, 99, 88)
PALE = (233, 227, 211)
SKY = (214, 228, 238)
ORANGE = (214, 110, 32)
GREEN = (46, 110, 58)

# ---------------------------------------------------------------- font
# 5x7 bitmap font: each glyph is 7 rows of 5 characters ('#' = on).
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".#...", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "&": (".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", ".##.#"),
    # bullet: a small filled square in the middle rows
    "\u2022": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}


def text_width(s, scale):
    """Width in pixels of string s drawn at the given scale."""
    return len(s) * 6 * scale - scale


def wrap(text, scale, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, t=1):
        x, y, d = 0, r, 3 - 2 * r
        while x <= y:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                           (cx + x, cy - y), (cx - x, cy - y),
                           (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                for a in range(t):
                    self.set(px + a, py, color)
            if d < 0:
                d += 4 * x + 6
            else:
                d += 4 * (x - y) + 10
                y -= 1
            x += 1

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.hline(cx - dx, yy, 2 * dx + 1, color)

    def border(self, x, y, w, h, color, t=1):
        self.hline(x, y, w, color, t)
        self.hline(x, y + h - t, w, color, t)
        self.vline(x, y, h, color, t)
        self.vline(x + w - t, y, h, color, t)

    def char(self, x, y, ch, scale, color):
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    self.rect(x + col * scale, y + row * scale,
                              scale, scale, color)

    def text(self, x, y, s, scale, color, align="left"):
        # The built-in font holds capitals only; uppercase here so
        # mixed-case copy still renders every letter.
        s = s.upper()
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        for ch in s:
            self.char(x, y, ch, scale, color)
            x += 6 * scale
        return x

    def para(self, x, y, lines, scale, color, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        for ln in lines:
            self.text(x, y, ln, scale, color)
            y += leading
        return y


# ---------------------------------------------------------------- icons
def icon_blast(c, x, y, w, h):
    """Explosion over a building silhouette."""
    c.rect(x, y, w, h, SKY)
    gy = y + h - 26
    c.rect(x, gy, w, h - (gy - y), (196, 188, 168))
    # building
    bx, bw, bh = x + 18, 64, 62
    c.rect(bx, gy - bh, bw, bh, GREY)
    for wy in range(gy - bh + 8, gy - 6, 14):
        for wx in range(bx + 8, bx + bw - 8, 16):
            c.rect(wx, wy, 7, 8, PAPER)
    # burst: fixed spikes around a centre above the building
    cx, cy = bx + bw + 52, gy - 58
    spikes = [(-46, -8), (-38, -30), (-16, -44), (6, -46), (28, -34),
              (44, -14), (46, 10), (30, 30), (4, 38), (-22, 34),
              (-40, 16)]
    for dx, dy in spikes:
        c.line(cx, cy, cx + dx, cy + dy, ORANGE, 3)
    c.disc(cx, cy, 15, RED)
    c.disc(cx, cy, 8, ORANGE)
    # smoke
    c.disc(cx - 52, cy - 52, 10, (150, 144, 132))
    c.disc(cx - 34, cy - 62, 12, (150, 144, 132))
    c.disc(cx + 40, cy - 58, 9, (150, 144, 132))


def icon_building(c, x, y, w, h):
    """Damaged city building with smoke, kept inside its box."""
    c.rect(x, y, w, h, SKY)
    gy = y + h - 8
    c.rect(x + 14, gy - 36, 46, 36, GREY)
    # jagged broken top on the second tower
    c.line(x + 76, gy - 30, x + 88, gy - 40, INK, 2)
    c.line(x + 88, gy - 40, x + 100, gy - 30, INK, 2)
    c.line(x + 100, gy - 30, x + 112, gy - 38, INK, 2)
    c.rect(x + 76, gy - 30, 40, 30, (130, 124, 112))
    for wy in range(gy - 28, gy - 6, 12):
        for wx in (x + 22, x + 40, x + 84, x + 102):
            c.rect(wx, wy, 7, 7, PAPER)
    c.disc(x + 96, gy - 42, 6, (150, 144, 132))
    c.disc(x + 108, gy - 48, 6, (150, 144, 132))
    c.disc(x + 84, gy - 48, 5, (150, 144, 132))


def icon_train(c, x, y, w, h):
    """A train crossing, arrow pointing onward."""
    c.rect(x, y, w, h, PALE)
    ty = y + h // 2 - 14
    c.rect(x + 14, ty, w - 44, 30, BLUE)
    c.rect(x + 14, ty, 12, 30, RED)
    for wx in range(x + 34, x + w - 44, 22):
        c.rect(wx, ty + 7, 13, 12, PAPER)
    c.disc(x + 30, ty + 34, 6, INK)
    c.disc(x + w - 52, ty + 34, 6, INK)
    c.hline(x + 8, ty + 42, w - 16, INK, 2)
    c.hline(x + 8, ty + 48, w - 16, INK, 2)
    c.line(x + w - 26, y + h // 2 - 6, x + w - 12, y + h // 2, RED, 3)
    c.line(x + w - 26, y + h // 2 + 6, x + w - 12, y + h // 2, RED, 3)


def icon_island(c, x, y, w, h):
    """Island in the sea with a marker."""
    c.rect(x, y, w, h, (178, 205, 224))
    cx, cy = x + w // 2, y + h // 2 + 6
    pts = [(cx - 52, cy + 12), (cx - 38, cy - 14), (cx - 6, cy - 20),
           (cx + 26, cy - 10), (cx + 52, cy + 8), (cx + 30, cy + 16),
           (cx - 20, cy + 18)]
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        c.line(a[0], a[1], b[0], b[1], GREEN, 2)
    # fill the island by scanlines between its left and right edges
    for yy in range(cy - 20, cy + 19):
        xs = []
        for i in range(len(pts)):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % len(pts)]
            if (ay <= yy < by) or (by <= yy < ay):
                t = (yy - ay) / (by - ay)
                xs.append(int(ax + t * (bx - ax)))
        if len(xs) >= 2:
            c.hline(min(xs), yy, max(xs) - min(xs), GREEN)
    c.disc(cx + 6, cy - 2, 5, RED)
    c.hline(x + 10, y + h - 10, 34, (255, 255, 255), 2)
    c.hline(x + w - 46, y + h - 10, 34, (255, 255, 255), 2)


def icon_rain(c, x, y, w, h):
    """Rain cloud over tents."""
    c.rect(x, y, w, h, PALE)
    cx, cy = x + w // 2, y + 26
    c.disc(cx - 26, cy, 14, GREY)
    c.disc(cx, cy - 6, 17, GREY)
    c.disc(cx + 26, cy, 14, GREY)
    c.rect(cx - 38, cy, 76, 12, GREY)
    for i, dx in enumerate((-44, -22, 0, 22, 44)):
        c.line(cx + dx, cy + 20 + (i % 2) * 4, cx + dx - 5,
               cy + 32 + (i % 2) * 4, BLUE, 2)
    # tents
    for tx in (x + 22, x + w // 2 - 8, x + w - 58):
        c.line(tx, y + h - 12, tx + 18, y + h - 34, INK, 2)
        c.line(tx + 18, y + h - 34, tx + 36, y + h - 12, INK, 2)
        c.hline(tx, y + h - 12, 36, INK, 2)


def icon_chart(c, x, y, w, h):
    """Rising bars with an upward arrow."""
    c.rect(x, y, w, h, PALE)
    ox, oy = x + 16, y + h - 16
    c.hline(ox, oy, w - 28, INK, 2)
    c.vline(ox, y + 12, h - 28, INK, 2)
    bars = [14, 24, 34, 48]
    for i, bh in enumerate(bars):
        bx = ox + 12 + i * 34
        c.rect(bx, oy - bh, 22, bh, BLUE)
    c.line(ox + 12, oy - 14, ox + 48, oy - 26, RED, 3)
    c.line(ox + 48, oy - 26, ox + 84, oy - 40, RED, 3)
    c.line(ox + 84, oy - 40, ox + 122, oy - 54, RED, 3)
    c.line(ox + 122, oy - 54, ox + 110, oy - 52, RED, 3)
    c.line(ox + 122, oy - 54, ox + 120, oy - 40, RED, 3)
    c.text(ox + 96, y + 8, "6%", 2, RED)


# ---------------------------------------------------------------- layout
def kicker(c, x, y, s):
    c.text(x, y, s, 2, RED)


def story(c, x, y, w, h, kick, headline, deck, icon):
    """One story column: kicker, headline, icon box, deck."""
    kicker(c, x, y, kick)
    hy = y + 22
    lines = wrap(headline, 3, w)
    c.para(x, hy, lines, 3, INK, leading=25)
    iy = hy + len(lines) * 25 + 8
    ih = 64
    c.border(x, iy, w, ih, INK, 1)
    icon(c, x + 1, iy + 1, w - 2, ih - 2)
    dy = iy + ih + 10
    deck_lines = wrap(deck, 2, w)
    c.para(x, dy, deck_lines, 2, INK, leading=18)


def draw():
    c = Canvas(W, H, PAPER)
    c.border(14, 14, W - 28, H - 28, INK, 3)
    c.border(20, 20, W - 40, H - 40, INK, 1)

    # ---- masthead
    c.text(W // 2, 36, "THE WORLD", 12, INK, align="center")
    # small globes flanking the title
    for gx in (132, 892):
        c.circle(gx, 78, 34, BLUE, 2)
        c.circle(gx, 78, 22, BLUE, 1)
        c.line(gx - 34, 78, gx + 34, 78, BLUE, 1)
        c.line(gx, 44, gx, 112, BLUE, 1)
    c.hline(28, 128, W - 56, INK, 2)
    c.text(W // 2, 138, "SATURDAY, 5 DECEMBER 2026", 4, RED, align="center")
    c.hline(28, 172, W - 56, INK, 1)
    c.text(W // 2, 180, "EVERY STORY FIRST REPORTED ON 5 DECEMBER 2026",
           2, GREY, align="center")
    c.hline(28, 202, W - 56, INK, 2)

    # ---- lead story
    lx, lw = 36, 604
    kicker(c, lx, 218, "RUSSIA")
    c.para(lx, 242, wrap("BLAST KILLS FIVE AT RUSSIA'S NUCLEAR CENTRE", 5, lw),
           5, INK, leading=39)
    c.para(lx, 366,
           wrap("A fire and munitions blast at the Sarov research centre, "
                "Russia's largest nuclear site, kills five people. "
                "Officials say there is no radiation risk.", 2, lw),
           2, INK, leading=18)
    ix, iy, iw, ih = 668, 218, 320, 226
    c.border(ix, iy, iw, ih, INK, 2)
    icon_blast(c, ix + 2, iy + 2, iw - 4, ih - 4)
    c.text(ix + iw // 2, iy + ih - 20, "SAROV, RUSSIA", 2, INK, align="center")

    c.hline(28, 462, W - 56, INK, 2)

    # ---- row of three
    cols = [(28, 305), (360, 305), (692, 304)]
    row2 = [
        ("UKRAINE", "RUSSIAN STRIKES KILL 25 IN KYIV",
         "Missiles hit the capital and damage the German embassy "
         "building.", icon_building),
        ("ASIA", "KIM ENDS FIRST STATE VISIT TO CHINA",
         "North Korea's leader returns home after talks with "
         "Xi Jinping in Beijing.", icon_train),
        ("INDONESIA", "62 KILLED IN PAPUA UNREST",
         "Riots over self-rule turn deadly in Indonesia's Papua "
         "region, police say.", icon_island),
    ]
    for (x, w), (kick, head, deck, icon) in zip(cols, row2):
        story(c, x, 476, w, 0, kick, head, deck, icon)

    c.hline(28, 716, W - 56, INK, 2)

    # ---- row of two
    def wide_story(x, w, kick, head, deck, icon):
        kicker(c, x, 730, kick)
        lines = wrap(head, 4, w)
        c.para(x, 754, lines, 4, INK, leading=32)
        iy = 754 + len(lines) * 32 + 10
        ih = 92
        c.border(x, iy, 170, ih, INK, 1)
        icon(c, x + 1, iy + 1, 168, ih - 2)
        c.para(x + 184, iy + 4, wrap(deck, 2, w - 184), 2, INK, leading=18)

    wide_story(28, 471, "MIDDLE EAST", "RAINS FLOOD GAZA CAMPS",
               "Heavy winter rain swamps displacement camps, worsening "
               "conditions for families sheltering in tents.",
               icon_rain)
    wide_story(524, 472, "ECONOMY", "INDIA LIFTS KEY RATE TO 6%",
               "The Reserve Bank raises its repo rate by half a point "
               "to tame inflation; home loan costs set to rise.",
               icon_chart)

    c.hline(28, 928, W - 56, INK, 2)

    # ---- also today
    c.para(28, 940,
           wrap("ALSO TODAY: CUBA CONDEMNS JET OVER HAVANA \u2022 "
                "EL NINO TO LAST INTO 2027, WARNS WMO \u2022 "
                "UN SEEKS $2.8BN TO FIGHT FAMINE \u2022 "
                "SAUDI INTERCEPTS MISSILE OVER RIYADH \u2022 "
                "GUKESH DRAWS GAME 8 AT WORLD CHESS", 2, W - 56),
           2, INK, leading=18)
    return c


# ---------------------------------------------------------------- png
def encode_png(w, h, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = draw()
    data = encode_png(W, H, canvas.px)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
