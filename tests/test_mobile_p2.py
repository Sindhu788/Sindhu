"""Mobile P2 server tests: journal paging + filters, alerts, candles, lab backfilled days, cron status, RLS heartbeat check."""
import os
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import m1_watch
from sindhu_web import mobile_auth as MA

UTC = timezone.utc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def client(test_db, monkeypatch):
    from sindhu_web import security
    from sindhu_web.api import mobile_v1
    monkeypatch.setattr(security, "CLOUD_MODE", True)
    m1_watch._ready[0] = None
    MA._reset_for_tests()
    mobile_v1.clear_snapshots()
    from fastapi.testclient import TestClient
    from cloud_runtime.app import app
    yield TestClient(app)
    mobile_v1.wait_background()


def _h(client):
    code, _ = MA.new_pairing_code()
    b = client.post("/api/mobile/v1/pair", json={"code": code, "device_name": "p2"}).json()["data"]
    return {"Authorization": "Bearer " + b["access_token"]}


def _rows(n):
    base = datetime(2026, 11, 19, 12, 0, tzinfo=UTC)
    return [{"id": str(i), "wallet_id": "MAIN_WALLET" if i % 2 else "LAB-1", "event": ["shadow", "open", "rejected"][i % 3],
             "created_at": (base - timedelta(hours=i)).isoformat(), "symbol": "BTC/USDT"} for i in range(n)]


def test_journal_pages_have_more_and_filters(client, monkeypatch):
    from sindhu_web.api import mobile_v1
    monkeypatch.setattr(mobile_v1, "_journal_rows", lambda: _rows(55))
    h = _h(client)
    p1 = client.get("/api/mobile/v1/journal?page=1", headers=h).json()["data"]
    assert len(p1["items"]) == 20 and p1["total"] == 55 and p1["has_more"] is True          # P1 bug: has_more was always false
    p3 = client.get("/api/mobile/v1/journal?page=3", headers=h).json()["data"]
    assert len(p3["items"]) == 15 and p3["has_more"] is False
    f = client.get("/api/mobile/v1/journal?event=open&wallet=MAIN_WALLET", headers=h).json()["data"]
    assert f["items"] and all(r["event"] == "open" and r["wallet_id"] == "MAIN_WALLET" for r in f["items"])
    d = client.get("/api/mobile/v1/journal?day=2026-11-18", headers=h).json()["data"]
    assert d["items"] and all(r["created_at"].startswith("2026-11-18") for r in d["items"])
    bad = client.get("/api/mobile/v1/journal?event=open%27%3B--&day=xx", headers=h)          # junk filters are cleaned, not passed on
    assert bad.status_code == 200 and bad.json()["data"]["filters"]["day"] is None


def test_alerts_endpoint_open_first_and_needs_token(client):
    t0 = datetime(2026, 11, 19, 3, 0, tzinfo=UTC)
    m1_watch.process_alerts([{"code": "data", "title": "Market data not fresh", "ok": False, "detail": "x"}], t0, lambda m: None)
    m1_watch.process_alerts([{"code": "tracker", "title": "Tracker", "ok": False, "detail": "y"}], t0, lambda m: None)
    m1_watch.process_alerts([{"code": "tracker", "title": "Tracker", "ok": True, "detail": "fixed"}], t0 + timedelta(hours=1), lambda m: None)
    assert client.get("/api/mobile/v1/alerts").status_code == 401
    d = client.get("/api/mobile/v1/alerts", headers=_h(client)).json()["data"]
    assert d["open"] == 1 and d["items"][0]["open"] is True and d["items"][0]["code"] == "data"
    assert any(i["code"] == "tracker" and not i["open"] and i["resolved_text"] for i in d["items"])


def test_candles_closed_only_and_whitelist(client, monkeypatch):
    from data_engine import binance_public
    now_ms = int(datetime.now(UTC).timestamp() * 1000)
    day = 86400000
    rows = [[now_ms - (5 - i) * day, "1", "2", "0.5", "1.5", "10", now_ms - (5 - i) * day + day - 1] for i in range(6)]
    monkeypatch.setattr(binance_public, "get_klines", lambda s, tf, limit=0: rows)
    h = _h(client)
    d = client.get("/api/mobile/v1/candles?symbol=btcusdt&tf=1d&limit=20", headers=h).json()["data"]
    assert d["symbol"] == "BTCUSDT" and len(d["candles"]) == 5 and d["candles"][-1]["c"] == 1.5          # the still-open candle is dropped
    assert client.get("/api/mobile/v1/candles?symbol=DOGEUSDT&tf=1d", headers=h).status_code == 400
    assert client.get("/api/mobile/v1/candles?symbol=BTCUSDT&tf=1m", headers=h).status_code == 400
    assert client.get("/api/mobile/v1/candles?symbol=DOGEUSDT").status_code == 401                         # no token -> 401 first


def test_lab_lists_backfilled_days(client, monkeypatch):
    monkeypatch.setattr(m1_watch, "backfilled_days", lambda: ["2026-11-20"])
    from sindhu_web.api import mobile_v1
    assert mobile_v1.b_lab()["backfilled_days"] == ["2026-11-20"]


def test_cron_status_and_security_check(test_db):
    m1_watch._ready[0] = None
    now = datetime(2026, 11, 19, 6, 0, tzinfo=UTC)
    assert m1_watch._cron_status(now)["configured"] is False
    m1_watch.heartbeat("cron", now - timedelta(minutes=12))
    s = m1_watch._cron_status(now)
    assert s["configured"] and s["ok"] and "12 min" in s["text"]
    assert m1_watch._cron_status(now + timedelta(hours=1))["ok"] is False
    ok, detail = m1_watch.check_security(now)                 # SQLite: not applicable, never an alert
    assert ok and "not applicable" in detail
    assert "security" in [c[0] for c in m1_watch.CHECKS]


def test_internal_heartbeat_marks_cron(client, monkeypatch):
    monkeypatch.setenv("SINDHU_CRON_SECRET", "c" * 40)
    monkeypatch.setattr(m1_watch, "tick", lambda: [])
    assert client.get("/internal/heartbeat", headers={"X-Sindhu-Cron": "c" * 40}).status_code == 200
    assert m1_watch.kv_get("last_cron") is not None


def test_demo_device_gets_synthetic_alerts_and_candles(client, monkeypatch):
    monkeypatch.setenv("SINDHU_MOBILE_DEMO", "on")
    monkeypatch.setenv("SINDHU_MOBILE_DEMO_CODE", "review-demo-1234")
    b = client.post("/api/mobile/v1/demo-login", json={"code": "review-demo-1234"}).json()["data"]
    h = {"Authorization": "Bearer " + b["access_token"]}
    assert client.get("/api/mobile/v1/alerts", headers=h).json()["data"]["demo"] is True
    assert client.get("/api/mobile/v1/candles?symbol=BTCUSDT&tf=1d", headers=h).json()["data"]["demo"] is True


def test_rls_sql_files_never_force_and_rollback_restores_grants():
    fwd = open(os.path.join(ROOT, "sql", "rls_v2_lockdown.sql"), encoding="utf-8").read()
    back = open(os.path.join(ROOT, "sql", "rls_v2_rollback.sql"), encoding="utf-8").read()
    assert "ENABLE ROW LEVEL SECURITY" in fwd and "REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated" in fwd
    assert "ALTER TABLE public.%I FORCE" not in fwd and "FORCE ROW LEVEL SECURITY found" in fwd
    assert "DISABLE ROW LEVEL SECURITY" in back and "GRANT ALL ON ALL TABLES IN SCHEMA public TO anon, authenticated" in back
    assert "service_role" not in fwd.split("BEGIN;", 1)[1]                    # service_role grants are never touched
