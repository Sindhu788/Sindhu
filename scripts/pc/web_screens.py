"""NX N3.5: web screenshots (1280 and 360 px, dark) of key pages from a LOCAL dev server -> out_dir.
  python scripts/pc/web_screens.py <base_url> <out_dir>     env: LAB_E2E_USER / LAB_E2E_PASS (local dev test owner only)
The dev server has an isolated, mostly empty database, so pages show real layout with empty/sample states, not production data."""
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
PAGES = ["home", "wallets", "scorecard", "scoreboard", "prereg", "more", "tradereplay"]
os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for label, vp, mob in (("1280", {"width": 1280, "height": 900}, False), ("360", {"width": 360, "height": 780}, True)):
        ctx = b.new_context(viewport=vp, is_mobile=mob, has_touch=mob, color_scheme="dark")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
        pg.goto(BASE + "/login")
        if pg.locator("#sxOpen").is_visible():
            pg.click("#sxOpen")
        pg.fill("#sxUser", os.environ["LAB_E2E_USER"])
        pg.fill("#sxPass", os.environ["LAB_E2E_PASS"])
        pg.click("#sxSubmit")
        pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
        for pid in PAGES:
            pg.goto(BASE + "/#/" + pid)
            end = time.time() + 20
            while time.time() < end and pg.evaluate("!!document.querySelector('#pageBody [aria-busy=true]')"):
                pg.wait_for_timeout(300)
            pg.wait_for_timeout(1000)
            pg.screenshot(path=os.path.join(OUT, f"web_{label}_{pid}.png"))
            print("shot", label, pid, flush=True)
        print("page errors", label, errs[:3])
        ctx.close()
    b.close()
