"""WQ-3 sweep: every page of the web app at 1280 and 360 px, light and dark. PAPER ONLY, read-only (no button is clicked except navigation).

  python tests/web_lab_e2e/qa_sweep.py <base_url> <out_dir>
  Credentials ONLY from the environment (LAB_E2E_USER / LAB_E2E_PASS) or, for the local dev server, the file named in DEV_OWNER_FILE
  (scripts/dev_local_server.py writes a throw-away owner there). The password is never printed or written to the report.
Per page and mode it records: console errors, page errors, failed /api calls (>= 400), horizontal overflow, empty page, keyboard focus ring on
the first 8 Tab stops, and (once per page) internal links that do not match a page. Writes results.json, REPORT.md and screenshots of the
first two modes per page. Exit code 0 always (this is a report); the numbers are the result."""
import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
USER, PW = os.environ.get("LAB_E2E_USER"), os.environ.get("LAB_E2E_PASS")
if not USER and os.environ.get("DEV_OWNER_FILE"):
    lines = open(os.environ["DEV_OWNER_FILE"], encoding="utf-8").read().split()
    USER, PW = lines[0], lines[1]
if not (USER and PW):
    sys.exit("no credentials in the environment")
os.makedirs(OUT, exist_ok=True)
MODES = [("1280", {"width": 1280, "height": 900}, False, "light"), ("1280", {"width": 1280, "height": 900}, False, "dark"),
         ("360", {"width": 360, "height": 780}, True, "light"), ("360", {"width": 360, "height": 780}, True, "dark")]
FOCUS_JS = """() => { const out = []; for (let i = 0; i < 8; i++) { document.activeElement && document.activeElement !== document.body && out.push(1); } return out.length; }"""
RING_JS = """() => { const e = document.activeElement; if (!e || e === document.body) return null; const s = getComputedStyle(e);
  return { tag: e.tagName, ring: (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || (s.boxShadow && s.boxShadow !== 'none') }; }"""


def login(pg):
    pg.goto(BASE + "/login")
    if pg.locator("#sxOpen").is_visible():
        pg.click("#sxOpen")
    pg.fill("#sxUser", USER)
    pg.fill("#sxPass", PW)
    pg.click("#sxSubmit")
    pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)


results, started = [], time.time()
with sync_playwright() as p:
    b = p.chromium.launch()
    pages = None
    for label, vp, mobile, scheme in MODES:
        ctx = b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile, color_scheme=scheme)
        pg = ctx.new_page()
        errs, bad_api, cur = [], [], {"page": None}
        pg.on("console", lambda m: errs.append(m.text[:160]) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)[:160]))
        pg.on("response", lambda r: bad_api.append(f"{r.status} {r.url.split('?')[0].replace(BASE, '')}") if r.status >= 400 and "/api/" in r.url else None)
        login(pg)
        pg.goto(BASE + "/#/home")
        pg.wait_for_timeout(2500)
        if pages is None:
            pages = sorted(pg.evaluate("Object.keys((window.S2 && S2.pages) || {})"))
            print("pages:", len(pages))
        for name in pages:
            errs.clear()
            bad_api.clear()
            pg.goto(BASE + "/#/" + name)
            pg.wait_for_timeout(1800)
            try:
                pg.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass
            row = {"page": name, "viewport": label, "scheme": scheme,
                   "overflow_px": pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"),
                   "text_len": len((pg.inner_text("main") if pg.locator("main").count() else pg.inner_text("body")).strip()),
                   "errors": list(errs), "bad_api": list(dict.fromkeys(bad_api)), "login_redirect": "/login" in pg.url}
            rings = []
            pg.evaluate("document.activeElement && document.activeElement.blur()")
            for _ in range(8):
                pg.keyboard.press("Tab")
                r = pg.evaluate(RING_JS)
                if r:
                    rings.append(bool(r["ring"]))
            row["focus_stops"], row["focus_without_ring"] = len(rings), sum(1 for x in rings if not x)
            if label == "1280" and scheme == "light":
                row["bad_links"] = pg.evaluate("""(known) => Array.from(document.querySelectorAll('a[href^="#/"]')).map(a => a.getAttribute('href').slice(2).split('?')[0].split('/')[0])
                    .filter(k => k && !known.includes(k))""", pages)
            if scheme == "light":
                pg.screenshot(path=os.path.join(OUT, f"{name}_{label}.png"), full_page=False)
            results.append(row)
        ctx.close()
    b.close()

json.dump(results, open(os.path.join(OUT, "results.json"), "w", encoding="utf-8"), indent=1)
n = len(results)
with_err = [r for r in results if r["errors"]]
with_bad = [r for r in results if r["bad_api"]]
overflow = [r for r in results if r["overflow_px"] > 1]
empty = [r for r in results if r["text_len"] < 20]
noring = [r for r in results if r["focus_without_ring"]]
bad_links = sorted({k for r in results for k in r.get("bad_links", [])})
md = [f"# WQ-3 sweep ({time.strftime('%Y-%m-%d %H:%M')}) base {BASE.split('//')[-1]}", "",
      f"{len(pages)} pages x 4 modes (1280/360 x light/dark) = {n} loads in {int(time.time() - started)} s. Read-only; local dev server with a throw-away owner.", "",
      "| check | loads affected |", "|---|---|", f"| console or page errors | {len(with_err)} |", f"| failed /api calls (>= 400) | {len(with_bad)} |",
      f"| horizontal overflow > 1 px | {len(overflow)} |", f"| nearly empty page (< 20 chars) | {len(empty)} |",
      f"| a Tab stop without a visible focus ring | {len(noring)} |", f"| internal links to a page that does not exist | {len(bad_links)} ({', '.join(bad_links) or 'none'}) |", ""]
for title, rows, key in (("Console / page errors", with_err, "errors"), ("Failed API calls", with_bad, "bad_api"), ("Horizontal overflow", overflow, "overflow_px"),
                         ("Empty pages", empty, "text_len"), ("Focus without ring", noring, "focus_without_ring")):
    if rows:
        md += [f"## {title}", ""]
        seen = {}
        for r in rows:
            seen.setdefault(r["page"], []).append(f"{r['viewport']}/{r['scheme']}: {json.dumps(r[key])[:140]}")
        md += [f"- **{k}** {v[0]}" + (f" (+{len(v) - 1} more modes)" if len(v) > 1 else "") for k, v in sorted(seen.items())] + [""]
open(os.path.join(OUT, "REPORT.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md[:14]))
