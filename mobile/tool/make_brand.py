"""Generates the SINDHU app artwork (original, no trading imagery): a glowing constellation shaped like an "S" (the "mind" mark).
Outputs into mobile/assets/brand: icon_full.png (1024, legacy/store), icon_foreground.png (adaptive, 1024, safe zone 66%),
icon_background.png (violet gradient), icon_monochrome.png (themed icon), splash.png (1152x1152 transparent mark),
feature_graphic.png (1024x500). Run: python mobile/tool/make_brand.py"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "brand")
os.makedirs(OUT, exist_ok=True)
VIOLET, PINK, BG0, BG1 = (139, 92, 246), (244, 143, 190), (18, 10, 36), (52, 24, 104)


def s_points(cx, cy, r):
    """Stars along an S curve (two arcs), as (x, y, size)."""
    pts = []
    rr = r * 0.52
    for i in range(8):                                     # upper circle: from upper-right, over the top, down the left to the middle
        t = math.radians(35 + i * (235 / 7))
        pts.append((cx + rr * math.cos(t), cy - rr - rr * math.sin(t)))
    for i in range(1, 8):                                  # lower circle: from the middle, right side, bottom, to lower-left
        t = math.radians(90 - i * (235 / 7))
        pts.append((cx + rr * math.cos(t), cy + rr - rr * math.sin(t)))
    return pts


def mark(size, color_main, color_accent, glow=True, mono=False, rs=0.36):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cx = cy = size / 2
    r = size * rs
    pts = s_points(cx, cy, r)
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for a, b in zip(pts, pts[1:]):
        d.line([a, b], fill=color_main + (230,), width=max(2, size // 90))
    for i in range(0, len(pts) - 2, 3):                    # a few short cross links = constellation feel
        d.line([pts[i], pts[i + 2]], fill=color_main + (110,), width=max(1, size // 220))
    for i, (x, y) in enumerate(pts):
        rad = size * (0.017 if i % 3 else 0.026)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(color_accent if i % 4 == 0 else (255, 255, 255)) + (255,))
    if glow and not mono:
        g = layer.filter(ImageFilter.GaussianBlur(size * 0.02))
        img = Image.alpha_composite(img, g)
        img = Image.alpha_composite(img, g)
    return Image.alpha_composite(img, layer)


def gradient(w, h):
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            t = min(1.0, math.hypot(x - w * 0.5, y - h * 0.42) / (max(w, h) * 0.75))
            px[x, y] = tuple(int(BG1[i] * (1 - t) + BG0[i] * t) for i in range(3))
    return img


bg = gradient(1024, 1024)
bg.save(os.path.join(OUT, "icon_background.png"))
fg = mark(1024, VIOLET, PINK, rs=0.29)   # adaptive safe zone (inner 66%)
fg.save(os.path.join(OUT, "icon_foreground.png"))
full = bg.convert("RGBA")
full = Image.alpha_composite(full, fg)
full.save(os.path.join(OUT, "icon_full.png"))
mono = mark(1024, (255, 255, 255), (255, 255, 255), glow=False, mono=True, rs=0.29)
mono.save(os.path.join(OUT, "icon_monochrome.png"))
splash = mark(1152, VIOLET, PINK, rs=0.30)
splash.save(os.path.join(OUT, "splash.png"))
fg_wide = gradient(1024, 500).convert("RGBA")
m = mark(440, VIOLET, PINK)
fg_wide.alpha_composite(m, (80, 30))
d = ImageDraw.Draw(fg_wide)
d.text((560, 210), "SINDHU", fill=(233, 228, 245, 255))
fg_wide.convert("RGB").save(os.path.join(OUT, "feature_graphic.png"))
print("brand assets written to", os.path.abspath(OUT))
