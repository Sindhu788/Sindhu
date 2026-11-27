"""Prompt 2 (P2-10): private entry link, access code, guest links. Neutral 404 matrix, headers, rate limits, hashing, guest 403 matrix,
cookie flags, token removal from the URL, fail-safe when the env vars are unset, existing login still works."""
import re

import pytest
from fastapi.testclient import TestClient

TOKEN = "T" * 48 + "abcd_-"
CODE = "open-sesame-77"
BROWSER = {"origin": "http://testserver", "sec-fetch-site": "same-origin"}


@pytest.fixture
def pa(test_db, monkeypatch, tmp_path):
    from sindhu_web import security, auth, assets, private_access
    monkeypatch.setattr(auth, "_CRED_FILE", f"p2_{tmp_path.name}.json")
    monkeypatch.setattr(auth, "_SESSIONS_FILE", f"p2s_{tmp_path.name}.json")
    monkeypatch.setattr(security, "_is_lan_client", lambda h: True)
    monkeypatch.delenv("SINDHU_ENTRY_TOKEN", raising=False)
    monkeypatch.delenv("SINDHU_ENTRY_CODE", raising=False)
    assets.reset()
    private_access._reset_for_tests()
    return private_access


@pytest.fixture
def client(pa):
    import cloud_runtime.app as cloud
    return TestClient(cloud.app, follow_redirects=False)


def _private(monkeypatch, code=True):
    monkeypatch.setenv("SINDHU_ENTRY_TOKEN", TOKEN)
    if code:
        monkeypatch.setenv("SINDHU_ENTRY_CODE", CODE)


def _owner(client):
    from sindhu_web import auth
    client.cookies.set(auth.SESSION_COOKIE, auth.create_session())
    return {"X-Sindhu-Token": client.get("/api/token").json()["token"]}


# ---------------------------------------------------------------- P2-2 headers and robots
def test_robots_disallow_and_noindex_headers_everywhere(client):
    assert "Disallow: /" in client.get("/robots.txt").text
    for path in ("/robots.txt", "/health", "/login", "/nothing-here", "/"):
        r = client.get(path)
        assert "noindex" in r.headers.get("x-robots-tag", ""), path
        assert r.headers.get("referrer-policy") == "no-referrer", path
        assert "no-store" in r.headers.get("cache-control", "") or path == "/robots.txt", path
        assert r.headers.get("x-frame-options") == "DENY", path


# ---------------------------------------------------------------- P2-3 neutral public face
def test_unknown_paths_and_other_pages_are_the_same_neutral_404(client):
    a, b, c = client.get("/ui-kit"), client.get("/wp-admin"), client.get("/legacy")
    assert a.status_code == b.status_code == c.status_code == 404
    assert a.text == b.text == c.text == "Not found"
    assert a.headers["content-type"] == b.headers["content-type"]


def test_root_goes_to_sign_in_only_while_the_private_link_is_off(client):
    for method in ("GET", "HEAD"):
        r = client.request(method, "/")
        assert r.status_code == 303 and r.headers["location"] == "/login", method
        assert r.content == b"", method                                        # the redirect itself says nothing about the site
        assert "no-store" in r.headers.get("cache-control", ""), method
    r = client.post("/")
    assert r.status_code != 303 and "location" not in r.headers
    from sindhu_web import auth
    client.cookies.set(auth.SESSION_COOKIE, "expired-or-forged")
    assert client.get("/").headers["location"] == "/login"
    assert client.get("/login").status_code == 200                             # no redirect loop


def test_root_stays_the_neutral_404_while_the_private_link_is_on(client, monkeypatch):
    _private(monkeypatch)
    unknown = client.get("/zzz")
    for method in ("GET", "HEAD"):
        r = client.request(method, "/")
        assert r.status_code == 404 and "location" not in r.headers, method
    assert (client.get("/").status_code, client.get("/").text) == (unknown.status_code, unknown.text)
    assert client.get(f"/enter/{TOKEN}").status_code == 303                    # even with an entry pass, "/" says nothing
    assert client.get("/").status_code == 404


# ---------------------------------------------------------------- P2-4 / P2-5 entry link + access code
def test_wrong_and_missing_entry_token_are_identical_404s(client, monkeypatch):
    _private(monkeypatch)
    unknown = client.get("/zzz")
    for p in ("/enter/wrong", "/enter/" + "x" * 60, "/enter/", "/access", "/login", "/api/auth/csrf", "/api/auth/status"):
        r = client.get(p)
        assert (r.status_code, r.text) == (unknown.status_code, unknown.text), p


def test_full_entry_flow_token_leaves_url_and_cookie_flags(client, monkeypatch):
    _private(monkeypatch)
    r = client.get(f"/enter/{TOKEN}")
    assert r.status_code == 303 and r.headers["location"] == "/access" and TOKEN not in r.headers["location"]
    sc = r.headers["set-cookie"].lower()
    assert "httponly" in sc and "samesite=strict" in sc
    assert client.get("/login").status_code == 404                     # code not given yet
    bad = client.post("/access", data={"code": "nope"})
    assert bad.status_code == 200 and "Incorrect" in bad.text
    ok = client.post("/access", data={"code": CODE})
    assert ok.status_code == 303 and ok.headers["location"] == "/login"
    assert client.get("/login").status_code == 200
    assert client.get("/api/auth/csrf").status_code == 200


def test_access_code_rate_limit_ip_and_global(client, monkeypatch, pa):
    _private(monkeypatch)
    client.get(f"/enter/{TOKEN}")
    for _ in range(5):
        client.post("/access", data={"code": "wrong"})
    r = client.post("/access", data={"code": CODE})                   # right code, but this IP is locked out
    assert r.status_code == 404
    pa._reset_for_tests()
    # 20 wrong codes in total lock everybody (different IPs)
    for i in range(20):
        client.get(f"/enter/{TOKEN}")
        client.post("/access", data={"code": "wrong"}, headers={"x-forwarded-for": f"10.0.0.{i}"})
    client.get(f"/enter/{TOKEN}")
    assert client.post("/access", data={"code": CODE}, headers={"x-forwarded-for": "10.9.9.9"}).status_code == 404


def test_token_without_code_goes_straight_to_login(client, monkeypatch):
    _private(monkeypatch, code=False)
    r = client.get(f"/enter/{TOKEN}")
    assert r.headers["location"] == "/login"
    assert client.get("/login").status_code == 200


def test_failsafe_when_token_unset_or_short(client, monkeypatch):
    assert client.get("/login").status_code == 200                      # unset: old behaviour
    monkeypatch.setenv("SINDHU_ENTRY_TOKEN", "short")
    assert client.get("/login").status_code == 200                      # too short: ignored, not a lockout
    assert client.get("/enter/short").status_code == 404
    from sindhu_web import private_access as p
    w = p.status_fields()["private_access"]["warnings"]
    assert any("SINDHU_ENTRY_TOKEN" in x for x in w)
    assert TOKEN not in str(p.status_fields())


def test_existing_session_keeps_working_in_token_mode(client, monkeypatch):
    _private(monkeypatch)
    _owner(client)
    assert client.get("/health/details").status_code == 200
    assert client.get("/").status_code == 200
    d = client.get("/health/details").json()
    assert d["private_access"]["entry_token_set"] is True and CODE not in str(d)


# ---------------------------------------------------------------- P2-6 guest links
def test_guest_link_create_hashes_and_never_stores_plain_text(client, pa):
    row, token, password = pa.create_link("Ali", "1h", 3)
    assert row["token_hash"] != token and token not in str(row) and password not in str(row)
    assert row["password_hash"].startswith("scrypt$") and password not in row["password_hash"]
    assert len(token) >= 48 and len(password) >= 12
    stored = pa._rows("SELECT * FROM guest_links")
    assert token not in str(stored) and password not in str(stored)
    assert "token_hash" not in str(pa.list_links()) and token not in str(pa.list_links())
    with pytest.raises(ValueError):
        pa.create_link("x", "2d", 1)
    assert pa.create_link("x", "30m", 99)[0]["max_uses"] == 5            # capped


def _guest_login(client, pa, ttl="1h", uses=1):
    row, token, pw = pa.create_link("Ali", ttl, uses)
    assert client.get(f"/g/{token}").headers["location"] == "/guest-access"
    r = client.post("/guest-access", data={"password": pw})
    assert r.status_code == 303 and r.headers["location"] == "/guest"
    return row, token, pw


def test_guest_flow_read_only_and_403_matrix(client, pa):
    _guest_login(client, pa)
    assert client.get("/guest").status_code == 200
    assert client.get("/guest.js").status_code == 200
    v = client.get("/api/guest/view")
    assert v.status_code == 200 and {"equity", "cash", "open", "closed"} <= set(v.json())
    assert "strategy" not in v.text.lower() and "token" not in v.text.lower()
    for method, path in (("get", "/api/wallet"), ("get", "/api/guest-links"), ("post", "/api/guest-links"), ("post", "/api/wallet/unpause/x"),
                         ("get", "/health/details"), ("get", "/api/token"), ("get", "/"), ("get", "/legacy"), ("get", "/api/settings"),
                         ("post", "/api/auth/logout"), ("get", "/static/js/app.js"),
                         ("post", "/api/guest/view")):
        r = getattr(client, method)(path)
        assert r.status_code == 403, (method, path, r.status_code)
    # nothing leaks through headers either
    r = client.get("/api/guest/view")
    assert r.headers["x-robots-tag"].startswith("noindex")


def test_guest_cannot_use_owner_endpoints_even_with_the_csrf_token(client, pa):
    _guest_login(client, pa)
    assert client.post("/api/guest-links", json={"label": "x", "ttl": "1h", "max_uses": 1}, headers={"X-Sindhu-Token": "guess"}).status_code == 403


def test_wrong_password_three_times_locks_the_link(client, pa):
    row, token, pw = pa.create_link("Bob", "1h", 2)
    client.get(f"/g/{token}")
    assert client.post("/guest-access", data={"password": "x1"}).status_code == 200
    assert client.post("/guest-access", data={"password": "x2"}).status_code == 200
    assert client.post("/guest-access", data={"password": "x3"}).status_code == 404          # locked now
    assert client.get(f"/g/{token}").status_code == 404
    assert pa.link_state(pa.get_link(row["id"])) == "locked"
    assert any(n["kind"] == "locked" for n in pa.notices())


def test_dead_links_are_the_same_404_as_unknown(client, pa):
    unknown = client.get("/g/" + "q" * 60)
    row, token, pw = pa.create_link("Dead", "1h", 1)
    pa.revoke(row["id"])
    r = client.get(f"/g/{token}")
    assert (r.status_code, r.text) == (unknown.status_code, unknown.text) == (404, "Not found")
    row2, token2, _ = pa.create_link("Old", "30m", 1)
    pa._exec("UPDATE guest_links SET expires_at = ? WHERE id = ?", ("2000-01-01T00:00:00+00:00", row2["id"]))
    r2 = client.get(f"/g/{token2}")
    assert (r2.status_code, r2.text) == (404, "Not found")
    assert any(n["kind"] == "failed_attempt" for n in pa.notices())


def test_max_uses_one_second_use_is_refused(client, pa, monkeypatch):
    row, token, pw = _guest_login(client, pa, uses=1)
    c2 = TestClient(client.app, follow_redirects=False)
    assert c2.get(f"/g/{token}").status_code == 404                       # the single use is spent


def test_revoke_cuts_an_open_guest_session_within_seconds(client, pa):
    row, _, _ = _guest_login(client, pa)
    assert client.get("/api/guest/view").status_code == 200
    pa.revoke(row["id"])
    pa._cache.clear()
    assert client.get("/api/guest/view").status_code in (401, 403, 404)


def test_guest_cookie_flags_and_tampering(client, pa):
    row, token, pw = pa.create_link("Ali", "1h", 1)
    client.get(f"/g/{token}")
    r = client.post("/guest-access", data={"password": pw})
    sc = " ".join(h.lower() for h in r.headers.get_list("set-cookie"))
    assert "sx_guest=" in sc and "httponly" in sc and "samesite=strict" in sc
    client.cookies.set("sx_guest", "9999999999|" + row["id"] + "|" + "0" * 64)       # forged signature
    assert client.get("/api/guest/view").status_code in (401, 403)


# ---------------------------------------------------------------- P2-8 owner API
def test_owner_creates_lists_and_revokes(client, pa):
    h = _owner(client)
    r = client.post("/api/guest-links", json={"label": "Ali", "ttl": "1d", "max_uses": 2}, headers=h)
    assert r.status_code == 200
    j = r.json()
    assert re.search(r"/g/[A-Za-z0-9_\-]{48,}$", j["url"]) and len(j["password"]) >= 12
    lst = client.get("/api/guest-links").json()
    assert lst["links"][0]["label"] == "Ali" and j["password"] not in str(lst) and j["url"].split("/g/")[1] not in str(lst)
    assert client.post(f"/api/guest-links/{j['id']}/revoke", headers=h).status_code == 200
    assert client.get("/api/guest-links").json()["links"][0]["status"] == "revoked"
    assert client.post("/api/guest-links", json={"label": "x", "ttl": "9y", "max_uses": 1}, headers=h).status_code == 400
    assert client.post("/api/guest-links/revoke-all", headers=h).json()["revoked"] == 0


# ---------------------------------------------------------------- P2-9 notices
def test_notices_for_open_expiry_and_five_minutes(client, pa):
    row, token, pw = _guest_login(client, pa)
    assert any(n["kind"] == "opened" for n in pa.notices())
    from datetime import datetime, timedelta, timezone
    soon = (datetime.now(timezone.utc) + timedelta(minutes=4)).isoformat()
    pa._exec("UPDATE guest_links SET expires_at = ? WHERE id = ?", (soon, row["id"]))
    pa.tick()
    assert any(n["kind"] == "expires_soon" for n in pa.notices())
    pa._exec("UPDATE guest_links SET expires_at = ? WHERE id = ?", ("2000-01-01T00:00:00+00:00", row["id"]))
    pa.tick()
    pa.tick()
    kinds = [n["kind"] for n in pa.notices()]
    assert kinds.count("expired") == 1 and kinds.count("expires_soon") == 1
    assert all(pw not in n["text"] and token not in n["text"] for n in pa.notices())


def test_notice_text_has_utc_and_pkt(pa):
    assert re.search(r"\d{2}:\d{2} UTC \(\d{2}:\d{2} PKT\)", pa.utc_pkt())


def test_guest_pages_are_a_neutral_404_for_a_stranger(client):
    base = client.get("/nothing-here")
    for path in ("/guest", "/guest.js"):
        r = client.get(path)
        assert r.status_code == 404 and r.text == base.text, path
