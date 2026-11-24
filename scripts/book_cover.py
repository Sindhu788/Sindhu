"""SINDHU book cover builder (gold variant of the owner's liked "idea 2"), HTML/SVG -> PNG/PDF with Playwright. No stock photos, no AI imagery.

    python scripts/book_cover.py [--pages N] [--out DIR] [--use v1|v2|v3]

Builds 3 composition variants of the same gold design, scores each with a written, measured checklist (CHECKLIST below), picks the best (ties: lowest number)
and writes for the chosen variant: front (2000x3000 PNG, trim size 6x9 in), back, spine, and the full wrap at print size (300 dpi PNG + PDF, 3 mm bleed).
The cover text is FULLY ENGLISH and never mentions the activity the project studies; COMPANY is a replaceable constant. The mark is the P4 logo
(assets/branding/svg/mark_gold_solid.svg). Fonts: Inter (open licence, embedded from the web app's vendor folder)."""
import argparse
import base64
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANY = "SINDHU Intelligent Systems"          # replaceable constant (cover text)
TITLE = "SINDHU"
SUBTITLE = "The Handbook"
TAGLINE = "Measure first. Believe later."
EDITION = "Edition 1 · 2026"
NAVY, GOLD, PAPER = "#0B1F3A", "#D9A441", "#F5F1E8"
TRIM_W, TRIM_H = 6.0, 9.0                         # inches (trade paperback, front is exactly 2:3)
BLEED_MM, SAFE_MM = 3.0, 6.0
PAPER_IN_PER_PAGE = 0.0025                        # cream 60-70 lb stock (printer may differ: spine is recomputed from the page count)
PX = 96.0
FONT = os.path.join(ROOT, "sindhu_web", "static", "vendor", "fonts", "inter-latin-wght-normal.woff2")
MARK = os.path.join(ROOT, "assets", "branding", "svg", "mark_gold_solid.svg")
FORBIDDEN = ["trad", "crypto", "bitcoin", "profit", "signal", "invest", "income", "wallet"]
HINGLISH = {"hai", "ka", "ki", "aur", "mein", "safar", "kitab", "nahi", "yeh", "sab"}
TAGLINES = ["Measure first. Believe later.", "Evidence before belief.", "Research with the receipts."]
BACK_COPY = ["A one-person project that learned to measure before it believed.",
             "This handbook explains, in plain words, how SINDHU is built, how it protects itself, how every idea is tested, and what happened when ideas failed.",
             "Design, safeguards, experiments, honest results and the road ahead: written for the owner, for a university reader and for anyone who inherits the work."]


def px(inches):
    return inches * PX


def mm(v):
    return v / 25.4 * PX


def mark_svg(uid, size, color=GOLD):
    s = open(MARK, encoding="utf-8").read().replace("#D9A441", color)
    s = re.sub(r"<title>.*?</title>", "", s)
    return s.replace("<svg ", f'<svg width="{size}" height="{size}" ', 1)


def css(font_b64):
    return f"""@font-face {{ font-family: 'InterV'; src: url(data:font/woff2;base64,{font_b64}) format('woff2'); font-weight: 100 900; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }} body {{ background: {NAVY}; font-family: 'InterV', Arial, sans-serif; color: {GOLD}; }}
.wrap {{ position: relative; background: {NAVY}; overflow: hidden; }}
.panel {{ position: absolute; overflow: hidden; }}
.t {{ position: absolute; white-space: nowrap; }}
.rule {{ position: absolute; background: {GOLD}; }}
.paper {{ color: {PAPER}; }}
"""


def front_variant(v, W, H):
    """Returns HTML for the front panel contents (panel coordinates 0..W x 0..H, trim size). Every text element has class 't' and data-txt for the checks."""
    cx = W / 2
    if v == "v1":      # monogram: centred mark over a wide-tracked title, double hairline frame
        m = px(1.55)
        return (f'<div class="rule" style="left:{mm(11)}px;top:{mm(11)}px;right:{mm(11)}px;bottom:{mm(11)}px;background:none;border:1px solid {GOLD}"></div>'
                f'<div class="rule" style="left:{mm(13)}px;top:{mm(13)}px;right:{mm(13)}px;bottom:{mm(13)}px;background:none;border:0.5px solid {GOLD};opacity:.55"></div>'
                f'<div style="position:absolute;left:{cx - m / 2}px;top:{px(1.55)}px">{mark_svg("m1", m)}</div>'
                f'<div class="t" data-txt="1" style="left:0;width:{W}px;text-align:center;top:{px(3.45)}px;font-size:{px(0.78)}px;font-weight:200;letter-spacing:{px(0.17)}px;padding-left:{px(0.17)}px">{TITLE}</div>'
                f'<div class="rule" style="left:{cx - px(0.6)}px;width:{px(1.2)}px;height:1.5px;top:{px(4.55)}px"></div>'
                f'<div class="t" data-txt="1" style="left:0;width:{W}px;text-align:center;top:{px(4.72)}px;font-size:{px(0.21)}px;font-weight:500;letter-spacing:{px(0.09)}px;padding-left:{px(0.09)}px">{SUBTITLE.upper()}</div>'
                f'<div class="t paper" data-txt="1" style="left:0;width:{W}px;text-align:center;top:{px(5.5)}px;font-size:{px(0.19)}px;font-weight:300;font-style:italic;opacity:.92">{TAGLINE}</div>'
                f'<div class="t" data-txt="1" style="left:0;width:{W}px;text-align:center;bottom:{px(0.95)}px;font-size:{px(0.125)}px;font-weight:600;letter-spacing:{px(0.045)}px;padding-left:{px(0.045)}px">{COMPANY.upper()}</div>'
                f'<div class="t paper" data-txt="1" style="left:0;width:{W}px;text-align:center;bottom:{px(0.72)}px;font-size:{px(0.115)}px;font-weight:300;opacity:.75">{EDITION}</div>')
    if v == "v2":      # typographic: huge tracked title, vertical gold bar, small mark at the foot
        return (f'<div class="rule" style="left:{mm(11)}px;top:{px(1.2)}px;width:3px;height:{px(5.0)}px"></div>'
                f'<div class="t" data-txt="1" style="left:{mm(18)}px;top:{px(1.15)}px;font-size:{px(0.2)}px;font-weight:600;letter-spacing:{px(0.06)}px">{COMPANY.upper()}</div>'
                f'<div class="t" data-txt="1" style="left:{mm(16)}px;top:{px(2.35)}px;font-size:{px(1.07)}px;font-weight:100;letter-spacing:{px(0.035)}px;line-height:1">{TITLE}</div>'
                f'<div class="t" data-txt="1" style="left:{mm(18)}px;top:{px(3.65)}px;font-size:{px(0.27)}px;font-weight:300;letter-spacing:{px(0.12)}px">{SUBTITLE.upper()}</div>'
                f'<div class="t paper" data-txt="1" style="left:{mm(18)}px;top:{px(4.35)}px;font-size:{px(0.19)}px;font-weight:300;font-style:italic">{TAGLINE}</div>'
                f'<div style="position:absolute;left:{mm(18)}px;bottom:{px(0.75)}px">{mark_svg("m2", px(0.9))}</div>'
                f'<div class="t paper" data-txt="1" style="right:{mm(14)}px;bottom:{px(0.8)}px;font-size:{px(0.115)}px;font-weight:300;opacity:.75">{EDITION}</div>')
    # v3 horizon: large mark cropped at the lower right, title top-left, thin horizon line
    return (f'<div style="position:absolute;right:{-px(1.2)}px;bottom:{-px(1.0)}px;opacity:.9">{mark_svg("m3", px(5.6))}</div>'
            f'<div class="t" data-txt="1" style="left:{mm(16)}px;top:{px(0.95)}px;font-size:{px(0.78)}px;font-weight:200;letter-spacing:{px(0.1)}px">{TITLE}</div>'
            f'<div class="rule" style="left:{mm(16)}px;width:{px(2.2)}px;height:1.5px;top:{px(1.95)}px"></div>'
            f'<div class="t" data-txt="1" style="left:{mm(16)}px;top:{px(2.12)}px;font-size:{px(0.22)}px;font-weight:500;letter-spacing:{px(0.1)}px">{SUBTITLE.upper()}</div>'
            f'<div class="t paper" data-txt="1" style="left:{mm(16)}px;top:{px(2.62)}px;font-size:{px(0.185)}px;font-weight:300;font-style:italic">{TAGLINE}</div>'
            f'<div class="t" data-txt="1" style="left:{mm(16)}px;top:{px(0.6)}px;font-size:{px(0.115)}px;font-weight:600;letter-spacing:{px(0.05)}px">{COMPANY.upper()}</div>'
            f'<div class="t paper" data-txt="1" style="left:{mm(16)}px;bottom:{px(0.62)}px;font-size:{px(0.115)}px;font-weight:300;opacity:.8">{EDITION}</div>')


def back_html(W, H):
    paras = "".join(f'<p style="margin-bottom:{px(0.2)}px">{t}</p>' for t in BACK_COPY[1:])
    return (f'<div class="rule" style="left:{mm(16)}px;top:{px(1.1)}px;width:{px(0.9)}px;height:2px"></div>'
            f'<div class="t" data-txt="1" style="left:{mm(16)}px;top:{px(1.3)}px;font-size:{px(0.26)}px;font-weight:300;white-space:normal;width:{W - mm(32)}px;line-height:1.25">{BACK_COPY[0]}</div>'
            f'<div class="t paper" data-txt="1" style="left:{mm(16)}px;top:{px(2.7)}px;font-size:{px(0.15)}px;font-weight:300;white-space:normal;width:{W - mm(32)}px;line-height:1.6">{paras}</div>'
            f'<div class="t" data-txt="1" style="left:{mm(16)}px;bottom:{px(0.8)}px;font-size:{px(0.115)}px;font-weight:600;letter-spacing:{px(0.045)}px">{COMPANY.upper()}</div>')


def spine_html(S, H):
    return (f'<div style="position:absolute;left:{(S - px(0.3)) / 2}px;top:{px(0.7)}px">{mark_svg("ms", px(0.3))}</div>'
            f'<div class="t" data-txt="1" style="left:50%;top:50%;transform:translate(-50%,-50%) rotate(90deg);font-size:{px(0.25)}px;font-weight:300;letter-spacing:{px(0.08)}px">{TITLE} · {SUBTITLE.upper()}</div>'
            f'<div class="t" data-txt="1" style="left:50%;bottom:{px(0.75)}px;transform:translateX(-50%) rotate(90deg);transform-origin:center;font-size:{px(0.105)}px;font-weight:600;letter-spacing:{px(0.04)}px;white-space:nowrap">&nbsp;</div>')


def wrap_html(v, pages, font_b64):
    S = pages * PAPER_IN_PER_PAGE * PX
    B = mm(BLEED_MM)
    W, H = px(TRIM_W), px(TRIM_H)
    total_w, total_h = 2 * B + 2 * W + S, 2 * B + H
    html = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>SINDHU book cover</title><style>{css(font_b64)}</style></head><body>'
            f'<div class="wrap" id="wrap" style="width:{total_w}px;height:{total_h}px">'
            f'<div class="panel" id="back" style="left:{B}px;top:{B}px;width:{W}px;height:{H}px">{back_html(W, H)}</div>'
            f'<div class="panel" id="spine" style="left:{B + W}px;top:{B}px;width:{S}px;height:{H}px">{spine_html(S, H)}</div>'
            f'<div class="panel" id="front" style="left:{B + W + S}px;top:{B}px;width:{W}px;height:{H}px">{front_variant(v, W, H)}</div></div></body></html>')
    return html, total_w, total_h, S


def measure(page, scale):
    return page.evaluate("""() => { const r = e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
      const out = {}; for (const id of ['back','spine','front']) { const p = document.getElementById(id); out[id] = { panel: r(p),
        texts: Array.from(p.querySelectorAll('[data-txt]')).map(e => ({ r: (() => { const g = document.createRange(); g.selectNodeContents(e); const q = g.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom]; })(), txt: e.textContent.trim(), fs: parseFloat(getComputedStyle(e).fontSize) })) }; } return out; }""")


def checklist(v, pages, pw, font_b64, outdir):
    """Measured checks. Returns (score, details dict)."""
    import numpy as np
    from PIL import Image
    html, tw, th, S = wrap_html(v, pages, font_b64)
    page = pw["page"]
    page.set_viewport_size({"width": int(tw) + 2, "height": int(th) + 2})
    page.set_content(html)
    page.wait_for_timeout(250)
    m = measure(page, 1)
    f = m["front"]
    # 1 legible title at 200 px wide thumbnail: cap height of the largest text at thumbnail scale
    big = max(f["texts"], key=lambda t: t["fs"])
    cap_px = big["fs"] * 0.73 * 200.0 / px(TRIM_W)
    d = {"title_cap_height_at_200px": round(cap_px, 1)}
    c1 = cap_px >= 9.0
    # 2 contrast: gold on navy and paper on navy (WCAG)
    lum = lambda h: sum(w * ((c / 255 / 12.92) if c / 255 <= 0.03928 else ((c / 255 + 0.055) / 1.055) ** 2.4) for w, c in zip((0.2126, 0.7152, 0.0722), (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))))
    ratio = lambda a, b: (max(lum(a), lum(b)) + 0.05) / (min(lum(a), lum(b)) + 0.05)
    d["contrast_gold_on_navy"], d["contrast_paper_on_navy"] = round(ratio(GOLD, NAVY), 2), round(ratio(PAPER, NAVY), 2)
    c2 = d["contrast_gold_on_navy"] >= 4.5 and d["contrast_paper_on_navy"] >= 4.5
    # 3 print-safe margins: every text box inside trim minus 6 mm (back, front, spine)
    safe = mm(SAFE_MM)
    bad = []
    for pid in ("front", "back", "spine"):
        L, T, R, Bm = m[pid]["panel"]
        for t in m[pid]["texts"]:
            a, b, c, e = t["r"]
            if pid == "spine":
                ok = a >= L and c <= R and b >= T + safe and e <= Bm - safe
            else:
                ok = a >= L + safe and c <= R - safe and b >= T + safe and e <= Bm - safe
            if not ok:
                bad.append((pid, t["txt"][:20]))
    d["text_outside_safe_zone"] = bad
    c3 = not bad
    # render for pixel checks
    png = os.path.join(outdir, f"_tmp_{v}.png")
    page.locator("#wrap").screenshot(path=png)
    im = np.asarray(Image.open(png).convert("RGB")).astype(int)
    fl, ft, fr, fb = f["panel"]
    fp = im[int(ft):int(fb), int(fl):int(fr)]
    gold = (fp[..., 0] > 150) & (fp[..., 1] > 110) & (fp[..., 2] < 130)
    ys, xs = np.nonzero(gold)
    cxr, cyr = xs.mean() / fp.shape[1], ys.mean() / fp.shape[0]
    d["gold_centroid_x_y"] = [round(float(cxr), 3), round(float(cyr), 3)]
    c4 = abs(cxr - 0.5) < 0.12 and abs(cyr - 0.5) < 0.15
    # 4 bleed: corner pixels of the wrap are navy
    corners = [im[0, 0], im[0, -1], im[-1, 0], im[-1, -1]]
    c5 = all(abs(int(px_[0]) - 11) < 4 and abs(int(px_[1]) - 31) < 4 for px_ in corners)
    # 5 words
    alltxt = " ".join(t["txt"].lower() for p in m.values() for t in p["texts"])
    words = set(re.findall(r"[a-z]+", alltxt))
    c6 = not any(w in alltxt for w in FORBIDDEN) and not (words & HINGLISH)
    d["forbidden_or_hinglish"] = [w for w in FORBIDDEN if w in alltxt] + sorted(words & HINGLISH)
    checks = {"thumbnail_legible": c1, "contrast_ok": c2, "print_safe_margins": c3, "balanced_weight": c4, "bleed_filled": c5, "english_no_forbidden_words": c6}
    os.remove(png)
    checks = {k: bool(v) for k, v in checks.items()}
    return int(sum(checks.values())), {"checks": checks, **d}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=301)
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "book", "cover"))
    ap.add_argument("--use", default=None)
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    os.makedirs(a.out, exist_ok=True)
    font_b64 = base64.b64encode(open(FONT, "rb").read()).decode()
    results = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(device_scale_factor=1)
        pw = {"page": ctx.new_page()}
        for v in ("v1", "v2", "v3"):
            results[v] = checklist(v, a.pages, pw, font_b64, a.out)
        best = a.use or max(("v1", "v2", "v3"), key=lambda k: (results[k][0], -int(k[1])))
        html, tw, th, S = wrap_html(best, a.pages, font_b64)
        for v in ("v1", "v2", "v3"):     # 3 variants as front thumbnails (2000x3000 front each) for the owner
            h, tw2, th2, S2 = wrap_html(v, a.pages, font_b64)
            ctx2 = b.new_context(device_scale_factor=2000.0 / px(TRIM_W))
            pg = ctx2.new_page()
            pg.set_viewport_size({"width": int(tw2) + 2, "height": int(th2) + 2})
            pg.set_content(h)
            pg.wait_for_timeout(250)
            pg.locator("#front").screenshot(path=os.path.join(a.out, f"front_{v}_2000x3000.png"))
            ctx2.close()
        ctx3 = b.new_context(device_scale_factor=300.0 / PX)
        pg = ctx3.new_page()
        pg.set_viewport_size({"width": int(tw) + 2, "height": int(th) + 2})
        pg.set_content(html)
        pg.wait_for_timeout(300)
        pg.locator("#wrap").screenshot(path=os.path.join(a.out, "cover_wrap_300dpi.png"))
        pg.locator("#front").screenshot(path=os.path.join(a.out, "front_chosen.png"))
        pg.locator("#back").screenshot(path=os.path.join(a.out, "back_chosen.png"))
        pg.locator("#spine").screenshot(path=os.path.join(a.out, "spine_chosen.png"))
        pg.pdf(path=os.path.join(a.out, "cover_wrap_print.pdf"), width=f"{tw}px", height=f"{th}px", print_background=True, page_ranges="1")
        b.close()
    info = {"company": COMPANY, "chosen": best, "pages": a.pages, "spine_mm": round(S / PX * 25.4, 1), "bleed_mm": BLEED_MM, "trim_in": [TRIM_W, TRIM_H],
            "wrap_px_300dpi": [round(tw / PX * 300), round(th / PX * 300)], "scores": {k: v[0] for k, v in results.items()}, "details": {k: v[1] for k, v in results.items()}}
    json.dump(info, open(os.path.join(a.out, "cover_info.json"), "w"), indent=1)
    print(json.dumps({k: info[k] for k in ("chosen", "spine_mm", "wrap_px_300dpi", "scores")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
