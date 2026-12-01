#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — deterministic PIL illustration.

Draws one square 1024x1024 PNG of the cutest tiny robot buddy holding a
cup of coffee, warm cozy indie-game style, to /output/entry.png.
No network, no external assets: every pixel is drawn in code.
Run:  python3 main.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024
SS = 2  # supersample factor for smooth edges
W = SIZE * SS

# Palette (warm & cozy)
INK = (74, 50, 38, 255)        # dark warm brown outline
CREAM = (255, 247, 233, 255)   # robot head / light cream
TEAL = (99, 184, 166, 255)     # robot body
TEAL_DARK = (74, 158, 140, 255)
CORAL = (232, 106, 90, 255)    # cup / scarf / accents
CORAL_DARK = (205, 84, 68, 255)
ORANGE = (255, 178, 107, 255)
PINK = (255, 158, 142, 255)
COFFEE = (107, 66, 38, 255)
LATTE = (245, 230, 200, 255)
EYE = (51, 38, 30, 255)


def s(v):
    """Scale a 1024-space coordinate to supersampled space."""
    return int(round(v * SS))


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def heart(d, cx, cy, size, fill):
    """Draw a small heart centred at (cx, cy) with given half-size."""
    r = size
    d.ellipse([cx - r, cy - r * 0.7, cx, cy + r * 0.7], fill=fill)
    d.ellipse([cx, cy - r * 0.7, cx + r, cy + r * 0.7], fill=fill)
    d.polygon([(cx - r, cy + r * 0.1), (cx + r, cy + r * 0.1),
               (cx, cy + r * 1.4)], fill=fill)


def steam_path(cx, top, bottom, amp, phase):
    """Wavy vertical steam line as a list of points."""
    pts = []
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        y = bottom - (bottom - top) * t
        x = cx + amp * math.sin(t * math.pi * 2.2 + phase)
        pts.append((x, y))
    return pts


def main():
    img = Image.new("RGB", (W, W))
    d = ImageDraw.Draw(img)

    # ---- warm vertical gradient background ----
    top_c = (255, 233, 200)
    bot_c = (255, 196, 143)
    for y in range(W):
        d.line([(0, y), (W, y)], fill=lerp(top_c, bot_c, y / W))

    # ---- soft glow circle behind the robot ----
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([s(102), s(92), s(922), s(912)], fill=(255, 246, 227, 255))
    glow = glow.filter(ImageFilter.GaussianBlur(s(18)))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    d = ImageDraw.Draw(img)

    # ---- scattered cozy decor: dots, stars, coffee beans ----
    for (x, y, r) in [(150, 210, 10), (880, 180, 12), (120, 700, 9),
                      (905, 640, 10), (250, 120, 8), (770, 110, 9)]:
        d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)],
                  fill=(255, 255, 255, 170))
    for (x, y) in [(205, 320), (830, 300), (165, 470), (865, 470)]:
        # four-point sparkle
        r = 16
        d.polygon([(s(x), s(y - r)), (s(x + 5), s(y - 5)), (s(x + r), s(y)),
                   (s(x + 5), s(y + 5)), (s(x), s(y + r)), (s(x - 5), s(y + 5)),
                   (s(x - r), s(y)), (s(x - 5), s(y - 5))],
                  fill=(255, 214, 130, 255))
    # coffee beans in the lower corners
    for (x, y, ang) in [(150, 880, -25), (880, 880, 25)]:
        bean = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bean)
        bd.ellipse([s(x - 34), s(y - 24), s(x + 34), s(y + 24)],
                   fill=(139, 90, 43, 255))
        bd.arc([s(x - 34), s(y - 24), s(x + 34), s(y + 24)],
               200, 340, fill=(245, 230, 200, 255), width=s(6))
        bean = bean.rotate(ang, center=(s(x), s(y)), resample=Image.BICUBIC)
        img = Image.alpha_composite(img, bean)
    d = ImageDraw.Draw(img)

    # ---- ground shadow ----
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([s(262), s(838), s(762), s(902)], fill=(214, 130, 80, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(s(10)))
    img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)

    # ---- robot feet ----
    for fx in (430, 552):
        d.rounded_rectangle([s(fx), s(800), s(fx + 42), s(852)],
                            radius=s(18), fill=TEAL_DARK, outline=INK,
                            width=s(7))

    # ---- robot body ----
    d.rounded_rectangle([s(400), s(560), s(624), s(812)], radius=s(58),
                        fill=TEAL, outline=INK, width=s(9))
    # belly panel
    d.rounded_rectangle([s(436), s(600), s(588), s(700)], radius=s(34),
                        fill=(255, 247, 233, 255), outline=INK, width=s(6))
    # three little belly buttons
    for i, by in enumerate((622, 652, 682)):
        col = (CORAL, ORANGE, (255, 214, 130))[i]
        d.ellipse([s(500), s(by), s(524), s(by + 24)], fill=col,
                  outline=INK, width=s(4))

    # ---- scarf ----
    d.rounded_rectangle([s(392), s(536), s(632), s(584)], radius=s(20),
                        fill=CORAL, outline=INK, width=s(7))
    d.rounded_rectangle([s(584), s(560), s(628), s(668)], radius=s(16),
                        fill=CORAL_DARK, outline=INK, width=s(6))

    # ---- arms reaching to the cup ----
    for (x0, y0, x1, y1) in [(408, 630, 452, 712), (616, 630, 572, 712)]:
        d.line([(s(x0), s(y0)), (s(x1), s(y1))], fill=TEAL_DARK,
               width=s(34))
        d.ellipse([s(x0 - 17), s(y0 - 17), s(x0 + 17), s(y0 + 17)],
                  fill=TEAL_DARK, outline=INK, width=s(6))
        d.ellipse([s(x1 - 19), s(y1 - 19), s(x1 + 19), s(y1 + 19)],
                  fill=CREAM, outline=INK, width=s(6))

    # ---- robot head ----
    # ears
    for ex in (330, 662):
        d.ellipse([s(ex), s(408), s(ex + 44), s(452)], fill=TEAL,
                  outline=INK, width=s(7))
        d.ellipse([s(ex + 13), s(421), s(ex + 31), s(439)],
                  fill=(255, 214, 130, 255))
    # antenna
    d.line([(s(512), s(306)), (s(512), s(224))], fill=INK, width=s(11))
    d.ellipse([s(488), s(178), s(536), s(226)], fill=CORAL, outline=INK,
              width=s(7))
    d.ellipse([s(496), s(186), s(510), s(200)], fill=(255, 255, 255, 255))
    # head shape
    d.rounded_rectangle([s(350), s(300), s(674), s(560)], radius=s(72),
                        fill=CREAM, outline=INK, width=s(10))
    # rivets
    for (rx, ry) in [(378, 330), (630, 330)]:
        d.ellipse([s(rx), s(ry), s(rx + 14), s(ry + 14)],
                  fill=(255, 214, 130, 255), outline=INK, width=s(4))

    # ---- face: big expressive eyes ----
    for (ex0, ex1) in [(408, 482), (542, 616)]:
        d.ellipse([s(ex0), s(388), s(ex1), s(482)], fill=EYE)
        d.ellipse([s(ex0 + 14), s(400), s(ex0 + 40), s(426)],
                  fill=(255, 255, 255, 255))
        d.ellipse([s(ex1 - 30), s(448), s(ex1 - 14), s(464)],
                  fill=(255, 255, 255, 220))
    # happy eyebrows
    d.arc([s(404), s(352), s(486), s(410)], 200, 340, fill=INK, width=s(8))
    d.arc([s(538), s(352), s(620), s(410)], 200, 340, fill=INK, width=s(8))
    # rosy cheeks
    for cx in (398, 612):
        d.ellipse([s(cx - 26), s(486), s(cx + 26), s(514)], fill=PINK)
    # warm smile
    d.arc([s(464), s(478), s(560), s(548)], 15, 165, fill=INK, width=s(9))

    # ---- coffee cup, held front and centre ----
    # saucer
    d.ellipse([s(414), s(792), s(610), s(826)], fill=CREAM, outline=INK,
              width=s(7))
    # handle (behind cup body edge)
    d.ellipse([s(566), s(688), s(640), s(762)], outline=INK, width=s(12))
    d.ellipse([s(578), s(700), s(628), s(750)], fill=bot_c)
    # cup body
    d.rounded_rectangle([s(432), s(656), s(592), s(800)], radius=s(30),
                        fill=CORAL, outline=INK, width=s(9))
    # coffee surface
    d.ellipse([s(440), s(656), s(584), s(690)], fill=COFFEE)
    # latte heart on the coffee
    heart(d, s(512), s(672), s(11), LATTE)
    # little heart emblem on the cup
    heart(d, s(512), s(742), s(16), (255, 255, 255, 255))

    # ---- steam curls above the cup ----
    steam = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    std = ImageDraw.Draw(steam)
    for (cx, phase) in [(478, 0.0), (512, 1.4), (546, 2.6)]:
        pts = [(s(x), s(y)) for (x, y) in
               steam_path(cx, 592, 652, 10, phase)]
        std.line(pts, fill=(255, 255, 255, 235), width=s(9), joint="curve")
    steam = steam.filter(ImageFilter.GaussianBlur(s(2)))
    img = Image.alpha_composite(img, steam)
    d = ImageDraw.Draw(img)

    # ---- floating hearts ----
    heart(d, s(268), s(330), s(20), CORAL)
    heart(d, s(756), s(300), s(15), (255, 120, 120, 255))
    heart(d, s(790), s(540), s(12), PINK)

    # ---- downscale to final 1024x1024 and save ----
    out = img.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", format="PNG", optimize=True)
    print("wrote /output/entry.png",
          out.size, os.path.getsize("/output/entry.png"), "bytes")


if __name__ == "__main__":
    main()
