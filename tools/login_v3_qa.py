"""Task Login V3 STEP 5: visual + behaviour QA of the sign-in page on the ISOLATED local QA server (Playwright Chromium, headless).

For 1440x900 and 390x844 it takes screenshots of: intro (2 moments), ready state, sign-in card. It also records:
frame rate during the intro, console errors, horizontal scroll, intro shown only once per browser session, reduced motion
(no intro, still core), and a keyboard-only sign-in with the throwaway QA account (credentials are read from the QA data dir and
never printed). Output: <out>/*.png and <out>/qa.json.

Usage (stable venv): set SINDHU_QA_DATA_DIR=D:/sindhu_runtime/smoke_data_f2
                     python tools/login_v3_qa.py --base http://127.0.0.1:8422 --out docs/ui/v3"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FPS = r"""async () => { const ts = []; await new Promise(r => { const t0 = performance.now();
  const f = t => { ts.push(t); if (t - t0 < 2000) requestAnimationFrame(f); else r(); }; requestAnimationFrame(f); });
  const d = ts.slice(1).map((t, i) => t - ts[i]); const avg = d.reduce((a, b) => a + b, 0) / d.length;
  return { fps: Math.round(1000 / avg), worst_ms: Math.round(Math.max(...d)) }; }"""
HSCROLL = "() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1"


def creds():
    from dashboard_baseline import CRED
    with open(CRED, encoding="utf-8") as f:
        c = json.load(f)
    return c["username"], c["password"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8422")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-login", action="store_true")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    os.makedirs(a.out, exist_ok=True)
    res = {"base": a.base, "sizes": {}}
    with sync_playwright() as p:
        try:   # real Edge (GPU canvas): Playwright's own headless shell draws canvas on the CPU and shows ~5x lower frame rates
            b = p.chromium.launch(channel="msedge", args=["--enable-gpu", "--ignore-gpu-blocklist"])
            res["browser"] = "msedge " + b.version
        except Exception:
            b = p.chromium.launch()
            res["browser"] = "chromium headless shell " + b.version
        for label, vp in (("desktop", {"width": 1440, "height": 900}), ("phone", {"width": 390, "height": 844})):
            r = {}
            ctx = b.new_context(viewport=vp)
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
            page.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)[:200]))
            page.goto(a.base + "/login", wait_until="load")
            page.wait_for_timeout(1500)
            page.screenshot(path=os.path.join(a.out, f"intro1_{label}.png"))
            r["intro_phase"] = page.evaluate("document.documentElement.dataset.phase")
            r["intro_fps"] = page.evaluate(FPS)
            page.wait_for_timeout(500)
            page.screenshot(path=os.path.join(a.out, f"intro2_{label}.png"))
            page.wait_for_function("document.documentElement.dataset.phase === 'ready'", timeout=15000)
            page.wait_for_timeout(800)
            page.screenshot(path=os.path.join(a.out, f"ready_{label}.png"))
            r["ready_focus"] = page.evaluate("document.activeElement && document.activeElement.id")
            r["quality"] = page.evaluate("document.getElementById('sxCanvas').dataset.quality")
            page.keyboard.press("Enter")                                   # keyboard: Enter leaves the intro
            page.wait_for_timeout(1600)
            page.screenshot(path=os.path.join(a.out, f"login_{label}.png"))
            r["login_phase"] = page.evaluate("document.documentElement.dataset.phase")
            r["login_focus"] = page.evaluate("document.activeElement && document.activeElement.id")
            r["login_fps"] = page.evaluate(FPS)
            r["hscroll"] = page.evaluate(HSCROLL)
            # wrong password -> the generic message (keyboard only)
            page.keyboard.type("nobody")
            page.keyboard.press("Tab")
            page.keyboard.type("wrong-password-123")
            page.keyboard.press("Enter")
            page.wait_for_selector("#sxError:not([hidden])", timeout=10000)
            r["wrong_password_message"] = page.inner_text("#sxError")
            page.screenshot(path=os.path.join(a.out, f"login_error_{label}.png"))
            # second load in the same browser session: no intro
            page.goto(a.base + "/login", wait_until="load")
            page.wait_for_timeout(400)
            r["second_load_phase"] = page.evaluate("document.documentElement.dataset.phase")
            if not a.no_login and label == "desktop":
                u, pw = creds()
                page.focus("#sxUser")
                page.keyboard.type(u)
                page.keyboard.press("Tab")
                page.keyboard.type(pw)
                page.keyboard.press("Enter")
                page.wait_for_url(lambda url: not url.endswith("/login"), timeout=20000)
                r["keyboard_login_landed_on"] = page.url.replace(a.base, "")
            r["console_errors"] = errs
            ctx.close()
            # reduced motion: no intro, still core
            ctx = b.new_context(viewport=vp, reduced_motion="reduce")
            page = ctx.new_page()
            errs2 = []
            page.on("console", lambda m: errs2.append(m.text[:200]) if m.type == "error" else None)
            page.goto(a.base + "/login", wait_until="load")
            page.wait_for_timeout(1000)
            r["reduced_motion"] = {"phase": page.evaluate("document.documentElement.dataset.phase"),
                                   "quality": page.evaluate("document.getElementById('sxCanvas').dataset.quality"),
                                   "console_errors": errs2}
            page.screenshot(path=os.path.join(a.out, f"reduced_motion_{label}.png"))
            ctx.close()
            res["sizes"][label] = r
            print(label, json.dumps(r), flush=True)
        b.close()
    with open(os.path.join(a.out, "qa.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
