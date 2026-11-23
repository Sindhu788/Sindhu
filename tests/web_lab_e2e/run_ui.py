"""Web LAB wallets: Playwright UI walk-through (desktop 1280 + mobile 360). PAPER ONLY.

  python tests/web_lab_e2e/run_ui.py <base_url> <out_dir>
  Credentials come ONLY from the environment: LAB_E2E_USER / LAB_E2E_PASS (a local dev test owner, or the owner running it themselves).

Steps per viewport: login -> Wallets (three groups, LAB-1..5 member counts, total) -> bad name shows an inline error and sends NO request ->
valid create -> success message + new card -> research group detail (members, why-not, trades, charts) -> pause + resume one strategy ->
custom detail -> archive the test wallet (soft). Fails (exit 1) on any console error, page error or failed check. Screenshots go to out_dir."""
import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
USER, PW = os.environ["LAB_E2E_USER"], os.environ["LAB_E2E_PASS"]
EXPECT = json.loads(os.environ.get("LAB_E2E_EXPECT_MEMBERS", "null") or "null")      # e.g. [2, 9, 14, 13, 3] on the live system
os.makedirs(OUT, exist_ok=True)
fails = []


def ok(cond, what):
    print(("PASS " if cond else "FAIL ") + what)
    if not cond:
        fails.append(what)


def until(pg, js, timeout=30):
    end = time.time() + timeout
    while time.time() < end:
        if pg.evaluate(js):
            return True
        pg.wait_for_timeout(250)
    return False


with sync_playwright() as p:
    b = p.chromium.launch()
    for label, vp, mobile in (("desktop", {"width": 1280, "height": 900}, False), ("mobile", {"width": 360, "height": 780}, True)):
        ctx = b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile)
        pg = ctx.new_page()
        errs, posts = [], []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
        pg.on("request", lambda r: posts.append(r.url) if r.method == "POST" and "/api/v5/lab" in r.url else None)
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, f"{label}_{n}.png"), full_page=True)  # noqa: E731
        pg.goto(BASE + "/login")
        if pg.locator("#sxOpen").is_visible():
            pg.click("#sxOpen")
        pg.fill("#sxUser", USER)
        pg.fill("#sxPass", PW)
        pg.click("#sxSubmit")
        pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
        pg.goto(BASE + "/#/wallets")
        pg.wait_for_selector("#lwCreate", timeout=90000)
        ok(until(pg, "document.querySelectorAll('#lwAuto .lw-card').length === 5"), f"{label}: 5 research group cards")
        txt = pg.inner_text("#lwAuto")
        for i in range(1, 6):
            ok(f"LAB-{i}" in txt, f"{label}: LAB-{i} visible")
        members = pg.evaluate("Array.from(document.querySelectorAll('#lwAuto .lw-card')).map(c => parseInt((c.innerText.match(/(\\d+) strategies/) || [0, -1])[1]))")
        if EXPECT:
            ok(members == EXPECT, f"{label}: member counts {members} == {EXPECT}")
        total = pg.inner_text("#lwTotal")
        n_custom = pg.locator("#lwCustom .lw-card").count()
        ok(f"Kul wallets: {1 + 5 + n_custom}" in total, f"{label}: total counter '{total.splitlines()[0]}'")
        ok("Ye design hai, bug nahi" in pg.inner_text("body") or "NO_ELIGIBLE" not in pg.inner_text(".lw-main"), f"{label}: MAIN explainer when NO_ELIGIBLE_STRATEGY")
        ok("LAB = experiment" in pg.inner_text("#lwForm"), f"{label}: form warning visible")
        shot("01_wallets")
        # bad input: inline error, no request
        name = f"e2e-{label}-{int(time.time()) % 100000}"
        pg.fill("#lwName", "has space")
        n0 = len(posts)
        pg.click("#lwCreate")
        ok(pg.locator("#lwNameErr").inner_text().strip() != "" and len(posts) == n0, f"{label}: bad name -> inline error, no POST")
        ok(pg.locator("#lwFormErr").is_visible(), f"{label}: error box visible")
        shot("02_name_error")
        pg.fill("#lwName", name)
        pg.click("#lwCreate")
        ok(len(posts) == n0 and "strategy" in pg.locator("[data-err=strategies]").inner_text().lower(), f"{label}: no strategy -> inline error, no POST")
        pg.fill("#lwSearch", "")
        boxes = pg.locator(".lw-opt input")
        if mobile:
            boxes.nth(0).tap()
            boxes.nth(1).tap()
        else:
            boxes.nth(0).check()
            boxes.nth(1).check()
        ok(pg.inner_text("#lwCount").startswith("2"), f"{label}: picker counts 2 chosen ({'tap' if mobile else 'click'})")
        pg.fill("#lwSearch", "zzzz-no-match")
        ok(pg.locator(".lw-opt:visible").count() == 0, f"{label}: search filters the list")
        pg.fill("#lwSearch", "")
        pg.fill("#lwBal", "150")
        pg.click("#lwCreate")
        pg.wait_for_selector(".modal", timeout=10000)
        shot("03_confirm")
        pg.locator(".modal .btn.primary").click()
        ok(until(pg, "!!document.getElementById('lwFlash')", 60), f"{label}: success message")
        ok(name in pg.inner_text("#lwCustom"), f"{label}: new card appears")
        shot("04_created")
        # research group detail
        pg.goto(BASE + "/#/labwallet?id=LAB-2")
        pg.wait_for_selector("#lwMem", timeout=60000)
        until(pg, "!!document.querySelector('#lwTr table, #lwTr p')", 30)
        body = pg.inner_text("body")
        for t in ("Strategies (members)", "Khule trades", "Band trades", "Trade kyun nahi liya", "Equity curve", "Drawdown", "LAB = experiment", "Fee drag"):
            ok(t in body, f"{label}: detail shows '{t}'")
        shot("05_lab2_detail")
        btn = pg.locator("[data-sp][data-to=pause]").first
        if btn.count():
            sid = btn.get_attribute("data-sp")
            btn.click()
            pg.wait_for_selector(".modal", timeout=10000)
            pg.locator(".modal .m-f .btn").last.click()
            ok(until(pg, f"!!document.querySelector('[data-sp=\"{sid}\"][data-to=resume]')", 60), f"{label}: strategy paused")
            shot("06_strategy_paused")
            pg.locator(f'[data-sp="{sid}"][data-to=resume]').click()
            pg.wait_for_selector(".modal", timeout=10000)
            pg.locator(".modal .m-f .btn").last.click()
            ok(until(pg, f"!!document.querySelector('[data-sp=\"{sid}\"][data-to=pause]')", 60), f"{label}: strategy resumed")
        else:
            ok(False, f"{label}: an active strategy to pause in LAB-2")
        th = pg.locator("#lwTr th[data-sort=pnl]")
        if th.count():
            th.click()
            ok(until(pg, "!!document.querySelector('#lwTr th[data-sort=pnl][aria-sort=descending]')", 20), f"{label}: trades sortable")
        # custom detail + archive (soft)
        pg.goto(BASE + "/#/wallets")
        pg.wait_for_selector("#lwCustom", timeout=60000)
        pg.locator("#lwCustom .lw-card", has_text=name).click()
        pg.wait_for_selector("#lwArch", timeout=60000)
        shot("07_custom_detail")
        pg.click("#lwArch")
        pg.wait_for_selector(".modal", timeout=10000)
        pg.locator(".modal .m-f .btn").last.click()
        ok(until(pg, "location.hash.indexOf('wallets') >= 0 && !!document.getElementById('lwCustom')", 60), f"{label}: archived -> back to wallets")
        until(pg, f"document.getElementById('lwCustom') && document.getElementById('lwCustom').innerText.indexOf('{name}') < 0", 30)
        ok(name not in pg.inner_text("#lwCustom"), f"{label}: archived wallet hidden")
        shot("08_after_archive")
        ok(not errs, f"{label}: no console errors {errs[:3]}")
        ctx.close()
    b.close()
print("RESULT", "FAIL" if fails else "PASS", len(fails))
sys.exit(1 if fails else 0)
