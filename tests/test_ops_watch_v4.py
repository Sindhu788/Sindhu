"""Master plan V4 O1/A3: operations alerts (once per 30 min per type, owner chat only when configured, else recorded) and the
/health fields (anonymous stays {"status": "ok"}; a signed-in owner gets the O1 fields). No network, no real Telegram."""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from paper_trading import alert_hooks, monitoring, ops_watch


class _Clock:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


@pytest.fixture
def lim():
    c = _Clock()
    return monitoring.Limiter(clock=c), c


@pytest.fixture(autouse=True)
def _reset(monkeypatch):
    ops_watch._st.update(consecutive_failures=0, last_success_utc=None, db_size_pct=None, db_size_at=0.0, memory_mb=None)
    monkeypatch.setattr(alert_hooks, "RUN_SYNC", True)
    yield


def test_ops_alert_once_per_30_min_per_type(lim):
    limiter, clock = lim
    sent = []
    send = lambda text: sent.append(text) or {"ok": True}
    assert alert_hooks.ops_alert("memory_high", "Cloud memory high", limiter=limiter, send=send, configured=True) == "sent"
    clock.t += 60
    assert alert_hooks.ops_alert("memory_high", "Cloud memory high", limiter=limiter, send=send, configured=True) == "suppressed"
    assert alert_hooks.ops_alert("db_size_high", "Database full", limiter=limiter, send=send, configured=True) == "sent"
    clock.t += 30 * 60
    assert alert_hooks.ops_alert("memory_high", "Cloud memory high", limiter=limiter, send=send, configured=True) == "sent"
    assert len(sent) == 3


def test_without_owner_chat_alerts_are_only_recorded(lim):
    limiter, _ = lim
    sent = []
    assert alert_hooks.ops_alert("data_stale", "Data stale", limiter=limiter, send=lambda t: sent.append(t), configured=False) == "recorded"
    assert sent == [] and alert_hooks.recent_ops_alerts()[-1]["code"] == "data_stale"


def test_secrets_are_redacted(lim):
    limiter, _ = lim
    out = []
    alert_hooks.ops_alert("x", "boom", "postgres://u:p@h/db token=abc", limiter=limiter,
                          send=lambda t: out.append(t) or {"ok": True}, configured=True)
    assert "postgres://" not in out[0] and "abc" not in out[0]


def test_three_failed_scans_in_a_row_alert(monkeypatch):
    calls = []
    monkeypatch.setattr(alert_hooks, "ops_alert", lambda code, *a, **k: calls.append(code))
    ops_watch.record_scan("error", "RuntimeError")
    ops_watch.record_scan("blocked", "No exchange symbols available.")
    assert calls == []
    ops_watch.record_scan("blocked", "Kill switch is active.")          # neutral: neither resets nor counts
    ops_watch.record_scan("error", "RuntimeError")
    assert calls == ["scan_failed"]
    ops_watch.record_scan("complete")
    assert ops_watch.status()["consecutive_failures"] == 0


def test_check_once_memory_db_size_and_stale(monkeypatch):
    calls = []
    monkeypatch.setattr(alert_hooks, "ops_alert", lambda code, *a, **k: calls.append(code))
    now = datetime(2026, 11, 9, 12, 0, tzinfo=timezone.utc)
    eng = SimpleNamespace(_running=True, _started_at=(now - timedelta(minutes=45)).isoformat(), _last_tick_at=None)
    raised = ops_watch.check_once(eng, now=now, rss=ops_watch.MEM_LIMIT_MB * 0.81, latency_fn=lambda: (12.5, True),
                                  size_fn=lambda: (410.0, 82.0), in_grace=False)
    assert set(raised) == {"memory_high", "db_size_high", "data_stale"} == set(calls)
    assert ops_watch.status()["db_latency_ms"] == 12.5
    calls.clear()
    ops_watch._st["db_size_at"] = 0.0
    ops_watch.record_scan("complete", now=now)
    assert ops_watch.check_once(eng, now=now, rss=100.0, latency_fn=lambda: (5.0, True), size_fn=lambda: (100.0, 20.0),
                                in_grace=False) == []
    # wake grace: a cold start never reports stale data
    eng2 = SimpleNamespace(_running=True, _started_at=(now - timedelta(hours=2)).isoformat(), _last_tick_at=None)
    ops_watch._st["last_success_utc"] = None
    assert "data_stale" not in ops_watch.check_once(eng2, now=now, rss=100.0, latency_fn=lambda: (5.0, True), in_grace=True)


def test_health_fields_shape_and_no_secrets(monkeypatch):
    monkeypatch.setenv("RENDER_GIT_COMMIT", "abcdef1234567")
    eng = SimpleNamespace(_running=True, _last_tick_at="2026-11-09T21:30:00+00:00")
    ops_watch._st.update(db_latency_ms=40.0, memory_mb=300.0)
    f = ops_watch.health_fields(eng)
    assert f == {"status": "ok", "engine_running": True, "last_scan_utc": "2026-11-09 21:30 UTC",
                 "last_scan_pkt": "2026-11-10 02:30 PKT", "memory_mb": 300.0, "db_latency_ms": 40.0, "build": "abcdef1"}


def test_public_health_unchanged_and_owner_gets_fields(monkeypatch):
    from fastapi.testclient import TestClient
    from cloud_runtime import app as cloud
    from sindhu_web import auth
    c = TestClient(cloud.app)
    r = c.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}
    assert c.head("/health").status_code == 200
    monkeypatch.setattr(auth, "is_valid_session", lambda tok: tok == "good")
    c.cookies.set(auth.SESSION_COOKIE, "bad")
    assert c.get("/health").json() == {"status": "ok"}
    c.cookies.set(auth.SESSION_COOKIE, "good")
    body = c.get("/health").json()
    assert body["status"] == "ok" and {"engine_running", "last_scan_utc", "last_scan_pkt", "memory_mb", "db_latency_ms",
                                       "build"} <= set(body)
    assert c.head("/health").status_code == 200
