"""Demo mirror tests: empty data everywhere, every write 403, startup refuses with real keys, guest login rules, no leaks.
Run: python -m pytest tests/test_demo_mirror.py -q"""
import json
import re
import subprocess
import sys
from pathlib import Path

import bcrypt
import pytest
from fastapi.testclient import TestClient

from demo_mirror import guard
from demo_mirror.app import create_app
from demo_mirror.guests import MAX_TRIES, SESSION_SECONDS, GuestStore
from demo_mirror.provider import EmptyProvider

ROOT = Path(__file__).resolve().parents[1]
PASSWORDS = {f"guest{i}": f"pw-{i}-Zx9!kLm2qPv7" for i in range(1, 6)}


def _hashes():
    return ";".join(f"{u}={bcrypt.hashpw(p.encode(), bcrypt.gensalt(rounds=4)).decode()}" for u, p in PASSWORDS.items())


@pytest.fixture(scope="module")
def env():
    return {"DEMO_MODE": "1", "DEMO_GUEST_HASHES": _hashes(), "DEMO_SESSION_SECRET": "t" * 32}


class Clock:
    t = 1_000_000.0

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def app(env, clock):
    return create_app(env, store=GuestStore(env, clock=clock))


@pytest.fixture
def client(app):
    return TestClient(app, raise_server_exceptions=False)


def login(c, user="guest1", pw=None):
    return c.post("/api/auth/login", json={"username": user, "password": pw or PASSWORDS[user]}, headers={"X-Login-Soft": "1"})


@pytest.fixture
def authed(client):
    assert login(client).json() == {"ok": True}
    return client


# ------------------------------------------------------------------ startup guard
def test_refuses_without_demo_mode():
    with pytest.raises(SystemExit):
        guard.assert_demo_env({"PATH": "x"})


@pytest.mark.parametrize("name", ["SUPABASE_URL", "TELEGRAM_BOT_TOKEN", "DATABASE_URL", "BINANCE_API_KEY", "GROQ_API_KEY", "DASHBOARD_PASSWORD", "SINDHU_CLOUD_MODE", "SOME_SERVICE_API_SECRET"])
def test_refuses_with_real_keys_and_logs_names_only(name, capsys):
    with pytest.raises(SystemExit):
        guard.assert_demo_env({"DEMO_MODE": "1", name: "super-secret-value-123"})
    err = capsys.readouterr().err
    assert name in err and "super-secret-value-123" not in err


def test_allows_demo_safe_env():
    guard.assert_demo_env({"DEMO_MODE": "1", "DEMO_GUEST_HASHES": "x", "DEMO_SESSION_SECRET": "y", "PORT": "10000", "RENDER": "true", "RENDER_GIT_COMMIT": "abc"})


def test_forbidden_modules_not_imported():
    code = ("import sys, demo_mirror.app\n"
            "bad=[m for m in sys.modules if m.split('.')[0] in ('data_engine','paper_trading','cloud_runtime','psycopg2','ccxt','supabase','telegram','pandas','numpy')]\n"
            "print(','.join(sorted(bad)))\n")
    out = subprocess.run([sys.executable, "-W", "ignore", "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr[-500:]
    assert out.stdout.strip() == "", out.stdout


# ------------------------------------------------------------------ fixtures contain no data
def test_fixtures_hold_no_values():
    p = EmptyProvider()                       # raises if any fixture holds a value
    assert len(p.table) > 30


def test_unknown_api_is_404(authed):
    assert authed.get("/api/does-not-exist").status_code == 404


def test_every_known_endpoint_is_empty(authed):
    p = EmptyProvider()
    for path in sorted(p.table):
        r = authed.get(path + ("x" if path.endswith("/") else ""))
        assert r.status_code == 200, path
        assert r.json() == p.table[path], path


def _no_data(v):
    if isinstance(v, dict):
        return all(_no_data(x) for x in v.values())
    if isinstance(v, list):
        return not v
    return v in (None, 0, False, "") or (isinstance(v, str) and v.startswith("Demo"))


def test_no_data_in_any_answer(authed):
    from demo_mirror.provider import STRUCTURE_OK
    for path in EmptyProvider().table:
        if path in STRUCTURE_OK:
            continue                                   # the page list: checked by test_nav_structure_is_labels_only
        assert _no_data(authed.get(path + ("x" if path.endswith("/") else "")).json()), path


# ------------------------------------------------------------------ read only
@pytest.mark.parametrize("method", ["post", "put", "patch", "delete"])
@pytest.mark.parametrize("path", ["/api/paper-trading/start", "/api/paper-trading/stop", "/api/wallet/settings", "/api/v5/wallets/x", "/api/paper-trading/telegram/settings",
                                  "/api/paper-trading/kill-switch/activate", "/api/v4/results/switch/x", "/api/g2/realmoney/approval", "/api/settings/account/password",
                                  "/api/guest-links", "/api/v5/whatif/run", "/api/anything/else"])
def test_every_write_is_403(authed, method, path):
    r = authed.request(method.upper(), path, json={})
    assert r.status_code == 403 and r.json() == {"detail": "Demo mode: read only"}


def test_write_is_403_even_without_login(client):
    assert client.post("/api/paper-trading/start", json={}).status_code == 403


# ------------------------------------------------------------------ login rules
def test_wrong_password(client):
    assert login(client, pw="nope").json()["status"] == 401


def test_unknown_user_same_message(client):
    r = login(client, "admin", "whatever").json()
    assert r["status"] == 401 and r["detail"] == login(client, pw="nope").json()["detail"]


def test_non_guest_cannot_login(client):
    assert login(client, "owner", "x").json()["status"] == 401


def test_direct_urls_need_login(client):
    assert client.get("/", follow_redirects=False).status_code == 307
    assert client.get("/api/summary").status_code == 401
    assert client.get("/health/details").status_code == 401
    assert client.get("/api/token").status_code == 401


def test_assets_private_when_signed_out(client):
    html = client.get("/login").text
    login_assets = re.findall(r'(?:src|href)="(/assets/[^"]+)"', html)
    assert login_assets, "login page must reference hashed assets"
    for a in login_assets:
        assert client.get(a).status_code == 200, a
    from sindhu_web import assets
    private = next(e["url"] for k, e in assets.state()[0].items() if k.startswith("js/v2/pages_home"))
    assert client.get(private).status_code == 404


def test_session_expires_server_side(app, client, clock):
    login(client)
    assert client.get("/api/summary").status_code == 200
    clock.t += SESSION_SECONDS + 1
    assert client.get("/api/summary").status_code == 401           # same cookie, reused after expiry


def test_sixth_failed_attempt_locked_out(client):
    for _ in range(MAX_TRIES):
        assert login(client, pw="bad").json()["status"] == 401
    r = login(client, pw="bad").json()
    assert r["status"] == 429
    assert login(client).json()["status"] == 429                   # even the right password while locked


def test_lockout_ends_after_window(client, clock):
    for _ in range(MAX_TRIES):
        login(client, pw="bad")
    clock.t += 15 * 60 + 1
    assert login(client).json() == {"ok": True}


def test_disabled_guest(env, clock):
    e = dict(env, DEMO_GUEST_DISABLED="guest2")
    c = TestClient(create_app(e, store=GuestStore(e, clock=clock)), raise_server_exceptions=False)
    assert login(c, "guest2").json()["status"] == 401
    assert login(c, "guest1").json() == {"ok": True}


def test_disable_kills_open_session(env, clock):
    store = GuestStore(env, clock=clock)
    c = TestClient(create_app(env, store=store), raise_server_exceptions=False)
    login(c)
    store.disabled.add("guest1")
    assert c.get("/api/summary").status_code == 401


def test_logout_ends_session(authed):
    assert authed.post("/api/auth/logout").json() == {"ok": True}
    assert authed.get("/api/summary").status_code == 401


@pytest.mark.parametrize("payload", ["' OR 1=1 --", "admin'--", "<script>alert(1)</script>", "\" OR \"\"=\"", "../../etc/passwd", "a" * 5000, "\x00"])
def test_injection_in_login_fields(client, payload):
    r = client.post("/api/auth/login", json={"username": payload, "password": payload}, headers={"X-Login-Soft": "1"})
    assert r.status_code == 200 and r.json()["ok"] is False
    assert "Traceback" not in r.text and payload[:20] not in r.text


def test_malformed_login_bodies(client):
    for body in (b"", b"not json", b"[]", b"null"):
        r = client.post("/api/auth/login", content=body, headers={"X-Login-Soft": "1", "Content-Type": "application/json"})
        assert r.status_code == 200 and r.json()["ok"] is False


def test_csrf_enforced_for_browsers(client):
    r = client.post("/api/auth/login", json={"username": "guest1", "password": PASSWORDS["guest1"]},
                    headers={"X-Login-Soft": "1", "Origin": "https://evil.example", "Host": "demo.test"})
    assert r.json()["status"] == 403
    c = client.get("/api/auth/csrf").json()["csrf"]
    ok = client.post("/api/auth/login", json={"username": "guest1", "password": PASSWORDS["guest1"]},
                     headers={"X-Login-Soft": "1", "Origin": "http://testserver", "X-Login-CSRF": c})
    assert ok.json() == {"ok": True}


def test_cookie_flags(client):
    r = client.post("/api/auth/login", json={"username": "guest1", "password": PASSWORDS["guest1"]}, headers={"X-Forwarded-Proto": "https"})
    sc = r.headers["set-cookie"].lower()
    assert "httponly" in sc and "samesite=lax" in sc and "secure" in sc


def test_passwords_only_stored_hashed(env, clock):
    store = GuestStore(env, clock=clock)
    blob = repr(store.hashes) + repr(vars(store))
    assert not any(p in blob for p in PASSWORDS.values())
    assert all(h.startswith(b"$2") for h in store.hashes.values())


# ------------------------------------------------------------------ headers, pages, leaks
def test_security_headers_and_noindex(client):
    r = client.get("/login")
    assert "noindex" in r.headers["x-robots-tag"]
    assert "connect-src 'self'" in r.headers["content-security-policy"]
    assert 'name="robots"' in r.text and "demo/overlay.js" in r.text
    assert client.get("/robots.txt").text.startswith("User-agent: *")


def test_no_docs_or_internals(client):
    for p in ("/docs", "/openapi.json", "/redoc", "/.env", "/demo_mirror/app.py"):
        assert client.get(p).status_code in (404, 307), p


def test_error_has_no_trace(app):
    @app.get("/boom")
    def boom():
        raise RuntimeError("secret internal text /d/path")
    r = TestClient(app, raise_server_exceptions=False).get("/boom")
    assert r.status_code == 500 and r.json() == {"detail": "internal error"}


def test_main_page_has_banner_hook_and_demo_build(authed):
    html = authed.get("/").text
    assert "demo/overlay.js" in html
    js = authed.get("/demo/overlay.js").text
    assert "DEMO - sirf dekhne ke liye, real data/real paisa nahi" in js
    assert "Demo - yahan data nahi dikhta" in js


def test_no_real_strategy_ids_in_served_pages(authed):
    ids = {p.name for p in (ROOT / "strategies" / "library").iterdir() if p.is_dir()} if (ROOT / "strategies" / "library").exists() else set()
    from sindhu_web import assets
    manifest = assets.state()[0]
    served = authed.get("/").text + authed.get("/login").text
    for k, e in manifest.items():
        if k.endswith((".js", ".css")):
            served += authed.get(e["url"]).text
    hits = sorted(i for i in ids if len(i) >= 8 and i in served)
    assert not hits, hits
    assert not re.search(r"[a-z0-9]{20}\.supabase\.co", served)
    assert "onrender.com" not in served


# ------------------------------------------------------------------ parity by construction
def test_pages_are_main_pages_plus_overlay_only(authed, app):
    """The demo serves MAIN's own HTML (same renderer, same files); the ONLY differences are the build tag, a noindex meta + overlay css, and the overlay script."""
    from sindhu_web import assets

    def strip(html):
        html = html.replace(assets.build_tag(), "demo")
        html = html.replace('<meta name="robots" content="noindex,nofollow"><link rel="stylesheet" href="/demo/overlay.css">', "")
        return html.replace('<script src="/demo/overlay.js" defer></script>', "")
    assert strip(authed.get("/").text) == assets.render_html("app2.html").replace(assets.build_tag(), "demo")
    assert strip(TestClient(app).get("/login").text) == assets.render_html("login.html").replace(assets.build_tag(), "demo")


def test_v2_bundle_served_is_main_bundle(authed):
    from sindhu_web import assets
    m = assets.state()[0]
    for logical in (assets.BUNDLE_NAME, "css/ds.css", "css/tokens.css", "js/v2/theme.js"):
        r = authed.get(m[logical]["url"])
        assert r.status_code == 200 and r.headers["etag"] == f'"{m[logical]["hash"]}"', logical


# ------------------------------------------------------------------ /legacy (the old dashboard, same file MAIN serves)
def test_legacy_requires_login(client):
    r = client.get("/legacy", follow_redirects=False)
    assert r.status_code in (302, 307) and r.headers["location"] == "/login"


def test_legacy_is_main_legacy_page_plus_overlay_only(authed):
    from sindhu_web import assets
    html = authed.get("/legacy").text
    assert "demo/overlay.js" in html and "noindex" in html
    stripped = html.replace('<meta name="robots" content="noindex,nofollow"><link rel="stylesheet" href="/demo/overlay.css">', "")
    stripped = stripped.replace('<script src="/demo/overlay.js" defer></script>', "")
    assert stripped == assets.legacy_response(True).body.decode("utf-8").replace(assets.build_tag(), "demo")


def test_legacy_scripts_served_without_real_service_address(authed):
    from sindhu_web import assets
    html = authed.get("/legacy").text
    urls = re.findall(r'src="(/assets/[^"]+)"', html)
    assert any(u.endswith(".js") for u in urls)
    served = html
    for k, e in assets.state()[0].items():
        if k.startswith("js/") and k.endswith(".js"):
            r = authed.get(e["url"])
            assert r.status_code == 200, k
            served += r.text
    assert "onrender.com" not in served and "sindhu-cloud" not in served
    app_js = [e for k, e in assets.state()[0].items() if k == "js/app.js"][0]
    assert len(authed.get(app_js["url"]).content) > 500_000          # still MAIN's real script, only the address was removed


def test_legacy_scripts_private_when_signed_out(client):
    from sindhu_web import assets
    e = assets.state()[0]["js/app.js"]
    assert client.get(e["url"]).status_code == 404


def test_legacy_writes_still_403(authed):
    for m in ("post", "put", "delete", "patch"):
        assert getattr(authed, m)("/api/settings/save").status_code == 403


def test_auth_status_expiry_is_iso_like_main(authed, clock):
    from datetime import datetime
    st = authed.get("/api/auth/status").json()
    exp = datetime.fromisoformat(st["session_expires_at"])          # MAIN's UI does new Date(<iso>): a number would read as 1970
    assert abs(exp.timestamp() - (clock.t + SESSION_SECONDS)) < 5


def test_overlay_keeps_same_origin_socket_inert_and_blocks_external():
    js = (ROOT / "demo_mirror" / "static" / "overlay.js").read_text(encoding="utf-8")
    assert "external connections are blocked" in js and "location.host" in js


def test_nav_structure_is_labels_only(authed):
    nav = authed.get("/api/nav").json()
    assert set(nav) == {"pages", "groups"} and all(isinstance(g, str) for g in nav["groups"])
    for pg in nav["pages"]:
        assert set(pg) <= {"id", "label", "enabled", "icon", "group"}
        assert all(isinstance(v, (str, bool)) for v in pg.values())
