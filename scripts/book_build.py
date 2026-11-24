"""Build the SINDHU book PDF from docs/book/*.md (+ generated appendices, diagrams, screenshot gallery) with Playwright Chromium.

  python scripts/book_build.py            -> D:\\sindhu\\book\\SINDHU_Book_v1.pdf + docs/book/SINDHU_Book_v1.pdf + docs/book/build/book.html
Steps: diagrams (light + dark SVG) -> appendices -> markdown to HTML (small built-in converter) -> chapters / sections numbered in file
order -> pass 1 PDF -> find each chapter's page (pypdf text search) -> pass 2 PDF with page numbers in the table of contents (every TOC
entry is a link) -> bookmarks (outline) -> QA (pages, links, images, secret scan, English-only cover).
Image paths in markdown: `assets/...` (generated), `R:<release>/...` (D:\\sindhu_releases), `A:...` (docs/book_assets), `Q:...` (docs/...)."""
import glob
import html
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "docs", "book")
ASSETS = os.path.join(BOOK, "assets")
BUILD = os.path.join(BOOK, "build")
REL = r"D:\sindhu_releases"
OUT_DIR = r"D:\sindhu\book"
OUT_PDF = os.path.join(OUT_DIR, "SINDHU_Book_v1.pdf")
COVER = os.path.join(BOOK, "cover", "front_chosen.png") if os.path.exists(os.path.join(BOOK, "cover", "front_chosen.png")) else os.path.join(OUT_DIR, "cover", "SINDHU_BOOK_COVER_FINAL.png")
THEMES = {"light": {"bg": "#ffffff", "fg": "#1f2430", "muted": "#5b6170", "box": "#f3f0ff", "line": "#6d28d9", "acc": "#0f766e"},
          "dark": {"bg": "#14111f", "fg": "#e8e6f0", "muted": "#a7a3b8", "box": "#241e38", "line": "#a78bfa", "acc": "#5eead4"}}
SECRET_PATTERNS = [
    (r"[\w.+-]+@[\w-]+\.[a-z]{2,}", "email"), (r"\b[0-9a-f]{40,}\b", "long hex"), (r"(?i)\b(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*[^\s`'\"]{6,}", "key=value"),
    (r"\b[A-Za-z0-9+/]{48,}={0,2}", "long base64"), (r"sk-[A-Za-z0-9]{16,}", "api key"), (r"\b\d{9,}:[A-Za-z0-9_-]{30,}", "telegram token"),
    (r"(?i)bearer\s+[A-Za-z0-9._-]{20,}", "bearer"), (r"\b[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}\b", "guest code shape")]


# ------------------------------------------------------------------ diagrams
def _svg(w, h, theme, body):
    c = THEMES[theme]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Inter,Arial,sans-serif">'
            f'<rect width="{w}" height="{h}" fill="{c["bg"]}"/>{body(c)}</svg>')


def architecture(theme):
    boxes = [("Owner (web / app / Telegram)", 20, 20), ("Render: FastAPI server", 250, 20), ("Supabase Postgres (RLS ON)", 480, 20),
             ("Paper engine + scans (OKX)", 250, 120), ("MAIN wallet (validated only)", 20, 220), ("LAB-1..5 + custom LAB", 250, 220),
             ("Forward test (S-A-vt tracker)", 480, 220), ("Research lab (laptop)", 480, 120), ("Demo app + demo website", 20, 120)]

    def body(c):
        out = []
        for t, x, y in boxes:
            out.append(f'<rect x="{x}" y="{y}" width="210" height="62" rx="10" fill="{c["box"]}" stroke="{c["line"]}" stroke-width="1.5"/>'
                       f'<text x="{x + 105}" y="{y + 36}" fill="{c["fg"]}" font-size="12.5" text-anchor="middle">{html.escape(t)}</text>')
        for (x1, y1, x2, y2) in ((230, 51, 250, 51), (460, 51, 480, 51), (355, 82, 355, 120), (355, 182, 355, 220), (250, 182, 125, 220),
                                 (460, 182, 585, 220), (585, 182, 585, 120), (230, 151, 250, 151)):
            out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["acc"]}" stroke-width="2"/>')
        out.append(f'<text x="355" y="312" fill="{c["muted"]}" font-size="11" text-anchor="middle">Paper only. MAIN read-only for every new feature. Research data stops at 2026-11-04.</text>')
        return "".join(out)
    return _svg(710, 325, theme, body)


JOURNEY = [("Jul 2026", "SINDHU 1.0: backtest engine, dashboard"), ("Aug 2026", "AI import, Telegram, first audit"),
           ("Sep 2026", "SINDHU 2.0, cloud (Render), confidence % truth"), ("Oct 2026", "Codex period, cloud DB expired"),
           ("2-5 Nov", "Recovery, OKX fix, Day 2-7"), ("6-16 Nov", "MAIN wallet, Supabase, master plans, epoch 2"),
           ("17 Nov", "Lockbox: 0 PASS, School"), ("18 Nov", "P12 / P13, forward test tracker"), ("18-19 Nov", "Android app, LAB-1..5"),
           ("19-20 Nov", "DSR / PBO, S43 / S44 FAIL, demos"), ("20 Nov", "Scorecard 0/45, GGM, this book")]


def journey(theme):
    def body(c):
        out = [f'<line x1="60" y1="30" x2="60" y2="{30 + 44 * (len(JOURNEY) - 1)}" stroke="{c["line"]}" stroke-width="3"/>']
        for i, (d, t) in enumerate(JOURNEY):
            y = 30 + 44 * i
            out.append(f'<circle cx="60" cy="{y}" r="8" fill="{c["acc"]}"/><text x="80" y="{y + 5}" fill="{c["fg"]}" font-size="13" font-weight="600">{html.escape(d)}</text>'
                       f'<text x="190" y="{y + 5}" fill="{c["muted"]}" font-size="13">{html.escape(t)}</text>')
        return "".join(out)
    return _svg(640, 30 + 44 * len(JOURNEY), theme, body)


def write_diagrams():
    os.makedirs(ASSETS, exist_ok=True)
    for th in THEMES:
        open(os.path.join(ASSETS, f"architecture_{th}.svg"), "w", encoding="utf-8").write(architecture(th))
        open(os.path.join(ASSETS, f"journey_{th}.svg"), "w", encoding="utf-8").write(journey(th))


# ------------------------------------------------------------------ appendices
def appendix_strategies():
    c = json.load(open(os.path.join(ROOT, "paper_trading", "validation_classes.json"), encoding="utf-8"))["classes"]
    n = json.load(open(os.path.join(ROOT, "paper_trading", "strategy_short_names.json"), encoding="utf-8"))
    sc = {}
    try:
        s = json.load(open(os.path.join(ROOT, "docs", "backtests", "results", "ggm_scorecard.json"), encoding="utf-8"))
        sc = {r["strategy_id"]: r for r in s["library"]}
    except Exception:
        pass

    def key(k):
        v = str(n.get(k, "ST999"))[2:]
        return int(v) if v.isdigit() else 999
    L = ["# Appendix A: Strategy naam <-> code", "", "Poore naam, chhote naam (ST) aur code (strategy id). Verdict `validation_classes.json` se; fees ke baad nateeja scorecard se.", "",
         "| short | code | poora naam | TF | verdict | fees ke baad |", "|---|---|---|---|---|---|"]
    ids = sorted(set(c) | set(n), key=key)
    for k in ids:
        v = c.get(k, {})
        r = sc.get(k, {})
        a = (r.get("after") or {}).get("total_pct")
        L.append(f"| {n.get(k, '-')} | `{k}` | {v.get('name') or k} | {v.get('entry_tf') or '-'} | {v.get('class') or 'shadow'} | {'' if a is None else f'{a:+.2f} %'} |")
    L += ["", "| naam | code | note |", "|---|---|---|", "| S43 | `GP-S43` | Grand plan pre-registered allocation; FAIL |",
          "| S44 | `GP-S44` | Grand plan pre-registered allocation; FAIL |", "| S-A-vt | `P12-SA-vt` | forward test 2027-02-15 tak; P13 ROBUST |", ""]
    return "\n".join(L)


def appendix_diagrams_dark():
    L = ["# Appendix B: Diagrams aur charts (dark versions)", "", "Har diagram aur chart ke do roop bane hain: light (kitab ke andar) aur dark (screen par padhne ke liye). Yahan dark roop.", ""]
    for f in sorted(glob.glob(os.path.join(ASSETS, "*_dark.svg"))):
        name = os.path.basename(f)[:-9].replace("_", " ")
        L += [f"![{name} (dark)](assets/{os.path.basename(f)})", ""]
    return "\n".join(L)


def appendix_gallery():
    L = ["# Appendix C: Screens ki tasveerein", "", "Asli screenshots (releases ke folders se). App: light Hinglish aur dark English. Web demo aur web LAB pages.", ""]
    app = os.path.join(REL, "1.1.0", "screenshots")
    if os.path.isdir(app):
        L += ["## Android app (v1.1.0)", ""]
        names = sorted({re.sub(r"_(dark|light)_(english|hinglish)\.png$", "", f) for f in os.listdir(app) if f.endswith(".png")})
        for nm in names:
            pretty = re.sub(r"^\d+_", "", nm).replace("_", " ")
            L += [f'<div class="pair"><figure><img src="R:1.1.0/screenshots/{nm}_light_hinglish.png"><figcaption>{pretty} (light, Hinglish)</figcaption></figure>'
                  f'<figure><img src="R:1.1.0/screenshots/{nm}_dark_english.png"><figcaption>{pretty} (dark, English)</figcaption></figure></div>', ""]
    lab = os.path.join(REL, "web-lab-1.0.0", "screenshots")
    if os.path.isdir(lab):
        L += ["## Web LAB wallets (desktop + phone)", ""]
        for f in sorted(os.listdir(lab)):
            if f.startswith("desktop_"):
                L += [f"![{f[8:-4].replace('_', ' ')} (desktop)](R:web-lab-1.0.0/screenshots/{f})", ""]
        L += ['<div class="pair">' + "".join(f'<figure><img src="R:web-lab-1.0.0/screenshots/{f}"><figcaption>{f[7:-4].replace("_", " ")} (phone)</figcaption></figure>'
                                          for f in sorted(os.listdir(lab)) if f.startswith("mobile_0") and f[8] in "1234") + "</div>", "",
              '<div class="pair">' + "".join(f'<figure><img src="R:web-lab-1.0.0/screenshots/{f}"><figcaption>{f[7:-4].replace("_", " ")} (phone)</figcaption></figure>'
                                          for f in sorted(os.listdir(lab)) if f.startswith("mobile_0") and f[8] in "5678") + "</div>", ""]
    demo = os.path.join(REL, "web-demo-1.0.0", "screenshots")
    if os.path.isdir(demo):
        L += ["## Demo website (sirf sample data)", ""]
        for f in sorted(os.listdir(demo)):
            if f.endswith(".jpg"):
                L += [f"![{re.sub(r'^[0-9]+_', '', f[:-4]).replace('_', ' ')}](R:web-demo-1.0.0/screenshots/{f})", ""]
        routes = sorted({f.split("_1280")[0] for f in os.listdir(demo) if "_1280_en_light" in f})
        for r in routes:
            L += [f'<div class="pair"><figure><img src="R:web-demo-1.0.0/screenshots/{r}_360_hi_light.png"><figcaption>{r} (phone, Hinglish, light)</figcaption></figure>'
                  f'<figure><img src="R:web-demo-1.0.0/screenshots/{r}_360_en_dark.png"><figcaption>{r} (phone, English, dark)</figcaption></figure></div>', ""]
    old = os.path.join(BOOK, "..", "qa_screens")
    if os.path.isdir(old):
        L += ["## Purana dashboard (2026, QA screenshots)", ""]
        for f in sorted(os.listdir(old)):
            if f.endswith(".png"):
                L += [f"![{f[:-4].replace('_', ' ')}](Q:qa_screens/{f})", ""]
    return "\n".join(L)


def appendix_docs():
    L = ["# Appendix D: Docs ka index", "", "`docs/` ki har markdown file aur us ki pehli heading. Sab se pehle yahan dekhein jab koi report dhoondhni ho.", "",
         "| file | pehli line |", "|---|---|"]
    for f in sorted(glob.glob(os.path.join(ROOT, "docs", "*.md"))):
        first = ""
        try:
            for ln in open(f, encoding="utf-8", errors="replace"):
                if ln.strip():
                    first = ln.strip().lstrip("#").strip()
                    break
        except Exception:
            pass
        L.append(f"| `{os.path.basename(f)}` | {first[:110].replace('|', '/')} |")
    return "\n".join(L) + "\n"


def appendix_routes():
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, "sindhu_web", "api", "*.py"))) + [os.path.join(ROOT, "cloud_runtime", "app.py")]:
        src = open(f, encoding="utf-8", errors="replace").read()
        consts = dict(re.findall(r'^(\w+)\s*=\s*"(/api[^"]*)"', src, re.M))
        for m in re.finditer(r'@(?:router|app)\.(get|post|put|delete|patch)\(\s*([A-Za-z_]+\s*\+\s*)?"([^"]*)"', src):
            prefix = consts.get((m.group(2) or "").replace("+", "").strip(), "")
            rows.append((prefix + m.group(3), m.group(1).upper(), os.path.relpath(f, ROOT).replace("\\", "/")))
    rows = sorted(set(rows))
    L = ["# Appendix E: API routes (developer reference)", "", f"Server ke {len(rows)} routes (code se nikale). Login ke baghair sab 401; guest ko owner routes par 403.", "",
         "| method | path | file |", "|---|---|---|"]
    L += [f"| {m} | `{p}` | `{f}` |" for p, m, f in rows]
    return "\n".join(L) + "\n"


def placeholders():
    p = os.path.join(BOOK, "GGM_PLACEHOLDERS.md")
    if not os.path.exists(p):
        open(p, "w", encoding="utf-8", newline="\n").write(
            "# GGM placeholders (fill at the end)\n\nOnly these values are left open in the book; everything else is written.\n\n"
            "| key | value |\n|---|---|\n| GGM_DEPLOY_COMMIT | (pending) |\n| APP_V120_APK_SHA256 | (pending) |\n| APP_V120_AAB_SHA256 | (pending) |\n"
            "| GGM_FINAL_PERCENT | (pending) |\n")
    vals = dict(re.findall(r"^\|\s*([A-Z0-9_]+)\s*\|\s*(.*?)\s*\|\s*$", open(p, encoding="utf-8").read(), re.M))
    return {k: v for k, v in vals.items() if k != "key"}


def appendix_ggm(vals):
    L = ["# Appendix F: GGM ke aakhri number", "", "Ye number kitab bante waqt GGM ke deploy / release se pehle ke the; `docs/book/GGM_PLACEHOLDERS.md` mein bharte hi agle build mein aate hain.", "",
         "| cheez | value |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in vals.items()]
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ markdown -> HTML
def _img_src(src):
    if src.startswith("R:"):
        p = os.path.join(REL, *src[2:].split("/"))
    elif src.startswith("A:"):
        p = os.path.join(ROOT, "docs", "book_assets", *src[2:].split("/"))
    elif src.startswith("Q:"):
        p = os.path.join(ROOT, "docs", *src[2:].split("/"))
    elif src.startswith("assets/"):
        p = os.path.join(BOOK, *src.split("/"))
    else:
        p = src
    return "file:///" + os.path.abspath(p).replace("\\", "/")


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    return t


def md_to_html(md, chap_no, sec_counter):
    out, i = [], 0
    lines = md.splitlines()
    heads = []
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("<div") or ln.startswith("<figure"):
            out.append(re.sub(r'src="([^"]+)"', lambda m: f'src="{_img_src(m.group(1))}"', ln))
            i += 1
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", ln)
        if m:
            lvl, txt = len(m.group(1)), m.group(2).strip()
            txt = re.sub(r"^\d+(\.\d+)*\.?\s+", "", txt)
            if lvl == 1:
                heads.append(("h1", txt))
                out.append(f'<h1 id="ch{chap_no}">{chap_no}. {inline(txt)}</h1>' if isinstance(chap_no, int) else f'<h1 id="ch{chap_no}">{inline(txt)}</h1>')
            elif lvl == 2:
                sec_counter[0] += 1
                sec_counter[1] = 0
                num = f"{chap_no}.{sec_counter[0]} " if isinstance(chap_no, int) and not re.match(r"(?i)(khulasa|common mistakes)", txt) else ""
                out.append(f"<h2>{num}{inline(txt)}</h2>")
            else:
                out.append(f"<h3>{inline(txt)}</h3>")
            i += 1
            continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", ln)
        if m:
            out.append(f'<figure><img src="{_img_src(m.group(2))}" alt="{html.escape(m.group(1))}"><figcaption>{inline(m.group(1))}</figcaption></figure>')
            i += 1
            continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>" +
                       "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table>")
            continue
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip())
                i += 1
            out.append(f'<blockquote>{inline(" ".join(buf))}</blockquote>')
            continue
        if re.match(r"^\s*(-|\d+\.)\s+", ln):
            ordered = bool(re.match(r"^\s*\d+\.", ln))
            items = []
            while i < len(lines) and re.match(r"^\s*(-|\d+\.)\s+", lines[i]):
                items.append(re.sub(r"^\s*(-|\d+\.)\s+", "", lines[i]))
                i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"^\s*(-|\d+\.)\s+", lines[i]):
                    items[-1] += " " + lines[i].strip()
                    i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        if ln.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre>{html.escape(chr(10).join(buf))}</pre>")
            continue
        if not ln.strip():
            i += 1
            continue
        buf = [ln]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||>|!\[|\s*(-|\d+\.)\s|<div|```)", lines[i]):
            buf.append(lines[i])
            i += 1
        out.append(f"<p>{inline(' '.join(x.strip() for x in buf))}</p>")
    return "\n".join(out), heads


CSS = """
@page { size: A5; margin: 16mm 13mm 16mm 13mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Inter, Arial, sans-serif; font-size: 10.3pt; line-height: 1.5; color: #1f2430; }
h1 { font-size: 20pt; color: #4c1d95; page-break-before: always; margin: 0 0 10pt; padding-top: 4pt; border-bottom: 2px solid #ddd6fe; }
h2 { font-size: 13pt; color: #5b21b6; margin: 14pt 0 6pt; page-break-after: avoid; }
h3 { font-size: 11pt; color: #312e81; margin: 10pt 0 4pt; page-break-after: avoid; }
p { margin: 0 0 6pt; text-align: left; }
table { width: 100%; border-collapse: collapse; margin: 6pt 0 10pt; font-size: 8.4pt; page-break-inside: auto; }
th, td { border: 1px solid #ddd6fe; padding: 3pt 4pt; vertical-align: top; word-break: break-word; }
th { background: #f3f0ff; color: #3b0764; }
tr { page-break-inside: avoid; }
code { font-family: Consolas, monospace; font-size: 8.6pt; background: #f4f4f7; padding: 0 2px; border-radius: 2px; word-break: break-all; }
pre { font-size: 8pt; background: #f4f4f7; padding: 6pt; white-space: pre-wrap; }
blockquote { margin: 8pt 0; padding: 7pt 9pt; background: #f5f3ff; border-left: 4px solid #7c3aed; font-size: 9.6pt; page-break-inside: avoid; }
figure { margin: 8pt 0; text-align: center; page-break-inside: avoid; }
figure img { max-width: 100%; max-height: 150mm; border: 1px solid #e5e7eb; }
figcaption { font-size: 8pt; color: #5b6170; margin-top: 2pt; }
.pair { display: flex; gap: 6pt; page-break-inside: avoid; }
.pair figure { flex: 1; } .pair figure img { max-height: 140mm; }
ul, ol { margin: 0 0 6pt 14pt; padding: 0; } li { margin: 0 0 2pt; }
.cover { page-break-after: always; height: 178mm; display: flex; flex-direction: column; justify-content: center; align-items: center;
  background: linear-gradient(160deg, #2e1065, #6d28d9 60%, #a78bfa); color: #fff; text-align: center; border-radius: 6pt; }
.cover h1.ct { font-size: 40pt; letter-spacing: 6pt; color: #fff; border: 0; page-break-before: avoid; margin: 0; }
.cover .sub { font-size: 12pt; opacity: .92; margin-top: 8pt; } .cover .co { font-size: 10pt; margin-top: 40pt; letter-spacing: 2pt; }
.coverimg { page-break-after: always; text-align: center; } .coverimg img { max-width: 100%; max-height: 178mm; }
.toc h1 { page-break-before: always; } .toc a { color: #1f2430; text-decoration: none; display: flex; justify-content: space-between; border-bottom: 1px dotted #c4b5fd; padding: 2pt 0; font-size: 9.6pt; }
.toc .pg { color: #6d28d9; }
.meta { font-size: 8.6pt; color: #5b6170; }
"""

ORDER = ["01_shuruaat.md", "02_safar_timeline.md", "03_sindhu_kya_hai.md", "03b_languages.md", "04_alerts_app.md", "05_backtest_backup_cloud.md",
         "06_dashboard_demo.md", "07_edge_forward.md", "08_gates_lab.md", "09_main_mobile_controls.md", "10_performance_features.md",
         "11_risk_reliability.md", "12_school_strategies.md", "13_telegram_whatif_wallets.md", "14_naakamiyan.md", "15_sach_nateeje.md",
         "16_prompts_ka_safar.md", "17_owner_guide.md", "17b_research_agla_daur.md", "17c_chart_lab.md", "17d_telegram_folder_map.md", "18_roadmap.md", "19_glossary.md",
         "20_branding_logo.md", "21_demo_site.md", "22_home_explainer_lab.md", "23_research_batch_p9.md", "24_video_system.md"]


def build_html(pages=None):
    vals = placeholders()
    apps = [("A", appendix_strategies()), ("B", appendix_diagrams_dark()), ("C", appendix_gallery()), ("D", appendix_docs()),
            ("E", appendix_routes()), ("F", appendix_ggm(vals))]
    os.makedirs(BUILD, exist_ok=True)
    for k, md in apps:
        open(os.path.join(BOOK, f"9{k}_appendix_{k.lower()}.md"), "w", encoding="utf-8", newline="\n").write(md)
    body, toc = [], []
    n = 0
    for f in ORDER:
        p = os.path.join(BOOK, f)
        if not os.path.exists(p):
            continue
        n += 1
        h, heads = md_to_html(open(p, encoding="utf-8").read(), n, [0, 0])
        body.append(h)
        toc.append((f"ch{n}", f"{n}. {heads[0][1] if heads else f}"))
    for k, md in apps:
        h, heads = md_to_html(md, k, [0, 0])
        body.append(h)
        toc.append((f"ch{k}", heads[0][1] if heads else k))
    for k, v in vals.items():
        body = [b.replace("{{" + k + "}}", html.escape(v)) for b in body]
    cover = (f'<div class="coverimg"><img src="{_img_src(COVER)}"></div>' if os.path.exists(COVER) else
             '<div class="cover"><h1 class="ct">SINDHU</h1><div class="sub">The SINDHU Book - Edition 1</div>'
             '<div class="sub">From idea to research lab</div><div class="co">SINDHU Intelligent Systems</div></div>')
    gen = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    toc_html = ('<div class="toc"><h1 id="toc">Fehrist (Table of contents)</h1>' +
                "".join(f'<a href="#{a}"><span>{html.escape(t)}</span><span class="pg">{(pages or {}).get(a, "")}</span></a>' for a, t in toc) +
                f'<p class="meta" style="margin-top:10pt">Bana: {gen}. Paper trading only; koi investment salah nahi. Secrets: sirf variable names.</p></div>')
    doc = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>SINDHU Book</title><style>{CSS}</style></head><body>{cover}{toc_html}{"".join(body)}</body></html>'
    hp = os.path.join(BUILD, "book.html")
    open(hp, "w", encoding="utf-8").write(doc)
    return hp, toc


def render(hp, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto("file:///" + hp.replace("\\", "/"), wait_until="load", timeout=300000)
        pg.wait_for_timeout(1500)
        broken = pg.evaluate("Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src).slice(0, 20)")
        n_img = pg.evaluate("document.images.length")
        kw = dict(path=out, format="A5", print_background=True, display_header_footer=True,
                  header_template="<span></span>",
                  footer_template='<div style="font-size:7pt;width:100%;text-align:center;color:#6b7280;font-family:Arial">SINDHU &middot; <span class="pageNumber"></span></div>',
                  margin={"top": "14mm", "bottom": "16mm", "left": "12mm", "right": "12mm"})
        try:
            pg.pdf(outline=True, tagged=True, **kw)
        except TypeError:
            pg.pdf(**kw)
        b.close()
    return n_img, broken


def page_map(pdf, toc):
    from pypdf import PdfReader
    r = PdfReader(pdf)
    texts = [(pg.extract_text() or "") for pg in r.pages]
    out, start = {}, 2
    for a, t in toc:
        probe = re.sub(r"\s+", " ", t)[:28]
        for i in range(start, len(texts)):
            if probe in re.sub(r"\s+", " ", texts[i]):
                out[a] = i + 1
                start = i
                break
    return out, len(texts)


def add_outline(pdf, toc, pages):
    from pypdf import PdfReader, PdfWriter
    r = PdfReader(pdf)
    if r.outline:
        return False
    w = PdfWriter(clone_from=r)
    for a, t in toc:
        if a in pages:
            w.add_outline_item(t, pages[a] - 1)
    w.write(pdf)
    return True


def qa(pdf):
    from pypdf import PdfReader
    r = PdfReader(pdf)
    n = len(r.pages)
    links = 0
    for pg in r.pages[:6]:
        for an in (pg.get("/Annots") or []):
            o = an.get_object()
            if o.get("/Subtype") == "/Link":
                links += 1
    text = "\n".join((pg.extract_text() or "") for pg in r.pages)
    hits = []
    for rx, name in SECRET_PATTERNS:
        for m in re.finditer(rx, text):
            hits.append((name, m.group(0)[:16] + "..."))
    cover = (r.pages[0].extract_text() or "")
    hing = [w for w in re.findall(r"[a-zA-Z]+", cover.lower()) if w in {"hai", "ka", "ki", "aur", "mein", "safar", "kitab", "nahi"}]
    return {"pages": n, "toc_links_first_pages": links, "secret_hits": hits[:20], "cover_text": cover.strip()[:120], "cover_hinglish_words": hing,
            "outline_items": len(r.outline or [])}


def main():
    write_diagrams()
    hp, toc = build_html()
    tmp = os.path.join(BUILD, "pass1.pdf")
    render(hp, tmp)
    pages, _ = page_map(tmp, toc)
    hp, toc = build_html(pages)
    os.makedirs(OUT_DIR, exist_ok=True)
    n_img, broken = render(hp, OUT_PDF)
    pages2, total = page_map(OUT_PDF, toc)
    added = add_outline(OUT_PDF, toc, pages2)
    shutil.copyfile(OUT_PDF, os.path.join(BOOK, "SINDHU_Book_v1.pdf"))
    res = qa(OUT_PDF)
    res.update({"images": n_img, "broken_images": broken, "toc_entries": len(toc), "toc_found": len(pages2), "outline_added_by_pypdf": added,
                "cover_image_found": os.path.exists(COVER), "pdf": OUT_PDF})
    json.dump(res, open(os.path.join(BUILD, "qa.json"), "w", encoding="utf-8"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))
    return res


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
