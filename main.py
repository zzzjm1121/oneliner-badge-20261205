#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint.

Draws a 1024x1024 Detail Passport page for SYMPHONY Prelude -- the
FIRST NOTE stamp earned on Soundcheck, with the holder's name, Prelude
Pass number and personal 8-note melody -- and writes it to
/output/entry.png.

Standard library only; no network, no fonts on disk. Text is drawn with
a built-in 5x7 bitmap font and the PNG is encoded by hand.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font: each glyph is 7 rows of 5 bits, "1" = ink.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
}

# ------------------------------------------------------------ palette
BG_TOP = (13, 18, 38)
BG_BOTTOM = (30, 44, 82)
BAR = (15, 24, 46)
CARD = (22, 32, 60)
CARD_BORDER = (84, 112, 168)
GOLD = (216, 178, 58)
GOLD_DARK = (148, 116, 28)
GOLD_PALE = (244, 214, 130)
WHITE = (242, 245, 252)
MUTED = (150, 165, 198)
NAVY = (13, 20, 38)
GREEN = (74, 222, 128)
STAFF = (120, 138, 178)

# The entry's own details.
NAME = "zzzjm1121"
PASS_NO = "No. 004821"
# Personal 8-note melody: C E G A G E D C (a rising-then-home phrase).
MELODY_NAMES = "C  E  G  A  G  E  D  C"
# Staff steps above the bottom line (higher = higher pitch), one per note.
MELODY_STEPS = [0, 2, 4, 5, 4, 2, 1, 0]
CHECKIN = "Checked in once on Soundcheck - first note earned."


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, color)

    def rect_border(self, x0, y0, x1, y1, t, color):
        self.fill_rect(x0, y0, x1, y0 + t, color)
        self.fill_rect(x0, y1 - t, x1, y1, color)
        self.fill_rect(x0, y0, x0 + t, y1, color)
        self.fill_rect(x1 - t, y0, x1, y1, color)

    def fill_circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, color)

    def ring(self, cx, cy, r_out, r_in, color):
        for y in range(cy - r_out, cy + r_out + 1):
            for x in range(cx - r_out, cx + r_out + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if r_in * r_in <= d2 <= r_out * r_out:
                    self.set(x, y, color)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, t, color):
        # Bresenham line with square thickness t, for slanted beams.
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx + dy, x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2,
                           x + t // 2 + 1, y + t // 2 + 1, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "1":
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            cx + (col + 1) * scale, y + (row + 1) * scale,
                            color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_centred(self, cx, y, s, scale, color):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, color)


def draw_note(c, cx, cy, color, stem_up=True):
    """A quaver (eighth note): filled oval head, stem, flag."""
    c.fill_ellipse(cx, cy, 13, 9, color)
    if stem_up:
        c.fill_rect(cx + 10, cy - 58, cx + 15, cy + 2, color)
        # flag sweeping right from the top of the stem
        for i in range(26):
            c.fill_rect(cx + 15, cy - 58 + i, cx + 15 + 26 - i, cy - 52 + i,
                        color)
    else:
        c.fill_rect(cx - 15, cy - 2, cx - 10, cy + 58, color)


def draw():
    c = Canvas(W, H)
    # Background: vertical gradient.
    for y in range(H):
        t = y / (H - 1)
        col = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t)
                    for i in range(3))
        c.fill_rect(0, y, W, y + 1, col)

    # Top app bar.
    c.fill_rect(0, 0, W, 96, BAR)
    c.fill_rect(0, 96, W, 99, CARD_BORDER)
    c.text(64, 26, "SYMPHONY PRELUDE", 6, WHITE)
    pill = "BNB CHAIN"
    pw = c.text_w(pill, 3)
    px0 = W - 64 - pw - 36
    c.fill_rect(px0, 26, px0 + pw + 36, 26 + 42, NAVY)
    c.rect_border(px0, 26, px0 + pw + 36, 26 + 42, 3, GOLD)
    c.text(px0 + 18, 35, pill, 3, GOLD)

    # Passport card.
    c.fill_rect(64, 128, 960, 976, CARD)
    c.rect_border(64, 128, 960, 976, 3, CARD_BORDER)
    c.text_centred(512, 156, "DETAIL PASSPORT", 5, GOLD_PALE)
    c.fill_rect(212, 216, 812, 219, CARD_BORDER)

    # ---- FIRST NOTE stamp: gold double-ring seal, left side. ----
    cx, cy = 300, 400
    c.ring(cx, cy, 174, 172, GOLD)  # thin outer accent ring, crisper edge
    c.ring(cx, cy, 168, 160, GOLD)
    c.ring(cx, cy, 148, 142, GOLD)
    c.fill_circle(cx, cy, 140, NAVY)
    c.ring(cx, cy, 140, 134, GOLD_DARK)
    draw_note(c, cx - 14, cy - 42, GOLD)
    c.text_centred(cx, cy + 18, "FIRST NOTE", 4, GOLD_PALE)
    c.text_centred(cx, cy + 58, "SOUNDCHECK", 3, MUTED)

    # ---- Details, right of the stamp. ----
    x = 520
    c.text(x, 268, "NAME", 3, GOLD)
    c.text(x, 296, NAME, 6, WHITE)
    c.fill_rect(x, 356, 920, 359, CARD_BORDER)
    c.text(x, 384, "PRELUDE PASS", 3, GOLD)
    c.text(x, 412, PASS_NO, 6, WHITE)
    c.fill_rect(x, 472, 920, 475, CARD_BORDER)
    c.text(x, 500, "MELODY - 8 NOTES", 3, GOLD)
    c.text(x, 528, MELODY_NAMES, 3, WHITE)

    # ---- Staff with the 8-note melody, bottom of the card. ----
    staff_top, staff_gap, staff_left, staff_right = 640, 22, 120, 904
    for i in range(5):
        y = staff_top + i * staff_gap
        c.fill_rect(staff_left, y, staff_right, y + 3, STAFF)
    c.text(120, 596, "MY MELODY", 3, GOLD)
    step_px = staff_gap // 2  # one diatonic step = half a line gap
    base_y = staff_top + 4 * staff_gap  # bottom line = step 0
    slot = (staff_right - staff_left - 60) // 8
    prev = None
    for i, step in enumerate(MELODY_STEPS):
        nx = staff_left + 40 + i * slot + slot // 2
        ny = base_y - step * step_px
        if prev is not None:
            # Slanted beam joining the tops of consecutive stems, so the
            # phrase reads as one connected run instead of stepped bars.
            c.line(prev[0] + 11, prev[1] - 34, nx + 11, ny - 34, 4, GOLD)
        c.fill_ellipse(nx, ny, 12, 8, GOLD)
        c.fill_rect(nx + 9, ny - 34, nx + 13, ny + 2, GOLD)
        prev = (nx, ny)
    # Note names under the staff.
    for i, name in enumerate("CEGAGEDC"):
        nx = staff_left + 40 + i * slot + slot // 2
        c.text_centred(nx, 768, name, 3, WHITE)
    c.text_centred(512, 812, CHECKIN, 3, MUTED)

    # Footer.
    foot = "SYMPHONY PRELUDE - DETAIL PASSPORT - BNB CHAIN"
    c.text_centred(512, 992, foot, 2, MUTED)
    return c


def write_png(path, canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, draw())
    assert size <= 1048576, f"entry.png too big: {size} bytes"
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
