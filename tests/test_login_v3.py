"""Task Login V3 STEP 4: the sign-in page and everything public says nothing about what the system does, keeps every V2 security
property (CSRF, backoff, both login paths), and the public surface is minimal (/health, robots.txt, the sign-in files only).
Intro behaviour in a real browser (once per session, reduced motion, keyboard sign-in) is checked by tools/login_v3_qa.py (STEP 5);
here the same rules are checked in the shipped code."""
import os
import re
import types

import pytest
from fastapi.testclient import TestClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "sindhu_web", "static")

# the owner's list: none of these may appear in the sign-in page, its files, its network answers or any public response
FORBIDDEN = re.compile(r"\b(trad(e|es|ing|er)|crypto\w*|coins?|wallets?|btc|usdt|markets?|candles?|candlesticks?|signals?|strateg(y|ies)|"
                       r"profits?|pnl|p&l|p&amp;l|exchange|binance|okx|forex|portfolio|paper)\b", re.I)
RESET_HINTS = re.compile(r"bhool|forgot|reset_dashboard_user|DASHBOARD_PASSWORD|render\.com|\brender\b|reset", re.I)
BROWSER = {"origin": "http://testserver", "sec-fetch-site": "same-origin"}


@pytest.fixture
def client(test_db, monkeypatch, tmp_path):
    from sindhu_web import security, auth, assets
    monkeypatch.setattr(auth, "_CRED_FILE", f"auth_v3_{tmp_path.name}.json")
    monkeypatch.setattr(auth, "_SESSIONS_FILE", f"sess_v3_{tmp_path.name}.json")
    monkeypatch.setattr(security, "_is_lan_client", lambda h: True)
    assets.reset()
    import cloud_runtime.app as cloud
    return TestClient(cloud.app, follow_redirects=False)


def _assert_clean(text, where):
    m = FORBIDDEN.search(text)
    assert m is None, f"{where}: forbidden word {m.group(0)!r} near {text[max(0, m.start() - 40):m.end() + 40]!r}"


def _public_text_files(client):
    """The sign-in HTML plus every text file it loads (and the files those load), as a signed-out browser gets them."""
    html = client.get("/login").text
    out, todo, seen = {"/login": html}, re.findall(r'(?:href|src)="(/assets/[^"]+)"', html), set()
    while todo:
        u = todo.pop()
        if u in seen:
            continue
        seen.add(u)
        r = client.get(u)
        assert r.status_code == 200, u
        if u.endswith((".css", ".js")):
            out[u] = r.text
            todo += re.findall(r'url\("?(/assets/[^")]+)"?\)', r.text)
    return out


# ---------------------------------------------------------------- I4: no project words anywhere public
def test_sign_in_page_and_its_files_have_no_project_words(client):
    files = _public_text_files(client)
    assert any(k.endswith(".css") for k in files) and any("login.bundle." in k for k in files)
    for where, text in files.items():
        _assert_clean(text, where)


def test_sign_in_network_answers_have_no_project_words(client, monkeypatch):
    from sindhu_web import auth
    monkeypatch.setenv("DASHBOARD_PASSWORD", "owner-secret-xyz-1")
    auth.set_credentials("sindhu", "account-pass-123")
    answers = {
        "status": client.get("/api/auth/status").text,
        "csrf": client.get("/api/auth/csrf").text,
        "wrong": client.post("/api/auth/login", json={"username": "x", "password": "nope-nope-1"}).text,
        "no-csrf": client.post("/api/auth/login", json={"username": "x", "password": "y"}, headers=BROWSER).text,
        "setup-refused": client.post("/api/auth/setup", json={"username": "x", "password": "nope-nope-1"}).text,
        "health": client.get("/health").text,
        "robots": client.get("/robots.txt").text,
        "404": client.get("/nothing-here", headers={"accept": "text/html"}).text,
    }
    for _ in range(4):
        answers["throttled"] = client.post("/api/auth/login", json={"username": "x", "password": "nope-nope-1"}).text
    for where, text in answers.items():
        _assert_clean(text, where)
        assert not RESET_HINTS.search(text), where


def test_error_page_template_is_neutral():
    _assert_clean(open(os.path.join(STATIC, "error.html"), encoding="utf-8").read(), "error.html")
    from sindhu_web import assets
    for title, text in assets.ERRORS.values():
        _assert_clean(title + " " + text, "assets.ERRORS")


# ---------------------------------------------------------------- I2 / I3: English card, no forgot-password
def test_sign_in_card_is_english_and_has_no_reset_help(client):
    html = client.get("/login").text
    for text in ("Sign in", "Username", "Password", "Show", "Caps Lock is on", "Authorized access only", ">SINDHU<",
                 'for="sxUser"', 'for="sxPass"', 'name="username"', 'name="password"'):
        assert text in html, text
    # login v4 (owner's plan U5): the one allowed hint is the "Password bhool gaye?" toggle, whose note only says the owner sets a new
    # password from the laptop / server settings. Still no reset link, env-variable name, host name or reset command anywhere.
    assert html.count("Password bhool gaye?") == 1
    assert not RESET_HINTS.search(html.replace("Password bhool gaye?", ""))
    js = open(os.path.join(STATIC, "js", "v2", "login.js"), encoding="utf-8").read()
    assert "Incorrect username or password." in js and not RESET_HINTS.search(js)
    for old in ("lgForgot", "lgHelp", "login-scene", "galat", "koshish", "mailto:", "/api/auth/forgot"):
        assert old not in html + js, old


def test_wrong_password_and_unknown_user_get_the_same_generic_error(client):
    from sindhu_web import auth
    auth.set_credentials("sindhu", "account-pass-123")
    a = client.post("/api/auth/login", json={"username": "sindhu", "password": "nope-nope-1"})
    b = client.post("/api/auth/login", json={"username": "nobody", "password": "nope-nope-1"})
    assert a.status_code == b.status_code == 401 and a.json() == b.json() == {"detail": "Incorrect username or password."}


# ---------------------------------------------------------------- no lockout + V2 security kept
def test_env_owner_and_saved_account_both_sign_in_with_csrf(client, monkeypatch):
    from sindhu_web import auth
    monkeypatch.setenv("DASHBOARD_PASSWORD", "owner-secret-xyz-1")
    auth.set_credentials("sindhu", "account-pass-123")
    for user, pw in (("owner", "owner-secret-xyz-1"), ("sindhu", "account-pass-123")):
        tok = client.get("/api/auth/csrf").json()["csrf"]
        r = client.post("/api/auth/login", json={"username": user, "password": pw}, headers={**BROWSER, "x-login-csrf": tok})
        assert r.status_code == 200, user
        assert client.get("/health/details").status_code == 200, user          # S3: details open once signed in
        client.post("/api/auth/logout", headers={"X-Sindhu-Token": client.get("/api/token").json()["token"]})


def test_csrf_and_cross_site_are_still_rejected(client, monkeypatch):
    monkeypatch.setenv("DASHBOARD_PASSWORD", "owner-secret-xyz-1")
    body = {"username": "owner", "password": "owner-secret-xyz-1"}
    assert client.post("/api/auth/login", json=body, headers=BROWSER).status_code == 403
    tok = client.get("/api/auth/csrf").json()["csrf"]
    assert client.post("/api/auth/login", json=body, headers={"origin": "https://evil.example", "x-login-csrf": tok}).status_code == 403


def test_backoff_still_slows_guessing(client, monkeypatch):
    monkeypatch.setenv("DASHBOARD_PASSWORD", "owner-secret-xyz-1")
    for _ in range(3):
        assert client.post("/api/auth/login", json={"username": "owner", "password": "bad-guess-1"}).status_code == 401
    r = client.post("/api/auth/login", json={"username": "owner", "password": "owner-secret-xyz-1"})
    assert r.status_code == 429 and re.search(r"Try again in \d+ s", r.json()["detail"])


# ---------------------------------------------------------------- I5: intro rules in the shipped code
def test_brain_motion_and_keyboard_rules_are_in_the_code():
    # login v4 (U5): the intro is gone; the brain backdrop keeps the same motion rules
    js = open(os.path.join(STATIC, "js", "v2", "login.js"), encoding="utf-8").read()
    core = open(os.path.join(STATIC, "js", "v2", "core_brain.js"), encoding="utf-8").read()
    assert "prefers-reduced-motion: reduce" in js and "still: reduce" in js    # reduced motion = one still frame
    assert "visibilitychange" in core and "document.hidden" in core           # pauses in a hidden tab
    assert "1000 / 60" in core and "phone ? 240" in core                       # 60 fps cap, <= 250 nodes on phones
    assert "core.stop()" in js                                                 # stops after sign-in
    assert "still" in core and "low" in core                                   # still frame + weak-device mode
    assert '"Escape"' in js and "openPanel" in js and "focus(" in js           # Esc closes, focus moves into the panel
    for bad in ("http", "import(", "fetch(", "XMLHttpRequest"):                # the backdrop never touches the network
        assert bad not in core, bad


def test_login_js_is_small_and_has_no_inline_script():
    import gzip
    from sindhu_web import assets
    assets.reset()
    m, _, _ = assets.state()
    assert len(gzip.compress(m[assets.LOGIN_BUNDLE_NAME]["data"], 9)) <= 60 * 1024
    html = open(os.path.join(STATIC, "login.html"), encoding="utf-8").read()
    for attrs, body in re.findall(r"<script([^>]*)>(.*?)</script>", html, re.S):
        assert "src=" in attrs or 'type="application/json"' in attrs
    assert "cdn" not in html.lower() and "http" not in re.sub(r'content="[^"]*"', "", html).replace("http-equiv", "")


# ---------------------------------------------------------------- S1-S4: public surface
def test_health_is_minimal_get_and_head(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"} and "ok" in r.text
    assert client.head("/health").status_code == 200


def test_details_and_removed_endpoint(client):
    assert client.get("/api/public/login-scene").status_code == 404
    d = client.get("/health/details")
    assert d.status_code in (302, 303, 307, 401)
    assert client.get("/health/details", headers={"accept": "application/json", "x-requested-with": "x"}).status_code != 200


def test_only_sign_in_files_are_public(client, monkeypatch):
    from sindhu_web import assets
    m, _, _ = assets.state()
    for k in assets.PUBLIC_FILES:
        assert client.get(m[k]["url"]).status_code == 200, k
    for k in ("js/v2.bundle.js", "css/tokens.css", "js/app.js", "vendor/lucide-sprite.svg"):
        assert client.get(m[k]["url"]).status_code == 404, k
    assert client.get("/static/js/app.js").status_code == 404
    monkeypatch.setenv("DASHBOARD_PASSWORD", "owner-secret-xyz-1")
    assert client.post("/api/auth/login", json={"username": "owner", "password": "owner-secret-xyz-1"}).status_code == 200
    assert client.get(m["js/v2.bundle.js"]["url"]).status_code == 200                    # signed in: the app loads


def test_robots_titles_and_headers(client):
    r = client.get("/robots.txt")
    assert r.status_code == 200 and "Disallow: /" in r.text
    html = client.get("/login").text
    assert re.search(r"<title>SINDHU</title>", html) and 'name="robots" content="noindex, nofollow"' in html
    assert 'name="description"' not in html
    for path in ("/login", "/health", "/robots.txt", "/nope"):
        h = {k.lower() for k in client.get(path).headers}
        assert "server" not in h and "x-powered-by" not in h, path


def test_uvicorn_server_header_is_dropped():
    import uvicorn.config
    from sindhu_web.security import drop_uvicorn_server_header
    cfg = uvicorn.config.Config(app=lambda *a: None)
    cfg.encoded_headers = [(b"server", b"uvicorn"), (b"x-a", b"1")]

    class Loader:                      # stands in for uvicorn's Config.load() frame, where the app module is imported
        def load(self_inner):
            self = cfg                 # noqa: F841 - drop_uvicorn_server_header() finds it in this frame
            return drop_uvicorn_server_header()

    assert Loader().load() is True and cfg.encoded_headers == [(b"x-a", b"1")] and cfg.server_header is False
    assert drop_uvicorn_server_header() is False                                    # no uvicorn Config up the stack: no-op


def test_local_health_is_minimal_except_for_this_computer(monkeypatch):
    monkeypatch.setenv("SINDHU_SAFE_START", "1")
    from sindhu_web import server
    far = types.SimpleNamespace(client=types.SimpleNamespace(host="203.0.113.9"))
    here = types.SimpleNamespace(client=types.SimpleNamespace(host="127.0.0.1"))
    assert server.health(far) == {"status": "ok"}
    assert server.health(here) == {"status": "ok", "safe_start": True}           # the local supervisor's safety check


# ---------------------------------------------------------------- L-FIX: local launcher
def test_local_launcher_never_uses_the_cloud_database_and_forces_safe_mode():
    import importlib.util
    spec = importlib.util.spec_from_file_location("start_local", os.path.join(ROOT, "tools", "start_local.py"))
    sl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sl)
    env, dropped = sl.child_env({"DATABASE_URL": "postgresql://x", "SINDHU_SAFE_START": "0", "SINDHU_PUBLIC_SIGNAL_OWNER": "me"})
    assert dropped and "DATABASE_URL" not in env
    assert env["SINDHU_SAFE_START"] == "1" and env["SINDHU_PUBLIC_SIGNAL_OWNER"] == "disabled" and env["SINDHU_TELEGRAM_DRY_RUN"] == "1"
    env2, _ = sl.child_env({"DATABASE_URL": "postgresql://x", "SINDHU_LOCAL_ALLOW_POSTGRES": "1"})
    assert env2["DATABASE_URL"] == "postgresql://x" and env2["SINDHU_SAFE_START"] == "1"
    assert "package is missing: pandas" in sl.explain("ModuleNotFoundError: No module named 'pandas'")
    assert "Port 8420" in sl.explain("OSError: [WinError 10048] Only one usage of each socket address")
    assert "cloud database" in sl.explain("psycopg2.OperationalError: ERROR: Your account or project has exceeded the compute time quota")
    assert "exit code 3" in sl.explain("", 3)


def test_soft_failures_for_the_sign_in_page_keep_the_same_checks(client, monkeypatch):
    """X-Login-Soft: 1 (sent only by login.js) turns a failed sign-in into 200 + ok:false so the browser console stays clean;
    without the header the real status codes stay, and the throttling counts the same either way."""
    monkeypatch.setenv("DASHBOARD_PASSWORD", "owner-secret-xyz-1")
    soft = {"x-login-soft": "1"}
    r = client.post("/api/auth/login", json={"username": "owner", "password": "bad-guess-1"}, headers=soft)
    assert r.status_code == 200 and r.json() == {"ok": False, "status": 401, "detail": "Incorrect username or password."}
    assert "set-cookie" not in {k.lower() for k in r.headers} or "sindhu_session" not in r.headers.get("set-cookie", "")
    r = client.post("/api/auth/login", json={"username": "owner", "password": "x"}, headers={**BROWSER, **soft})
    assert r.json()["status"] == 403
    for _ in range(2):
        client.post("/api/auth/login", json={"username": "owner", "password": "bad-guess-1"}, headers=soft)
    r = client.post("/api/auth/login", json={"username": "owner", "password": "owner-secret-xyz-1"}, headers=soft)
    assert r.json()["ok"] is False and r.json()["status"] == 429                     # backoff still applies, even to the right password
    assert client.post("/api/auth/login", json={"username": "owner", "password": "owner-secret-xyz-1"}).status_code == 429


def test_env_password_ignores_spaces_pasted_around_it(client, monkeypatch):
    """A newline or space pasted into Render's DASHBOARD_PASSWORD field must not lock the owner out."""
    monkeypatch.setenv("DASHBOARD_PASSWORD", "  owner-secret-xyz-1\n")
    assert client.post("/api/auth/login", json={"username": "Owner", "password": "owner-secret-xyz-1"}).status_code == 200
    monkeypatch.setenv("DASHBOARD_PASSWORD", "   ")                                  # only spaces = not set
    from sindhu_web.api import auth as auth_api
    assert auth_api._env_dashboard_password() is None
