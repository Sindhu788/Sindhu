"""Playwright end-to-end tests for the demo website (run in .github/workflows/demo_web.yml; skipped where Playwright is not installed).
Starts the FAKE bridge + the real demo_web app on localhost (re-check period 5 s for speed; production is 60 s) and drives Chromium:
login ok / wrong / expired, revoke mid-session -> kicked, session timer, logout, every route, dark + light, 360 px + 1280 px
(no horizontal scroll, banned-word scan of the visible text, no page errors), and network isolation (only localhost is contacted).
Screenshots go to $E2E_SHOTS (default build/e2e_shots)."""
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.request

import pytest

pw = pytest.importorskip("playwright.sync_api")
if not os.environ.get("RUN_DEMO_E2E"):
    pytest.skip("set RUN_DEMO_E2E=1 to run the browser tests", allow_module_level=True)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SECRET = "e2e-only-bridge-secret-not-used-anywhere-else-000"
SHOTS = os.environ.get("E2E_SHOTS", os.path.join(ROOT, "build", "e2e_shots"))
BANNED = re.compile(r"(?<![a-z])(trade|trades|trading|crypto|coins?|bitcoin|btc|eth|ethereum|wallets?|profit|loss|losses|p&l|signals?|"
                    r"strateg(y|ies)|buy|sell|prices?|markets?|exchange|portfolio|binance|coingecko|candles?|ohlc|usdt)(?![a-z])", re.I)
ROUTES = ["home", "mission", "chart", "edge", "system", "settings", "settings/appearance", "more", "scorecard", "results", "lab", "limits",
          "reports", "school"]
GOOD = ("guest-river07", "oak-river-moon-123")


def _free():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def _wait(url, t=30):
    end = time.time() + t
    while time.time() < end:
        try:
            urllib.request.urlopen(url, timeout=2)
            return
        except Exception:
            time.sleep(0.3)
    raise RuntimeError("server did not start: " + url)


@pytest.fixture(scope="module")
def servers():
    bp, dp = _free(), _free()
    env = dict(os.environ, DEMO_BRIDGE_SECRET=SECRET, DEMO_BRIDGE_URL=f"http://127.0.0.1:{bp}", DEMO_RECHECK_SECONDS="5")
    b = subprocess.Popen([sys.executable, "-m", "uvicorn", "--app-dir", os.path.join(ROOT, "tests", "demo_web_e2e"), "fake_bridge:app",
                          "--host", "127.0.0.1", "--port", str(bp)], env=env)
    d = subprocess.Popen([sys.executable, "-m", "uvicorn", "--app-dir", os.path.join(ROOT, "demo_web"), "app:app", "--host", "127.0.0.1",
                          "--port", str(dp)], env=env)
    try:
        _wait(f"http://127.0.0.1:{dp}/healthz")
        time.sleep(1)
        yield f"http://localhost:{dp}", f"http://127.0.0.1:{bp}"
    finally:
        b.terminate()
        d.terminate()


def _admin(bridge, path, body):
    req = urllib.request.Request(bridge + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
    urllib.request.urlopen(req, timeout=5).read()


@pytest.fixture(scope="module")
def browser():
    with pw.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


_n = [0]


def _ctx(browser, width=390, scheme="dark", reduced=False):
    """Each browser context looks like a different visitor (own X-Forwarded-For), because the demo's real 5-per-minute login limit
    per IP would otherwise stop a fast test run. The limit itself is unchanged (covered in tests/test_demo_web.py)."""
    _n[0] += 1
    return browser.new_context(viewport={"width": width, "height": 860}, color_scheme=scheme, reduced_motion="reduce" if reduced else "no-preference",
                               extra_http_headers={"X-Forwarded-For": f"10.9.{_n[0] // 250}.{_n[0] % 250 + 1}"})


def _until(page, js, timeout=15.0):
    """Poll a JS expression through page.evaluate (the strict CSP blocks wait_for_function's string eval, which is good)."""
    end = time.time() + timeout
    while time.time() < end:
        if page.evaluate(js):
            return
        page.wait_for_timeout(150)
    raise AssertionError("timed out waiting for " + js)


def _login(page, base, user=GOOD[0], password=GOOD[1]):
    page.goto(base + "/login")
    page.click("#sxOpen")
    page.fill("#sxUser", user)
    page.fill("#sxPass", password)
    page.click("#sxSubmit")


def _error_shown(page):
    _until(page, "document.getElementById('sxError').textContent.length > 0")
    return page.inner_text("#sxError")


def test_login_ok_timer_and_logout(servers, browser):
    base, _ = servers
    ctx = _ctx(browser)
    page = ctx.new_page()
    hosts = set()
    page.on("request", lambda r: hosts.add(re.sub(r"^https?://([^/:]+).*$", r"\1", r.url)) if r.url.startswith("http") else None)
    page.goto(base + "/")
    assert page.url.endswith("/login")                                  # the plain link goes to the sign-in page, like the main site
    _login(page, base)
    page.wait_for_selector("#userBtn")
    _until(page, "document.getElementById('left').textContent.includes('min baqi')")
    assert "koi data nahi" in page.inner_text("body")
    page.click("#userBtn")
    page.click("#logoutBtn")
    page.wait_for_selector("#sxOpen")
    page.goto(base + "/")
    assert page.url.endswith("/login")
    assert hosts <= {"localhost"}, hosts                       # network isolation: nothing but this demo server
    ctx.close()


def test_wrong_password_generic_error(servers, browser):
    base, _ = servers
    page = _ctx(browser).new_page()
    _login(page, base, password="wrong-one-000")
    assert "Incorrect username or password" in _error_shown(page)
    _login(page, base, user="nobody-here", password="wrong-one-000")
    assert "Incorrect username or password" in _error_shown(page)


def test_expired_guest_cannot_login(servers, browser):
    base, bridge = servers
    _admin(bridge, "/admin/add", {"username": "guest-short01", "password": "pine-lake-star-111", "seconds": 1})
    time.sleep(2)
    page = _ctx(browser).new_page()
    _login(page, base, "guest-short01", "pine-lake-star-111")
    assert "Incorrect username or password" in _error_shown(page)


def test_revoke_mid_session_kicks_out(servers, browser):
    base, bridge = servers
    _admin(bridge, "/admin/add", {"username": "guest-kick02", "password": "fern-hill-wave-222", "seconds": 3600})
    page = _ctx(browser).new_page()
    _login(page, base, "guest-kick02", "fern-hill-wave-222")
    page.wait_for_selector("#userBtn")
    _admin(bridge, "/admin/revoke", {"username": "guest-kick02"})
    t0 = time.time()
    page.wait_for_selector("#sxOpen", timeout=60_000)          # the page's own 30 s check sends it back to the sign-in page
    assert time.time() - t0 <= 60


@pytest.mark.parametrize("width", [360, 1280])
@pytest.mark.parametrize("scheme", ["dark", "light"])
def test_every_route_renders_clean(servers, browser, width, scheme):
    base, _ = servers
    ctx = _ctx(browser, width, scheme, reduced=True)
    page = ctx.new_page()
    errors, hosts = [], set()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)        # includes blocked-by-CSP messages
    page.on("request", lambda r: hosts.add(re.sub(r"^https?://([^/:]+).*$", r"\1", r.url)) if r.url.startswith("http") else None)
    user = f"guest-r{width}{scheme}"
    _admin(servers[1], "/admin/add", {"username": user, "password": "oak-river-moon-123", "seconds": 3600})
    _login(page, base, user)
    page.wait_for_selector("#userBtn")
    os.makedirs(SHOTS, exist_ok=True)
    for r in ROUTES:
        page.goto(f"{base}/#/{r}")
        page.wait_for_timeout(250)
        text = page.inner_text("body")
        hit = BANNED.search(text)
        assert not hit, (r, hit.group(0))
        assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"), (r, width)
        assert "DEMO" in text
        page.screenshot(path=os.path.join(SHOTS, f"{r.replace('/', '_')}_{width}_{scheme}.png"), full_page=True)
    assert not errors, errors
    assert hosts <= {"localhost"}, hosts
    ctx.close()


def test_login_page_screens_and_text_scale(servers, browser):
    base, _ = servers
    os.makedirs(SHOTS, exist_ok=True)
    for width in (360, 1280):
        ctx = _ctx(browser, width)
        page = ctx.new_page()
        page.goto(base + "/login")
        page.wait_for_selector("#sxOpen")
        assert not BANNED.search(page.inner_text("body"))
        page.screenshot(path=os.path.join(SHOTS, f"login_{width}.png"))
        page.click("#sxOpen")
        page.wait_for_timeout(700)
        page.screenshot(path=os.path.join(SHOTS, f"login_open_{width}.png"))
        page.evaluate("document.documentElement.style.fontSize = '200%'")      # text scaled to 200 %
        page.wait_for_timeout(200)
        assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"), width
        ctx.close()
