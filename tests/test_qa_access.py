"""GRAND2 M1: QA link. Read-only, expiring, masked, hashed, revocable, owner-only creation."""
from datetime import datetime, timedelta, timezone

import pytest
from tests.test_p2_private_access import pa, client, _owner  # noqa: F401  (fixtures)


def _make(client, minutes=60):
    h = _owner(client)
    r = client.post("/api/qa-links", json={"minutes": minutes}, headers=h)
    assert r.status_code == 200, r.text
    client.cookies.clear()
    return r.json()


def _open(client, url):
    path = "/qa/" + url.rsplit("/qa/", 1)[1]
    r = client.get(path)
    assert r.status_code == 303 and r.headers["location"] == "/"
    return r


def test_token_is_hashed_and_shown_once(client):
    from sindhu_web import qa_access as qa
    d = _make(client)
    token = d["url"].rsplit("/", 1)[1]
    rows = qa._rows("SELECT * FROM qa_links")
    assert len(rows) == 1 and token not in str(rows[0]) and rows[0]["token_hash"] == qa.token_hash(token)
    h = _owner(client)
    assert token not in client.get("/api/qa-links", headers=h).text


def test_only_30_60_120(client):
    h = _owner(client)
    assert client.post("/api/qa-links", json={"minutes": 5}, headers=h).status_code == 400
    assert client.post("/api/qa-links", json={"minutes": 1440}, headers=h).status_code == 400


def test_unknown_token_is_neutral_404(client):
    assert client.get("/qa/" + "z" * 64).status_code == 404


def test_qa_reads_all_but_every_write_is_403(client):
    d = _make(client)
    _open(client, d["url"])
    assert client.get("/api/auth/status").json()["logged_in"] is True
    assert client.get("/").status_code == 200                       # the app page itself
    for path in ("/api/summary", "/api/school/overview", "/api/v5/wallets"):
        assert client.get(path).status_code in (200, 404, 500), path   # reachable (not 401/403); content depends on seed
        assert client.get(path).status_code not in (401, 403), path
    for m in ("post", "put", "patch", "delete"):
        r = client.request(m.upper(), "/api/settings", json={"x": 1})
        assert r.status_code == 403, m
    assert client.post("/api/qa-links", json={"minutes": 30}).status_code == 403
    assert client.get("/api/qa-links").status_code == 403           # cannot even list/see access management
    assert client.get("/api/guest-links").status_code == 403


def test_qa_cannot_create_or_revoke_access(client):
    d = _make(client)
    _open(client, d["url"])
    assert client.post(f"/api/qa-links/{d['id']}/revoke").status_code == 403
    assert client.post("/api/guest-links", json={"label": "x"}).status_code == 403
    assert client.post("/api/guest-links/revoke-all").status_code == 403


def test_expiry(client):
    from sindhu_web import qa_access as qa
    d = _make(client)
    _open(client, d["url"])
    old = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
    qa._exec("UPDATE qa_links SET expires_at = ?", (old,))
    qa._cache.clear()
    assert client.get("/api/auth/status").json()["logged_in"] is False   # no session any more
    assert client.get("/qa/" + d["url"].rsplit("/", 1)[1]).status_code == 404   # link dead


def test_revoke_bites_immediately(client):
    from sindhu_web import qa_access as qa
    d = _make(client)
    _open(client, d["url"])
    assert client.get("/api/auth/status").status_code == 200
    h = _owner(client)
    c2 = client
    saved = dict(client.cookies)
    assert c2.post(f"/api/qa-links/{d['id']}/revoke", headers=h).status_code == 200
    qa._cache.clear()
    client.cookies.clear()
    for k, v in saved.items():
        if k == "sx_qa":
            client.cookies.set(k, v)
    assert client.get("/api/auth/status").json()["logged_in"] is False


def test_masking_removes_secrets():
    from sindhu_web import qa_access as qa
    obj = {"ok": 1, "api_key": "AbCdEf123456", "nested": {"telegram_chat_id": "987654321", "password_hash": "x" * 40, "name": "ok"},
           "list": [{"bot_token": "123456789:" + "A" * 35}], "note": "token 123456789:" + "B" * 35 + " end",
           "db": "postgresql://user:pw@host/db", "flag_token": False}
    m = qa.mask(obj)
    s = str(m)
    for bad in ("AbCdEf123456", "987654321", "A" * 35, "B" * 35, "user:pw@host"):
        assert bad not in s
    assert m["ok"] == 1 and m["nested"]["name"] == "ok" and m["flag_token"] is False


def test_use_is_logged_and_masked_in_log(client):
    from sindhu_web import qa_access as qa
    d = _make(client)
    token = d["url"].rsplit("/", 1)[1]
    _open(client, d["url"])
    client.get("/api/auth/status")
    client.post("/api/settings", json={})
    uses = qa.recent_uses()
    assert any(u["method"] == "POST" and u["status"] == 403 for u in uses)
    assert token not in str(uses)
    assert qa._rows("SELECT uses, first_used_at FROM qa_links")[0]["uses"] == 1


def test_guest_still_blocked_and_owner_unaffected(client):
    h = _owner(client)
    assert client.get("/api/qa-links", headers=h).status_code == 200
    client.cookies.clear()
    assert client.get("/api/summary").status_code in (401, 404)
