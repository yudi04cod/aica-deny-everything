#!/usr/bin/env python3
"""Aica Deny Everything — editorial cartoon PNG, stdlib only, deterministic.

A golden retriever sits proudly in an exploded sofa cushion, white fluff
everywhere, calmly insisting it was like that. Drawn with simple vector
shapes rasterised by hand; PNG encoded with zlib/struct (no Pillow).
"""
import math
import os
import struct
import zlib

W = H = 1024
MAX_BYTES = 1024 * 1024

INK = (38, 44, 52)
WALL = (246, 231, 200)
WALL_DOT = (238, 218, 178)
FLOOR = (196, 141, 92)
FLOOR_LINE = (170, 116, 70)
RUG = (190, 84, 62)
RUG_IN = (214, 120, 84)
SOFA = (47, 127, 122)
SOFA_DARK = (35, 99, 96)
SOFA_LIGHT = (74, 154, 147)
HOLE = (24, 54, 54)
GOLD = (232, 163, 61)
GOLD_DARK = (185, 111, 36)
GOLD_DEEP = (160, 90, 28)
CREAM = (252, 238, 205)
FLUFF = (255, 253, 247)
FLUFF_SHADE = (216, 222, 226)
PINK = (238, 150, 140)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def span(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0))
        x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0), int(y1) + 1):
            self.span(y, x0, x1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, color)

    def ellipse_o(self, cx, cy, rx, ry, fill, outline=INK, w=6):
        self.ellipse(cx, cy, rx, ry, outline)
        self.ellipse(cx, cy, rx - w, ry - w, fill)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(y, nodes[i], nodes[i + 1], color)

    def line(self, x0, y0, x1, y1, color, w=6):
        r = w / 2
        for y in range(int(min(y0, y1) - r - 1), int(max(y0, y1) + r + 2)):
            for x in range(int(min(x0, x1) - r - 1), int(max(x0, x1) + r + 2)):
                dx, dy = x1 - x0, y1 - y0
                t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy or 1)))
                if math.hypot(x - (x0 + t * dx), y - (y0 + t * dy)) <= r:
                    self.span(y, x, x, color)

    def polyline(self, pts, color, w=6):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], color, w)

    def polygon_o(self, pts, fill, outline=INK, w=6):
        self.polygon(pts, fill)
        self.polyline(pts + [pts[0]], outline, w)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        pts = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                           (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for a in range(a0, a0 + 91, 10):
                pts.append((cx + r * math.cos(math.radians(a)),
                            cy + r * math.sin(math.radians(a))))
        self.polygon(pts, color)

    def rounded_rect_o(self, x0, y0, x1, y1, r, fill, outline=INK, w=7):
        self.rounded_rect(x0, y0, x1, y1, r, outline)
        self.rounded_rect(x0 + w, y0 + w, x1 - w, y1 - w, max(4, r - w), fill)

    def rot_ellipse(self, cx, cy, rx, ry, deg, color):
        a = math.radians(deg)
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * math.cos(a) - ey * math.sin(a),
                        cy + ex * math.sin(a) + ey * math.cos(a)))
        self.polygon(pts, color)
        return pts

    def puff(self, cx, cy, r):
        """One clump of cushion fluff: shaded base, white lobes."""
        for dx, dy, rr in ((-0.55, 0.18, 0.62), (0.0, 0.30, 0.72), (0.58, 0.16, 0.60)):
            self.ellipse(cx + dx * r, cy + dy * r + 4, rr * r, rr * r * 0.82, FLUFF_SHADE)
        for dx, dy, rr in ((-0.58, 0.05, 0.60), (-0.18, -0.28, 0.68),
                           (0.30, -0.24, 0.66), (0.62, 0.06, 0.56), (0.02, 0.16, 0.74)):
            self.ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.84, FLUFF)


FONT = {
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    " ": ["....."] * 7,
}


def draw_text(c, text, cx, cy, scale=5, color=INK):
    width = len(text) * 6 * scale - scale
    x = cx - width / 2
    y = cy - 7 * scale / 2
    for ch in text:
        for row, line in enumerate(FONT[ch]):
            for col, bit in enumerate(line):
                if bit == "#":
                    c.rect(x + col * scale, y + row * scale,
                           x + col * scale + scale - 1, y + row * scale + scale - 1, color)
        x += 6 * scale


def scene(c):
    # Wall, floor, rug.
    c.rect(0, 0, W - 1, 824, WALL)
    for gy in range(40, 800, 56):
        for gx in range(30 + (gy // 56 % 2) * 28, W, 56):
            c.ellipse(gx, gy, 4, 4, WALL_DOT)
    c.rect(0, 825, W - 1, H - 1, FLOOR)
    for y in (868, 918, 972):
        c.line(0, y, W, y, FLOOR_LINE, 4)
    for x in range(90, W, 190):
        c.line(x, 825, x - 46, H, FLOOR_LINE, 4)
    c.ellipse_o(512, 918, 430, 78, RUG, INK, 6)
    c.ellipse(512, 918, 372, 58, RUG_IN)
    c.ellipse(512, 918, 300, 42, RUG)

    # Crooked picture frame, knocked askew by the blast.
    frame = [(96, 92), (300, 64), (322, 238), (118, 266)]
    c.polygon_o(frame, (250, 244, 224), GOLD_DEEP, 12)
    c.ellipse(208, 150, 42, 42, (244, 196, 84))          # little sun
    c.polygon([(128, 248), (196, 176), (252, 248)], SOFA)  # little hill
    c.polygon([(206, 248), (262, 192), (306, 248)], SOFA_DARK)

    # Sofa: shadow, back, arms, base, side cushions.
    c.ellipse(512, 862, 440, 46, (150, 100, 64))
    c.rounded_rect_o(128, 402, 896, 724, 72, SOFA)
    c.rounded_rect(160, 434, 864, 700, 56, SOFA_LIGHT)
    c.line(512, 446, 512, 692, SOFA_DARK, 6)
    for x in (300, 724):  # backrest buttons
        c.ellipse_o(x, 520, 13, 13, SOFA_DARK, SOFA_DARK, 2)
    c.rounded_rect_o(96, 552, 252, 826, 58, SOFA_DARK)
    c.rounded_rect_o(772, 552, 928, 826, 58, SOFA_DARK)
    c.ellipse_o(174, 586, 66, 40, SOFA, INK, 6)
    c.ellipse_o(850, 586, 66, 40, SOFA, INK, 6)
    c.rounded_rect_o(150, 706, 874, 850, 42, SOFA_DARK)
    c.rounded_rect_o(196, 668, 428, 772, 36, SOFA)   # surviving left cushion
    c.rounded_rect_o(596, 668, 828, 772, 36, SOFA)   # surviving right cushion
    for x in (224, 800):  # stubby legs
        c.rect(x, 842, x + 34, 884, GOLD_DEEP)

    # The exploded centre cushion: dark torn crater, fabric flaps, stitches.
    crater = [(372, 742), (408, 676), (462, 716), (512, 662), (562, 714),
              (618, 674), (654, 744), (606, 786), (512, 806), (418, 788)]
    c.polygon_o(crater, HOLE, INK, 7)
    c.polygon_o([(372, 742), (300, 700), (352, 792), (418, 788)], SOFA_LIGHT, INK, 6)
    c.polygon_o([(654, 744), (728, 704), (676, 796), (606, 786)], SOFA_LIGHT, INK, 6)
    c.polygon_o([(462, 716), (512, 662), (512, 730), (470, 758)], SOFA, INK, 5)
    for x0, y0, x1, y1 in ((330, 724, 352, 740), (362, 752, 384, 764),
                           (676, 726, 654, 742), (646, 756, 624, 768)):
        c.line(x0, y0, x1, y1, CREAM, 5)  # burst stitching
    for x0, y0, x1, y1 in ((318, 612, 282, 566), (706, 612, 742, 566),
                           (268, 682, 214, 664), (756, 682, 810, 664)):
        c.line(x0, y0, x1, y1, INK, 7)  # blast lines

    # Fluff mound the dog is enthroned on (behind the body).
    for cx, cy, r in ((356, 742, 74), (448, 714, 88), (576, 714, 88),
                      (670, 744, 72), (512, 748, 96), (402, 788, 66), (622, 788, 66)):
        c.puff(cx, cy, r)

    # Tail curling out to the right, fluff stuck to the tip.
    c.polyline([(622, 742), (716, 762), (778, 726), (792, 668)], GOLD_DARK, 46)
    c.polyline([(622, 742), (716, 762), (778, 726), (792, 668)], GOLD, 32)
    c.puff(796, 656, 34)

    # Body: haunches, torso, cream chest, straight front legs, paws.
    c.ellipse_o(386, 726, 96, 104, GOLD, INK, 7)
    c.ellipse_o(638, 726, 96, 104, GOLD, INK, 7)
    c.ellipse_o(512, 648, 158, 176, GOLD, INK, 7)
    c.ellipse(512, 668, 96, 138, CREAM)
    for x in (440, 552):  # front legs planted like he owns the place
        c.rounded_rect_o(x, 668, x + 56, 806, 26, GOLD, INK, 6)
        c.ellipse_o(x + 28, 812, 48, 28, GOLD, INK, 6)
        for dx in (-16, 16):
            c.line(x + 28 + dx, 796, x + 28 + dx, 818, INK, 5)  # toes
    for cx in (330, 694):  # hind paws peeking out
        c.ellipse_o(cx, 818, 56, 28, GOLD, INK, 6)
        for dx in (-18, 18):
            c.line(cx + dx, 802, cx + dx, 824, INK, 5)
    # Chest fur zigzags.
    c.polyline([(452, 586), (482, 620), (512, 590), (542, 620), (572, 586)], GOLD_DARK, 6)
    c.polyline([(466, 650), (496, 680), (526, 652), (556, 680)], GOLD_DARK, 5)

    # Ears first (behind head), long and unbothered.
    for cx, deg in ((372, 18), (652, -18)):
        pts = c.rot_ellipse(cx, 392, 62, 138, deg, INK)
        c.rot_ellipse(cx, 392, 54, 130, deg, GOLD_DARK)
        c.rot_ellipse(cx, 420, 30, 92, deg, GOLD_DEEP)

    # Head, held high.
    c.ellipse_o(512, 372, 168, 152, GOLD, INK, 8)
    c.ellipse(512, 300, 120, 74, (240, 182, 92))  # forehead light
    c.polyline([(462, 238), (492, 268), (522, 240), (552, 268)], GOLD_DARK, 7)  # tuft

    # Muzzle, nose, smug closed mouth.
    c.ellipse_o(512, 448, 104, 74, CREAM, INK, 6)
    c.ellipse_o(512, 414, 42, 30, INK, INK, 3)
    c.ellipse(498, 404, 13, 8, (120, 128, 138))  # nose shine
    c.line(512, 444, 512, 470, INK, 6)
    c.polyline([(512, 470), (478, 486), (452, 474)], INK, 7)   # flat left mouth
    c.polyline([(512, 470), (548, 488), (578, 468)], INK, 7)   # smirk lifts right
    for cx in (448, 576):  # whisker dots
        for dx, dy in ((-14, -8), (0, 4), (14, -8)):
            c.ellipse(cx + dx, 446 + dy, 3, 3, GOLD_DEEP)
    c.ellipse(408, 452, 24, 14, PINK)  # faint cheek blush
    c.ellipse(616, 452, 24, 14, PINK)

    # Torn cushion flaps and stuffing spilling out around the dog, in front
    # of the seat, so the explosion reads even where his body covers it.
    c.polygon_o([(330, 716), (238, 756), (318, 812), (386, 776)], SOFA_LIGHT, INK, 6)
    c.polygon_o([(694, 716), (786, 756), (706, 812), (638, 776)], SOFA_LIGHT, INK, 6)
    for x0, y0, x1, y1 in ((282, 764, 306, 780), (742, 764, 718, 780),
                           (300, 792, 326, 800), (724, 792, 698, 800)):
        c.line(x0, y0, x1, y1, CREAM, 5)  # burst stitching on the flaps
    for cx, cy, r in ((318, 748, 46), (706, 748, 46), (404, 824, 40), (620, 824, 40)):
        c.puff(cx, cy, r)  # stuffing heaped against his haunches and paws

    # Eyes: half-lidded, glancing sideways away from the evidence.
    for cx in (440, 584):
        c.ellipse_o(cx, 356, 34, 26, (255, 255, 255), INK, 6)
        c.ellipse(cx - 13, 360, 14, 17, INK)          # pupil looks left, away
        c.ellipse(cx - 17, 352, 5, 5, (255, 255, 255))
        c.line(cx - 36, 344, cx + 36, 338, GOLD_DEEP, 13)  # heavy smug lid
        c.line(cx - 36, 340, cx + 36, 334, INK, 6)
    # One brow raised in innocence, the other flat.
    c.polyline([(402, 300), (440, 282), (478, 298)], INK, 9)
    c.polyline([(548, 306), (586, 300), (622, 308)], INK, 9)

    # Fluff evidence: on the head, ear, nose; airborne; all over the floor.
    c.puff(452, 238, 40)
    c.puff(656, 300, 30)
    c.puff(548, 402, 20)
    for cx, cy, r in ((196, 420, 40), (292, 300, 34), (150, 560, 30),
                      (856, 452, 42), (902, 330, 30), (760, 250, 26),
                      (356, 168, 28), (640, 150, 24), (112, 700, 34), (916, 690, 36)):
        c.puff(cx, cy, r)
    for cx, cy, r in ((238, 896, 52), (392, 934, 62), (620, 940, 58),
                      (782, 900, 54), (512, 884, 44), (140, 856, 36), (888, 852, 38)):
        c.puff(cx, cy, r)
    for cx, cy in ((262, 512), (742, 540), (330, 220), (700, 420),
                   (180, 330), (840, 580), (452, 120), (596, 560)):
        c.puff(cx, cy, 15)  # stray wisps

    # The denial itself.
    c.polygon_o([(668, 196), (612, 292), (716, 222)], FLUFF, INK, 6)  # bubble tail
    c.ellipse_o(806, 128, 196, 96, FLUFF, INK, 7)
    draw_text(c, "IT WAS", 806, 96, 5)
    draw_text(c, "LIKE THAT.", 806, 158, 5)


def encode_png(c):
    raw = b"".join(b"\x00" + bytes(c.px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    canvas = Canvas()
    scene(canvas)
    png = encode_png(canvas)
    if len(png) > MAX_BYTES:
        raise ValueError(f"PNG is {len(png)} bytes, over the 1 MiB limit")
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("encoded output is missing the PNG magic bytes")
    if struct.unpack(">II", png[16:24]) != (1024, 1024):
        raise ValueError("encoded PNG dimensions are not pinned at 1024x1024")
    out_dir = "/output" if os.path.isdir("/output") else os.path.join(os.getcwd(), "output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(png)


if __name__ == "__main__":
    main()
