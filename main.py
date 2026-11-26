# news-image-20261125: one image summing up world news of Wednesday 25 November 2026.
# Pure Python 3 standard library. Draws a newspaper front page and writes a
# deterministic PNG (1024x1024) to /output/entry.png. No network, no randomness.
import binascii
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (24, 24, 30)
RED = (178, 34, 34)
BLUE = (30, 80, 160)
TEAL = (0, 128, 128)
GOLD = (214, 154, 32)
GREEN = (46, 125, 50)
ORANGE = (230, 110, 20)
GREY = (110, 110, 118)
LIGHT = (255, 255, 255)
SKY = (28, 38, 84)
SEA = (36, 110, 170)

# 5x7 bitmap font, '#' = ink. Authored for this entry.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    "-": [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"],
    "+": [".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def frame(self, x, y, w, h, color, t=3):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, t=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, color)

    def text(self, x, y, s, color, scale=3, spacing=2):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + gx * scale, y + gy * scale, scale, scale, color)
            cx += (5 + spacing) * scale
        return cx

    def text_w(self, s, scale=3, spacing=2):
        return len(s) * (5 + spacing) * scale

    def text_c(self, cx, y, s, color, scale=3, spacing=2):
        w = self.text_w(s, scale, spacing)
        self.text(cx - w // 2, y, s, color, scale, spacing)

    def wrap(self, x, y, s, color, scale, max_w, line_gap=6):
        words = s.split(" ")
        line = ""
        yy = y
        for word in words:
            trial = (line + " " + word).strip()
            if self.text_w(trial, scale) <= max_w or not line:
                line = trial
            else:
                self.text(x, yy, line, color, scale)
                yy += 7 * scale + line_gap
                line = word
        if line:
            self.text(x, yy, line, color, scale)
            yy += 7 * scale + line_gap
        return yy

    def to_png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(kind, data):
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", binascii.crc32(body) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b"")


def draw_tanker(c, x, y, w, h):
    # sea
    c.rect(x, y + h - 40, w, 40, SEA)
    # hull
    c.rect(x + 20, y + h - 90, w - 60, 50, INK)
    c.rect(x + w - 40, y + h - 80, 24, 40, INK)
    # deck + superstructure
    c.rect(x + 30, y + h - 100, w - 80, 12, RED)
    c.rect(x + 40, y + h - 150, 60, 52, LIGHT)
    c.frame(x + 40, y + h - 150, 60, 52, INK, 3)
    c.rect(x + 50, y + h - 140, 14, 12, BLUE)
    c.rect(x + 72, y + h - 140, 14, 12, BLUE)
    # tanks
    for i in range(3):
        c.circle(x + 160 + i * 90, y + h - 112, 22, GREY)
    # flame at bow
    fx = x + w - 110
    fy = y + h - 120
    c.circle(fx, fy, 26, ORANGE)
    c.circle(fx, fy - 18, 16, GOLD)
    c.circle(fx + 18, fy + 8, 14, RED)
    # naval mine in water
    mx = x + w - 70
    my = y + h - 22
    c.circle(mx, my, 12, INK)
    for dx, dy in ((-16, 0), (16, 0), (0, -16), (0, 16), (-12, -12), (12, -12)):
        c.line(mx, my, mx + dx, my + dy, INK, 3)


def draw_rocket(c, x, y, w, h):
    # stars
    for sx, sy in ((30, 16), (90, 36), (150, 14), (210, 32), (60, 68), (240, 68), (120, 84)):
        c.rect(x + sx, y + sy, 5, 5, GOLD)
    # station module
    c.rect(x + 150, y + 38, 110, 22, LIGHT)
    c.frame(x + 150, y + 38, 110, 22, INK, 3)
    c.rect(x + 112, y + 31, 38, 36, BLUE)
    c.rect(x + 260, y + 31, 38, 36, BLUE)
    # rocket body (compact, fits the art box)
    rx = x + 55
    ry = y + 2
    c.rect(rx, ry + 24, 38, 62, LIGHT)
    c.frame(rx, ry + 24, 38, 62, INK, 3)
    c.circle(rx + 19, ry + 24, 19, RED)
    c.circle(rx + 19, ry + 50, 8, BLUE)
    c.rect(rx - 14, ry + 68, 14, 18, RED)
    c.rect(rx + 38, ry + 68, 14, 18, RED)
    # flame
    c.circle(rx + 19, ry + 94, 10, ORANGE)
    c.circle(rx + 19, ry + 102, 6, GOLD)
    # docking line
    c.line(rx + 38, ry + 38, x + 150, y + 47, GOLD, 3)


def draw_islands(c, x, y, w, h):
    c.rect(x, y + h - 34, w, 34, SEA)
    # two islands
    c.circle(x + 85, y + h - 38, 32, GREEN)
    c.circle(x + 235, y + h - 40, 38, GREEN)
    # flags
    c.line(x + 85, y + h - 66, x + 85, y + h - 104, INK, 3)
    c.rect(x + 85, y + h - 104, 30, 17, BLUE)
    c.line(x + 235, y + h - 74, x + 235, y + h - 112, INK, 3)
    c.rect(x + 235, y + h - 112, 30, 17, GOLD)
    # treaty link between the islands
    c.line(x + 100, y + h - 82, x + 220, y + h - 88, RED, 5)
    c.circle(x + 160, y + h - 86, 9, RED)


def draw_flame_truck(c, x, y, w, h):
    # road
    c.rect(x, y + h - 26, w, 26, GREY)
    # tanker truck
    c.rect(x + 35, y + h - 82, 150, 48, ORANGE)
    c.frame(x + 35, y + h - 82, 150, 48, INK, 3)
    c.rect(x + 185, y + h - 70, 52, 36, RED)
    c.circle(x + 68, y + h - 30, 12, INK)
    c.circle(x + 145, y + h - 30, 12, INK)
    c.circle(x + 208, y + h - 30, 12, INK)
    # flame above the tank
    c.circle(x + 110, y + 42, 24, RED)
    c.circle(x + 110, y + 26, 15, ORANGE)
    c.circle(x + 110, y + 14, 9, GOLD)
    c.circle(x + 80, y + 52, 11, ORANGE)
    c.circle(x + 140, y + 52, 11, ORANGE)


def draw_chip(c, x, y, w, h):
    cx = x + w // 2 - 50
    cy = y + 16
    c.rect(cx, cy, 100, 100, INK)
    c.rect(cx + 16, cy + 16, 68, 68, BLUE)
    # pins
    for i in range(4):
        c.rect(cx + 8 + i * 24, cy - 12, 8, 12, GOLD)
        c.rect(cx + 8 + i * 24, cy + 100, 8, 12, GOLD)
        c.rect(cx - 12, cy + 8 + i * 24, 12, 8, GOLD)
        c.rect(cx + 100, cy + 8 + i * 24, 12, 8, GOLD)
    # red X: convicted / banned
    c.line(cx - 4, cy - 4, cx + 104, cy + 104, RED, 7)
    c.line(cx + 104, cy - 4, cx - 4, cy + 104, RED, 7)


def draw_chart(c, x, y, w, h):
    # axes
    c.line(x + 30, y + 20, x + 30, y + h - 30, INK, 3)
    c.line(x + 30, y + h - 30, x + w - 20, y + h - 30, INK, 3)
    # bars rising
    heights = (40, 65, 55, 95, 130)
    for i, bh in enumerate(heights):
        bx = x + 55 + i * 45
        c.rect(bx, y + h - 30 - bh, 30, bh, GREEN if i < 4 else GOLD)
    # arrow
    c.line(x + 50, y + h - 80, x + w - 40, y + 35, RED, 5)
    c.line(x + w - 40, y + 35, x + w - 62, y + 38, RED, 5)
    c.line(x + w - 40, y + 35, x + w - 38, y + 58, RED, 5)


def panel(c, x, y, w, h, tag, tag_color, art, headline, sub):
    c.rect(x, y, w, h, LIGHT)
    c.frame(x, y, w, h, INK, 3)
    # tag chip
    tw = c.text_w(tag, 2) + 16
    c.rect(x, y, tw, 30, tag_color)
    c.text(x + 8, y + 7, tag, LIGHT, 2)
    art(c, x + 8, y + 32, w - 16, 120)
    yy = c.wrap(x + 14, y + 158, headline, INK, 3, w - 28)
    c.wrap(x + 14, yy + 2, sub, GREY, 2, w - 28)


def build():
    c = Canvas(W, H, PAPER)
    # outer border
    c.frame(10, 10, W - 20, H - 20, INK, 4)
    # masthead
    c.text_c(W // 2, 28, "THE WORLD IN ONE DAY", INK, 6)
    c.rect(40, 84, W - 80, 4, INK)
    # date banner
    c.rect(40, 94, W - 80, 52, INK)
    c.text_c(W // 2, 106, "WEDNESDAY 25 NOVEMBER 2026", LIGHT, 4)
    # lead story
    lx, ly, lw, lh = 40, 158, W - 80, 240
    c.rect(lx, ly, lw, lh, LIGHT)
    c.frame(lx, ly, lw, lh, INK, 3)
    tw = c.text_w("MIDDLE EAST - ENERGY", 2) + 16
    c.rect(lx, ly, tw, 30, RED)
    c.text(lx + 8, ly + 7, "MIDDLE EAST - ENERGY", LIGHT, 2)
    draw_tanker(c, lx + 20, ly + 36, 520, 196)
    hx = lx + 565
    yy = c.wrap(hx, ly + 40, "TANKERS HIT MINES IN HORMUZ", INK, 4, lw - 590)
    c.wrap(hx, yy + 4, "TWO TANKERS EXPLODED, IRAN SAYS. OIL ROSE AS HOUTHIS CLAIMED A SAUDI REFINERY HIT.", INK, 2, lw - 590)
    # grid 2x2
    pw = (W - 80 - 16) // 2
    ph = 262
    gx0, gy0 = 40, 408
    panel(c, gx0, gy0, pw, ph, "SPACE", SKY, draw_rocket,
          "FIRST PAKISTANI IN ORBIT",
          "SHENZHOU-24 DOCKS AT TIANGONG, FIRST FOREIGN ASTRONAUT ABOARD.")
    panel(c, gx0 + pw + 16, gy0, pw, ph, "PACIFIC", TEAL, draw_islands,
          "AUSTRALIA-SOLOMONS TREATY",
          "NO FOREIGN BASES. AUSTRALIA IS PARTNER OF CHOICE.")
    panel(c, gx0, gy0 + ph + 14, pw, ph, "EGYPT", ORANGE, draw_flame_truck,
          "CAIRO TANKER FIRE KILLS 31",
          "FUEL TANKER OVERTURNED IN GIZA. 21 INJURED.")
    panel(c, gx0 + pw + 16, gy0 + ph + 14, pw, ph, "TECH - LAW", BLUE, draw_chip,
          "US JURY CONVICTS HUAWEI",
          "GUILTY ON 10 OF 12 COUNTS. RACKETEERING ACQUITTED.")
    # footer ticker
    fy = gy0 + 2 * ph + 28
    c.rect(40, fy, W - 80, 52, INK)
    c.wrap(56, fy + 8, "ALSO TODAY: US GROWTH 4.3% + TARIFFS ON 14 ECONOMIES - UKRAINE: ODESA + KYIV HIT - SUDAN: 19 KILLED - POPE: COP31 FAILED", LIGHT, 2, W - 112)
    return c.to_png()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    data = build()
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
