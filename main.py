#!/usr/bin/env python3
"""One-image summary of the world's news of Saturday 28 November 2026.

Draws a newspaper-style front page, 1024x1024, with the standard library
only: a hand-written 5x7 bitmap font and a hand-written PNG encoder.
No network, no timestamps, no randomness: running this file twice writes
byte-identical output to /output/entry.png.
"""

import math
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (246, 241, 227)
CARD = (255, 253, 247)
INK = (26, 26, 26)
RED = (179, 32, 44)
BLUE = (31, 58, 95)
GREY = (112, 107, 92)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is seven rows of five "0"/"1" characters.
# ---------------------------------------------------------------------------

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
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10000", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01101", "10011", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "11011", "10001"),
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
    ";": ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "—": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "10011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "•": ("00000", "00000", "01100", "11110", "11110", "01100", "00000"),
}

BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


# ---------------------------------------------------------------------------
# Canvas and drawing helpers
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(color) * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, self.w)
        y1 = min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color):
        x = 0
        y = r
        d = 1 - r
        while x <= y:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                           (cx + x, cy - y), (cx - x, cy - y),
                           (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                self.set(px, py, color)
            if d < 0:
                d += 2 * x + 3
            else:
                d += 2 * (x - y) + 5
                y -= 1
            x += 1

    def chord(self, cx, cy, r, dy, color):
        half = int(math.sqrt(max(r * r - dy * dy, 0)))
        self.hline(cx - half, cy + dy, 2 * half + 1, color)


def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(cv, x, y, text, scale, color, bold=False):
    cx = x
    for ch in text:
        glyph = FONT.get(ch, BLANK)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
                    if bold:
                        cv.fill_rect(cx + col * scale + 1, y + row * scale,
                                     scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(cv, y, text, scale, color, bold=False, cx=512):
    x = cx - text_width(text, scale) // 2
    draw_text(cv, x, y, text, scale, color, bold=bold)


def wrap(text, max_w, scale):
    lines = []
    cur = ""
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


def draw_para(cv, x, y, text, scale, color, max_w, line_h,
              bold=False, max_lines=None):
    lines = wrap(text, max_w, scale)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * line_h, line, scale, color, bold=bold)
    return len(lines)


# ---------------------------------------------------------------------------
# PNG encoding (standard library only)
# ---------------------------------------------------------------------------

def png_bytes(w, h, rgb):
    raw = bytearray()
    stride = w * 3
    for yy in range(h):
        raw.append(0)
        raw += rgb[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# The front page
# ---------------------------------------------------------------------------

def draw_card(cv, x, y, w, h, kicker, headline, body, body_lines=5):
    cv.fill_rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, INK, 1)
    cv.fill_rect(x, y, w, 4, RED)
    draw_text(cv, x + 16, y + 16, kicker, 2, RED)
    draw_para(cv, x + 16, y + 42, headline, 2, INK, w - 32, 18,
              bold=True, max_lines=2)
    draw_para(cv, x + 16, y + 86, body, 2, INK, w - 32, 17,
              max_lines=body_lines)


def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Outer double border.
    cv.rect(10, 10, 1004, 1004, INK, 2)
    cv.rect(15, 15, 994, 994, INK, 1)

    # --- Masthead ---------------------------------------------------------
    # Small globe at the left.
    cv.circle(72, 60, 28, BLUE)
    cv.circle(72, 60, 27, BLUE)
    cv.chord(72, 60, 28, -14, BLUE)
    cv.chord(72, 60, 28, 0, BLUE)
    cv.chord(72, 60, 28, 14, BLUE)
    cv.fill_rect(71, 32, 2, 56, BLUE)
    for dx in (-14, 14):
        half = int(math.sqrt(max(28 * 28 - dx * dx, 0)))
        cv.fill_rect(72 + dx, 60 - half, 1, 2 * half + 1, BLUE)

    draw_centered(cv, 30, "THE DAILY GLOBE", 8, INK, bold=True)
    draw_centered(cv, 100, "SATURDAY, 28 NOVEMBER 2026  —  THE WORLD IN ONE PAGE",
                  2, GREY)
    cv.fill_rect(28, 122, 968, 2, INK)
    cv.fill_rect(28, 126, 968, 1, INK)

    # --- Top story --------------------------------------------------------
    draw_text(cv, 28, 142, "TOP STORY  •  TAIWAN", 2, RED)
    draw_text(cv, 28, 166, "TAIWAN VOTES", 9, INK, bold=True)
    draw_para(cv, 28, 242,
              "Voters elect mayors and county chiefs and decide in a "
              "referendum whether to restart nuclear power, as China sends "
              "warplanes around the island and state media attack Taipei's "
              "ruling-party candidate.",
              2, INK, 968, 18)
    cv.fill_rect(28, 308, 968, 2, INK)

    # --- Story cards ------------------------------------------------------
    # Row 1
    draw_card(cv, 28, 322, 476, 190, "GULF OF OMAN",
              "US disables ship 'breaching Iran blockade'",
              "US forces fired on the Palau-flagged Pacific Archer after it "
              "tried to run the naval blockade on Iranian ports, the "
              "military said.")
    draw_card(cv, 520, 322, 476, 190, "AFGHANISTAN",
              "Blast beside school kills 10 pupils",
              "A blast at a mining explosives depot beside a school in "
              "Asadabad, Kunar, killed 10 pupils and wounded 110 more, "
              "most of them children.")
    # Row 2
    draw_card(cv, 28, 524, 476, 190, "MYANMAR",
              "Airstrikes kill 30, wedding hit",
              "Jets bombed a wedding venue in Moe Bye, killing 21 people "
              "including five children, and struck Rakhine state. About 60 "
              "have died in three days.")
    draw_card(cv, 520, 524, 476, 190, "RED SEA",
              "Houthis and Saudis trade attacks",
              "Saudi Arabia said it intercepted missiles on Saturday, "
              "including a cruise missile aimed at Riyadh. The Houthis "
              "claimed hits on the airport, a refinery and power stations.")
    # Row 3, full width
    draw_card(cv, 28, 726, 968, 190, "SPAIN",
              "Spain votes tomorrow as right leads polls",
              "Spaniards go to the polls on Sunday in a snap election "
              "called by prime minister Pedro Sanchez. Polls point to a "
              "right-wing win, with the conservative Popular Party and "
              "far-right Vox ahead of the Socialists. Sanchez hopes the "
              "vote will hand his party a majority after months of "
              "deadlock, but polls say the left trails.")

    # --- Footer -----------------------------------------------------------
    cv.fill_rect(28, 930, 968, 2, INK)
    draw_para(cv, 28, 944,
              "ALSO: Zelensky criticises Trump for calling Putin a "
              "'friend'  •  Netanyahu offers rival Eisenkot the first turn "
              "as prime minister in a unity government.",
              2, INK, 968, 18, max_lines=2)
    draw_text(cv, 28, 988,
              "Sources: Reuters, Al Jazeera, AP, AFP, The Hindu — "
              "Saturday, 28 November 2026",
              1, GREY)

    return cv


def main():
    cv = build()
    data = png_bytes(WIDTH, HEIGHT, cv.px)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
