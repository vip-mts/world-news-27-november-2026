"""World news poster for Friday 27 November 2026.

Pure standard-library Python 3.13. Draws a 1024x1024 newspaper front page
with a hand-built 5x7 bitmap font and a hand-built PNG encoder, then writes
/output/entry.png. Deterministic: no network, no clock, no randomness, so
two runs write identical bytes.

Layout: navy masthead naming the day, one lead story (EU summit), six
regional story panels with pictograms, an "also today" strip and a footer.
Every headline and deck comes from real reporting of 27 November 2026.
"""

import binascii
import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (22, 22, 26)
NAVY = (18, 38, 74)
GOLD = (242, 194, 0)
RED = (178, 34, 34)
GREY = (112, 110, 104)
CARD = (255, 255, 255)
RULE = (198, 192, 176)
TEAL = (14, 116, 110)
SLATE = (52, 68, 92)
WINE = (122, 28, 44)
STEEL = (58, 96, 140)
OLIVE = (106, 122, 44)
PLUM = (96, 52, 110)
BLUE = (31, 78, 160)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits, top row first.
FONT = {
    "A": [0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
    "B": [0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110],
    "C": [0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110],
    "D": [0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110],
    "E": [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111],
    "F": [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000],
    "G": [0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111],
    "H": [0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
    "I": [0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
    "J": [0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100],
    "K": [0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001],
    "L": [0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111],
    "M": [0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001],
    "N": [0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001],
    "O": [0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
    "P": [0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000],
    "Q": [0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101],
    "R": [0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001],
    "S": [0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110],
    "T": [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100],
    "U": [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
    "V": [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100],
    "W": [0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001],
    "X": [0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001],
    "Y": [0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100],
    "Z": [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111],
    "0": [0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110],
    "1": [0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
    "2": [0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111],
    "3": [0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110],
    "4": [0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010],
    "5": [0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110],
    "6": [0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110],
    "7": [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000],
    "8": [0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110],
    "9": [0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100],
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 0b01100, 0b01100],
    ",": [0, 0, 0, 0, 0b01100, 0b00100, 0b01000],
    ":": [0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0],
    ";": [0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000],
    "-": [0, 0, 0, 0b01110, 0, 0, 0],
    "'": [0b00100, 0b00100, 0b01000, 0, 0, 0, 0],
    "/": [0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000],
    "(": [0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010],
    ")": [0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000],
    "!": [0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100],
    "?": [0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100],
    "%": [0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011],
    "&": [0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101],
    "+": [0, 0b00100, 0b00100, 0b01110, 0b00100, 0b00100, 0],
    "=": [0, 0, 0b11111, 0, 0b11111, 0, 0],
    "$": [0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100],
    '"': [0b01010, 0b01010, 0, 0, 0, 0, 0],
    "*": [0, 0b10101, 0b01110, 0b10101, 0, 0, 0],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i], self.pix[i + 1], self.pix[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.pix[i], self.pix[i + 1], self.pix[i + 2] = r, g, b

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, length, color):
        self.fill_rect(x, y, length, 1, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        rad = width // 2
        for s in range(steps + 1):
            x = x0 + dx * s // steps
            y = y0 + dy * s // steps
            for oy in range(-rad, rad + 1):
                for ox in range(-rad, rad + 1):
                    self.set(x + ox, y + oy, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, cy + dy, dx * 2 + 1, 1, color)

    def ring(self, cx, cy, r, color, t=2):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            inner = int(math.sqrt(max(0, (r - t) * (r - t) - dy * dy))) if abs(dy) < r - t else 0
            self.fill_rect(cx - dx, cy + dy, dx - inner, 1, color)
            self.fill_rect(cx + inner + 1, cy + dy, dx - inner, 1, color)

    def diamond(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            half = r - abs(dy)
            self.fill_rect(cx - half, cy + dy, half * 2 + 1, 1, color)

    def poly(self, points, color):
        # Even-odd scanline fill for a simple polygon.
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(math.ceil(xs[j])), y, int(xs[j + 1]) - int(math.ceil(xs[j])), 1, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(cx + col * scale, y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, color)


def wrap(text, max_w, scale):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    adv = 6 * scale
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if len(trial) * adv <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.pix[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------- pictograms (drawn inside a square at x, y, size s) ----------------

def icon_eu(cv, x, y, s):
    cv.fill_rect(x, y, s, s, BLUE)
    cx, cy = x + s // 2, y + s // 2
    r = s // 2 - 14
    for k in range(12):
        a = 2 * math.pi * k / 12 - math.pi / 2
        sx = cx + int(r * math.cos(a))
        sy = cy + int(r * math.sin(a))
        cv.diamond(sx, sy, 7, GOLD)
    cv.disc(cx, cy, 12, GOLD)
    cv.disc(cx, cy, 8, BLUE)


def icon_oil(cv, x, y, s):
    cv.fill_rect(x, y, s, s, TEAL)
    white = (255, 255, 255)
    # rising chart bars
    base = y + s - 22
    cv.fill_rect(x + 16, base - 18, 14, 18, white)
    cv.fill_rect(x + 38, base - 32, 14, 32, white)
    cv.fill_rect(x + 60, base - 48, 14, 48, white)
    # arrow climbing to the top right
    cv.line(x + 14, base - 14, x + 82, y + 22, GOLD, 4)
    cv.poly([(x + 82, y + 22), (x + 64, y + 20), (x + 80, y + 40)], GOLD)


def icon_drone(cv, x, y, s):
    cv.fill_rect(x, y, s, s, SLATE)
    white = (255, 255, 255)
    cx, cy = x + s // 2, y + s // 2
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        rx, ry = cx + dx * 30, cy + dy * 30
        cv.line(cx, cy, rx, ry, white, 3)
        cv.disc(rx, ry, 11, white)
        cv.disc(rx, ry, 5, SLATE)
    cv.fill_rect(cx - 16, cy - 9, 32, 18, white)
    cv.disc(cx, cy - 12, 5, RED)


def icon_radar(cv, x, y, s):
    cv.fill_rect(x, y, s, s, WINE)
    white = (255, 255, 255)
    cx, cy = x + s // 2, y + s // 2 + 6
    cv.ring(cx, cy, 34, white, 3)
    cv.ring(cx, cy, 20, white, 3)
    cv.disc(cx, cy, 5, white)
    cv.line(cx, cy, cx + 26, cy - 22, GOLD, 3)
    cv.diamond(cx - 22, cy - 14, 5, GOLD)
    cv.diamond(cx + 12, cy + 18, 5, GOLD)


def icon_storm(cv, x, y, s):
    cv.fill_rect(x, y, s, s, STEEL)
    white = (255, 255, 255)
    cx, cy = x + s // 2, y + s // 2 - 12
    cv.disc(cx - 20, cy, 18, white)
    cv.disc(cx + 4, cy - 10, 22, white)
    cv.disc(cx + 24, cy + 2, 16, white)
    cv.fill_rect(cx - 34, cy, 72, 14, white)
    # lightning bolt
    cv.poly([(cx + 8, cy + 16), (cx - 6, cy + 16), (cx + 2, cy + 32),
             (cx - 6, cy + 32), (cx + 14, cy + 56), (cx + 8, cy + 34),
             (cx + 18, cy + 34)], GOLD)
    # rain
    for dx in (-30, -12, 26):
        cv.line(cx + dx, cy + 34, cx + dx - 6, cy + 50, white, 3)


def icon_wheat(cv, x, y, s):
    cv.fill_rect(x, y, s, s, OLIVE)
    gold = (255, 214, 64)
    cx = x + s // 2
    cv.fill_rect(cx - 2, y + 30, 4, s - 44, gold)
    for k in range(4):
        gy = y + 34 + k * 14
        cv.disc(cx - 12, gy, 6, gold)
        cv.disc(cx + 12, gy, 6, gold)
    cv.disc(cx, y + 22, 7, gold)


def icon_ballot(cv, x, y, s):
    cv.fill_rect(x, y, s, s, PLUM)
    white = (255, 255, 255)
    cx, cy = x + s // 2, y + s // 2
    cv.fill_rect(cx - 26, cy - 4, 52, 34, white)
    cv.fill_rect(cx - 26, cy - 4, 52, 6, NAVY)
    cv.line(cx - 14, cy - 22, cx - 2, cy - 8, GOLD, 5)
    cv.line(cx - 2, cy - 8, cx + 20, cy - 34, GOLD, 5)


ICONS = {
    "eu": icon_eu,
    "oil": icon_oil,
    "drone": icon_drone,
    "radar": icon_radar,
    "storm": icon_storm,
    "wheat": icon_wheat,
    "ballot": icon_ballot,
}

# ---------------- content: real reporting of 27 November 2026 ----------------

LEAD = {
    "kicker": "EUROPE - LEAD STORY",
    "headline": "EU SUMMIT FAILS TO AGREE\nUKRAINE AID PACKAGE",
    "deck": "LEADERS END 12 HOURS OF TALKS IN BRUSSELS WITH NO DEAL ON THE "
            "2028-2034 BUDGET OR A 45BN EURO LOAN FOR KYIV. A DECISION IS "
            "PUT OFF TO DECEMBER AS 24 STATES BACKED THE LOAN.",
    "icon": "eu",
}

PANELS = [
    {
        "kicker": "MIDDLE EAST",
        "headline": "OIL NEARS $100 AS HOUTHIS HIT SAUDI",
        "body": "ONE KILLED AT JAZAN REFINERY. SAUDI JETS HIT SANAA.",
        "icon": "oil",
    },
    {
        "kicker": "MIDDLE EAST",
        "headline": "DRONE KILLS 2 ITALIANS IN KUWAIT",
        "body": "KUWAIT AND ITALY BLAME IRAN. TEHRAN DENIES IT.",
        "icon": "drone",
    },
    {
        "kicker": "UKRAINE WAR",
        "headline": "RUSSIA FIRES 155 DRONES AT UKRAINE",
        "body": "110 DOWNED, 27 SITES HIT. ZELENSKY WARNS OF MORE.",
        "icon": "radar",
    },
    {
        "kicker": "NORTH AMERICA",
        "headline": "THANKSGIVING STORM BLACKS OUT 800,000",
        "body": "WINDS AND FLOODS HIT THE EAST COAST. PARADE PUT OFF A DAY.",
        "icon": "storm",
    },
    {
        "kicker": "GLOBAL",
        "headline": "UN WARNS OF HUNGER IN 16 HOTSPOTS",
        "body": "FAMINE RISK IN SUDAN AND SOUTH SUDAN, AGENCIES SAY.",
        "icon": "wheat",
    },
    {
        "kicker": "OCEANIA",
        "headline": "NEW ZEALAND VOTE ENDS IN DEADLOCK",
        "body": "COALITION 65 OF 130 SEATS, ONE SHORT OF A MAJORITY.",
        "icon": "ballot",
    },
]

ALSO = [
    "SPAIN VOTES SUNDAY IN SNAP POLL AFTER 10 DIE IN CANARY BOAT TRAGEDY.",
    "ITALY BANS FACE COVERINGS IN SCHOOLS. EBOLA IN CONGO PASSES 12,000 CASES.",
]


def draw_masthead(cv):
    cv.fill_rect(0, 0, W, 150, NAVY)
    cv.text_center(W // 2, 26, "THE WORLD IN ONE DAY", 5, CARD)
    cv.text_center(W // 2, 86, "FRIDAY 27 NOVEMBER 2026", 4, GOLD)
    cv.fill_rect(0, 146, W, 4, GOLD)


def draw_lead(cv):
    x, y, w, h = 24, 166, 976, 206
    cv.fill_rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, INK, 2)
    ICONS[LEAD["icon"]](cv, x + 20, y + 28, 150)
    tx = x + 196
    cv.text(tx, y + 18, LEAD["kicker"], 2, RED)
    hy = y + 44
    for line in LEAD["headline"].split("\n"):
        cv.text(tx, hy, line, 4, INK)
        hy += 32
    dy = hy + 10
    for line in wrap(LEAD["deck"], 760, 2):
        cv.text(tx, dy, line, 2, INK)
        dy += 17


def draw_panel(cv, x, y, panel):
    w, h = 476, 148
    cv.fill_rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, INK, 2)
    ICONS[panel["icon"]](cv, x + 14, y + 26, 96)
    tx = x + 126
    cv.text(tx, y + 12, panel["kicker"], 2, RED)
    hy = y + 32
    for line in wrap(panel["headline"], 336, 3):
        cv.text(tx, hy, line, 3, INK)
        hy += 23
    by = hy + 4
    for line in wrap(panel["body"], 336, 2):
        cv.text(tx, by, line, 2, GREY)
        by += 16


def draw_also(cv):
    x, y, w, h = 24, 880, 976, 72
    cv.fill_rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, RULE, 2)
    cv.text(x + 16, y + 12, "ALSO TODAY", 2, RED)
    cv.text(x + 16, y + 34, ALSO[0], 2, INK)
    cv.text(x + 16, y + 52, ALSO[1], 2, INK)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    for i, panel in enumerate(PANELS):
        px = 24 + (i % 2) * 500
        py = 388 + (i // 2) * 164
        draw_panel(cv, px, py, panel)
    draw_also(cv)
    cv.text_center(W // 2, 972, "27 NOVEMBER 2026 - THE WORLD IN ONE IMAGE", 2, GREY)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    path = os.path.join(outdir, "entry.png")
    size = write_png(path, cv)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, cv.w, cv.h))


if __name__ == "__main__":
    main()
