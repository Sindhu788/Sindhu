"""Web demo guests (real server side): lifecycle, bcrypt, bridge auth / shape / rate limit, Telegram commands, isolation from MAIN."""
import re
from datetime import datetime, timedelta, timezone

import bcrypt
import pytest

from paper_trading import telegram_commands as TC
from paper_trading import web_guests as W
from sindhu_web.api import demo_bridge as BR

UTC = timezone.utc
NOW = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
SECRET = "s" * 64


@pytest.fixture
def db(test_db, monkeypatch):
    W._ready[0] = None
    BR._reset_for_tests()
    sent = []
    monkeypatch.setattr(W, "_notify", lambda text: sent.append(text))
    return sent


def test_create_hash_and_password_shape(db):
    u, pw, exp = W.create(2, now=NOW)
    assert re.fullmatch(r"guest-[a-z]+\d\d", u) and re.fullmatch(r"[a-z]+-[a-z]+-[a-z]+-\d{3}", pw)
    assert exp - NOW == timedelta(hours=2)
    h = W._rows("SELECT password_hash FROM demo_guests WHERE username = ?", (u,))[0]["password_hash"]
    assert pw not in h and h.startswith("$2b$12$") and bcrypt.checkpw(pw.encode(), h.encode())


def test_verify_ok_wrong_expired_revoked_and_notify(db):
    u, pw, exp = W.create(1, now=NOW)
    r = W.verify(u, pw, ip="1.2.3.4", now=NOW + timedelta(minutes=5))
    assert r == {"valid": True, "expires_at": exp.isoformat()}
    assert db and u in db[0] and "logged in" in db[0]
    assert W.verify(u, "wrong", now=NOW)["valid"] is False
    assert W.verify("nobody", pw, now=NOW) == {"valid": False, "expires_at": None}
    assert W.verify(u, pw, now=NOW + timedelta(hours=2))["valid"] is False          # expired
    assert W.session_check(u, now=NOW + timedelta(minutes=10))["valid"] is True
    assert W.revoke(u, now=NOW)
    assert W.verify(u, pw, now=NOW + timedelta(minutes=1))["valid"] is False
    assert W.session_check(u, now=NOW + timedelta(minutes=1))["valid"] is False
    g = W._rows("SELECT * FROM demo_guests WHERE username = ?", (u,))[0]
    assert g["login_count"] == 1 and g["last_login_at"]
    kinds = [e["event"] for e in W._rows("SELECT event FROM demo_guest_events WHERE username = ?", (u,))]
    assert {"created", "login_ok", "login_fail", "revoked"} <= set(kinds)


def test_max_five_extend_and_revoke_all(db):
    users = [W.create(1, now=NOW)[0] for _ in range(5)]
    with pytest.raises(PermissionError):
        W.create(1, now=NOW)
    exp = W.extend(users[0], 72, now=NOW)
    assert exp - NOW == timedelta(hours=72)
    assert W.extend(users[0], 500, now=NOW) - NOW == timedelta(hours=72)
    assert sorted(W.revoke_all(now=NOW)) == sorted(users)
    assert W.active(NOW) == []
    assert W.extend(users[0], 2, now=NOW) is None


# ------------------------------------------------------------------ bridge
@pytest.fixture
def client(test_db, monkeypatch):
    from sindhu_web import security
    monkeypatch.setattr(security, "CLOUD_MODE", True)
    monkeypatch.setenv("DEMO_BRIDGE_SECRET", SECRET)
    monkeypatch.setattr(W, "_notify", lambda text: None)
    W._ready[0] = None
    BR._reset_for_tests()
    from fastapi.testclient import TestClient
    from cloud_runtime.app import app
    return TestClient(app)


def test_bridge_auth_and_shape(client):
    u, pw, _ = W.create(1)
    url = "/api/demo-bridge/verify"
    assert client.post(url, json={"username": u, "password": pw}).status_code == 401
    assert client.post(url, json={"username": u, "password": pw}, headers={"X-Demo-Bridge-Secret": "x" * 64}).status_code == 401
    r = client.post(url, json={"username": u, "password": pw}, headers={"X-Demo-Bridge-Secret": SECRET})
    assert r.status_code == 200 and set(r.json()) == {"valid", "expires_at"} and r.json()["valid"] is True
    bad = client.post(url, json={"username": u, "password": "nope"}, headers={"X-Demo-Bridge-Secret": SECRET}).json()
    assert bad == {"valid": False, "expires_at": None}
    sc = client.post("/api/demo-bridge/session-check", json={"username": u, "event": "logout"}, headers={"X-Demo-Bridge-Secret": SECRET})
    assert sc.status_code == 200 and set(sc.json()) == {"valid", "expires_at"}
    assert client.get(url).status_code in (404, 405)


def test_bridge_off_without_secret(client, monkeypatch):
    monkeypatch.setenv("DEMO_BRIDGE_SECRET", "")
    assert client.post("/api/demo-bridge/verify", json={}, headers={"X-Demo-Bridge-Secret": ""}).status_code == 503


def test_bridge_rate_limit(client, monkeypatch):
    monkeypatch.setattr(BR, "RATE_PER_MIN", 3)
    h = {"X-Demo-Bridge-Secret": SECRET}
    codes = [client.post("/api/demo-bridge/session-check", json={"username": "x"}, headers=h).status_code for _ in range(5)]
    assert codes[:3] == [200, 200, 200] and 429 in codes[3:]


def test_bridge_does_not_open_other_routes(client):
    assert client.get("/api/demo-bridge/anything").status_code == 404
    assert client.get("/api/wallets", headers={"X-Demo-Bridge-Secret": SECRET}).status_code in (401, 403, 404, 303, 307)


# ------------------------------------------------------------------ Telegram
def _msg(text, chat="42"):
    return {"message": {"chat": {"id": chat}, "text": text}}


def test_telegram_web_guest_commands(db, monkeypatch):
    sent = []
    monkeypatch.setattr(TC, "_reply", lambda chat_id, text: sent.append(text))
    monkeypatch.setattr(TC, "owner_chat_id", lambda: "42")
    monkeypatch.setenv("DEMO_WEB_URL", "https://example-demo.invalid")
    out = TC.handle_update(_msg("/guest_new 3"))
    assert "Username: guest-" in out and "Password: " in out and "https://example-demo.invalid" in out
    u = re.search(r"Username: (\S+)", out).group(1)
    assert u in TC.handle_update(_msg("/guest_list"))
    assert "now expires" in TC.handle_update(_msg(f"/guest_extend {u} 5"))
    assert "revoked" in TC.handle_update(_msg(f"/guest_revoke {u}"))
    assert "No active web guest" in TC.handle_update(_msg(f"/guest_revoke {u}"))
    for _ in range(5):
        TC.handle_update(_msg("/guest_new"))
    assert "Cannot" in TC.handle_update(_msg("/guest_new"))
    assert "Revoked 5" in TC.handle_update(_msg("/guest_revoke_all"))
    assert TC.handle_update(_msg("/guest_new", chat="999")) is None
    assert "/guest_code" in TC._help_reply()
