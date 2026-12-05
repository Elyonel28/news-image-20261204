#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Friday 4 December 2026.

A newspaper front page summing up 4 December 2026 in one image.
Pure Python 3 standard library, no network, deterministic output.
Draws entry.png (1024x1024) with a hand-built 5x7 bitmap font.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (250, 246, 236)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
WHITE = (255, 255, 255)
PANEL_BG = (255, 255, 255)

# ---------------------------------------------------------------- font (5x7)
# Each glyph is 7 rows of 5 bits, '#' = on, '.' = off.
_G = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    max_chars = max(1, (max_w + scale) // (6 * scale))
    words = s.split(" ")
    lines, cur = [], ""
    for w_ in words:
        cand = w_ if not cur else cur + " " + w_
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            # long single word: hard-split it
            while len(w_) > max_chars:
                lines.append(w_[:max_chars])
                w_ = w_[max_chars:]
            cur = w_
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and r * r - 2 * r <= d <= r * r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        min_y, max_y = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(min_y, max_y + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                     (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    t = (yy - ay) / (by - ay)
                    xs.append(ax + t * (bx - ax))
            if len(xs) >= 2:
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self.set(xx, yy, c)

    def draw_text(self, x, y, s, scale, c):
        for ch in s:
            g = _G.get(ch.upper(), _G[' '])
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == '1':
                        self.rect(x + col * scale, y + r * scale,
                                  scale, scale, c)
            x += 6 * scale

    def text_centered(self, cx, y, s, scale, c):
        self.draw_text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def paragraph(self, x, y, s, scale, c, max_w, line_h, max_lines=None):
        lines = wrap_text(s, scale, max_w)
        if max_lines:
            lines = lines[:max_lines]
        for i, ln in enumerate(lines):
            self.draw_text(x, y + i * line_h, ln, scale, c)
        return len(lines)


# ---------------------------------------------------------------- pictograms
def pic_blast(cv, x, y, s, c, accent=None):
    # starburst over a small plant block
    cx, cy = x + s // 2, y + s // 2 - 6
    for ang in range(0, 360, 30):
        import math
        r = s // 2 - 2
        ex = int(cx + r * math.cos(math.radians(ang)))
        ey = int(cy + r * math.sin(math.radians(ang)))
        cv.line(cx, cy, ex, ey, c, 3)
    cv.circle(cx, cy, 7, c)
    cv.rect(x + 6, y + s - 14, s - 12, 12, c)
    cv.rect(x + 10, y + s - 22, 6, 8, c)
    cv.rect(x + s - 22, y + s - 20, 6, 6, c)


def pic_mountains(cv, x, y, s, c, accent=None):
    cv.triangle(x + 2, y + s - 4, x + s // 3, y + 8, x + 2 * s // 3 - 4,
                y + s - 4, c)
    cv.triangle(x + s // 3, y + s - 4, x + 2 * s // 3 + 2, y + 2,
                x + s - 2, y + s - 4, c)
    cv.circle(x + s - 10, y + 8, 5, c)


def pic_shield(cv, x, y, s, c, accent=None):
    cv.rect(x + 6, y + 4, s - 12, s // 2, c)
    cv.triangle(x + 6, y + s // 2 - 2, x + s // 2, y + s - 4,
                x + s - 6, y + s // 2 - 2, c)
    # check mark in the panel's own accent colour so it reads on white
    chk = accent if accent is not None else PAPER
    cv.line(x + s // 4, y + s // 2 - 2, x + s // 2 - 2, y + s // 2 + 8,
            chk, 4)
    cv.line(x + s // 2 - 2, y + s // 2 + 8, x + 3 * s // 4 + 2, y + s // 4,
            chk, 4)


def pic_ship(cv, x, y, s, c, accent=None):
    # hull
    cv.rect(x + 6, y + s - 16, s - 16, 4, c)
    cv.triangle(x + 4, y + s - 16, x + s - 4, y + s - 16, x + s - 12,
                y + s - 4, c)
    # mast + sail, right of centre
    cv.vline(x + s // 2 - 6, y + 14, s - 30, c, 3)
    cv.triangle(x + s // 2 - 4, y + 14, x + s // 2 - 4, y + 28,
                x + s - 8, y + 28, c)
    # blast star, top-left, clear of the sail
    cx, cy = x + 11, y + 11
    for (dx, dy) in ((-7, 0), (7, 0), (0, -7), (0, 7), (-5, -5), (5, -5),
                     (-5, 5), (5, 5)):
        cv.line(cx, cy, cx + dx, cy + dy, c, 2)
    cv.circle(cx, cy, 3, c)


def pic_chart(cv, x, y, s, c, accent=None):
    bars = [34, 28, 22, 14]
    bw = (s - 8) // 4
    for i, bh in enumerate(bars):
        bx = x + 4 + i * bw
        cv.rect(bx, y + s - 6 - bh, bw - 4, bh, c)
    cv.line(x + 2, y + 6, x + s - 4, y + s - 12, c, 3)
    # arrow head
    cv.line(x + s - 4, y + s - 12, x + s - 14, y + s - 12, c, 3)
    cv.line(x + s - 4, y + s - 12, x + s - 4, y + s - 22, c, 3)


def pic_ballot(cv, x, y, s, c, accent=None):
    cv.rect(x + 6, y + s // 2, s - 12, s // 2 - 6, c)
    cv.rect(x + 2, y + s // 2 - 8, s - 4, 8, c)
    cv.rect(x + s // 2 - 8, y + s // 2 - 5, 16, 3, PAPER)
    cv.line(x + s // 4, y + s // 2 - 18, x + s // 2 - 2, y + s // 2 - 8,
            c, 4)
    cv.line(x + s // 2 - 2, y + s // 2 - 8, x + 3 * s // 4 + 4,
            y + s // 2 - 24, c, 4)


# ---------------------------------------------------------------- stories
STORIES = [
    dict(tag="RUSSIA", color=(192, 57, 43),
         headline="BLAST AT RUSSIA'S NUCLEAR CENTRE",
         stat="5 KILLED",
         caption=("Blast and fire at the Federal Nuclear Center in Sarov. "
                  "Officials say no radiation leaked."),
         source="SOURCE: AP", pic=pic_blast),
    dict(tag="INDONESIA", color=(211, 84, 0),
         headline="PAPUA TOLL RISES TO 62",
         stat="62 DEAD",
         caption=("Death toll rises in unrest across Papua, 39 in Wamena. "
                  "69 injured, 11,111 displaced."),
         source="SOURCE: AP", pic=pic_mountains),
    dict(tag="GAZA", color=(14, 124, 123),
         headline="GAZA FORCE WITHIN WEEKS",
         stat="30-60 DAYS",
         caption=("An international force could enter Gaza in 30-60 days, "
                  "up to 500 troops, starting in Rafah."),
         source="SOURCE: AP / BOARD OF PEACE", pic=pic_shield),
    dict(tag="YEMEN", color=(108, 52, 131),
         headline="HOUTHI STRIKE KILLS SYRIAN NAVY CHIEF",
         stat="4 OFFICERS",
         caption=("Houthis hit a Saudi base, killing Syria's navy chief "
                  "and three officers."),
         source="SOURCE: AP", pic=pic_ship),
    dict(tag="USA", color=(31, 97, 141),
         headline="US JOBS MISS, STOCKS SLIDE",
         stat="6,000 JOBS LOST",
         caption=("US lost 6,000 jobs in November. Stocks fell; Nvidia "
                  "delayed its report; Bitcoin under $50,000."),
         source="SOURCE: DOW JONES / MORNINGSTAR", pic=pic_chart),
    dict(tag="VENEZUELA", color=(30, 132, 73),
         headline="GONZALEZ BACK IN VENEZUELA",
         stat="BACK FROM EXILE",
         caption=("Edmundo Gonzalez, widely seen as Venezuela's election "
                  "winner, returns from exile in Spain."),
         source="SOURCE: AP", pic=pic_ballot),
]


BRIEFS = [
    "EU RELEASES EUR 1.79BN FOR UKRAINE DEFENCE",
    "RUSSIA PROTESTS FAKE MACRON-BURNHAM TRANSCRIPT",
    "DUTERTE TESTIFIES IN IMPEACHMENT TRIAL",
    "DOORDASH: HACKERS USED AI TO STEAL DATA",
    "GAMBIA VOTES TOMORROW; BARROW SEEKS 3RD TERM",
    "KIM JONG UN RETURNS HOME FROM CHINA VISIT",
]


def draw_panel(cv, x, y, w, h, st):
    color = st["color"]
    cv.rect(x, y, w, h, PANEL_BG)
    # border
    cv.rect(x, y, w, 2, color)
    cv.rect(x, y + h - 2, w, 2, color)
    cv.rect(x, y, 2, h, color)
    cv.rect(x + w - 2, y, 2, h, color)
    # colour band with pictogram + region tag
    cv.rect(x + 2, y + 2, w - 4, 62, color)
    st["pic"](cv, x + 14, y + 8, 52, WHITE, color)
    cv.draw_text(x + 80, y + 26, st["tag"], 2, WHITE)
    # headline
    inner = w - 28
    cv.paragraph(x + 14, y + 78, st["headline"], 2, INK, inner, 19,
                 max_lines=2)
    # accent rule
    cv.rect(x + 14, y + 122, 64, 4, color)
    # big stat
    cv.draw_text(x + 14, y + 138, st["stat"], 3, color)
    # caption
    cv.paragraph(x + 14, y + 176, st["caption"], 2, INK, inner, 18,
                 max_lines=3)
    # source line
    cv.draw_text(x + 14, y + h - 24, st["source"], 1, (110, 110, 110))


def build():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.rect(0, 0, W, 6, NAVY)
    cv.rect(0, H - 6, W, 6, NAVY)
    cv.rect(0, 0, 6, H, NAVY)
    cv.rect(W - 6, 0, 6, H, NAVY)

    # masthead
    cv.text_centered(W // 2, 20, "THE WORLD IN ONE DAY", 6, NAVY)
    cv.hline(24, 72, W - 48, NAVY, 3)
    cv.text_centered(W // 2, 86, "FRIDAY 4 DECEMBER 2026", 3, INK)
    cv.hline(24, 114, W - 48, NAVY, 3)

    # grid 2x3
    gx, gy = 24, 126
    pw, ph = 484, 262
    gap = 14
    for i, st in enumerate(STORIES):
        px = gx + (i % 2) * (pw + gap)
        py = gy + (i // 2) * (ph + gap)
        draw_panel(cv, px, py, pw, ph, st)

    # "more from Friday" strip: 3 columns x 2 rows, one line each
    cv.hline(24, 946, W - 48, NAVY, 2)
    cv.text_centered(W // 2, 952, "MORE FROM FRIDAY 4 DECEMBER", 2, NAVY)
    col_w = (W - 48) // 3
    for i, b in enumerate(BRIEFS):
        bx = 24 + (i % 3) * col_w
        by = 972 + (i // 3) * 13
        cv.rect(bx, by + 1, 5, 5, NAVY)
        cv.draw_text(bx + 9, by, b, 1, INK)

    # footer ticker
    ty = 992
    cv.rect(24, ty, W - 48, 26, NAVY)
    ticker = ("STORM KILLS 3 IN CALIFORNIA-TIJUANA  |  "
              "SYDNEY HITS 39C IN FIRST HEATWAVE")
    cv.draw_text(24 + (W - 48 - text_width(ticker, 2)) // 2, ty + 6,
                 ticker, 2, WHITE)
    return cv


# ---------------------------------------------------------------- PNG encode
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    cv = build()
    data = png_bytes(cv)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        if os.path.isdir("/output") and os.access("/output", os.W_OK):
            out_dir = "/output"
        else:
            out_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
