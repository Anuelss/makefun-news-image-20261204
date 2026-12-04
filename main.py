#!/usr/bin/env python3
"""The World in One Image -- Friday 4 December 2026.

A pure-stdlib (struct / zlib / os / sys only) program that draws a
1024x1024 newspaper front-page poster summing up the world news of
Friday 4 December 2026 and writes it to /output/entry.png.

No network, no randomness, no clock: two runs write identical bytes.

Stories (all verified against sources dated in the 4 December 2026 news
cycle; see README.md):
  1. CLIMATE  - WMO: strongest El Nino on record, peaks Dec-Jan; November
                was the first month ever 2C above pre-industrial.
  2. TECH/USA - Nvidia chief Jensen Huang grilled for 3 hours by the US
                Senate over chips smuggled to China.
  3. DISASTER - M5.5 earthquake in Corum, Turkiye, felt in Ankara.
  4. DIPLOMACY- UAE quits the Sudan peace Quad.
  5. HUNGER   - UN: famine warning flashes red in the Horn of Africa;
                Guterres seeks $2.8bn for Somalia, South Sudan, Sudan.
  6. SPORT    - Chess: Gukesh holds Sindarov to a Game 7 draw; Sindarov
                leads the World Championship 4.5-2.5.
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (20, 20, 20)
WHITE = (255, 253, 247)
RED = (166, 30, 34)
NAVY = (22, 54, 92)
TEAL = (14, 107, 107)
GOLD = (192, 138, 0)
SKY = (186, 214, 235)
SKY_D = (140, 180, 215)
OCEAN = (36, 90, 140)
OCEAN_D = (22, 64, 108)
SUN = (232, 164, 32)
GREY = (90, 88, 82)
LIGHT_GREY = (220, 214, 200)

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on, '.' = off. Written from scratch.
FONT = {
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
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns list of lines."""
    words = text.split(' ')
    lines = []
    cur = ''
    for w in words:
        trial = w if not cur else cur + ' ' + w
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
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

    def polyline(self, points, color, t=1):
        for a, b in zip(points, points[1:]):
            self.line(a[0], a[1], b[0], b[1], color, t)

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
            self.fill_rect(cx - half, yy, half * 2 + 1, 1, color)

    def circle(self, cx, cy, r, color, t=2):
        for a in range(360):
            import math
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            self.fill_rect(x, y, t, t, color)

    def fill_poly(self, points, color):
        """Scanline polygon fill (points: list of (x, y))."""
        if not points:
            return
        ymin = min(p[1] for p in points)
        ymax = max(p[1] for p in points)
        n = len(points)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                        xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, color)

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centered(self, cx, y, text, scale, color):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)

    def text_block(self, x, y, lines, scale, color, leading=None):
        if leading is None:
            leading = 9 * scale
        for ln in lines:
            self.draw_text(x, y, ln, scale, color)
            y += leading
        return y


# -------------------------------------------------------------- PNG write
def _chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += _chunk(b'IHDR', ihdr)
    png += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------ illustrations
def draw_sun(c, cx, cy, r):
    import math
    for k in range(12):
        a = math.radians(k * 30)
        x0 = int(cx + (r + 6) * math.cos(a))
        y0 = int(cy + (r + 6) * math.sin(a))
        x1 = int(cx + (r + 22) * math.cos(a))
        y1 = int(cy + (r + 22) * math.sin(a))
        c.line(x0, y0, x1, y1, SUN, 4)
    c.fill_circle(cx, cy, r, SUN)
    c.fill_circle(cx - r // 3, cy - r // 3, r // 3, (244, 196, 80))


def draw_waves(c, x, y, w, h):
    """Stacked ocean wave bands."""
    import math
    bands = [(OCEAN, 0), (OCEAN_D, 1), (NAVY, 2)]
    bh = h // 3
    for idx, (col, _) in enumerate(bands):
        top = y + idx * bh
        pts = [(x, top + bh)]
        for xx in range(x, x + w + 1, 8):
            yy = top + int(7 * math.sin((xx - x) / w * math.pi * 2 + idx))
            pts.append((xx, yy))
        pts.append((x + w, top + bh))
        c.fill_poly(pts, col)
    c.fill_rect(x, y + h - 2, w, 2, NAVY)


def draw_thermometer(c, x, y, w, h):
    # tube
    c.fill_rect(x, y, w, h, WHITE)
    c.rect(x, y, w, h, INK, 2)
    # mercury: 85% full
    mh = int(h * 0.85)
    c.fill_rect(x + 3, y + h - mh, w - 6, mh - 3, RED)
    # bulb
    c.fill_circle(x + w // 2, y + h + 4, w // 2 + 6, RED)
    c.circle(x + w // 2, y + h + 4, w // 2 + 6, INK, 2)
    # tick marks
    for k in range(5):
        ty = y + 8 + k * (h - 16) // 4
        c.hline(x + w - 8, ty, 8, INK, 2)


def draw_capitol(c, x, y, w, h):
    """Simple US Capitol dome + columns."""
    import math
    # dome
    cx = x + w // 2
    dome_w = w // 2
    dome_h = h // 3
    for yy in range(dome_h):
        frac = yy / dome_h
        half = int(dome_w / 2 * (1 - frac * frac) ** 0.5)
        c.fill_rect(cx - half, y + yy, half * 2, 1, NAVY)
    # drum + columns
    c.fill_rect(x + w // 4, y + dome_h, w // 2, h // 6, NAVY)
    col_w = 8
    gap = (w - 5 * col_w) // 6
    for k in range(5):
        c.fill_rect(x + gap + k * (col_w + gap), y + dome_h + h // 6,
                    col_w, h // 2, NAVY)
    c.fill_rect(x, y + dome_h + h // 6 + h // 2, w, h // 12, NAVY)
    # flag on top
    c.vline(cx, y - 18, 18, INK, 2)
    c.fill_rect(cx, y - 18, 20, 10, RED)


def draw_chip(c, x, y, s):
    # pins
    for k in range(4):
        off = 8 + k * ((s - 16) // 3)
        c.fill_rect(x + off, y - 8, 6, 8, INK)
        c.fill_rect(x + off, y + s, 6, 8, INK)
        c.fill_rect(x - 8, y + off, 8, 6, INK)
        c.fill_rect(x + s, y + off, 8, 6, INK)
    c.fill_rect(x, y, s, s, NAVY)
    c.rect(x, y, s, s, INK, 2)
    c.fill_rect(x + s // 4, y + s // 4, s // 2, s // 2, TEAL)
    c.rect(x + s // 4, y + s // 4, s // 2, s // 2, WHITE, 2)


def draw_seismograph(c, x, y, w, h):
    c.fill_rect(x, y, w, h, WHITE)
    c.rect(x, y, w, h, INK, 2)
    mid = y + h // 2
    pts = [(x + 4, mid)]
    import math
    spikes = [0, 2, -3, 8, -14, 22, -30, 18, -8, 4, -2, 0]
    step = (w - 8) // (len(spikes) - 1)
    for k, amp in enumerate(spikes):
        pts.append((x + 4 + k * step, mid - amp))
    pts.append((x + w - 4, mid))
    c.polyline(pts, RED, 2)
    c.hline(x, mid, w, LIGHT_GREY, 1)


def draw_crack(c, x, y, w, h):
    pts = [(x, y)]
    steps = [(0.12, 0.30), (0.25, 0.65), (0.38, 0.25), (0.52, 0.70),
             (0.66, 0.35), (0.80, 0.75), (0.92, 0.45)]
    for fx, fy in steps:
        pts.append((x + int(w * fx), y + int(h * fy)))
    pts.append((x + w, y + h))
    c.polyline(pts, INK, 3)
    c.polyline([(px + 6, py + 4) for px, py in pts], GREY, 2)


def draw_flag_chips(c, x, y, labels, colors, gap=6, bw=52, bh=44):
    """Row of small flag chips; returns x positions."""
    xs = []
    for k, (lab, col) in enumerate(zip(labels, colors)):
        fx = x + k * (bw + gap)
        xs.append(fx)
        c.fill_rect(fx, y, bw, bh, col)
        c.rect(fx, y, bw, bh, INK, 2)
        c.draw_text(fx + 6, y + bh + 6, lab, 2, INK)
    return xs


def draw_wheat(c, x, y, h):
    c.vline(x, y, h, GOLD, 3)
    for k in range(5):
        gy = y + 8 + k * 14
        # grains left and right
        c.fill_circle(x - 9, gy, 6, GOLD)
        c.fill_circle(x + 9, gy + 7, 6, GOLD)
    c.fill_circle(x, y + 2, 7, GOLD)


def draw_chessboard(c, x, y, s):
    sq = s // 8
    for r in range(8):
        for col in range(8):
            colr = WHITE if (r + col) % 2 == 0 else INK
            c.fill_rect(x + col * sq, y + r * sq, sq, sq, colr)
    c.rect(x, y, s, s, INK, 2)
    # two pieces: white king on e1, black queen on d8
    kx, ky = x + 4 * sq + sq // 2, y + 7 * sq + sq // 2
    qx, qy = x + 3 * sq + sq // 2, y + 0 * sq + sq // 2
    c.fill_circle(kx, ky, sq // 2 - 1, WHITE)
    c.circle(kx, ky, sq // 2 - 1, INK, 2)
    c.draw_text(kx - 5, ky - 7, 'K', 2, INK)
    c.fill_circle(qx, qy, sq // 2 - 1, INK)
    c.draw_text(qx - 5, qy - 7, 'Q', 2, WHITE)


# ----------------------------------------------------------------- layout
def kicker_band(c, x, y, w, text, bg, fg=WHITE):
    c.fill_rect(x, y, w, 26, bg)
    c.draw_text(x + 10, y + 6, text, 2, fg)


def panel(c, x, y, w, h):
    c.fill_rect(x, y, w, h, WHITE)
    c.rect(x, y, w, h, INK, 3)


def build():
    c = Canvas(W, H, PAPER)

    # ---- masthead ----
    c.text_centered(W // 2, 26, "THE WORLD IN ONE IMAGE", 6, INK)
    c.hline(28, 84, W - 56, INK, 3)
    c.hline(28, 90, W - 56, INK, 1)
    c.text_centered(W // 2, 100, "FRIDAY - 4 DECEMBER 2026", 3, RED)
    c.text_centered(W // 2, 128, "SIX STORIES FROM AROUND THE WORLD", 2, INK)

    # ---- hero: El Nino ----
    hx, hy, hw, hh = 28, 158, 968, 292
    panel(c, hx, hy, hw, hh)
    kicker_band(c, hx, hy, hw, "CLIMATE - THE PLANET HEATS UP", RED)
    c.draw_text(hx + 18, hy + 44, "STRONGEST EL NINO", 4, INK)
    c.draw_text(hx + 18, hy + 76, "ON RECORD", 4, INK)
    c.draw_text(hx + 18, hy + 116, "UN: IT PEAKS IN DEC-JAN.", 2, NAVY)
    c.draw_text(hx + 18, hy + 140, "NOVEMBER WAS THE FIRST", 2, INK)
    c.draw_text(hx + 18, hy + 164, "MONTH EVER 2C ABOVE", 2, INK)
    c.draw_text(hx + 18, hy + 188, "PRE-INDUSTRIAL TIMES.", 2, INK)
    c.draw_text(hx + 18, hy + 224, "+3.7C OCEAN WARMING", 2, RED)
    c.draw_text(hx + 18, hy + 248, "EXPECTED DEC-FEB", 2, RED)
    # hero art, right side
    ax = hx + 560
    c.fill_rect(ax, hy + 26, hw - 560, hh - 26, SKY)
    draw_sun(c, ax + 130, hy + 105, 46)
    draw_waves(c, ax, hy + 190, hw - 560, hh - 190 - 26)
    draw_thermometer(c, ax + 300, hy + 60, 26, 120)
    c.draw_text(ax + 215, hy + 70, "+3.7C", 2, RED)

    # ---- row 2 ----
    ry, rh = 462, 208
    pw = 478
    # NVIDIA
    px = 28
    panel(c, px, ry, pw, rh)
    kicker_band(c, px, ry, pw, "TECH - USA", NAVY)
    c.draw_text(px + 14, ry + 40, "NVIDIA CHIEF", 3, INK)
    c.draw_text(px + 14, ry + 64, "GRILLED IN THE", 3, INK)
    c.draw_text(px + 14, ry + 88, "SENATE", 3, INK)
    c.draw_text(px + 14, ry + 124, "HUANG PRESSED 3 HOURS", 2, INK)
    c.draw_text(px + 14, ry + 148, "ON CHIPS SMUGGLED", 2, INK)
    c.draw_text(px + 14, ry + 172, "TO CHINA.", 2, INK)
    draw_capitol(c, px + 330, ry + 46, 120, 70)
    draw_chip(c, px + 356, ry + 138, 56)
    # Turkiye quake
    px = 518
    panel(c, px, ry, pw, rh)
    kicker_band(c, px, ry, pw, "DISASTER - TURKIYE", TEAL)
    c.draw_text(px + 14, ry + 40, "M5.5 QUAKE", 3, INK)
    c.draw_text(px + 14, ry + 64, "SHAKES TURKIYE", 3, INK)
    c.draw_text(px + 14, ry + 100, "CORUM TREMOR FELT", 2, INK)
    c.draw_text(px + 14, ry + 124, "IN ANKARA; NO DEATHS", 2, INK)
    c.draw_text(px + 14, ry + 148, "REPORTED.", 2, INK)
    draw_seismograph(c, px + 300, ry + 40, 160, 64)
    draw_crack(c, px + 300, ry + 122, 160, 60)

    # ---- row 3 ----
    ry = 682
    # UAE quits Quad
    px = 28
    panel(c, px, ry, pw, rh)
    kicker_band(c, px, ry, pw, "DIPLOMACY - SUDAN", GOLD)
    c.draw_text(px + 14, ry + 40, "UAE QUITS SUDAN", 3, INK)
    c.draw_text(px + 14, ry + 64, "PEACE QUAD", 3, INK)
    c.draw_text(px + 14, ry + 100, "ABU DHABI EXITS THE", 2, INK)
    c.draw_text(px + 14, ry + 124, "US-LED MEDIATION", 2, INK)
    c.draw_text(px + 14, ry + 148, "GROUP; TRUCE IN DOUBT.", 2, INK)
    draw_flag_chips(c, px + 300, ry + 44,
                    ["USA", "KSA", "EGY"],
                    [(178, 34, 52), (0, 122, 61), (206, 17, 38)])
    c.fill_rect(px + 300, ry + 132, 64, 44, (255, 255, 255))
    c.rect(px + 300, ry + 132, 64, 44, RED, 3)
    c.draw_text(px + 306, ry + 138, "UAE", 2, RED)
    c.draw_text(px + 306, ry + 156, "OUT", 2, RED)
    # Horn of Africa
    px = 518
    panel(c, px, ry, pw, rh)
    kicker_band(c, px, ry, pw, "HUNGER - AFRICA", RED)
    c.draw_text(px + 14, ry + 40, "UN: FAMINE", 3, INK)
    c.draw_text(px + 14, ry + 64, "WARNING FLASHES", 3, INK)
    c.draw_text(px + 14, ry + 88, "RED", 3, RED)
    c.draw_text(px + 14, ry + 124, "GUTERRES SEEKS $2.8BN", 2, INK)
    c.draw_text(px + 14, ry + 148, "FOR SOMALIA, S. SUDAN", 2, INK)
    c.draw_text(px + 14, ry + 172, "AND SUDAN.", 2, INK)
    draw_wheat(c, px + 360, ry + 44, 90)
    draw_wheat(c, px + 400, ry + 60, 74)
    c.draw_text(px + 330, ry + 152, "$2.8BN", 3, RED)

    # ---- bottom strip: chess + sources ----
    by = 902
    c.fill_rect(28, by, 968, 96, WHITE)
    c.rect(28, by, 968, 96, INK, 3)
    draw_chessboard(c, 40, by + 8, 80)
    c.draw_text(136, by + 10, "SPORT - CHESS", 2, NAVY)
    c.draw_text(136, by + 32, "GUKESH HOLDS SINDAROV IN GAME 7", 3, INK)
    c.draw_text(136, by + 60, "DRAW AFTER 48 MOVES - SINDAROV LEADS 4.5-2.5", 2, INK)
    c.text_centered(W // 2, 1000 - 18, "SOURCES: REUTERS, AP, WMO, UN NEWS, CHESS.COM", 1, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    canvas = build()
    size = write_png(canvas, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
