"""Wordless snack-heist scene, painted pixel by pixel with the stdlib only.

A proud guard dog boosts a delighted raccoon up to the cookie jar.
Rendered at double size, then averaged down for smooth cartoon edges.
"""

import math
import os
import struct
import zlib

SS = 2
W = H = 1024 * SS
INK = (58, 38, 32)
buf = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    x0, y0, x1, y1 = (int(v * SS) for v in (x0, y0, x1, y1))
    row = bytes(rgb) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, rgb, rot=0.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy) - ext, int(cy) + ext + 1):
        for x in range(int(cx) - ext, int(cx) + ext + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                put(x, y, rgb)


def disc(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def ring(cx, cy, rx, ry, rgb, thick=6, a0=0.0, a1=math.tau):
    steps = max(24, int(abs(a1 - a0) * max(rx, ry) / 3))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], thick, rgb)
        prev = p


def capsule(x0, y0, x1, y1, thick, rgb):
    x0, y0, x1, y1, r = x0 * SS, y0 * SS, x1 * SS, y1 * SS, thick * SS / 2
    lo_x, hi_x = int(min(x0, x1) - r - 2), int(max(x0, x1) + r + 2)
    lo_y, hi_y = int(min(y0, y1) - r - 2), int(max(y0, y1) + r + 2)
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1.0
    for y in range(lo_y, hi_y + 1):
        for x in range(lo_x, hi_x + 1):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            if math.hypot(x - (x0 + t * dx), y - (y0 + t * dy)) <= r:
                put(x, y, rgb)


def poly(points, rgb):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay <= y < by) or (by <= y < ay):
                nodes.append(ax + (y - ay) * (bx - ax) / (by - ay))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                put(x, y, rgb)


def outlined_ellipse(cx, cy, rx, ry, rgb, rot=0.0, ink=INK, grow=5):
    ellipse(cx, cy, rx + grow, ry + grow, ink, rot)
    ellipse(cx, cy, rx, ry, rgb, rot)


def outlined_poly(points, rgb, grow=1.045):
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    big = [(cx + (x - cx) * grow, cy + (y - cy) * grow) for x, y in points]
    poly(big, INK)
    poly(points, rgb)


def star(cx, cy, r, rgb, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.45
        a = rot + i * math.pi / 5
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    poly(pts, rgb)


def heart(cx, cy, s, rgb):
    disc(cx - s * 0.45, cy - s * 0.25, s * 0.52, rgb)
    disc(cx + s * 0.45, cy - s * 0.25, s * 0.52, rgb)
    poly([(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05),
          (cx, cy + s * 1.05)], rgb)


def cookie(cx, cy, r):
    outlined_ellipse(cx, cy, r, r * 0.92, (216, 154, 84), grow=3)
    for dx, dy, s in ((-0.4, -0.25, 0.16), (0.25, -0.45, 0.13),
                      (0.42, 0.3, 0.17), (-0.15, 0.42, 0.12), (0.05, 0.02, 0.14)):
        disc(cx + dx * r, cy + dy * r, s * r, (96, 54, 34))


def kitchen():
    for i in range(16):  # warm wall, gently banded
        rect(0, i * 56, 1024, i * 56 + 56,
             (252 - i * 2, 231 - i * 3, 196 - i * 3))
    rect(0, 872, 1024, 1024, (176, 118, 84))          # floor
    for x in range(0, 1024, 128):
        capsule(x, 1024, x + 90, 872, 5, (146, 94, 64))
    capsule(0, 872, 1024, 872, 8, (146, 94, 64))
    # night window, top left
    rect(56, 64, 300, 356, INK)
    rect(70, 78, 286, 342, (44, 58, 104))
    capsule(178, 78, 178, 342, 10, INK)
    capsule(70, 210, 286, 210, 10, INK)
    disc(238, 128, 30, (250, 238, 180))
    disc(224, 118, 26, (44, 58, 104))
    for x, y in ((104, 116), (140, 168), (96, 282), (250, 292), (132, 318)):
        star(x, y, 9, (255, 244, 190))
    poly([(56, 64), (128, 64), (104, 356), (56, 356)], (196, 84, 84))
    poly([(300, 64), (232, 64), (256, 356), (300, 356)], (196, 84, 84))
    # hanging lamp over the counter
    capsule(842, 0, 842, 92, 8, INK)
    poly([(772, 168), (912, 168), (868, 92), (816, 92)], (64, 140, 138))
    poly([(772, 168), (912, 168), (842, 196)], INK)
    disc(842, 196, 20, (255, 224, 140))
    # counter and cabinets, right side
    rect(566, 580, 1024, 884, (64, 140, 138))
    rect(566, 580, 1024, 884, (64, 140, 138))
    for x in (592, 736, 880):
        rect(x, 640, x + 118, 828, (52, 122, 120))
        rect(x + 12, 652, x + 106, 816, (72, 152, 150))
        disc(x + 96, 734, 9, (240, 200, 110))
    rect(540, 548, 1024, 592, (146, 94, 64))
    rect(540, 548, 1024, 566, (196, 140, 92))
    capsule(540, 592, 1024, 592, 7, INK)


def jar_and_loot():
    # cookie jar on the counter, lid long gone
    outlined_ellipse(918, 492, 74, 62, (188, 226, 232), grow=5)
    rect(852, 470, 984, 548, (188, 226, 232))
    capsule(852, 470, 852, 548, 9, INK)
    capsule(984, 470, 984, 548, 9, INK)
    capsule(852, 548, 984, 548, 9, INK)
    ellipse(918, 462, 74, 20, (150, 198, 208))
    ring(918, 462, 74, 20, INK, 7)
    cookie(884, 508, 30)
    cookie(946, 518, 27)
    cookie(918, 478, 24)
    # bulging loot sack beside the raccoon
    outlined_ellipse(806, 512, 58, 46, (150, 116, 78), grow=5)
    poly([(782, 478), (830, 478), (818, 448), (794, 448)], (150, 116, 78))
    capsule(782, 480, 830, 480, 10, (110, 80, 50))
    cookie(782, 452, 24)
    cookie(824, 446, 21)
    cookie(804, 428, 19)


def raccoon():
    grey, dark, pale = (138, 142, 156), (70, 72, 88), (226, 228, 234)
    # striped tail curling out behind
    for i, (x, y, r) in enumerate(((742, 520, 30), (724, 486, 28),
                                   (724, 450, 25), (740, 420, 21))):
        disc(x, y, r + 4, INK)
        disc(x, y, r, dark if i % 2 else grey)
    # body perched on the counter edge
    outlined_ellipse(706, 486, 62, 70, grey, rot=0.18)
    ellipse(716, 506, 38, 46, pale, rot=0.18)
    outlined_ellipse(678, 556, 30, 16, dark, rot=-0.3)   # feet
    outlined_ellipse(738, 556, 30, 16, dark, rot=0.3)
    # ears and head
    outlined_poly([(652, 392), (646, 338), (692, 366)], grey)
    outlined_poly([(748, 388), (766, 336), (722, 362)], grey)
    poly([(658, 382), (656, 354), (680, 370)], (240, 190, 196))
    poly([(742, 380), (752, 354), (730, 368)], (240, 190, 196))
    outlined_ellipse(704, 404, 66, 58, grey)
    ellipse(704, 432, 40, 30, pale)                        # muzzle
    ellipse(704, 398, 58, 24, dark, rot=-0.06)             # bandit mask
    disc(676, 396, 11, (255, 255, 255))
    disc(728, 396, 11, (255, 255, 255))
    disc(680, 392, 6, INK)
    disc(732, 392, 6, INK)
    disc(682, 390, 2, (255, 255, 255))
    disc(734, 390, 2, (255, 255, 255))
    outlined_ellipse(704, 424, 13, 9, INK, grow=2)        # nose
    ring(704, 436, 24, 16, INK, 6, 0.15 * math.pi, 0.85 * math.pi)
    cookie(704, 466, 17)                                  # one for the road
    # arms hugging a double armful of cookies
    capsule(656, 470, 626, 512, 34, INK)
    capsule(656, 470, 626, 512, 24, grey)
    capsule(752, 466, 782, 500, 34, INK)
    capsule(752, 466, 782, 500, 24, grey)
    cookie(640, 500, 30)
    cookie(676, 524, 26)
    disc(622, 516, 15, dark)
    disc(786, 504, 15, dark)


def dog():
    fur, cream, spot = (232, 168, 92), (252, 232, 196), (176, 108, 62)
    # wagging tail with motion arcs
    capsule(196, 742, 108, 656, 52, INK)
    capsule(196, 742, 108, 656, 40, fur)
    disc(104, 648, 30, cream)
    ring(120, 700, 86, 86, (150, 110, 80), 7, 2.5, 3.6)
    ring(120, 700, 116, 116, (170, 132, 98), 7, 2.6, 3.5)
    # hind feet planted wide, on duty
    outlined_ellipse(268, 916, 86, 40, fur, rot=-0.08)
    outlined_ellipse(486, 916, 86, 40, fur, rot=0.08)
    for x in (224, 268, 312, 442, 486, 530):
        capsule(x, 892, x, 922, 7, INK)
    # big proud body
    outlined_ellipse(378, 682, 196, 252, fur)
    ellipse(378, 724, 128, 182, cream)
    ellipse(250, 596, 52, 78, spot, rot=0.5)
    # collar and shiny guard badge
    ring(378, 500, 132, 62, (196, 64, 72), 30, 0.12 * math.pi, 0.88 * math.pi)
    disc(378, 566, 34, INK)
    disc(378, 566, 29, (250, 206, 92))
    star(378, 566, 20, (214, 150, 52))
    # left arm raised in a cheery wave: nothing to see here, officer
    capsule(228, 620, 140, 540, 76, INK)
    capsule(228, 620, 140, 540, 62, fur)
    outlined_ellipse(124, 500, 48, 56, fur, rot=0.3)
    ellipse(124, 516, 24, 30, (244, 170, 160), rot=0.3)   # paw pad
    for tx, ty in ((92, 462), (124, 448), (156, 462)):
        disc(tx, ty, 13, (244, 170, 160))                 # toe beans
    ring(124, 500, 84, 84, (170, 132, 98), 7, 3.5, 4.4)  # wave arcs
    ring(124, 500, 108, 108, (190, 156, 120), 7, 3.6, 4.3)
    # right arm stretched up, boosting the raccoon to the counter
    capsule(528, 616, 640, 560, 76, INK)
    capsule(528, 616, 640, 560, 62, fur)
    outlined_ellipse(662, 556, 54, 30, fur, rot=-0.15)
    for x in (632, 664, 696):
        capsule(x, 538, x + 6, 566, 7, INK)
    # floppy ears
    outlined_ellipse(238, 386, 56, 118, spot, rot=0.28)
    outlined_ellipse(522, 386, 56, 118, spot, rot=-0.28)
    ellipse(244, 404, 30, 82, (206, 140, 88), rot=0.28)
    ellipse(516, 404, 30, 82, (206, 140, 88), rot=-0.28)
    # head, beaming with dopey pride
    outlined_ellipse(380, 372, 168, 152, fur)
    ellipse(492, 300, 58, 44, spot, rot=-0.5)
    ellipse(380, 446, 104, 72, cream)                      # muzzle
    outlined_ellipse(380, 404, 42, 30, (66, 44, 44), grow=3)
    disc(362, 392, 11, (255, 235, 230))
    capsule(380, 432, 380, 452, 8, INK)
    ring(380, 448, 78, 52, INK, 9, 0.08 * math.pi, 0.92 * math.pi)
    # tongue lolling out of the grin
    outlined_ellipse(428, 512, 34, 52, (244, 128, 150), rot=0.25, grow=4)
    capsule(420, 478, 438, 548, 6, (214, 96, 122))
    # eyes squeezed shut with joy, brows up
    ring(296, 338, 34, 26, INK, 11, 1.05 * math.pi, 1.95 * math.pi)
    ring(464, 338, 34, 26, INK, 11, 1.05 * math.pi, 1.95 * math.pi)
    ring(296, 306, 40, 22, INK, 9, 1.15 * math.pi, 1.85 * math.pi)
    ring(464, 306, 40, 22, INK, 9, 1.15 * math.pi, 1.85 * math.pi)
    disc(268, 420, 26, (246, 170, 140))                    # blush
    disc(492, 420, 26, (246, 170, 140))
    # guard cap, worn at a heroic tilt
    poly([(268, 268), (492, 268), (452, 178), (312, 178)], INK)
    poly([(276, 262), (484, 262), (448, 188), (316, 188)], (64, 96, 150))
    ellipse(380, 268, 128, 26, (48, 74, 120))
    ring(380, 268, 128, 26, INK, 7)
    disc(380, 222, 24, (250, 206, 92))
    star(380, 222, 15, (214, 150, 52))
    heart(596, 300, 26, (240, 110, 130))
    heart(648, 238, 18, (240, 140, 156))
    heart(560, 214, 14, (246, 170, 182))


def crumbs():
    for x, y, r in ((612, 936, 15), (688, 962, 12), (756, 930, 14),
                    (838, 966, 11), (920, 938, 13)):
        cookie(x, y, r)
    for x, y in ((640, 900), (724, 896), (806, 904), (892, 898)):
        disc(x, y, 6, (190, 138, 88))
        disc(x + 22, y + 10, 4, (190, 138, 88))


def write_png(path):
    small = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            acc = [0, 0, 0]
            for dy in (0, 1):
                base = ((2 * y + dy) * W + 2 * x) * 3
                for dx in (0, 1):
                    i = base + dx * 3
                    acc[0] += buf[i]
                    acc[1] += buf[i + 1]
                    acc[2] += buf[i + 2]
            j = (y * 1024 + x) * 3
            small[j:j + 3] = bytes(v // 4 for v in acc)
    raw = b"".join(b"\x00" + bytes(small[y * 3072:(y + 1) * 3072])
                   for y in range(1024))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    # Back to front: room, loot, the accomplice, the thief, the evidence.
    kitchen()
    jar_and_loot()
    dog()
    raccoon()
    crumbs()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
