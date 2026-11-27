"""Mobile P1 tests: heartbeat/alerts/backfill (A), sealed fresh data (B), backup + restore check (C), mobile API (D), pairing/auth (E),
existing private access unchanged. Every test uses a fresh temp SQLite database; nothing here can send a Telegram message."""
import gzip
import json
import os
import re
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import m1_watch, m1_fresh, m1_backup
from sindhu_web import mobile_auth as MA

UTC = timezone.utc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def db(test_db, monkeypatch):
    m1_watch._ready[0] = None; m1_fresh._ready[0] = None; m1_backup._ready[0] = None
    MA._reset_for_tests()
    from sindhu_web.api import mobile_v1
    mobile_v1.clear_snapshots()
    yield test_db
    mobile_v1.wait_background()
    MA._reset_for_tests()


def kl(day0, n, step_ms=86400_000, price=100.0):
    """Fake Binance klines [open_time, o, h, l, c, v, close_time] ending with the candle that opens on day0 + n - 1."""
    t0 = int(datetime.strptime(day0, "%Y-%m-%d").replace(tzinfo=UTC).timestamp() * 1000)
    out = []
    for i in range(n):
        ot = t0 + i * step_ms
        p = price + i
        out.append([ot, str(p), str(p + 2), str(p - 2), str(p + 1), "10", ot + step_ms - 1])
    return out


# ------------------------------------------------------------------ A: heartbeat, dedupe, recovery, checks
def test_heartbeat_and_alert_dedupe_reminder_recovery(db):
    sent = []
    t0 = datetime(2026, 11, 20, 4, 0, tzinfo=UTC)
    m1_watch.heartbeat("test", t0)
    assert m1_watch.kv_get("last_heartbeat")["at"] == t0.isoformat()
    bad = [{"code": "tracker", "title": "Shadow tracker record missing", "ok": False, "detail": "no record"}]
    assert len(m1_watch.process_alerts(bad, t0, sent.append)) == 1
    assert m1_watch.process_alerts(bad, t0 + timedelta(hours=1), sent.append) == []          # same problem: no repeat
    assert len(m1_watch.process_alerts(bad, t0 + timedelta(hours=6, minutes=1), sent.append)) == 1   # reminder after 6 h
    assert len(m1_watch.open_alerts()) == 1
    good = [dict(bad[0], ok=True, detail="fixed")]
    rec = m1_watch.process_alerts(good, t0 + timedelta(hours=7), sent.append)
    assert len(rec) == 1 and "recovered" in rec[0]
    assert m1_watch.open_alerts() == [] and len(sent) == 3


def test_market_data_check_uses_closed_candles():
    now = datetime(2026, 11, 20, 6, 0, tzinfo=UTC)
    ok, _ = m1_watch.check_market_data(now, kl("2026-11-17", 4))          # 17,18,19 closed, 20 still open
    assert ok
    ok, detail = m1_watch.check_market_data(now, kl("2026-11-16", 3))     # last closed = 18 -> stale
    assert not ok and "2026-11-18" in detail


def test_errors_check_ignores_coingecko(db):
    from paper_trading import log_volume
    m1_watch.kv_set("last_error_seq", log_volume._err_seq[0])
    log_volume.note_error_text("ERROR CoinGecko HTTPError fallback used")
    assert m1_watch.check_errors(datetime.now(UTC))[0]
    log_volume.note_error_text("ERROR something real broke")
    ok, detail = m1_watch.check_errors(datetime.now(UTC))
    assert not ok and "1 new ERROR" in detail
    assert m1_watch.check_errors(datetime.now(UTC))[0]                     # counted once


def test_daily_summary_once_per_day(db):
    sent = []
    now = datetime(2026, 11, 20, 3, 5, tzinfo=UTC)
    res = [{"code": "x", "title": "X", "ok": True, "detail": ""}]
    assert "All OK" in m1_watch.daily_summary(now, sent.append, res)
    assert m1_watch.daily_summary(now + timedelta(hours=2), sent.append, res) is None
    assert m1_watch.daily_summary(datetime(2026, 11, 21, 2, 0, tzinfo=UTC), sent.append, res) is None   # before 03:00 UTC
    assert len(sent) == 1


def test_backfill_uses_same_code_never_edits_rows(db):
    from paper_trading import p13_shadow as sh
    import pandas as pd
    import numpy as np
    k = {a: kl("2025-09-01", 450) for a in ("BTC", "ETH")}          # last candle opens 2026-11-24
    first = m1_watch._fetch_for_day("2026-11-19", k)
    assert sh.run_daily(datetime(2026, 11, 19, 0, 30, tzinfo=UTC), first)["status"] == "recorded"
    with sh._conn() as c:
        before = c.execute("SELECT key, payload FROM p13_shadow WHERE day = '2026-11-19' ORDER BY key").fetchall()
    done = m1_watch.backfill_missing(datetime(2026, 11, 22, 5, 0, tzinfo=UTC), k, send=lambda m: None)
    assert done == ["2026-11-20", "2026-11-21"]
    assert sh.has_day("2026-11-20") and sh.has_day("2026-11-21") and not sh.has_day("2026-11-22")
    with sh._conn() as c:
        after = c.execute("SELECT key, payload FROM p13_shadow WHERE day = '2026-11-19' ORDER BY key").fetchall()
    assert [tuple(r) for r in before] == [tuple(r) for r in after]
    assert m1_watch.backfilled_days() == ["2026-11-20", "2026-11-21"]
    # the backfilled day equals what the live run would have produced with the same closed candles
    live = m1_watch._fetch_for_day("2026-11-20", k)()
    assert str(live[0].index[-1].date()) == "2026-11-19" and live[2] == "2026-11-20"
    assert m1_watch.backfill_missing(datetime(2026, 11, 22, 6, 0, tzinfo=UTC), k, send=lambda m: None) == []   # idempotent


def test_health_snapshot_fields(db):
    h = m1_watch.health()
    for key in ("service_up", "last_heartbeat", "last_tracker_record", "last_fresh_candle", "last_backup", "open_alerts", "deploy_commit"):
        assert key in h
    assert "token" not in json.dumps(h).lower()


# ------------------------------------------------------------------ B: fresh data + seal
def test_fresh_collect_append_only_and_conflict_logged(db):
    now = datetime(2026, 11, 10, 1, 0, tzinfo=UTC)
    calls = []

    def fake(symbol, tf, start_time_ms=None, limit=1000):
        calls.append(symbol)
        step = m1_fresh.TFS[tf]
        return [r for r in kl("2026-11-05", 6 if tf == "1d" else 31, step) if r[0] >= start_time_ms]
    r = m1_fresh.collect(now, fake, coins=["BTC", "RNDR"])
    assert r["added"] == 2 * (5 + 30) and r["conflicts"] == 0
    assert "RENDERUSDT" in calls and "RNDRUSDT" not in calls
    assert m1_fresh.collect(now, fake, coins=["BTC", "RNDR"])["added"] == 0           # idempotent
    with m1_fresh._conn() as c:
        c.execute("UPDATE market_candles_fresh SET checksum = 'x' WHERE symbol='BTC' AND tf='1d' AND open_time = (SELECT MAX(open_time) FROM market_candles_fresh WHERE symbol='BTC' AND tf='1d')")
    # an overlapping re-fetch with different numbers keeps the first row and logs the conflict
    with m1_fresh._conn() as c:
        last = c.execute("SELECT MAX(open_time) FROM market_candles_fresh WHERE symbol='BTC' AND tf='1d'").fetchone()[0]
        ot = int(last)
        c.execute("DELETE FROM market_candles_fresh WHERE symbol='BTC' AND tf='1d' AND open_time > ?", (ot - 86400_000 * 2,))
        c.execute("INSERT INTO market_candles_fresh (symbol, tf, open_time, checksum) VALUES ('BTC','1d',?, 'first')", (ot,))
    r2 = m1_fresh.collect(now + timedelta(days=1), fake, coins=["BTC"])
    assert r2["conflicts"] >= 1
    with m1_fresh._conn() as c:
        kept = c.execute("SELECT checksum FROM market_candles_fresh WHERE symbol='BTC' AND tf='1d' AND open_time = ?", (ot,)).fetchone()[0]
    assert kept == "first"
    g = m1_fresh.gap_report(now)
    assert g["coins_total"] == len(m1_fresh.COINS) and any(x.startswith("ETH(") for x in g["gaps"])
    assert m1_fresh.last_candle_day() == "2026-11-10"


def test_fresh_data_is_sealed_by_default(db, monkeypatch):
    monkeypatch.delenv("SINDHU_FRESH_UNSEAL", raising=False)
    with pytest.raises(m1_fresh.FreshDataSealed):
        m1_fresh.read_fresh("BTC")
    monkeypatch.setenv("SINDHU_FRESH_UNSEAL", "1")              # the flag alone is not enough: a registered pre-registration is needed
    monkeypatch.setattr(m1_fresh, "UNSEAL_FILE", os.path.join(ROOT, "docs", "backtests", "NO_SUCH_FILE.json"))
    with pytest.raises(m1_fresh.FreshDataSealed):
        m1_fresh.read_fresh("BTC")


def test_fresh_unseals_only_with_matching_prereg(db, monkeypatch, tmp_path):
    root = tmp_path / "repo"; (root / "docs" / "backtests").mkdir(parents=True)
    pre = root / "docs" / "PRE.md"; pre.write_text("frozen plan\n")
    import hashlib
    reg = root / "docs" / "backtests" / "FRESH_UNSEAL.json"
    reg.write_text(json.dumps({"prereg_file": "docs/PRE.md", "prereg_sha256": hashlib.sha256(b"frozen plan\n").hexdigest()}))
    monkeypatch.setattr(m1_fresh, "UNSEAL_FILE", str(reg))
    monkeypatch.setenv("SINDHU_FRESH_UNSEAL", "1")
    assert m1_fresh.unseal_status()[0]
    assert m1_fresh.read_fresh("BTC") == []
    pre.write_text("changed after the fact\n")
    assert not m1_fresh.unseal_status()[0]


def test_research_code_cannot_read_fresh_table():
    """No research / backtest / strategy code may touch market_candles_fresh: read_fresh() in m1_fresh is the only door."""
    bad = []
    for top in ("research", "backtest_engine", "evolution_engine", "strategies", "sindhu_strategy", "school", "self_learning_engine"):
        for dp, _, fs in os.walk(os.path.join(ROOT, top)):
            for f in fs:
                if f.endswith(".py") and "market_candles_fresh" in open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read():
                    bad.append(os.path.join(dp, f))
    assert bad == []


def test_fresh_universe_matches_research_universe():
    line = [l for l in open(os.path.join(ROOT, "research", "p12", "run.py"), encoding="utf-8") if l.startswith("COINS")][0]
    assert line.split('"')[1].split() == m1_fresh.COINS


# ------------------------------------------------------------------ C: backup + restore check
def test_backup_manifest_restore_and_retention(db, tmp_path):
    from paper_trading import p13_shadow as sh
    sh.ensure()
    MA.new_pairing_code()                                       # an auth row exists: it must NOT be in the backup
    for i in range(10):
        r = m1_backup.run_backup(datetime(2026, 11, 1 + i, 1, 0, tzinfo=UTC), kind="test", send=lambda m: None, local_dir=str(tmp_path))
        assert r["restore_check"]["ok"], r["restore_check"]
    man = r["manifest"]
    assert not set(man["tables"]) & m1_backup.NEVER
    assert "p13_shadow" in man["tables"] and "fresh_data_manifest" in man["tables"]
    assert len([f for f in os.listdir(tmp_path) if f.endswith(".json.gz")]) == 8
    with m1_backup._conn() as c:
        assert c.execute("SELECT COUNT(*) FROM m1_backups").fetchone()[0] == 8
    blob = m1_backup.load_blob()
    assert m1_backup.restore_check(blob)["ok"]
    doc = json.loads(gzip.decompress(blob))
    doc["tables"]["p13_shadow"].append({"day": "x"})
    bad = gzip.compress(json.dumps(doc).encode())
    rc = m1_backup.restore_check(bad)
    assert not rc["ok"] and any("p13_shadow" in p or "payload" in p for p in rc["problems"])
    assert "code_hash" not in gzip.decompress(blob).decode()
    assert m1_backup.last_backup()["kind"] == "test"


# ------------------------------------------------------------------ E: pairing + tokens
def test_pairing_code_single_use_expiry_and_attempts(db):
    t = datetime(2026, 11, 20, 10, 0, tzinfo=UTC)
    code, _ = MA.new_pairing_code(t)
    b = MA.redeem_pairing_code(code, "Pixel", t + timedelta(minutes=1))
    assert b["access_token"] and b["refresh_token"] and b["scopes"] == ["read"]
    with pytest.raises(PermissionError):
        MA.redeem_pairing_code(code, "again", t + timedelta(minutes=2))                  # single use
    code2, _ = MA.new_pairing_code(t)
    with pytest.raises(PermissionError):
        MA.redeem_pairing_code(code2, "late", t + timedelta(minutes=5, seconds=1))       # expired
    code3, _ = MA.new_pairing_code(t)
    wrong = "000000" if code3 != "000000" else "111111"
    for _ in range(5):
        with pytest.raises(PermissionError):
            MA.redeem_pairing_code(wrong, "x", t)
    with pytest.raises(PermissionError):
        MA.redeem_pairing_code(code3, "x", t)                                            # burnt after 5 wrong tries


def test_tokens_stored_only_as_hashes_refresh_rotation_and_revoke(db):
    code, _ = MA.new_pairing_code()
    b = MA.redeem_pairing_code(code, "Phone")
    with MA._conn() as c:
        dump = json.dumps([list(r) for r in c.execute("SELECT * FROM mobile_devices").fetchall()] +
                          [list(r) for r in c.execute("SELECT * FROM mobile_pairing").fetchall()])
    assert b["access_token"] not in dump and b["refresh_token"] not in dump and code not in dump
    assert len(b["access_token"]) >= 43                                                    # 256 bits url-safe
    assert MA.device_for_access_token(b["access_token"])["id"] == b["device_id"]
    b2 = MA.refresh(b["refresh_token"])
    assert MA.device_for_access_token(b["access_token"]) is None                          # old access token replaced
    assert MA.device_for_access_token(b2["access_token"]) is not None
    with pytest.raises(PermissionError):
        MA.refresh(b["refresh_token"])                                                     # re-use of the old refresh token ...
    assert MA.device_for_access_token(b2["access_token"]) is None                         # ... revokes the device
    assert MA.list_devices()[0]["revoked"] is True


def test_access_token_expires(db):
    code, _ = MA.new_pairing_code()
    b = MA.redeem_pairing_code(code, "Phone")
    assert MA.device_for_access_token(b["access_token"], datetime.now(UTC) + timedelta(hours=2)) is None


def test_telegram_devices_and_revoke_commands(db):
    from paper_trading import telegram_commands as tc
    assert "No mobile device" in tc._devices_reply()
    code, _ = MA.new_pairing_code()
    b = MA.redeem_pairing_code(code, "Galaxy")
    assert "Galaxy" in tc._devices_reply() and "token" not in tc._devices_reply().lower()
    assert "revoked" in tc._revoke_reply(b["device_id"])
    assert MA.device_for_access_token(b["access_token"]) is None
    assert "/devices" in tc._COMMANDS and "/revoke" in tc._COMMANDS


# ------------------------------------------------------------------ D: API over the real cloud app
@pytest.fixture
def client(db, monkeypatch):
    from sindhu_web import security
    monkeypatch.setattr(security, "CLOUD_MODE", True)
    from fastapi.testclient import TestClient
    from cloud_runtime.app import app
    return TestClient(app)


def _paired(client):
    code, _ = MA.new_pairing_code()
    r = client.post("/api/mobile/v1/pair", json={"code": code, "device_name": "Test phone"})
    assert r.status_code == 200 and r.json()["ok"]
    return r.json()["data"]


GETS = ["/me", "/home", "/wallets", "/wallets/MAIN_WALLET", "/positions?status=open", "/positions?status=closed&page=2", "/journal",
        "/results", "/portfolio-lab", "/school", "/system/health"]


def test_mobile_endpoints_need_a_token(client):
    for p in GETS:
        r = client.get("/api/mobile/v1" + p)
        assert r.status_code == 401, p
        assert r.json() == {"ok": False, "data": None, "error": "unauthorized", "ts": r.json()["ts"]}
    assert client.get("/api/mobile/v1" + "/me", headers={"Authorization": "Bearer nope"}).status_code == 401
    assert client.get("/api/mobile/v1/zzz").status_code == 404
    m = client.get("/api/mobile/v1/meta")
    assert m.status_code == 200 and m.json()["data"]["app_min_version"]


def test_mobile_endpoints_with_token_envelope_etag_and_mask(client):
    b = _paired(client)
    h = {"Authorization": "Bearer " + b["access_token"]}
    for p in GETS:
        r = client.get("/api/mobile/v1" + p, headers=h)
        assert r.status_code in (200, 503), (p, r.status_code, r.text[:200])
        j = r.json()
        assert set(j) == {"ok", "data", "error", "ts"}
        body = r.text.lower()
        assert b["access_token"].lower() not in body and "password" not in body and "refresh_token" not in body
    for p in ("/me", "/wallets", "/positions?status=open", "/journal", "/system/health"):
        assert client.get("/api/mobile/v1" + p, headers=h).status_code == 200, p
    r = client.get("/api/mobile/v1/wallets", headers=h)
    r2 = client.get("/api/mobile/v1/wallets", headers={**h, "If-None-Match": r.headers["etag"]})
    assert r2.status_code == 304
    me = client.get("/api/mobile/v1/me", headers=h).json()["data"]
    assert me["device"]["name"] == "Test phone" and me["device"]["scopes"] == ["read"]
    from sindhu_web.api import mobile_v1
    assert mobile_v1.mask({"a": 1, "bot_token": "x", "nested": [{"password_hash": "y", "ok": 2}], "webhook_url": "z"}) == {"a": 1, "nested": [{"ok": 2}]}


def test_mobile_numbers_equal_web_dashboard(client):
    b = _paired(client)
    h = {"Authorization": "Bearer " + b["access_token"]}
    from sindhu_web.api import wallets_v5, mobile_v1
    web = wallets_v5.wallets(mobile_v1._NoCookies())
    app_ = client.get("/api/mobile/v1/wallets", headers=h).json()["data"]
    assert json.loads(json.dumps(mobile_v1.mask(web), default=str)) == app_
    from paper_trading import wallet
    pos = client.get("/api/mobile/v1/positions?status=closed", headers=h).json()["data"]
    assert pos["total"] == len(wallet.closed_positions())


def test_revoked_device_is_blocked(client):
    b = _paired(client)
    h = {"Authorization": "Bearer " + b["access_token"]}
    assert client.get("/api/mobile/v1/me", headers=h).status_code == 200
    MA.revoke(b["device_id"])
    assert client.get("/api/mobile/v1/me", headers=h).status_code == 401
    with MA._conn() as c:
        rows = c.execute("SELECT endpoint, status FROM mobile_audit").fetchall()
    assert ("me", 200) in [tuple(r) for r in rows] and ("me", 401) in [tuple(r) for r in rows]


def test_rate_limit_and_lockout(client, monkeypatch):
    b = _paired(client)
    h = {"Authorization": "Bearer " + b["access_token"]}
    monkeypatch.setattr(MA, "RATE_DEVICE_PER_MIN", 3)
    codes = [client.get("/api/mobile/v1/me", headers=h).status_code for _ in range(5)]
    assert codes[:3] == [200, 200, 200] and codes[-1] == 429
    MA._reset_for_tests()
    for _ in range(MA.BAD_AUTH_LIMIT):
        client.get("/api/mobile/v1/me", headers={"Authorization": "Bearer wrong-token"})
    r = client.get("/api/mobile/v1/me", headers=h)                       # even a good token is refused from a locked-out IP
    assert r.status_code == 429 and r.json()["error"] == "locked"


def test_pair_endpoint_wrong_code_and_refresh_endpoint(client):
    assert client.post("/api/mobile/v1/pair", json={"code": "12345x", "device_name": "x"}).status_code == 401
    b = _paired(client)
    r = client.post("/api/mobile/v1/token/refresh", json={"refresh_token": b["refresh_token"]})
    assert r.status_code == 200 and r.json()["data"]["access_token"] != b["access_token"]
    assert client.post("/api/mobile/v1/token/refresh", json={"refresh_token": "nope"}).status_code == 401


def test_demo_mode_off_by_default_and_isolated(client, monkeypatch):
    monkeypatch.delenv("SINDHU_MOBILE_DEMO", raising=False)
    assert client.post("/api/mobile/v1/demo-login", json={"code": "whatever-code"}).status_code == 404
    monkeypatch.setenv("SINDHU_MOBILE_DEMO", "on")
    monkeypatch.setenv("SINDHU_MOBILE_DEMO_CODE", "review-demo-1234")
    assert client.post("/api/mobile/v1/demo-login", json={"code": "wrong-code"}).status_code == 401
    r = client.post("/api/mobile/v1/demo-login", json={"code": "review-demo-1234"})
    assert r.status_code == 200 and r.json()["data"]["scopes"] == ["demo"]
    h = {"Authorization": "Bearer " + r.json()["data"]["access_token"]}
    from sindhu_web.api import mobile_v1
    called = []
    monkeypatch.setattr(mobile_v1, "b_wallets", lambda: called.append(1) or {"real": True})
    for p in GETS[1:]:
        d = client.get("/api/mobile/v1" + p, headers=h).json()["data"]
        assert d.get("demo") is True, p
    assert called == []                                                 # the real builder never ran for the demo device


# ------------------------------------------------------------------ owner/ops endpoints + existing private access unchanged
def test_admin_and_health_need_owner_session(client):
    for m, p in (("get", "/api/system/health"), ("post", "/api/mobile/admin/pair-code"), ("get", "/api/mobile/admin/devices"),
                 ("post", "/api/mobile/admin/devices/x/revoke"), ("post", "/api/backup/run"), ("get", "/api/backup/restore-check")):
        assert getattr(client, m)(p).status_code in (401, 403, 404), p


def test_internal_endpoints_need_cron_secret(client, monkeypatch):
    monkeypatch.delenv("SINDHU_CRON_SECRET", raising=False)
    assert client.get("/internal/heartbeat").status_code == 404
    monkeypatch.setenv("SINDHU_CRON_SECRET", "s" * 40)
    assert client.get("/internal/heartbeat", headers={"X-Sindhu-Cron": "wrong"}).status_code == 404
    monkeypatch.setattr(m1_watch, "tick", lambda: [{"ok": True}])
    r = client.get("/internal/heartbeat", headers={"X-Sindhu-Cron": "s" * 40})
    assert r.status_code == 200 and r.json()["ok"]
    monkeypatch.setenv("SINDHU_CRON_SECRET", "short")                   # a weak secret disables the endpoint
    assert client.get("/internal/heartbeat", headers={"X-Sindhu-Cron": "short"}).status_code == 404


def test_privacy_public_and_private_access_unchanged(client):
    r = client.get("/privacy")
    assert r.status_code == 200 and "paper" in r.text.lower() and "no ads" in r.text.lower()
    r = client.get("/", follow_redirects=False)                         # private link off: strangers go to the sign-in page
    assert r.status_code == 303 and r.headers["location"] == "/login"
    assert client.get("/enter/wrong-token").status_code == 404
    assert client.get("/g/not-a-link").status_code == 404
    assert client.get("/api/p13/lab").status_code in (401, 404)
    assert client.get("/api/g2/aaj").status_code in (401, 404)
    for p in ("/docs", "/openapi.json", "/redoc"):                      # OpenAPI docs only for a signed-in owner (stranger: redirect/401/404)
        assert client.get(p, follow_redirects=False).status_code in (302, 303, 307, 401, 404), p
    assert client.get("/health").json() == {"status": "ok"}
    assert "noindex" in client.get("/privacy").headers.get("x-robots-tag", "")


def test_routes_registered_in_cloud_app():
    from cloud_runtime.app import app
    paths = set(app.openapi()["paths"])
    for p in ("/api/mobile/v1/me", "/api/mobile/v1/pair", "/api/system/health", "/api/mobile/admin/pair-code", "/internal/heartbeat", "/privacy"):
        assert p in paths, p


def test_binance_public_falls_back_and_skips_blocked_host(monkeypatch):
    """Render runs in the US: api.binance.com answers 451 there. The public data host is tried first; a 451 moves on, no retries."""
    from data_engine import binance_public as BP
    calls = []

    class R:
        def __init__(self, code, body=None):
            self.status_code, self._b = code, body

        def json(self):
            return self._b
    answers = {"https://blocked.example": R(451), "https://ok.example": R(200, [[1, "1", "2", "0", "1.5", "9", 2]])}
    monkeypatch.setattr(BP._session, "get", lambda url, params=None, timeout=None: calls.append(url) or answers[url.split("/api")[0]])
    assert BP.get_klines("BTCUSDT", "1d", hosts=("https://blocked.example", "https://ok.example"))[0][4] == "1.5"
    assert len(calls) == 2
    assert BP.HOSTS[0] == "https://data-api.binance.vision"


def test_tracker_and_watchers_use_the_us_safe_host():
    for f in ("paper_trading/p13_shadow.py", "paper_trading/m1_watch.py", "paper_trading/m1_fresh.py"):
        src = open(os.path.join(ROOT, f), encoding="utf-8").read()
        assert "binance_public as binance_client" in src and "import binance_client\n" not in src, f


def test_first_backup_made_at_once_then_weekly(db, monkeypatch):
    made = []
    monkeypatch.setattr(m1_backup, "run_backup", lambda now, kind="manual", **k: made.append(kind))
    monkeypatch.setattr(m1_backup, "last_backup", lambda: None)
    m1_watch._maybe_backup(datetime(2026, 11, 19, 1, 0, tzinfo=UTC))                    # Thursday, no backup yet
    assert made == ["initial"]
    monkeypatch.setattr(m1_backup, "last_backup", lambda: {"created_at": "2026-11-19T01:00:00+00:00"})
    m1_watch._maybe_backup(datetime(2026, 11, 20, 1, 0, tzinfo=UTC))                    # Friday: nothing
    m1_watch._maybe_backup(datetime(2026, 11, 22, 2, 0, tzinfo=UTC))                    # Sunday, 3 days later: nothing
    m1_watch._maybe_backup(datetime(2026, 11, 29, 2, 0, tzinfo=UTC))                    # next Sunday: weekly
    assert made == ["initial", "weekly"]


def test_weak_etag_from_proxy_still_gives_304(client):
    b = _paired(client)
    h = {"Authorization": "Bearer " + b["access_token"]}
    e = client.get("/api/mobile/v1/wallets", headers=h).headers["etag"]
    assert client.get("/api/mobile/v1/wallets", headers={**h, "If-None-Match": "W/" + e}).status_code == 304
    assert client.get("/api/mobile/v1/wallets", headers={**h, "If-None-Match": 'W/"other", ' + e}).status_code == 304


def test_warm_skips_fresh_snapshots(monkeypatch):
    from sindhu_web.api import mobile_v1
    mobile_v1.clear_snapshots()
    calls = []
    monkeypatch.setattr(mobile_v1, "b_school", lambda: calls.append(1) or {"x": 1})
    monkeypatch.setattr(mobile_v1, "b_results", lambda: {"r": 1})
    mobile_v1.warm(); mobile_v1.warm()
    assert calls == [1]                                          # second tick: snapshot still fresh, no rebuild
    assert mobile_v1.snapshot(("school",), lambda: {"never": 1}) == {"x": 1}


def test_slow_screen_never_computes_inside_the_request(client, monkeypatch):
    import threading
    from sindhu_web.api import mobile_v1
    mobile_v1.clear_snapshots()
    gate = threading.Event()
    monkeypatch.setattr(mobile_v1, "b_school", lambda: gate.wait(5) and {"overview": {"units": [1]}})
    b = _paired(client)
    h = {"Authorization": "Bearer " + b["access_token"]}
    d = client.get("/api/mobile/v1/school", headers=h).json()["data"]
    assert d["warming"] is True and d["retry_after_s"] == 30            # answered at once while the build runs
    gate.set()
    for _ in range(50):
        if ("school",) in mobile_v1._snap:
            break
        threading.Event().wait(0.05)
    assert client.get("/api/mobile/v1/school", headers=h).json()["data"]["overview"] == {"units": [1]}
