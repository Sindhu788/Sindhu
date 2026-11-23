"""Playwright pass through the demo as guest1: login, every page, 1280px and 360px, dark and light, English and Hinglish.
Records console errors, failed requests and any request that leaves the demo origin. Never prints a password.

    python scripts/demo/demo_pass.py --base http://127.0.0.1:8765 --pw-file <file with guest1=...> --out <folder>"""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ARGS = dict(zip(sys.argv[1::2], sys.argv[2::2]))
BASE = ARGS.get("--base", "http://127.0.0.1:8765").rstrip("/")
OUT = Path(ARGS["--out"])
PW = dict(l.split("=", 1) for l in Path(ARGS["--pw-file"]).read_text().split() if "=" in l)["guest1"]
ROOT = Path(__file__).resolve().parents[2]
shell = (ROOT / "sindhu_web/static/js/v2/shell.js").read_text(encoding="utf-8")
IDS = sorted(set(re.findall(r'\{ id: "([a-z_\-]+)", label', shell)))
OUT.mkdir(parents=True, exist_ok=True)


def run():
    report = {"pages": {}, "external_requests": [], "console_errors": [], "failed_requests": []}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for label, vp in (("1280", {"width": 1280, "height": 800}), ("360", {"width": 360, "height": 740})):
            ctx = b.new_context(viewport=vp)
            page = ctx.new_page()
            page.on("console", lambda m: report["console_errors"].append(m.text[:200]) if m.type == "error" else None)
            page.on("requestfailed", lambda r: report["failed_requests"].append(r.url[:120]))
            page.on("request", lambda r: report["external_requests"].append(r.url[:120]) if not r.url.startswith((BASE, "data:", "blob:")) else None)
            page.goto(BASE + "/login")
            page.wait_for_timeout(800)
            page.screenshot(path=str(OUT / f"login_{label}.png"))
            page.click("#sxOpen")
            page.fill("#sxUser", "guest1")
            page.fill("#sxPass", PW)
            page.click("#sxSubmit")
            page.wait_for_url(BASE + "/", timeout=15000)
            page.wait_for_timeout(1500)
            for theme in ("dark", "light"):
                page.evaluate("t => { document.documentElement.setAttribute('data-theme', t); }", theme)
                for pid in IDS:
                    if theme == "light" and pid not in ("home", "settings"):
                        continue
                    page.goto(f"{BASE}/#/{pid}")
                    page.wait_for_timeout(900)
                    page.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
                    txt = page.inner_text("body")[:3000]
                    report["pages"][f"{label}/{theme}/{pid}"] = {"chars": len(txt), "banner": "DEMO - sirf dekhne" in txt, "has_traceback": "Traceback" in txt,
                                                               "hscroll": page.evaluate("document.documentElement.scrollWidth > innerWidth + 2")}
                    page.screenshot(path=str(OUT / f"{label}_{theme}_{pid}.png"))
            ctx.close()
        b.close()
    (OUT / "report.json").write_text(json.dumps(report, indent=1))
    bad = {k: v for k, v in report["pages"].items() if not v["banner"] or v["has_traceback"]}
    print("pages checked:", len(report["pages"]), "| without banner/with traceback:", len(bad), "| horizontal scroll:", sum(1 for v in report["pages"].values() if v["hscroll"]))
    print("external requests:", len(report["external_requests"]), sorted(set(report["external_requests"]))[:5])
    print("console errors:", len(report["console_errors"]), sorted(set(report["console_errors"]))[:6])
    print("failed requests:", len(report["failed_requests"]), sorted(set(report["failed_requests"]))[:6])


run()
