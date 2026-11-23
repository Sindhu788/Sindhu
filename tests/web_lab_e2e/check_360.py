"""GGM W7: open every v2 page at 360 px (phone) and report horizontal overflow: the page must not scroll sideways (wide tables may scroll
inside their own .tbl-wrap box). python tests/web_lab_e2e/check_360.py <base_url> <out_dir>   (env LAB_E2E_USER / LAB_E2E_PASS)"""
import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
os.makedirs(OUT, exist_ok=True)
JS_IDS = "(S2.NAV || []).concat(S2.ADVANCED || []).map(x => x.id).concat(['more', 'labwallet?id=LAB-3', 'tradereplay'])"
JS_OVER = """() => {
  const W = document.documentElement.clientWidth, bad = [];
  document.querySelectorAll('#pageBody *').forEach(e => {
    const r = e.getBoundingClientRect();
    if (r.width === 0) return;
    let p = e.parentElement, inScroller = false;
    while (p && p.id !== 'pageBody') { const cs = getComputedStyle(p); if (cs.overflowX === 'auto' || cs.overflowX === 'scroll') { inScroller = true; break; } p = p.parentElement; }
    if (!inScroller && r.right > W + 1) bad.push((e.id ? '#' + e.id : e.tagName.toLowerCase() + '.' + String(e.className).split(' ')[0]) + ' ' + Math.round(r.right));
  });
  return { page: document.documentElement.scrollWidth, view: W, bad: bad.slice(0, 8) };
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 360, "height": 780}, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.goto(BASE + "/login")
    if pg.locator("#sxOpen").is_visible():
        pg.click("#sxOpen")
    pg.fill("#sxUser", os.environ["LAB_E2E_USER"])
    pg.fill("#sxPass", os.environ["LAB_E2E_PASS"])
    pg.click("#sxSubmit")
    pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
    pg.goto(BASE + "/#/home")
    pg.wait_for_function("() => window.S2 && S2.NAV", timeout=60000)
    ids = pg.evaluate(JS_IDS)
    res = {}
    for pid in ids:
        pg.goto(BASE + "/#/" + pid)
        end = time.time() + 25
        while time.time() < end and pg.evaluate("!!document.querySelector('#pageBody [aria-busy=true]')"):
            pg.wait_for_timeout(300)
        pg.wait_for_timeout(1200)
        r = pg.evaluate(JS_OVER)
        res[pid] = r
        flag = "OK " if r["page"] <= r["view"] + 1 and not r["bad"] else "BAD"
        print(flag, pid, r["page"], r["view"], r["bad"][:4], flush=True)
        pg.screenshot(path=os.path.join(OUT, "360_" + pid.split("?")[0] + ".png"), full_page=False)
    json.dump(res, open(os.path.join(OUT, "check_360.json"), "w"), indent=1)
    b.close()
bad = [k for k, r in res.items() if r["page"] > r["view"] + 1 or r["bad"]]
print("RESULT", "PASS" if not bad else "FAIL", bad)
sys.exit(1 if bad else 0)
