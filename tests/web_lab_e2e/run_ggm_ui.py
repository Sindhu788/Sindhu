"""GGM web pages walk-through (Playwright): desktop 1280 + mobile 360, dark + light. PAPER ONLY.

  python tests/web_lab_e2e/run_ggm_ui.py <base_url> <out_dir>      credentials only from env LAB_E2E_USER / LAB_E2E_PASS
Visits Home (edge card + performance strip), scorecard, pre-registration (creates one test pre-registration only when LAB_E2E_PREREG=1),
scoreboard, leaderboard, heatmap, risk tools (computes), execution quality, trade replay, a LAB detail with benchmarks. Fails on console errors."""
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
USER, PW = os.environ["LAB_E2E_USER"], os.environ["LAB_E2E_PASS"]
os.makedirs(OUT, exist_ok=True)
fails = []


def ok(cond, what):
    print(("PASS " if cond else "FAIL ") + what)
    if not cond:
        fails.append(what)


def until(pg, js, timeout=40):
    end = time.time() + timeout
    while time.time() < end:
        if pg.evaluate(js):
            return True
        pg.wait_for_timeout(250)
    return False


PAGES = [("scorecard", "Pass: 0 / 45"), ("scoreboard", "Pass strategies"), ("leaderboard", "NOT a recommendation"), ("heatmap", "Har mahine"),
         ("execution", "Execution quality"), ("prereg", "Nayi pre-registration"), ("tools", "Position size calculator"), ("alerts", "Backup + restore drill")]

with sync_playwright() as p:
    b = p.chromium.launch()
    for label, vp, mobile, scheme in (("desktop-dark", {"width": 1280, "height": 900}, False, "dark"), ("mobile-light", {"width": 360, "height": 780}, True, "light")):
        ctx = b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile, color_scheme=scheme)
        pg = ctx.new_page()
        errs, bench = [], []
        pg.on("response", lambda r: bench.append(r.status) if "/api/v6/ggm/benchmarks" in r.url else None)
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, f"{label}_{n}.png"), full_page=True)  # noqa: E731
        pg.goto(BASE + "/login")
        if pg.locator("#sxOpen").is_visible():
            pg.click("#sxOpen")
        pg.fill("#sxUser", USER)
        pg.fill("#sxPass", PW)
        pg.click("#sxSubmit")
        pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
        pg.goto(BASE + "/#/home")
        ok(until(pg, "!!document.querySelector('#ggmEdge .ggm-edge-b')", 60), f"{label}: edge card")
        ok("Pass strategies" in pg.inner_text("#ggmEdge") and "/45" in pg.inner_text("#ggmEdge"), f"{label}: edge card text")
        ok(until(pg, "!!document.querySelector('#ggmPerf .ggm-row')", 60), f"{label}: performance strip")
        t = pg.inner_text("#ggmPerf")
        ok("MAIN" in t and "LAB" in t and "Forward test" in t, f"{label}: three separate rows")
        pg.locator("#ggmPerf [data-pp=today]").click()
        ok(until(pg, "!!document.querySelector('#ggmPerf [data-pp=today][aria-pressed=true]')", 10), f"{label}: period switch")
        shot("01_home")
        for i, (pid, txt) in enumerate(PAGES, 2):
            pg.goto(BASE + "/#/" + pid)
            ok(until(pg, f"document.getElementById('pageBody') && document.getElementById('pageBody').innerText.indexOf({txt!r}) >= 0", 60), f"{label}: {pid} shows {txt!r}")
            if pid == "tools":
                pg.click("#psGo")
                ok(until(pg, "document.getElementById('psOut').innerText.indexOf('coins') >= 0", 20), f"{label}: position size computed")
                pg.click("#rrGo")
                ok(until(pg, "document.getElementById('rrOut').innerText.indexOf('raaston') >= 0", 60), f"{label}: risk of ruin computed")
            if pid == "prereg" and os.environ.get("LAB_E2E_PREREG") == "1" and label.startswith("desktop"):
                pg.fill("#pr_title", "E2E test pre-registration")
                pg.fill("#pr_hypothesis", "Test only: checks that the form saves an immutable record.")
                pg.fill("#pr_rules", "Test only: no data run will ever use this record.")
                pg.click("#prSave")
                pg.wait_for_selector(".modal", timeout=10000)
                pg.locator(".modal .btn.primary").click()
                ok(until(pg, "document.getElementById('pageBody').innerText.indexOf('E2E test pre-registration') >= 0", 30), f"{label}: prereg saved")
            shot(f"{i:02d}_{pid}")
        pg.goto(BASE + "/#/labwallet?id=LAB-3")
        ok(until(pg, "!!document.querySelector('#lwEq svg')", 60), f"{label}: LAB equity chart")
        until(pg, "false", 4)
        ok(bench and bench[-1] == 200, f"{label}: BTC benchmark API answered {bench[-1:]} (lines show when the curve spans >= 2 days)")
        rp = pg.locator("#lwTr a[href*=tradereplay]").first
        if rp.count():
            rp.click()
            ok(until(pg, "document.getElementById('pageBody').innerText.indexOf('Kyun band') >= 0", 40), f"{label}: trade replay")
            shot("10_replay")
        ok(not errs, f"{label}: no console errors {errs[:3]}")
        ctx.close()
    b.close()
print("RESULT", "FAIL" if fails else "PASS", len(fails))
sys.exit(1 if fails else 0)
