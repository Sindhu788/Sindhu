"""Build the SINDHU brand asset pack from the hand-built vector candidates (no raster AI, no network, no secrets).

    python scripts/brand/build_brand.py            score the 3 candidates, write scoring files, build the pack for assets/branding/ACTIVE
    python scripts/brand/build_brand.py --use B_delta     switch the active logo (rewrites assets/branding/ACTIVE) and rebuild the pack
    python scripts/brand/build_brand.py --score-only      only recompute the scoring table

Needs: Pillow, numpy, playwright (+ chromium) for rasterising the SVG. Nothing outside assets/branding/ is written.
"""
import argparse
import base64
import io
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.brand import logo_defs as L  # noqa: E402

OUT = ROOT / "assets" / "branding"
DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
ICON_R = 0.34          # mark radius as a fraction of the icon width (app icon)
FAVICON_R = 0.40
NOTIF_BOX = 20 / 24    # notification mark fits 20 dp inside the 24 dp box
SAFE_ADAPTIVE = 0.97 * 33 / 108   # adaptive icon: critical content stays inside a 66 dp circle of the 108 dp layer (3 % margin for anti-aliasing)
SAFE_MASKABLE = 0.40       # PWA maskable: safe zone = circle of 80 % diameter
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")


class Renderer:
    """SVG -> PNG through headless Chromium (exact vector rendering, transparent background supported)."""

    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self._p = sync_playwright().start()
        self._b = self._p.chromium.launch()
        self._pg = self._b.new_page(viewport={"width": 64, "height": 64})
        return self

    def __exit__(self, *a):
        self._b.close()
        self._p.stop()

    def png(self, svg, w, h=None):
        h = h or w
        self._pg.set_viewport_size({"width": w, "height": h})
        self._pg.set_content(f'<html><body style="margin:0;background:transparent"><style>svg{{display:block}}</style>{svg}</body></html>')
        return self._pg.screenshot(omit_background=True, clip={"x": 0, "y": 0, "width": w, "height": h})

    def page(self, html, w, h, path):
        self._pg.set_viewport_size({"width": w, "height": h})
        self._pg.set_content(html)
        self._pg.screenshot(path=str(path), full_page=False)


def img(png_bytes):
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        path.write_text(data, encoding="utf-8", newline="\n")
    elif isinstance(data, Image.Image):
        data.save(path, format="PNG", optimize=True)
    else:
        path.write_bytes(data)


# ---------------------------------------------------------------- geometry helpers
_R_CACHE = {}


def mark_radius(R, cid, detail=True):
    """Largest distance (grid units) of any inked pixel from the grid centre = the radius of the circle that contains the mark."""
    key = (cid, detail)
    if key not in _R_CACHE:
        im = img(R.png(L.wrap(L.mark(cid, "#000000", detail=detail), 512, bg="#FFFFFF"), 512)).convert("L")
        a = np.array(im) < 128
        ys, xs = np.nonzero(a)
        _R_CACHE[key] = float(np.sqrt((xs - 255.5) ** 2 + (ys - 255.5) ** 2).max()) * 2
    return _R_CACHE[key]


def placed(R, cid, fg, radius_frac, detail=True, uid=None):
    """Mark scaled so its bounding circle has radius radius_frac * 1024, centred on the grid."""
    k = radius_frac * L.GRID / mark_radius(R, cid, detail)
    inner = L.mark(cid, fg, uid=uid, detail=detail)
    return f'<g transform="translate(512 512) scale({k:.5f}) translate(-512 -512)">{inner}</g>'


def icon_svg(R, cid, bg=L.NAVY, fg=L.GOLD, radius_frac=ICON_R, detail=True, shape="square", size=None):
    inner = placed(R, cid, fg, radius_frac, detail)
    if shape == "square":
        back = f'<rect width="1024" height="1024" fill="{bg}"/>'
    elif shape == "rounded":
        back = f'<rect width="1024" height="1024" rx="224" fill="{bg}"/>'
    elif shape == "circle":
        back = f'<circle cx="512" cy="512" r="512" fill="{bg}"/>'
    else:
        back = ""
    return L.wrap(back + inner, size)


def mark_only_svg(R, cid, fg, radius_frac=0.5, detail=True, size=None, title=None):
    return L.wrap(placed(R, cid, fg, radius_frac, detail), size, title=title)


# ---------------------------------------------------------------- scoring
def morph(mask, size, kind):
    """Binary dilation/erosion with a square kernel of the given (odd) size, through PIL rank filters."""
    im = Image.fromarray((mask * 255).astype("uint8"))
    f = ImageFilter.MaxFilter(size) if kind == "dilate" else ImageFilter.MinFilter(size)
    return np.array(im.filter(f)) > 127


def detail_lost(mask, px):
    """Share of the mark that would be lost or filled in when the drawing is shown `px` wide: gaps narrower than one pixel get filled
    (closing) and strokes narrower than one pixel disappear (opening). mask is a 256x256 binary render of the mark."""
    k = int(math.ceil(256 / px))
    k = k + 1 if k % 2 == 0 else k
    closed = morph(morph(mask, k, "dilate"), k, "erode")
    opened = morph(morph(mask, k, "erode"), k, "dilate")
    area = max(1, int(mask.sum()))
    return (int((closed & ~mask).sum()) + int((mask & ~opened).sum())) / area


def lost_to_score(x):
    for limit, s in ((0.02, 5), (0.05, 4), (0.10, 3), (0.18, 2), (0.30, 1)):
        if x <= limit:
            return s
    return 0


def size_scores(R, cid):
    """Legibility at 48 / 24 / 16 px, scored on the drawing as it is SHIPPED at that size (the small-size variant below 40 px)."""
    out = {}
    for px in (48, 24, 16):
        detail = px >= 40
        im = img(R.png(L.wrap(L.mark(cid, "#000000", detail=detail), 256, bg="#FFFFFF"), 256)).convert("L")
        mask = np.array(im) < 128
        lost = detail_lost(mask, px)
        full = np.array(img(R.png(L.wrap(L.mark(cid, "#000000"), 256, bg="#FFFFFF"), 256)).convert("L")) < 128
        out[px] = {"lost_pct": round(100 * lost, 1), "lost_pct_full_detail": round(100 * detail_lost(full, px), 1), "score": lost_to_score(lost)}
    return out


BACKGROUNDS = {"white": "#FFFFFF", "paper": L.PAPER, "navy": L.NAVY, "black": "#000000", "mid-grey": "#808080", "blue": "#2D6CDF",
               "green": "#1E8E5A", "red": "#D64545", "gold": L.GOLD}


def background_scores(cid):
    """Best of the two brand colours (navy / gold) against 9 backgrounds, WCAG >= 3:1 for graphical objects. Candidate C also needs its S
    (the background showing through) to stay readable against the tile, so the tile colour must contrast with the background it sits on."""
    passes, detail = 0, {}
    for name, bg in BACKGROUNDS.items():
        best = max(L.contrast(c, bg) for c in (L.NAVY, L.GOLD, "#FFFFFF"))
        detail[name] = round(best, 2)
        passes += best >= 3.0
    return passes, detail


def complexity(cid):
    svg = L.mark(cid, "#000000")
    cmds = sum(len(re.findall(r"[MLHVCSQTAZmlhvcsqtaz]", d)) for d in re.findall(r'\sd="([^"]+)"', svg))
    shapes = len(re.findall(r"<(?:path|rect|circle|ellipse|line|polygon)\b", svg)) + svg.count("<mask")
    return cmds, shapes


# Judgement scores (0-5) a script cannot measure. The reasoning is stored with the score so the owner can disagree with it.
JUDGEMENT = {
    # V6 scale note: "reveals_nothing" is a hard gate. It must be 5, otherwise the candidate is dropped (see scoring_md / main).
    "D_dolphin": {
        "distinct_from_crypto": (5, "A river dolphin over one wave: an animal and water. No coin, chart, arrow, shield or letter."),
        "no_brand_lookalike": (4, "Dolphin silhouettes exist in many logos (swim clubs, a few banks use leaping dolphins). This one has a very long thin beak, a hump back and a notched fluke over a single wave, unlike the common leaping pair. No reverse-image search run: UNVERIFIED."),
        "reveals_nothing": (5, "Nothing about trading, crypto, finance or markets: a river animal."),
        "needs_second_drawing": (-1, "Below 40 px the eye and the wave are dropped (detail=False): the solid dolphin silhouette is the small-size drawing."),
    },
    "E_riverbend": {
        "distinct_from_crypto": (4, "Three joining strokes could be misread as a network or flow diagram; there is no coin, arrow or chart, and the bend stops it reading as a trident."),
        "no_brand_lookalike": (2, "Honest visual review: it reads as a coral or a twig, a very common nature/wellness-brand shape, and as a generic confluence icon; it does not read as a river on its own. UNVERIFIED by search."),
        "reveals_nothing": (5, "Only flowing lines; no price, chart or finance cue."),
        "needs_second_drawing": (0, ""),
    },
    "F_ajrak": {
        "distinct_from_crypto": (5, "A block-print tile motif from Sindh textile; no finance cue."),
        "no_brand_lookalike": (3, "Diamond-in-rounded-square tiles are used by several apps and a hotel chain; the disc rhythm differs, but it is generic. UNVERIFIED by search."),
        "reveals_nothing": (5, "A textile pattern; nothing about markets."),
        "needs_second_drawing": (-1, "The four corner discs close up at 16 px; detail=False drops them."),
    },
}


def simplicity_score(cid):
    cmds, shapes = complexity(cid)
    total = cmds + shapes
    base = 5 if total <= 8 else 4 if total <= 12 else 3 if total <= 16 else 2
    return base + JUDGEMENT[cid]["needs_second_drawing"][0], cmds, shapes


def one_colour_score(R, cid):
    """The mark must read from a single flat colour. Measured: ink coverage of a one-colour print (a very heavy solid block wastes ink and
    loses the shape when printed small or stamped)."""
    mask = np.array(img(R.png(L.wrap(L.mark(cid, "#000000"), 256, bg="#FFFFFF"), 256)).convert("L")) < 128
    cover = float(mask.mean())
    return (5 if cover <= 0.30 else 4 if cover <= 0.45 else 3 if cover <= 0.60 else 2), round(100 * cover, 1)


def score_all(R):
    table = {}
    for cid, meta in L.CANDIDATES.items():
        sz = size_scores(R, cid)
        passes, bgd = background_scores(cid)
        simp, cmds, shapes = simplicity_score(cid)
        oc, cover = one_colour_score(R, cid)
        crit = {
            "legible_48px": sz[48]["score"], "legible_24px": sz[24]["score"], "legible_16px": sz[16]["score"],
            "one_colour": oc,
            "light_dark_coloured_bg": 5 if passes == len(BACKGROUNDS) else 4 if passes >= len(BACKGROUNDS) - 1 else 3 if passes >= len(BACKGROUNDS) - 2 else 2,
            "distinct_from_crypto": JUDGEMENT[cid]["distinct_from_crypto"][0],
            "simple_to_redraw": max(0, min(5, simp)),
            "no_brand_lookalike": JUDGEMENT[cid]["no_brand_lookalike"][0],
            "reveals_nothing": JUDGEMENT[cid]["reveals_nothing"][0],
        }
        table[cid] = {"title": meta["title"], "criteria": crit, "total": sum(crit.values()), "max": 5 * len(crit),
                      "measured": {"size": sz, "backgrounds_passing_3to1": passes, "background_contrast_best_brand_colour": bgd,
                                   "path_commands": cmds, "shapes": shapes, "ink_coverage_pct": cover},
                      "judgement": {k: {"score": v[0], "why": v[1]} for k, v in JUDGEMENT[cid].items()}}
    eligible = [c for c in table if table[c]["criteria"]["reveals_nothing"] == 5]      # V6: "reveals nothing" must be 5 or the candidate is dropped
    for c in table:
        table[c]["eligible"] = c in eligible
    ranked = sorted(eligible, key=lambda c: (-table[c]["total"], -table[c]["criteria"]["legible_16px"], -table[c]["criteria"]["no_brand_lookalike"], c))
    return table, ranked


def scoring_md(table, ranked, active):
    crits = list(next(iter(table.values()))["criteria"])
    lines = ["# Logo scoring (0-5 per criterion, higher is better)", "",
             "Measured by script: legibility at 48/24/16 px (share of the mark lost or filled in at that pixel size), one-colour ink coverage, contrast on 9 backgrounds,",
             "path complexity. Judgement by the designer (stored with a reason in `scoring.json`): distinct from crypto logos, looks like a known brand, needs a second drawing.",
             "No reverse-image search or trademark search was run (UNVERIFIED): the 'lookalike' scores are reasoning from the shape description only.", "",
             "| criterion | " + " | ".join(table) + " |", "|---|" + "---|" * len(table)]
    for c in crits:
        lines.append(f"| {c} | " + " | ".join(str(table[k]["criteria"][c]) for k in table) + " |")
    lines.append("| **total (of %d)** | " % next(iter(table.values()))["max"] + " | ".join(f"**{table[k]['total']}**" for k in table) + " |")
    lines += ["", f"Ranking: {' > '.join(ranked)}. Winner by total score (ties: 16 px legibility, then lookalike score): **{ranked[0]}**.",
              f"Active logo (`assets/branding/ACTIVE`): **{active}**.", "", "## Measured detail", ""]
    for k, v in table.items():
        m = v["measured"]
        sz = ", ".join(f"{px}px lost {m['size'][px]['lost_pct']}% (full-detail drawing: {m['size'][px]['lost_pct_full_detail']}%)" for px in (48, 24, 16))
        lines.append(f"- **{k}**: {sz}; one-colour ink coverage {m['ink_coverage_pct']}%; {m['backgrounds_passing_3to1']}/9 backgrounds >= 3:1; {m['path_commands']} path commands + {m['shapes']} shapes.")
    lines += ["", "## Judgement notes", ""]
    for k, v in table.items():
        for name, j in v["judgement"].items():
            if j["why"]:
                lines.append(f"- **{k} / {name}** ({j['score']}): {j['why']}")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- pack
def build_pack(R, cid):
    svg = OUT / "svg"
    png = OUT / "png"
    full = lambda size=None, **kw: icon_svg(R, cid, size=size, **kw)

    # --- vector masters
    save(svg / "logo_master.svg", icon_svg(R, cid, shape="rounded", detail=True))
    save(svg / "icon_full_bleed.svg", icon_svg(R, cid))
    save(svg / "mark_gold.svg", mark_only_svg(R, cid, L.GOLD, title="SINDHU"))
    save(svg / "mark_gold_solid.svg", mark_only_svg(R, cid, L.GOLD, detail=False, title="SINDHU"))
    save(svg / "mark_navy.svg", mark_only_svg(R, cid, L.NAVY, title="SINDHU"))
    save(svg / "mark_mono_black.svg", mark_only_svg(R, cid, "#000000", title="SINDHU"))
    save(svg / "mark_mono_white.svg", mark_only_svg(R, cid, "#FFFFFF", title="SINDHU"))

    # --- PNG icons (optical-size rule: solid variant below 40 px)
    for px in (1024, 512, 192, 96, 48):
        save(png / f"icon_{px}.png", img(R.png(icon_svg(R, cid, size=px, detail=px >= 40), px)))
    save(png / "mark_gold_transparent_1024.png", img(R.png(mark_only_svg(R, cid, L.GOLD, size=1024), 1024)))

    # --- Android
    a = OUT / "android" / "res"
    for d, f in DENS.items():
        px = int(108 * f)
        fg = L.wrap(placed(R, cid, L.GOLD, SAFE_ADAPTIVE), px)
        mono = L.wrap(placed(R, cid, "#000000", SAFE_ADAPTIVE), px)
        save(a / f"mipmap-{d}" / "ic_launcher_foreground.png", img(R.png(fg, px)))
        save(a / f"mipmap-{d}" / "ic_launcher_monochrome.png", img(R.png(mono, px)))
        save(a / f"mipmap-{d}" / "ic_launcher_background.png", Image.new("RGBA", (px, px), L.NAVY))
        lp = int(48 * f)
        save(a / f"mipmap-{d}" / "ic_launcher.png", img(R.png(icon_svg(R, cid, shape="rounded", size=lp, detail=lp >= 40), lp)))
        save(a / f"mipmap-{d}" / "ic_launcher_round.png", img(R.png(icon_svg(R, cid, shape="circle", radius_frac=0.30, size=lp, detail=lp >= 40), lp)))
        npx = int(24 * f)
        nsvg = L.wrap(placed(R, cid, "#FFFFFF", NOTIF_BOX / 2, detail=False), npx)
        save(a / f"drawable-{d}" / "ic_stat_sindhu.png", img(R.png(nsvg, npx)))
    save(OUT / "android" / "adaptive_foreground_108dp.svg", L.wrap(placed(R, cid, L.GOLD, SAFE_ADAPTIVE), view=(0, 0, 1024, 1024)))
    save(a / "mipmap-anydpi-v26" / "ic_launcher.xml",
         '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
         '    <background android:drawable="@color/ic_launcher_background"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
         '    <monochrome android:drawable="@mipmap/ic_launcher_monochrome"/>\n</adaptive-icon>\n')
    save(a / "mipmap-anydpi-v26" / "ic_launcher_round.xml", (a / "mipmap-anydpi-v26" / "ic_launcher.xml").read_text(encoding="utf-8"))
    save(a / "values" / "ic_launcher_background.xml",
         f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">{L.NAVY}</color>\n</resources>\n')
    save(OUT / "android" / "play_store_icon_512.png", img(R.png(icon_svg(R, cid, size=512), 512)))
    save(OUT / "android" / "splash_logo_960.png", img(R.png(mark_only_svg(R, cid, L.GOLD, radius_frac=0.5 * 0.62, size=960), 960)))
    save(OUT / "android" / "splash_background.txt", f"{L.NAVY}\n")

    # --- Web / PWA
    w = OUT / "web"
    fav = icon_svg(R, cid, shape="rounded", radius_frac=FAVICON_R, detail=True)
    save(w / "favicon.svg", fav)
    ico_imgs = []
    for px in (16, 32, 48):
        im = img(R.png(icon_svg(R, cid, shape="rounded", radius_frac=FAVICON_R, size=px, detail=px >= 40), px))
        save(w / f"favicon-{px}.png", im)
        ico_imgs.append(im)
    ico_imgs[-1].save(w / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)], append_images=ico_imgs[:-1])
    save(w / "icon-192.png", img(R.png(icon_svg(R, cid, shape="rounded", size=192), 192)))
    save(w / "icon-512.png", img(R.png(icon_svg(R, cid, shape="rounded", size=512), 512)))
    save(w / "icon-maskable-512.png", img(R.png(icon_svg(R, cid, radius_frac=SAFE_MASKABLE * 0.88, size=512), 512)))
    ap = img(R.png(icon_svg(R, cid, size=180), 180)).convert("RGB")
    save(w / "apple-touch-icon.png", ap.convert("RGBA"))
    save(w / "site.webmanifest", json.dumps({
        "name": "SINDHU", "short_name": "SINDHU", "start_url": "/", "display": "standalone", "background_color": L.NAVY, "theme_color": L.NAVY,
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=2) + "\n")
    save(w / "head_snippet.html",
         '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
         '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<link rel="manifest" href="/site.webmanifest">\n'
         f'<meta name="theme-color" content="{L.NAVY}">\n')

    # --- Social / video
    s = OUT / "social"
    save(s / "telegram_bot_avatar_640.png", img(R.png(icon_svg(R, cid, radius_frac=0.30, size=640), 640)))
    save(s / "social_avatar_400.png", img(R.png(icon_svg(R, cid, radius_frac=0.30, size=400), 400)))
    save(s / "social_avatar_1080.png", img(R.png(icon_svg(R, cid, radius_frac=0.30, size=1080), 1080)))
    wm = Image.new("RGBA", (512, 512))
    base = img(R.png(mark_only_svg(R, cid, "#FFFFFF", radius_frac=0.5, size=512), 512))
    alpha = base.getchannel("A").point(lambda v: int(v * 0.6))
    wm.paste(Image.new("RGBA", (512, 512), (255, 255, 255, 255)), (0, 0), alpha)
    save(s / "video_watermark_white_512.png", wm)


def contact_sheet(R, table, ranked, active):
    import html as H
    tiny = {}
    for cid in L.CANDIDATES:
        tiny[cid] = {}
        for px in (48, 24, 16):
            b = R.png(icon_svg(R, cid, shape="rounded", radius_frac=FAVICON_R, size=px, detail=px >= 40), px)
            tiny[cid][px] = base64.b64encode(b).decode()
    cards = []
    for cid, meta in L.CANDIDATES.items():
        v = table[cid]
        navy = L.wrap(placed(R, cid, L.GOLD, 0.40, uid="cs1" + cid[0]), 220, bg=L.NAVY)
        paper = L.wrap(placed(R, cid, L.NAVY, 0.40, uid="cs2" + cid[0]), 220, bg=L.PAPER)
        mono = L.wrap(placed(R, cid, "#000000", 0.40, uid="cs3" + cid[0]), 220, bg="#FFFFFF")
        blue = L.wrap(placed(R, cid, "#FFFFFF", 0.40, uid="cs4" + cid[0]), 220, bg="#2D6CDF")
        small = "".join(f'<div style="text-align:center"><img src="data:image/png;base64,{tiny[cid][px]}" style="width:{px*3}px;height:{px*3}px;image-rendering:pixelated"><br><small>{px}px</small></div>' for px in (48, 24, 16))
        crit = "".join(f"<tr><td>{H.escape(k)}</td><td style='text-align:right'>{x}</td></tr>" for k, x in v["criteria"].items())
        tag = " (WINNER)" if cid == ranked[0] else ""
        cards.append(f'<div class="card"><h3>{H.escape(cid)}{tag}</h3><p>{H.escape(meta["title"])}</p>'
                     f'<div class="row">{navy}{paper}</div><div class="row">{mono}{blue}</div><div class="row" style="align-items:end">{small}</div>'
                     f'<table>{crit}<tr><th>total</th><th style="text-align:right">{v["total"]}/{v["max"]}</th></tr></table></div>')
    page = ('<html><body style="margin:0;background:#E8E6E0;font-family:Segoe UI,Arial,sans-serif;color:#0B1F3A"><style>'
            '.wrap{display:flex;gap:16px;padding:16px}.card{background:#fff;padding:14px;width:480px;border-radius:6px}.card h3{margin:0 0 4px}'
            '.row{display:flex;gap:10px;margin:8px 0}svg{display:block}table{width:100%;border-collapse:collapse;font-size:13px;margin-top:10px}td,th{padding:2px 4px;border-bottom:1px solid #ddd;text-align:left}'
            f'</style><div style="padding:12px 16px 0;font-size:20px;font-weight:600">SINDHU logo candidates (contact sheet). Active: {H.escape(active)}</div>'
            f'<div class="wrap">{"".join(cards)}</div></body></html>')
    R.page(page, 1568, 1130, OUT / "contact_sheet.png")


def misuse_sheet(R, cid):
    def tile(label, body, bg):
        return f'<div class="t"><div class="b" style="background:{bg}">{body}</div><div class="c">{label}</div></div>'
    m = lambda fg, uid, **kw: placed(R, cid, fg, 0.34, uid=uid, **kw)
    wrap = lambda inner, extra="": L.wrap(extra + inner, 200)
    tiles = [
        tile("Do not stretch or squash", L.wrap(f'<g transform="translate(512 512) scale(1.5 0.7) translate(-512 -512)">{m(L.GOLD, "u1")}</g>', 200), L.NAVY),
        tile("Do not rotate or tilt", L.wrap(f'<g transform="rotate(18 512 512)">{m(L.GOLD, "u2")}</g>', 200), L.NAVY),
        tile("Do not use off-brand colours", wrap(m("#E2362F", "u3")), "#33D17A"),
        tile("Do not add glow or shadow", L.wrap('<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="30" dy="40" stdDeviation="22" flood-color="#000"/></filter></defs>' f'<g filter="url(#g)">{m(L.GOLD, "u4")}</g>', 200), "#6D7C99"),
        tile("Do not put it on low contrast", wrap(m(L.GOLD, "u5")), "#E6C77C"),
        tile("Do not place it on busy patterns", L.wrap('<defs><pattern id="p" width="60" height="60" patternUnits="userSpaceOnUse"><rect width="30" height="60" fill="#2D6CDF"/><rect x="30" width="30" height="60" fill="#E2362F"/></pattern></defs><rect width="1024" height="1024" fill="url(#p)"/>' + m(L.GOLD, "u6"), 200), "#fff"),
        tile("Do not crowd it (keep clear space = half the mark height)", L.wrap(placed(R, cid, L.GOLD, 0.62, uid="u7"), 200), L.NAVY),
        tile("Do not use gradients or split colours", L.wrap('<defs><linearGradient id="gr" gradientUnits="userSpaceOnUse" x1="300" y1="200" x2="720" y2="840"><stop offset="0" stop-color="#D9A441"/><stop offset="1" stop-color="#E2362F"/></linearGradient></defs>' + m("url(#gr)", "u8"), 200), L.NAVY),
    ]
    page = ('<html><body style="margin:0;background:#fff;font-family:Segoe UI,Arial,sans-serif;color:#0B1F3A"><style>.g{display:grid;grid-template-columns:repeat(4,220px);gap:14px;padding:16px}'
            '.b{width:200px;height:200px;margin:auto}.t{background:#F5F1E8;padding:10px;border-radius:6px}.c{font-size:13px;margin-top:8px;min-height:34px}svg{display:block}'
            '.x{color:#B3261E;font-weight:700}</style><div style="padding:14px 16px 0;font-size:20px"><span class="x">Misuse examples</span>: all of these are wrong</div><div class="g">'
            + "".join(tiles) + "</div></body></html>")
    R.page(page, 960, 600, OUT / "misuse_examples.png")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--use", help="switch the active logo to this candidate id, then rebuild")
    ap.add_argument("--score-only", action="store_true")
    a = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    active_file = OUT / "ACTIVE"
    with Renderer() as R:
        table, ranked = score_all(R)
        if a.use:
            if a.use not in L.CANDIDATES:
                print("unknown candidate", a.use, "choose from", list(L.CANDIDATES))
                return 1
            active_file.write_text(a.use + "\n", encoding="utf-8")
        elif not active_file.exists() or active_file.read_text(encoding="utf-8").strip() not in L.CANDIDATES:      # V6: retired S candidates fall back to the new winner
            active_file.write_text(ranked[0] + "\n", encoding="utf-8")
        active = active_file.read_text(encoding="utf-8").strip()
        save(OUT / "scoring.json", json.dumps({"ranking": ranked, "winner": ranked[0], "active": active, "candidates": table}, indent=2) + "\n")
        save(OUT / "SCORING.md", scoring_md(table, ranked, active))
        for cid in L.CANDIDATES:
            alt = OUT / "alternatives" / cid
            save(alt / "mark_gold.svg", mark_only_svg(R, cid, L.GOLD, title=L.CANDIDATES[cid]["title"]))
            save(alt / "mark_mono_black.svg", mark_only_svg(R, cid, "#000000", title=L.CANDIDATES[cid]["title"]))
            save(alt / "icon_full_bleed.svg", icon_svg(R, cid))
            save(alt / "icon_512.png", img(R.png(icon_svg(R, cid, size=512), 512)))
        contact_sheet(R, table, ranked, active)
        print("ranking:", " > ".join(f"{c} ({table[c]['total']})" for c in ranked), "| active:", active)
        if not a.score_only:
            build_pack(R, active)
            misuse_sheet(R, active)
            print("pack built for", active, "in", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
