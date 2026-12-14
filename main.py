#!/usr/bin/env python3
"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough.

Pure-stdlib procedural raster painter (2x supersample, PNG via zlib).
A tiny earnest kitchen robot, dusted white with flour on its apron and
face, lifts its first sourdough overhead with both arms. The loaf tilts
at a comical angle and is just beginning to slide, crumbs trailing,
while one eye squints with pride. Warm kitchen, no text in the image.
Writes one 1024x1024 PNG (<= 1 MiB) to /output/entry.png.
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)

INK = (84, 48, 32)          # warm cocoa outline
WALL = (252, 231, 199)
WALL_D = (244, 214, 172)
TILE = (222, 150, 106)
TILE_D = (205, 128, 86)
WOOD = (166, 104, 62)
WOOD_D = (138, 82, 46)
TEAL = (96, 178, 168)
TEAL_D = (62, 140, 132)
TEAL_L = (150, 214, 202)
FACE = (255, 240, 214)
FLOUR = (255, 252, 244)
FLOUR_SH = (238, 228, 210)
APRON = (255, 250, 238)
CRUST = (198, 116, 44)
CRUST_D = (156, 80, 28)
CRUST_L = (232, 164, 84)
SCORE = (250, 222, 168)
PINK = (248, 150, 140)
GOLD = (250, 196, 64)


def _row(x0, x1, y, c):
    x0, x1 = max(0, x0), min(W, x1)
    if x1 <= x0 or not 0 <= y < H:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = [int(v * S) for v in (x0, y0, x1, y1)]
    for y in range(max(0, y0), min(H, y1)):
        _row(x0, x1, y, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row(int(cx - dx), int(cx + dx), y, c)


def rellipse(cx, cy, rx, ry, deg, c):
    """Ellipse rotated by deg degrees (positive = clockwise on screen)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    R = max(rx, ry)
    for py in range(int((cy - R) * S), int((cy + R) * S) + 1):
        y = py / S - cy
        # solve for x range: rotate point into ellipse frame
        # u = x*ca + y*sa ; v = -x*sa + y*ca ; (u/rx)^2+(v/ry)^2<=1
        A = (ca / rx) ** 2 + (sa / ry) ** 2
        B = 2 * y * (ca * sa / rx ** 2 - sa * ca / ry ** 2)
        C = (y * sa / rx) ** 2 + (y * ca / ry) ** 2 - 1
        disc = B * B - 4 * A * C
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        x0 = cx + (-B - sq) / (2 * A)
        x1 = cx + (-B + sq) / (2 * A)
        _row(int(x0 * S), int(x1 * S), py, c)


def poly(pts, c):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            _row(int(a), int(b) + 1, y, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        ellipse(cx, cy, r, r, c)


def line(x0, y0, x1, y1, wdt, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * S) + 1
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wdt / 2, wdt / 2, c)


def arc(cx, cy, rx, ry, a0, a1, wdt, c):
    steps = 80
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], wdt, c)
        prev = p


def sparkle(cx, cy, r, c=GOLD):
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], c)


def flour_puff(cx, cy, r):
    for dx, dy, rr in [(0, 0, 1.0), (-0.7, 0.25, 0.65), (0.7, 0.2, 0.6),
                       (-0.35, -0.45, 0.55), (0.4, -0.4, 0.5)]:
        ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.8, FLOUR)


def kitchen():
    rect(0, 0, 1024, 1024, WALL)
    # warm light wash from upper left, in soft bands
    for i, c in enumerate([(253, 238, 208), (252, 233, 200), WALL]):
        poly([(0, 0), (760 - i * 160, 0), (0, 620 - i * 130)], c)
    # terracotta tile backsplash
    rect(0, 640, 1024, 848, TILE)
    for x in range(0, 1024, 128):
        rect(x, 640, x + 6, 848, TILE_D)
    rect(0, 740, 1024, 747, TILE_D)
    rect(0, 640, 1024, 650, TILE_D)
    # arched window, left
    rrect(66, 92, 292, 470, 90, INK)
    rrect(78, 104, 280, 458, 80, (255, 214, 140))
    ellipse(150, 196, 46, 46, GOLD)
    ellipse(150, 196, 62, 62, (255, 224, 150))
    ellipse(150, 196, 44, 44, GOLD)
    poly([(78, 458), (78, 360), (170, 300), (280, 380), (280, 458)],
         (240, 170, 110))
    rect(172, 104, 184, 458, INK)
    rect(78, 272, 280, 284, INK)
    rect(52, 458, 306, 482, WOOD)
    rect(52, 458, 306, 468, WOOD_D)
    # little potted herb on the sill
    poly([(108, 458), (122, 414), (168, 414), (182, 458)], (196, 96, 62))
    for dx, dy in [(-22, -18), (0, -34), (22, -18), (-12, -44), (14, -46)]:
        ellipse(145 + dx, 414 + dy, 17, 24, (96, 164, 92))
    # shelf with jars, right
    rect(726, 300, 974, 322, WOOD)
    rect(726, 300, 974, 310, WOOD_D)
    for jx, jc, jh in [(756, (250, 222, 168), 92), (830, (244, 178, 120), 116),
                       (908, (252, 240, 214), 82)]:
        rrect(jx - 30, 300 - jh, jx + 30, 300, 14, INK)
        rrect(jx - 24, 300 - jh + 6, jx + 24, 294, 11, jc)
        rect(jx - 24, 300 - jh + 34, jx + 24, 294, (255, 252, 244)
             if jx != 908 else (232, 196, 150))
        rrect(jx - 32, 300 - jh - 16, jx + 32, 300 - jh + 8, 8, WOOD_D)
    # hanging ladle + whisk under shelf
    line(786, 322, 786, 404, 9, INK)
    ellipse(786, 428, 26, 30, INK)
    ellipse(786, 428, 19, 23, (190, 200, 208))
    line(884, 322, 884, 388, 9, INK)
    for dx in (-22, 0, 22):
        arc(884 + dx // 2, 424, 24 - abs(dx) // 2, 40, 0, 360, 5,
            (150, 158, 166))
    # counter
    rect(0, 848, 1024, 1024, WOOD)
    rect(0, 848, 1024, 876, (190, 128, 78))
    for y in (916, 968):
        rect(0, y, 1024, y + 5, WOOD_D)
    ellipse(512, 946, 300, 42, (146, 90, 52))   # soft shadow under robot


def counter_props():
    # flour bowl, left
    ellipse(150, 906, 104, 30, INK)
    poly([(52, 884), (248, 884), (216, 952), (84, 952)], (196, 96, 62))
    poly([(52, 884), (248, 884), (238, 910), (62, 910)], (214, 116, 74))
    ellipse(150, 882, 98, 26, FLOUR)
    ellipse(128, 868, 52, 24, FLOUR)
    ellipse(178, 874, 36, 17, FLOUR_SH)
    flour_puff(96, 838, 26)
    # scattered flour + a wheat stalk on the counter
    ellipse(300, 962, 66, 13, FLOUR_SH)
    ellipse(730, 972, 80, 14, FLOUR_SH)
    # rolling pin, right
    line(742, 896, 936, 896, 54, INK)
    line(742, 896, 936, 896, 44, (226, 178, 122))
    line(700, 896, 746, 896, 20, WOOD_D)
    line(932, 896, 978, 896, 20, WOOD_D)
    ellipse(838, 884, 60, 10, FLOUR_SH)          # flour on the pin


def loaf():
    """The sourdough, tilted, already sliding toward the low side."""
    cx, cy, deg = 548, 192, 15            # right side dipping down
    rellipse(cx, cy + 10, 244, 134, deg, INK)
    rellipse(cx, cy, 236, 126, deg, CRUST)
    rellipse(cx - 14, cy - 26, 206, 84, deg, CRUST_L)      # top glow
    rellipse(cx + 34, cy + 72, 178, 44, deg, CRUST_D)      # underside shade
    rellipse(cx - 20, cy - 34, 168, 62, deg, (240, 184, 104))
    rellipse(cx - 26, cy - 62, 128, 40, deg, (248, 204, 132))
    # scoring slashes, following the tilt
    a = math.radians(deg)
    for t in (-0.52, -0.18, 0.16, 0.5):
        sx = cx + 236 * t * math.cos(a) - (-38) * math.sin(a)
        sy = cy + 236 * t * math.sin(a) + (-38) * math.cos(a)
        rellipse(sx, sy, 52, 15, deg + 24, INK)
        rellipse(sx, sy - 3, 48, 12, deg + 24, SCORE)
    # flour dusting on the crust
    for t, off, r in [(-0.68, 6, 30), (-0.3, 34, 24), (0.28, 26, 27),
                      (0.66, -2, 22), (0.02, -66, 20)]:
        sx = cx + 236 * t * math.cos(a) - off * math.sin(a)
        sy = cy + 236 * t * math.sin(a) + off * math.cos(a)
        ellipse(sx, sy, r * 0.72, r * 0.32, (244, 206, 156))
    # crumbs escaping off the low right end + falling trail
    for x, y, r in [(806, 330, 13), (838, 386, 10), (796, 430, 9),
                    (852, 452, 8), (770, 486, 7)]:
        ellipse(x, y, r, r * 0.8, CRUST_D)
        ellipse(x - r * 0.3, y - r * 0.3, r * 0.5, r * 0.4, CRUST_L)
    flour_puff(812, 300, 30)
    flour_puff(330, 150, 24)
    # steam curls
    for sx, sy in [(452, 96), (560, 76), (664, 108)]:
        pts = [(sx + 16 * math.sin(t * 2.6), sy - t * 52)
               for t in (i / 14 for i in range(15))]
        for p, q in zip(pts, pts[1:]):
            line(p[0], p[1], q[0], q[1], 8, (255, 250, 238))
    sparkle(300, 258, 26)
    sparkle(788, 168, 30)
    sparkle(716, 84, 20)


def robot():
    cx = 512
    # raised arms first (behind head/body), reaching up to the loaf.
    # Left arm reaches higher; right arm strains under the sliding end.
    for sx, sy, ex, ey, hx, hy in [(392, 648, 318, 486, 356, 302),
                                   (632, 648, 716, 500, 688, 374)]:
        line(sx, sy, ex, ey, 64, INK)
        line(sx, sy, ex, ey, 50, TEAL)
        line(ex, ey, hx, hy, 58, INK)
        line(ex, ey, hx, hy, 44, TEAL)
        line(sx, sy, ex, ey, 16, TEAL_L)          # metal highlight
        ellipse(ex, ey, 34, 34, INK)              # elbow joint
        ellipse(ex, ey, 26, 26, TEAL_D)
        ellipse(ex, ey, 10, 10, GOLD)
    # stubby legs + feet
    for lx in (cx - 84, cx + 84):
        rect(lx - 36, 856, lx + 36, 922, INK)
        rect(lx - 28, 856, lx + 28, 922, TEAL_D)
        ellipse(lx, 930, 58, 26, INK)
        ellipse(lx, 926, 50, 20, TEAL)
        ellipse(lx - 16, 918, 22, 8, TEAL_L)
    # round body
    ellipse(cx, 742, 188, 168, INK)
    ellipse(cx, 742, 180, 160, TEAL)
    ellipse(cx - 118, 676, 44, 78, TEAL_L)         # side light
    # apron: bib + skirt, flour-dusted
    poly([(cx - 96, 622), (cx + 96, 622), (cx + 132, 884), (cx - 132, 884)],
         INK)
    poly([(cx - 88, 630), (cx + 88, 630), (cx + 124, 876), (cx - 124, 876)],
         APRON)
    rect(cx - 88, 630, cx + 88, 648, FLOUR_SH)    # bib top edge shade
    line(cx - 88, 636, cx - 130, 560, 21, INK)    # straps up to neck
    line(cx + 88, 636, cx + 130, 560, 21, INK)
    line(cx - 88, 636, cx - 130, 560, 13, APRON)
    line(cx + 88, 636, cx + 130, 560, 13, APRON)
    # pocket with a tiny wheat sprig stitched on (no text)
    rrect(cx - 58, 772, cx + 58, 856, 16, INK)
    rrect(cx - 51, 779, cx + 51, 849, 12, (252, 240, 216))
    line(cx, 838, cx, 792, 6, (214, 164, 72))
    for i in range(3):
        gy = 796 + i * 15
        ellipse(cx - 14, gy, 13, 7, GOLD)
        ellipse(cx + 14, gy, 13, 7, GOLD)
    # flour handprints + dust smears on the apron
    for hx, hy in [(cx - 84, 716), (cx + 88, 742)]:
        ellipse(hx, hy, 22, 26, FLOUR_SH)
        for dx in (-18, -6, 6, 18):
            ellipse(hx + dx, hy - 32, 7, 13, FLOUR_SH)
    flour_puff(cx - 40, 668, 30)
    flour_puff(cx + 62, 826, 24)

    # ear knobs
    for sgn in (-1, 1):
        ellipse(cx + sgn * 186, 500, 34, 44, INK)
        ellipse(cx + sgn * 186, 500, 26, 36, TEAL_D)
        ellipse(cx + sgn * 186, 500, 12, 16, GOLD)
    # head
    ellipse(cx, 492, 196, 172, INK)
    ellipse(cx, 492, 188, 164, TEAL)
    ellipse(cx - 104, 420, 62, 84, TEAL_L)
    # cream face plate
    ellipse(cx, 506, 152, 132, INK)
    ellipse(cx, 506, 145, 125, FACE)
    # flour dusted across the face: forehead swoop, nose dab, cheek smear
    ellipse(cx - 58, 420, 88, 40, FLOUR)
    ellipse(cx + 66, 404, 56, 30, FLOUR)
    ellipse(cx - 118, 486, 34, 52, FLOUR)
    ellipse(cx + 8, 538, 20, 14, FLOUR)
    flour_puff(cx + 104, 566, 26)
    ellipse(cx - 44, 616, 40, 15, FLOUR)
    # tiny tilted chef hat, also floury
    poly([(cx - 84, 386), (cx + 66, 352), (cx + 78, 406), (cx - 72, 438)],
         INK)
    poly([(cx - 76, 390), (cx + 60, 358), (cx + 70, 402), (cx - 64, 430)],
         FLOUR)
    for hx, hy, r in [(cx - 62, 352, 46), (cx - 6, 326, 56), (cx + 52, 344, 44)]:
        ellipse(hx, hy, r + 7, r * 0.82 + 7, INK)
        ellipse(hx, hy, r, r * 0.82, FLOUR)
    ellipse(cx - 20, 300, 40, 18, FLOUR_SH)
    # proud face: left eye squints in a happy ^, right eye round & shining
    arc(cx - 68, 512, 34, 28, 195, 345, 13, INK)          # squinting eye
    arc(cx - 68, 466, 36, 20, 205, 330, 9, INK)           # raised brow
    ellipse(cx + 68, 500, 17, 23, INK)                    # round eye
    ellipse(cx + 62, 490, 6, 8, FLOUR)
    arc(cx + 68, 462, 34, 18, 215, 335, 9, INK)
    ellipse(cx - 104, 560, 30, 17, PINK)                  # blush
    ellipse(cx + 104, 560, 30, 17, PINK)
    ellipse(cx, 536, 11, 8, (232, 150, 110))              # button nose
    # small open smile, slightly lopsided with effort
    arc(cx + 4, 556, 40, 34, 18, 152, 11, INK)
    poly([(cx - 26, 574), (cx + 38, 568), (cx + 20, 600), (cx - 6, 602)],
         (150, 70, 58))
    ellipse(cx + 8, 594, 16, 8, PINK)                     # tongue tip
    # hands gripping under the loaf (drawn last, over crust edge)
    for hx, hy in [(356, 302), (688, 374)]:
        ellipse(hx, hy, 46, 38, INK)
        ellipse(hx, hy, 38, 30, TEAL)
        for dx in (-24, 0, 24):                            # finger bumps
            ellipse(hx + dx, hy - 26, 15, 17, INK)
            ellipse(hx + dx, hy - 26, 11, 13, TEAL_L)
        flour_puff(hx - 8, hy + 6, 20)                     # floury palms


def scene():
    kitchen()
    robot()          # arms + body; loaf sits above the hands' reach
    loaf()
    # redraw finger bumps over the crust so the grip reads clearly
    for hx, hy in [(356, 302), (688, 374)]:
        for dx in (-24, 0, 24):
            ellipse(hx + dx, hy - 30, 15, 17, INK)
            ellipse(hx + dx, hy - 30, 11, 13, TEAL_L)
    counter_props()


def downscale():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            i = (y * 1024 + x) * 3
            for k in range(3):
                s = 0
                for dy in range(S):
                    row = ((y * S + dy) * W + x * S) * 3 + k
                    for dx in range(S):
                        s += buf[row + dx * 3]
                out[i + k] = s // (S * S)
    return bytes(out)


def write_png(path, raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    scan = b"".join(b"\x00" + raw[y * 3072:(y + 1) * 3072]
                    for y in range(1024))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(scan, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    raw = downscale()
    target = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png(target, raw)
    except OSError:
        target = "entry.png"
        size = write_png(target, raw)
    print(f"wrote {target}: 1024x1024 PNG, {size} bytes")


if __name__ == "__main__":
    main()
