"""MAIN vs DEMO parity: every page at 1280 and 360 px, dark and light, side by side.

Both servers run LOCALLY on empty data: MAIN = scripts/dev_local_server.py (local test owner account, no production), DEMO = scripts/demo/run_local.py.
Only difference allowed: the demo banner, the "no data" note, disabled write buttons. Text is compared after removing those.

    python scripts/demo/parity_pass.py --main http://127.0.0.1:8431 --main-cred <dev_owner.txt> --demo http://127.0.0.1:8771 --demo-pw <pw file> --out <folder>

Passwords are read from the two files and never printed."""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

A = dict(zip(sys.argv[1::2], sys.argv[2::2]))
MAIN, DEMO = A["--main"].rstrip("/"), A["--demo"].rstrip("/")
OUT = Path(A["--out"])
mu, mp = Path(A["--main-cred"]).read_text().split()[:2]
dp = dict(l.split("=", 1) for l in Path(A["--demo-pw"]).read_text().split() if "=" in l)["guest1"]
ROOT = Path(__file__).resolve().parents[2]
shell = (ROOT / "sindhu_web/static/js/v2/shell.js").read_text(encoding="utf-8")
IDS = sorted(set(re.findall(r'\{ id: "([a-z_\-]+)", label', shell)))
PAGES = IDS + ["legacy"]
NOISE = ["DEMO - sirf dekhne ke liye, real data/real paisa nahi", "Demo - yahan data nahi dikhta"]
OUT.mkdir(parents=True, exist_ok=True)


def login(page, base, user, pw):
    page.goto(base + "/login")
    page.wait_for_timeout(600)
    page.click("#sxOpen")
    page.fill("#sxUser", user)
    page.fill("#sxPass", pw)
    page.click("#sxSubmit")
    page.wait_for_url(base + "/", timeout=20000)
    page.wait_for_timeout(1200)


def grab(page, base, pid, theme, shot):
    page.goto(base + ("/legacy" if pid == "legacy" else f"/#/{pid}"))
    page.wait_for_timeout(1400)
    page.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
    page.wait_for_timeout(300)
    txt = page.inner_text("body")
    for n in NOISE:
        txt = txt.replace(n, "")
    txt = re.sub(r"\d{1,2}:\d{2}(:\d{2})?\s*(AM|PM)?\s*\w{0,4}", "<time>", txt)           # the clock
    txt = re.sub(r"\s+", " ", txt).strip()
    page.screenshot(path=str(shot))
    return txt


def side(a, b, out):
    ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    h = max(ia.height, ib.height)
    im = Image.new("RGB", (ia.width + ib.width + 12, h + 22), (60, 60, 60))
    im.paste(ia, (0, 22)); im.paste(ib, (ia.width + 12, 22))
    d = ImageDraw.Draw(im); d.text((6, 4), "MAIN (local, empty)", fill=(255, 255, 255)); d.text((ia.width + 18, 4), "DEMO", fill=(255, 255, 255))
    im.save(out, optimize=True)


def sheet(paths, out, cols=3, w=520):
    ims = []
    for p in paths:
        im = Image.open(p).convert("RGB"); r = w / im.width
        ims.append(im.resize((w, int(im.height * r))))
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
    H = sum(max(i.height for i in r) + 4 for r in rows)
    sh = Image.new("RGB", (cols * (w + 4), H), (40, 40, 40)); y = 0
    for r in rows:
        for k, i in enumerate(r):
            sh.paste(i, (k * (w + 4), y))
        y += max(i.height for i in r) + 4
    sh.save(out, optimize=True)


report = {"diff_pages": {}, "same_pages": 0, "errors": {}, "external_demo": []}
with sync_playwright() as p:
    b = p.chromium.launch()
    for label, vp in (("1280", {"width": 1280, "height": 800}), ("360", {"width": 360, "height": 740})):
        ctxm, ctxd = b.new_context(viewport=vp), b.new_context(viewport=vp)
        pm, pd = ctxm.new_page(), ctxd.new_page()
        pd.on("request", lambda r: report["external_demo"].append(r.url[:100]) if not r.url.startswith((DEMO, "data:", "blob:")) else None)
        login(pm, MAIN, mu, mp); login(pd, DEMO, "guest1", dp)
        for theme in ("dark", "light"):
            made = []
            for pid in PAGES:
                key = f"{label}/{theme}/{pid}"
                try:
                    sm, sd = OUT / f"{label}_{theme}_{pid}_main.png", OUT / f"{label}_{theme}_{pid}_demo.png"
                    tm, td = grab(pm, MAIN, pid, theme, sm), grab(pd, DEMO, pid, theme, sd)
                    side(sm, sd, OUT / f"{label}_{theme}_{pid}_side.png"); made.append(OUT / f"{label}_{theme}_{pid}_side.png")
                    sm.unlink(); sd.unlink()
                    if tm == td:
                        report["same_pages"] += 1
                    else:
                        import difflib
                        wm, wd = tm.split(" "), td.split(" ")
                        d = [x for x in difflib.unified_diff(wm, wd, lineterm="", n=0) if x[:1] in "+-" and x[:3] not in ("+++", "---")]
                        report["diff_pages"][key] = {"main_chars": len(tm), "demo_chars": len(td), "diff_words": " ".join(d)[:400]}
                except Exception as e:                 # noqa: BLE001
                    report["errors"][key] = type(e).__name__ + ": " + str(e)[:120]
            for i in range(0, len(made), 6):
                sheet(made[i:i + 6], OUT / f"contact_{label}_{theme}_{i // 6 + 1}.png", cols=2, w=700 if label == "1280" else 360)
        ctxm.close(); ctxd.close()
    b.close()
report["external_demo"] = sorted(set(report["external_demo"]))
(OUT / "parity_report.json").write_text(json.dumps(report, indent=1))
print("same text:", report["same_pages"], "| differing:", len(report["diff_pages"]), "| errors:", len(report["errors"]), "| external demo requests:", len(report["external_demo"]))
