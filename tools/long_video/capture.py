"""Part B capture: 1920x1080 viewport screenshots of the DEMO UI (isolated local dev server with demo data only; never production).

    python tools/long_video/capture.py <base_url> <out_dir> <cookie_file>
cookie_file holds one line "<cookie_name> <value>" for the isolated dev server's throw-away owner session (never a real session). Refuses non-local base URLs."""
import os
import sys
import time

PAGES = ["home", "mission", "chart", "edge", "strategies", "wallets", "rwallets", "labnofee", "limits", "school", "system", "reports"]


def main(base, out, cookie_file):
    if not base.startswith(("http://127.0.0.1", "http://localhost")):
        sys.exit("REFUSED: demo capture only from a local dev server")
    name, value = open(cookie_file).read().split()
    from playwright.sync_api import sync_playwright
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        ctx.add_cookies([{"name": name, "value": value, "url": base}])
        pg = ctx.new_page()
        for pid in PAGES:
            pg.goto(f"{base}/#/{pid}")
            pg.wait_for_timeout(6000)
            pg.evaluate("window.scrollTo(0,0)")
            pg.screenshot(path=os.path.join(out, f"{pid}.png"))
            print("captured", pid, flush=True)
        b.close()


if __name__ == "__main__":
    main(*sys.argv[1:4])
