"""GRAND2 M4: phone viewport smoke test. Opens every page headless and fails on horizontal page overflow.

Used by tests/test_viewport_smoke.py (360x740) and by hand for screenshots:
  python scripts/viewport_smoke.py http://127.0.0.1:8432 <session_token_file> --shots docs/design/mobile --width 390
Needs playwright and a local Chrome (skipped by the test when missing).
"""
import argparse
import sys

PAGES = ["home", "mission", "chart", "edge", "system", "settings", "more", "wallet", "trades", "strategies", "results", "whatif",
         "wallets", "limits", "school", "school_chart", "school_exams", "school_teacher", "school_cards", "school_mistakes",
         "backtests", "reports", "realmoney", "whynot", "coins", "aichart"]


def run(base, session_token, width=360, height=740, shots=None, pages=PAGES, wait_ms=1500):
    from playwright.sync_api import sync_playwright
    bad = []
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            b = p.chromium.launch(headless=True)
        ctx = b.new_context(viewport={"width": width, "height": height}, has_touch=True, is_mobile=width < 700)
        host = base.split("//", 1)[1].split("/")[0].split(":")[0]
        ctx.add_cookies([{"name": "sindhu_session", "value": session_token, "domain": host, "path": "/"}])
        page = ctx.new_page()
        page.goto(base + "/")
        page.wait_for_timeout(wait_ms)
        for pid in pages:
            page.evaluate("id => { location.hash = '#/' + id }", pid)
            page.wait_for_timeout(wait_ms)
            sw, cw = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
            if sw > cw + 1:
                bad.append((pid, sw, cw))
            if shots:
                import os
                os.makedirs(shots, exist_ok=True)
                page.screenshot(path=os.path.join(shots, f"{pid}_{width}.png"))
        b.close()
    return bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("base"); ap.add_argument("token_file")
    ap.add_argument("--width", type=int, default=390); ap.add_argument("--height", type=int, default=844)
    ap.add_argument("--shots", default=None)
    a = ap.parse_args()
    tok = open(a.token_file).read().strip()
    bad = run(a.base, tok, a.width, a.height, a.shots)
    print("OVERFLOW:", bad if bad else "none")
    sys.exit(1 if bad else 0)
