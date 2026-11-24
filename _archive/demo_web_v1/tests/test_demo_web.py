"""SINDHU Intelligence demo website (demo_web/): login, CSRF, cookies, headers, rate limits, lockout, server-side expiry, revoke within the
re-check period, data needs a session, no docs/openapi, banned-content scan of static files + API answers, secret scan of the folder."""
import importlib
import os
import re
import sys
from datetime import datetime, timedelta, timezone

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(ROOT, "demo_web")
UTC = timezone.utc

BANNED_WORDS = ["trade", "trades", "trading", "crypto", "coin", "coins", "bitcoin", "btc", "eth", "ethereum", "wallet", "wallets", "profit",
                "loss", "losses", "p&l", "signal", "signals", "strategy", "strategies", "buy", "sell", "price", "prices", "market", "markets",
                "exchange", "portfolio", "binance", "coingecko", "candle", "candles", "ohlc", "usdt"]
BANNED_SUBSTR = ["s-a-vt", "lab-1", "lab-2", "lab-3", "lab-4", "lab-5", "lab-6", "yzxqebpkrqagjedksjqd", "sindhu-cloud-1", "srv-dabhrd8",
                 "supabase", "onrender.com/api", "telegram"]


def banned_hits(text):
    low = text.lower()
    hits = [w for w in BANNED_WORDS if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low)]
    return hits + [s for s in BANNED_SUBSTR if s in low]


@pytest.fixture
def demo(monkeypatch):
    sys.path.insert(0, DEMO)
    for m in ("app", "sample"):
        sys.modules.pop(m, None)
    app_mod = importlib.import_module("app")
    sys.path.remove(DEMO)
    guests = {"guest-river07": {"pw": "oak-river-moon-123", "exp": datetime.now(UTC) + timedelta(hours=1), "revoked": False}}
    calls = []

    def fake_bridge(path, payload):
        calls.append((path, payload))
        g = guests.get(payload.get("username"))
        if path == "verify":
            ok = bool(g) and g["pw"] == payload.get("password") and not g["revoked"] and g["exp"] > datetime.now(UTC)
        else:
            ok = bool(g) and not g["revoked"] and g["exp"] > datetime.now(UTC)
        return {"valid": ok, "expires_at": g["exp"].isoformat() if ok else None}
    monkeypatch.setattr(app_mod, "bridge", fake_bridge)
    app_mod._reset_for_tests()
    from fastapi.testclient import TestClient
    c = TestClient(app_mod.app, base_url="https://testserver")
    return app_mod, c, guests, calls


def _login(c, user="guest-river07", pw="oak-river-moon-123"):
    tok = c.get("/api/csrf").json()["data"]["token"]
    return c.post("/api/login", json={"username": user, "password": pw}, headers={"X-CSRF-Token": tok}), tok


def test_login_ok_cookie_flags_and_me(demo):
    _, c, _, _ = demo
    r, _ = _login(c)
    assert r.status_code == 200 and r.json()["data"]["username"] == "guest-river07"
    sc = r.headers.get("set-cookie", "")
    assert "sid=" in sc and "HttpOnly" in sc and "Secure" in sc and "SameSite=strict" in sc.replace("Strict", "strict")
    me = c.get("/api/me").json()["data"]
    assert 3000 < me["seconds_left"] <= 3600 and me["recheck_seconds"] == 60


def test_wrong_password_and_unknown_user_give_the_same_answer(demo):
    _, c, _, _ = demo
    a, _ = _login(c, pw="wrong")
    b, _ = _login(c, user="nobody", pw="wrong")
    assert a.status_code == b.status_code == 401 and a.json() == b.json() == {"ok": False, "data": None, "error": "login_failed"}


def test_csrf_required_on_login_and_logout(demo):
    _, c, _, _ = demo
    assert c.post("/api/login", json={"username": "guest-river07", "password": "oak-river-moon-123"}).status_code == 403
    c.get("/api/csrf")
    assert c.post("/api/login", json={"username": "x", "password": "y"}, headers={"X-CSRF-Token": "forged"}).status_code == 403
    _login(c)
    assert c.post("/api/logout").status_code == 403
    tok = c.get("/api/csrf").json()["data"]["token"]
    assert c.post("/api/login", json={}, headers={"X-CSRF-Token": tok, "Origin": "https://evil.example"}).status_code == 403


def test_rate_limit_and_lockout(demo):
    app_mod, c, _, _ = demo
    codes = [_login(c, pw=f"bad{i}")[0].status_code for i in range(7)]
    assert codes[:5] == [401] * 5 and codes[5] == 429
    app_mod._hits.clear()
    for i in range(10):                                  # 10 failures -> username locked even with the right password
        app_mod._hits.clear()
        _login(c, pw=f"bad{i}")
    app_mod._hits.clear()
    assert _login(c)[0].status_code == 429


def test_expiry_is_server_side(demo):
    app_mod, c, guests, _ = demo
    guests["guest-river07"]["exp"] = datetime.now(UTC) + timedelta(seconds=90)
    _login(c)
    sid = list(app_mod._sessions)[0]
    app_mod._sessions[sid]["ends_at"] = datetime.now(UTC) - timedelta(seconds=1)
    assert c.get("/api/me").json()["data"]["signed_in"] is False and c.get("/api/data/home").status_code == 401


def test_session_is_capped_at_two_hours(demo):
    _, c, guests, _ = demo
    guests["guest-river07"]["exp"] = datetime.now(UTC) + timedelta(hours=40)
    _login(c)
    assert c.get("/api/me").json()["data"]["seconds_left"] <= 7200


def test_revoke_ends_session_at_next_recheck(demo, monkeypatch):
    app_mod, c, guests, calls = demo
    _login(c)
    assert c.get("/api/data/home").status_code == 200
    guests["guest-river07"]["revoked"] = True
    assert c.get("/api/me").json()["data"]["signed_in"] is True   # inside the 60 s window: not re-checked yet
    sid = list(app_mod._sessions)[0]
    app_mod._sessions[sid]["checked_at"] -= timedelta(seconds=60)
    assert c.get("/api/me").json()["data"]["signed_in"] is False and c.get("/api/data/home").status_code == 401
    assert any(p == "session-check" for p, _ in calls)
    assert app_mod.recheck_seconds() == 60
    monkeypatch.setenv("DEMO_RECHECK_SECONDS", "600")
    assert app_mod.recheck_seconds() == 60                     # never longer than 60 s


def test_bridge_down_fails_closed_after_two_periods(demo, monkeypatch):
    app_mod, c, _, _ = demo
    _login(c)

    def down(path, payload):
        raise ConnectionError("x")
    monkeypatch.setattr(app_mod, "bridge", down)
    sid = list(app_mod._sessions)[0]
    app_mod._sessions[sid]["checked_at"] -= timedelta(seconds=61)
    assert c.get("/api/me").json()["data"]["signed_in"] is True
    app_mod._sessions[sid]["checked_at"] -= timedelta(seconds=70)
    assert c.get("/api/me").json()["data"]["signed_in"] is False
    tok = c.get("/api/csrf").json()["data"]["token"]
    assert c.post("/api/login", json={"username": "a", "password": "b"}, headers={"X-CSRF-Token": tok}).status_code == 503


def test_logout(demo):
    _, c, _, calls = demo
    _, tok = _login(c)
    r = c.post("/api/logout", headers={"X-CSRF-Token": tok})
    assert r.status_code == 200 and c.get("/api/me").json()["data"]["signed_in"] is False
    assert ("session-check", {"username": "guest-river07", "event": "logout"}) in calls


def test_data_needs_session_and_bad_ids(demo):
    _, c, _, _ = demo
    for p in ("/api/data/home", "/api/data/cells", "/api/data/cells/aurora", "/api/data/experiments", "/api/data/results", "/api/data/events",
              "/api/data/health"):
        assert c.get(p).status_code == 401
    _login(c)
    assert c.get("/api/data/cells/nope").status_code == 404
    assert c.get("/api/data/events?page=999").json()["data"]["items"] == []


HEADERS = {"content-security-policy": "default-src 'self'", "strict-transport-security": "max-age=", "x-frame-options": "DENY",
           "x-content-type-options": "nosniff", "referrer-policy": "no-referrer", "permissions-policy": "camera=()",
           "x-robots-tag": "noindex, nofollow"}


@pytest.mark.parametrize("path", ["/", "/app.js", "/app.css", "/robots.txt", "/api/me", "/api/csrf", "/nope", "/docs", "/openapi.json", "/redoc"])
def test_security_headers_everywhere_and_no_docs(demo, path):
    _, c, _, _ = demo
    r = c.get(path)
    for k, v in HEADERS.items():
        assert v in r.headers.get(k, ""), (path, k)
    if path in ("/docs", "/openapi.json", "/redoc", "/nope"):
        assert r.status_code == 404
    assert "unsafe-inline" not in r.headers["content-security-policy"] and "unsafe-eval" not in r.headers["content-security-policy"]


def test_robots_and_meta(demo):
    _, c, _, _ = demo
    assert "Disallow: /" in c.get("/robots.txt").text
    html = c.get("/").text
    assert 'name="robots" content="noindex, nofollow"' in html and "<title>SINDHU Intelligence</title>" in html
    assert "<script>" not in html and "style=" not in html                  # nothing inline (strict CSP)


def test_no_source_maps_or_listing(demo):
    _, c, _, _ = demo
    assert c.get("/app.js.map").status_code == 404 and c.get("/static/").status_code == 404 and c.get("/static/app.js").status_code == 404
    assert "sourceMappingURL" not in c.get("/app.js").text


# ------------------------------------------------------------------ banned content: static files, API answers, sample data
def test_static_files_have_no_banned_content():
    hits = {}
    for dp, _dn, fns in os.walk(os.path.join(DEMO, "static")):
        for fn in fns:
            h = banned_hits(open(os.path.join(dp, fn), encoding="utf-8").read())
            if h:
                hits[fn] = h
    assert not hits, hits


def test_api_answers_have_no_banned_content(demo):
    _, c, _, _ = demo
    _login(c)
    for p in ("/api/me", "/api/data/home", "/api/data/cells", "/api/data/cells/aurora", "/api/data/experiments", "/api/data/results",
              "/api/data/events?page=1", "/api/data/events?page=12", "/api/data/health", "/api/csrf", "/robots.txt", "/manifest.webmanifest"):
        assert not banned_hits(c.get(p).text), p
    for err in (_login(c, pw="x")[0].text, c.get("/nope").text):
        assert not banned_hits(err)


def test_server_code_and_names_are_neutral():
    for fn in ("sample.py",):
        assert not banned_hits(open(os.path.join(DEMO, fn), encoding="utf-8").read()), fn


def test_demo_folder_has_no_secrets_or_real_addresses():
    for dp, _dn, fns in os.walk(DEMO):
        for fn in fns:
            if fn.endswith((".pyc",)):
                continue
            t = open(os.path.join(dp, fn), encoding="utf-8", errors="replace").read()
            assert not re.search(r"eyJ[A-Za-z0-9_-]{20,}|sk_live|BEGIN [A-Z ]*PRIVATE|postgres(ql)?://|sb_secret|service_role", t), fn
            assert "sindhu-cloud-1.onrender.com" not in t and "yzxqebpkrqagjedksjqd" not in t, fn
    req = open(os.path.join(DEMO, "requirements.txt"), encoding="utf-8").read().lower()
    for dep in ("supabase", "psycopg", "telegram", "requests"):
        assert dep not in req


def test_sample_data_is_deterministic():
    sys.path.insert(0, DEMO)
    sys.modules.pop("sample", None)
    s1 = importlib.import_module("sample").DATA
    sys.modules.pop("sample", None)
    s2 = importlib.import_module("sample").DATA
    sys.path.remove(DEMO)
    assert s1 == s2 and len(s1["cells"]) == 6 and len(s1["experiments"]) == 18
    assert all(5 <= v <= 95 for e in s1["experiments"] for v in e["scores"])


def test_spoofed_forwarded_for_does_not_bypass_rate_limit(demo):
    _, c, _, _ = demo
    codes = []
    for i in range(7):
        tok = c.get("/api/csrf").json()["data"]["token"]
        codes.append(c.post("/api/login", json={"username": "guest-river07", "password": f"bad{i}"},
                            headers={"X-CSRF-Token": tok, "X-Forwarded-For": f"10.0.0.{i}, 203.0.113.9"}).status_code)
    assert 429 in codes
