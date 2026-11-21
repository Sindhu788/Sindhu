"""NX N6 QA: Chart Lab at 1280 and 360 px, dark and light, against a LOCAL dev server. Checks: page renders, SHADOW banner, no horizontal scroll at 360,
chart canvas present, checklist rendered, no page errors. Saves screenshots.
  python scripts/pc/chartlab_qa.py <base_url> <out_dir>      env: LAB_E2E_USER / LAB_E2E_PASS (local dev test owner only)"""
import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
os.makedirs(OUT, exist_ok=True)
res = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for vlabel, vp, mob in (("1280", {"width": 1280, "height": 900}, False), ("360", {"width": 360, "height": 780}, True)):
        for scheme in ("dark", "light"):
            ctx = b.new_context(viewport=vp, is_mobile=mob, has_touch=mob, color_scheme=scheme)
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            pg.goto(BASE + "/login")
            if pg.locator("#sxOpen").is_visible():
                pg.click("#sxOpen")
            pg.fill("#sxUser", os.environ["LAB_E2E_USER"])
            pg.fill("#sxPass", os.environ["LAB_E2E_PASS"])
            pg.click("#sxSubmit")
            pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
            pg.evaluate(f"localStorage.setItem('sindhu_theme','{scheme}')")
            pg.goto(BASE + "/#/chartlab")
            pg.reload()
            end = time.time() + 60
            while time.time() < end and not pg.locator("#clRoot").count():
                pg.wait_for_timeout(300)
            end = time.time() + 45                                       # chart data or an honest "no data" message
            while time.time() < end and pg.locator("#clState").is_visible() and "load ho raha" in pg.locator("#clState").inner_text():
                pg.wait_for_timeout(500)
            pg.wait_for_timeout(1500)
            info = pg.evaluate("""() => ({
              banner: (document.querySelector('.cl-banner')||{}).innerText || null,
              canvas: !!document.querySelector('#clChart canvas'),
              state: (document.getElementById('clState')||{}).innerText || '',
              checklist: document.querySelectorAll('#clCheck li').length,
              verdict: (document.getElementById('clVerdict')||{}).innerText || '',
              hscroll: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
              chartW: (document.getElementById('clWrap')||{clientWidth:0}).clientWidth,
              theme: document.documentElement.getAttribute('data-theme')})""")
            pg.screenshot(path=os.path.join(OUT, f"chartlab_{vlabel}_{scheme}.png"), full_page=False)
            info.update(viewport=vlabel, scheme=scheme, page_errors=errs[:3])
            res.append(info)
            print(json.dumps(info, ensure_ascii=False), flush=True)
            ctx.close()
    b.close()
