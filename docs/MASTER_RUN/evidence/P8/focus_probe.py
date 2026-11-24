import os
from playwright.sync_api import sync_playwright
BASE = "http://localhost:8431"
lines = open(os.environ["DEV_OWNER_FILE"], encoding="utf-8").read().split()
U, PW = lines[0], lines[1]
JS = """() => { const e = document.activeElement; if (!e || e === document.body) return null; const s = getComputedStyle(e);
  return { tag: e.tagName, id: e.id, cls: String(e.className).slice(0,60), txt: (e.textContent||'').trim().slice(0,30), href: e.getAttribute('href'),
           ol: s.outlineStyle + ' ' + s.outlineWidth, bs: s.boxShadow.slice(0,40) } }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login")
    if pg.locator("#sxOpen").is_visible():
        pg.click("#sxOpen")
    pg.fill("#sxUser", U); pg.fill("#sxPass", PW); pg.click("#sxSubmit")
    pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
    for name in ("school_exams", "school_teacher", "school"):
        pg.goto(BASE + "/#/" + name)
        pg.wait_for_timeout(2500)
        pg.evaluate("document.activeElement && document.activeElement.blur()")
        print("==", name)
        for i in range(8):
            pg.keyboard.press("Tab")
            print(i, pg.evaluate(JS))
    b.close()
