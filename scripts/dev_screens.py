"""Screenshots of the LOCAL dev server (scripts/dev_local_server.py) into docs/design/. Usage: python scripts/dev_screens.py <tag> [page ...]
Pages: login, or an app hash such as home, settings. Signs in with the local test owner only."""
import os
import sys
import tempfile

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("SHOT_OUT") or os.path.join(ROOT, "docs", "design")
BASE = "http://127.0.0.1:" + os.environ.get("PORT", "8431")
user, pw = open(os.path.join(os.environ.get("SINDHU_DEV_DATA") or os.path.join(tempfile.gettempdir(), "sindhu_p3_dev"), "dev_owner.txt")).read().split()[:2]
tag, pages = sys.argv[1], sys.argv[2:] or ["login"]
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
    for name, vp in (("desktop", {"width": 1440, "height": 900}), ("mobile", {"width": 390, "height": 844})):
        ctx = b.new_context(viewport=vp, device_scale_factor=1, bypass_csp=True, reduced_motion="reduce")
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto(BASE + "/login")
        pg.wait_for_timeout(2500)
        if "login" in pages:
            pg.screenshot(path=os.path.join(OUT, f"login_{name}.png" if tag == "final" else f"login_{name}_{tag}.png"))
            pg.click("#sxOpen"); pg.wait_for_timeout(900)
            pg.screenshot(path=os.path.join(OUT, f"login_panel_{name}.png"))
        rest = [x for x in pages if x != "login"]
        if rest:
            if not pg.is_visible("#sxUser"):
                pg.click("#sxOpen"); pg.wait_for_timeout(600)
            pg.fill("#sxUser", user); pg.fill("#sxPass", pw); pg.click("#sxSubmit")
            pg.wait_for_timeout(4000)
            for h in rest:
                pg.goto(BASE + "/#/" + ("" if h == "home" else h), wait_until="commit"); pg.wait_for_timeout(5000)
                pg.screenshot(path=os.path.join(OUT, f"{h}_{name}_{tag}.png"), full_page=(name == "mobile"))
                sw = pg.evaluate("document.documentElement.scrollWidth")
                print(h, name, "scrollWidth", sw, "viewport", vp["width"])
        print(name, "console errors:", errs[:5])
        ctx.close()
    b.close()
