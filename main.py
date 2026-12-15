"""Deny Everything: a golden retriever sits proudly in the middle of a
sofa cushion that has well and truly exploded, wearing the calm of a dog
who is certain nothing happened. Pure-stdlib rasterizer + PNG encoder,
1024x1024. Writes entry.png to MAKEFUN_OUTPUT_DIR or /output.
"""

import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def blend(x, y, rgb, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = rgb
        else:
            buf[i] = int(buf[i] * (1 - alpha) + rgb[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * (1 - alpha) + rgb[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * (1 - alpha) + rgb[2] * alpha)


def rect(x0, y0, x1, y1, rgb, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, rgb, alpha)


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, rgb, alpha)


def circle(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, alpha)


def rounded_rect(x0, y0, x1, y1, r, rgb, alpha=1.0):
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = max(x0 + r - x, 0, x - (x1 - r - 1))
            dy = max(y0 + r - y, 0, y - (y1 - r - 1))
            if dx * dx + dy * dy <= r * r:
                blend(x, y, rgb, alpha)


def line(x0, y0, x1, y1, rgb, width=4):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
               width / 2, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, rgb)


def fluff(cx, cy, r):
    """One puff of cushion stuffing: grey shade under, white on top."""
    for dx, dy, rr in [(-0.55, 0.18, 0.62), (0.55, 0.15, 0.66),
                       (0, -0.28, 0.78), (-0.25, 0.3, 0.6), (0.3, 0.32, 0.58)]:
        circle(int(cx + dx * r), int(cy + dy * r) + 3, rr * r,
               (214, 218, 224))
    for dx, dy, rr in [(-0.55, 0.18, 0.62), (0.55, 0.15, 0.66),
                       (0, -0.28, 0.78), (-0.25, 0.3, 0.6), (0.3, 0.32, 0.58)]:
        circle(int(cx + dx * r), int(cy + dy * r), rr * r, (255, 255, 255))


def draw():
    wall = (243, 233, 210)
    floor = (176, 122, 74)
    rect(0, 0, W, 712, wall)
    rect(0, 712, W, H, floor)
    for y in range(760, H, 64):  # floorboards
        rect(0, y, W, y + 4, (150, 100, 58))
    ellipse(512, 905, 430, 92, (196, 84, 70))          # rug
    ellipse(512, 905, 380, 76, (212, 104, 88))

    # picture frame, knocked crooked, fluff stuck to it
    polygon([(120, 92), (330, 118), (318, 300), (108, 274)], (120, 84, 48))
    polygon([(140, 112), (312, 134), (302, 282), (128, 258)], (168, 205, 220))
    circle(215, 180, 34, (250, 214, 110))              # sun in the picture
    polygon([(128, 258), (200, 196), (262, 252), (302, 282)], (110, 160, 110))
    fluff(322, 130, 26)

    # floor lamp on the right, shade askew
    rect(906, 380, 916, 760, (90, 70, 50))
    polygon([(852, 392), (972, 356), (946, 268), (878, 292)], (250, 224, 160))
    ellipse(911, 768, 52, 14, (90, 70, 50))
    fluff(880, 300, 22)

    # sofa
    teal_dark = (38, 96, 92)
    teal = (52, 128, 120)
    teal_light = (70, 148, 138)
    rounded_rect(150, 338, 874, 660, 46, teal_dark)    # back
    rounded_rect(176, 362, 848, 560, 38, teal)
    for x in (300, 512, 724):                          # back buttons
        circle(x, 452, 9, teal_dark)
    rounded_rect(120, 470, 232, 760, 40, teal)         # arms
    rounded_rect(792, 470, 904, 760, 40, teal)
    rounded_rect(136, 486, 216, 560, 30, teal_light)
    rounded_rect(808, 486, 888, 560, 30, teal_light)
    rect(210, 640, 814, 762, teal_dark)                # base
    rect(196, 762, 226, 806, (90, 60, 36))             # legs
    rect(798, 762, 828, 806, (90, 60, 36))

    # seat cushions: left and right intact, centre exploded
    rounded_rect(232, 556, 402, 668, 26, teal_light)
    rounded_rect(622, 556, 792, 668, 26, teal_light)
    # torn centre cushion: fabric flaps peeled back
    polygon([(402, 668), (402, 580), (470, 640), (500, 668)], (44, 110, 102))
    polygon([(622, 668), (622, 580), (554, 640), (524, 668)], (44, 110, 102))
    polygon([(402, 580), (470, 640), (440, 560), (420, 540)], (86, 164, 152))
    polygon([(622, 580), (554, 640), (584, 560), (604, 540)], (86, 164, 152))
    # burst seam zigzag along the front of the centre cushion
    pts = [(410, 652), (450, 628), (488, 656), (524, 630), (560, 658),
           (596, 632), (616, 650)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        line(x0, y0, x1, y1, (24, 62, 58), 6)

    # stuffing everywhere: on the seat, arms, floor, in the air
    for cx, cy, r in [(300, 560, 40), (716, 556, 44), (176, 486, 34),
                      (848, 480, 36), (262, 640, 34), (762, 646, 36),
                      (512, 690, 54), (400, 712, 42), (626, 714, 44),
                      (300, 790, 46), (724, 796, 48), (512, 830, 56),
                      (196, 880, 40), (828, 884, 42), (392, 896, 38),
                      (640, 900, 40), (512, 946, 48)]:
        fluff(cx, cy, r)
    for cx, cy, r in [(250, 330, 20), (770, 300, 24), (660, 210, 18),
                      (360, 220, 16), (512, 150, 20), (150, 420, 18),
                      (884, 430, 20), (430, 300, 14), (600, 320, 15)]:
        fluff(cx, cy, r)

    # ---- the dog, planted proudly in the wreckage ----
    gold = (224, 168, 62)
    gold_dark = (196, 138, 44)
    gold_light = (244, 200, 110)
    cream = (252, 232, 196)

    # tail, curled round the right side, tip in the fluff
    for i in range(41):
        t = i / 40
        ang = -0.4 + t * 2.2
        x = int(648 + 108 * math.sin(ang))
        y = int(640 + 66 * math.cos(ang) * 0.8 + t * 40)
        circle(x, y, 30 - t * 8, gold_dark)
    fluff(742, 724, 30)

    ellipse(512, 612, 152, 168, gold)                  # body
    ellipse(512, 650, 104, 122, gold_light)            # chest
    ellipse(512, 668, 66, 88, cream)
    # haunches
    ellipse(388, 706, 72, 58, gold)
    ellipse(636, 706, 72, 58, gold)
    # front legs planted straight down, paws in the stuffing
    rounded_rect(446, 640, 492, 788, 22, gold)
    rounded_rect(532, 640, 578, 788, 22, gold)
    ellipse(469, 792, 40, 24, gold_light)
    ellipse(555, 792, 40, 24, gold_light)
    for x in (452, 469, 486, 538, 555, 572):           # toes
        line(x, 782, x, 800, gold_dark, 4)
    ellipse(372, 762, 52, 26, gold_light)              # back paws
    ellipse(652, 762, 52, 26, gold_light)

    # head: utterly calm
    ellipse(404, 420, 46, 104, gold_dark)              # ears
    ellipse(620, 420, 46, 104, gold_dark)
    ellipse(410, 436, 30, 80, gold)
    ellipse(614, 436, 30, 80, gold)
    circle(512, 408, 118, gold)
    ellipse(512, 352, 96, 62, gold_light)              # forehead sheen
    ellipse(512, 468, 72, 54, cream)                   # muzzle
    ellipse(512, 442, 30, 22, (52, 38, 34))            # nose
    circle(502, 434, 8, (120, 100, 96))
    line(512, 464, 512, 488, (120, 84, 52), 5)         # mouth: one flat line
    line(478, 492, 546, 492, (120, 84, 52), 5)
    # eyes: serene half-moons, looking straight at the viewer
    for cx in (458, 566):
        ellipse(cx, 402, 17, 20, (58, 40, 30))
        circle(cx - 5, 394, 6, (255, 255, 255))
        line(cx - 24, 384, cx + 24, 380, gold_dark, 7)  # heavy lids
        line(cx - 26, 356, cx + 26, 348, gold_dark, 8)  # raised innocent brows
    ellipse(428, 452, 26, 16, (240, 176, 120), 0.55)   # cheeks
    ellipse(596, 452, 26, 16, (240, 176, 120), 0.55)

    # torn fabric flaps hanging in front of the seat, stuffing spilling out
    polygon([(404, 668), (470, 668), (452, 748), (416, 726)], (86, 164, 152))
    polygon([(620, 668), (554, 668), (572, 748), (608, 726)], (86, 164, 152))
    fluff(512, 726, 40)
    fluff(452, 752, 28)
    fluff(574, 752, 28)

    # the evidence, worn as a hat; one puff on the nose
    fluff(512, 282, 44)
    fluff(560, 300, 26)
    fluff(512, 428, 17)
    fluff(430, 560, 24)                                # stuck to the chest
    fluff(596, 600, 20)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    size = write_png(os.path.join(out, "entry.png"))
    print(f"entry.png written ({size} bytes)")


if __name__ == "__main__":
    main()
