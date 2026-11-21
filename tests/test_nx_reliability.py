"""NX N5: 3-hour sleep catch-up behaviour, slot-idempotent scan trigger, heartbeat, and safe-stop tests. No network, no real Telegram."""
import threading
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from tests.test_ggm import db  # noqa: F401

T0 = datetime(2026, 11, 21, 10, 0, tzinfo=timezone.utc)


def _rows(*times):
    return [{"started_at": t.strftime("%Y-%m-%d %H:%M:%S")} for t in times]


# ------------------------------------------------------------------ N5.1 missed-scan catch-up (3-hour sleep)
def test_three_hour_sleep_is_logged_once_and_never_replayed(db):
    from paper_trading import ggm_jobs
    rows = _rows(T0, T0 + timedelta(minutes=3), T0 + timedelta(minutes=185), T0 + timedelta(minutes=188))
    new = ggm_jobs.scan_gaps(now=T0 + timedelta(hours=4), rows=rows)
    assert len(new) == 1 and new[0]["minutes"] == 182.0
    assert "not re-run" in new[0]["action"]                         # missed windows are logged, never replayed with stale prices
    again = ggm_jobs.scan_gaps(now=T0 + timedelta(hours=4, minutes=1), rows=rows)
    assert again == []                                               # idempotent: a gap is logged once
    assert sum(1 for e in ggm_jobs.catchup_log() if e.get("kind") == "scan_gap") == 1


def test_scan_lock_refuses_overlapping_scan():
    from paper_trading.engine import PaperTradingEngine
    eng = PaperTradingEngine()
    assert eng._scan_lock.acquire(blocking=False)
    try:
        with pytest.raises(RuntimeError, match="duplicate scan refused"):
            eng._run_scan("test", lambda: None)
    finally:
        eng._scan_lock.release()


def test_late_tag_marks_only_scans_after_a_gap():
    from paper_trading import nx_reliability as N
    assert N.late_tag(T0, T0 + timedelta(minutes=3), gap_min=25) == {"late": False, "minutes": 3.0}
    assert N.late_tag(T0, T0 + timedelta(hours=3), gap_min=25) == {"late": True, "minutes": 180.0}
    assert N.late_tag(None, T0)["late"] is False


# ------------------------------------------------------------------ N5.2 scan trigger
class _Eng:
    def __init__(self, running=True):
        self._running, self._scan_lock, self.ticks = running, threading.Lock(), 0

    def is_running(self):
        return self._running

    def run_single_tick_now(self):
        self.ticks += 1


def _sync(f):
    f()


def test_trigger_is_off_by_default(db, monkeypatch):
    from paper_trading import nx_reliability as N
    monkeypatch.delenv("SINDHU_FLAG_NX_SCAN_TRIGGER", raising=False)
    eng = _Eng()
    assert N.trigger_scan(now=T0, eng=eng, runner=_sync)["status"] == "disabled" and eng.ticks == 0


def test_trigger_after_sleep_starts_one_late_tagged_tick_and_is_slot_idempotent(db, monkeypatch):
    from paper_trading import ggm_jobs, nx_reliability as N
    monkeypatch.setenv("SINDHU_FLAG_NX_SCAN_TRIGGER", "on")
    eng = _Eng()
    now = T0 + timedelta(hours=3, minutes=2)
    r = N.trigger_scan(now=now, eng=eng, runner=_sync, last_scan=T0)
    assert r["status"] == "started" and r["late"] is True and eng.ticks == 1
    assert any(e.get("kind") == "late_scan" for e in ggm_jobs.catchup_log())
    r2 = N.trigger_scan(now=now + timedelta(minutes=1), eng=eng, runner=_sync, last_scan=T0)    # same 5-minute slot
    assert r2["status"] == "duplicate_slot" and eng.ticks == 1
    r3 = N.trigger_scan(now=now + timedelta(minutes=6), eng=eng, runner=_sync, last_scan=now + timedelta(minutes=4))  # next slot, a scan started 2 min ago
    assert r3["status"] == "recent_scan" and eng.ticks == 1


def test_trigger_never_starts_a_stopped_engine_nor_overlaps(db, monkeypatch):
    from paper_trading import nx_reliability as N
    monkeypatch.setenv("SINDHU_FLAG_NX_SCAN_TRIGGER", "on")
    stopped = _Eng(running=False)
    assert N.trigger_scan(now=T0, eng=stopped, runner=_sync, last_scan=None)["status"] == "engine_not_running" and stopped.ticks == 0
    busy = _Eng()
    busy._scan_lock.acquire()
    assert N.trigger_scan(now=T0 + timedelta(minutes=10), eng=busy, runner=_sync, last_scan=None)["status"] == "scan_in_progress" and busy.ticks == 0


def test_endpoint_needs_secret_and_flag(db, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sindhu_web.api import m1_ops
    app = FastAPI()
    app.include_router(m1_ops.router)
    c = TestClient(app)
    monkeypatch.setenv("SINDHU_CRON_SECRET", "s" * 40)
    monkeypatch.delenv("SINDHU_FLAG_NX_SCAN_TRIGGER", raising=False)
    assert c.post("/internal/nx/scan-trigger").status_code == 404
    assert c.post("/internal/nx/scan-trigger", headers={"X-Sindhu-Cron": "wrong"}).status_code == 404
    r = c.post("/internal/nx/scan-trigger", headers={"X-Sindhu-Cron": "s" * 40})
    assert r.status_code == 200 and r.json()["status"] == "disabled"        # authorised, but the flag is OFF -> nothing runs


# ------------------------------------------------------------------ heartbeat
def test_heartbeat_once_per_day_after_0300_utc(db):
    from paper_trading import nx_reliability as N
    sent = []
    send = lambda t: sent.append(t)
    assert N.heartbeat_maybe(datetime(2026, 11, 21, 2, 0, tzinfo=timezone.utc), send) is None           # too early
    assert N.heartbeat_maybe(datetime(2026, 11, 21, 3, 5, tzinfo=timezone.utc), send) == "sent"
    assert N.heartbeat_maybe(datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc), send) is None           # already sent today
    assert N.heartbeat_maybe(datetime(2026, 11, 22, 3, 5, tzinfo=timezone.utc), send) == "sent"
    assert len(sent) == 2 and sent[0].startswith("SINDHU roz ki khabar") and "Paper only" in sent[0]


def test_heartbeat_flags_a_problem_in_plain_hinglish(db):
    from paper_trading import nx_reliability as N
    txt = N.heartbeat_text(datetime(2026, 11, 21, 3, 5, tzinfo=timezone.utc))
    assert "dhyan do" in txt and "scan record nahi mila" in txt           # empty scan log = a visible warning, not a silent "ok"


# ------------------------------------------------------------------ N5.4 safe stop
def test_stale_feed_pauses_new_entries_and_resumes_by_itself():
    from paper_trading.feed_guard import FeedGuard
    g = FeedGuard(pause_after_s=180, resume_after_ok_checks=2)
    m = 60_000
    now = 10_000 * m
    assert g.observe(now - 2 * m, "1m", now) is None and g.entries_allowed()                # fresh
    late = now + 10 * m                                                                       # feed frozen for 10 minutes
    assert g.observe(now - 2 * m, "1m", late) == "paused" and not g.entries_allowed()
    assert g.observe(late // m * m - 2 * m + 0, "1m", late) is None                          # one fresh check is not enough
    assert not g.entries_allowed()
    assert g.observe(late // m * m - 2 * m, "1m", late + 1000) == "resumed" and g.entries_allowed()


def test_exchange_failure_pauses_entries():
    from paper_trading.feed_guard import FeedGuard
    g = FeedGuard(pause_after_s=180, resume_after_ok_checks=2)
    t = 5_000_000_000
    assert g.observe_failure(t) is None
    assert g.observe_failure(t + 400_000) == "paused" and "exchange unreachable" in g.status()["reason"]


def test_open_is_rejected_while_feed_is_paused(monkeypatch):
    from paper_trading import feed_guard
    from paper_trading.engine import PaperTradingEngine
    monkeypatch.setattr(feed_guard.GUARD, "_paused", True)
    seen = []
    fake = SimpleNamespace(_log_decision=lambda *a: seen.append(a[3:5]))
    out = PaperTradingEngine._open_if_allowed(fake, "main", "binance", "BTC/USDT", {}, {}, {})
    assert out == (0, 1) and seen and seen[0][0] == "rejected"                              # rejected, nothing opened, no exception


def test_database_outage_never_crashes_the_watcher(monkeypatch):
    from paper_trading import alert_hooks, ops_watch
    monkeypatch.setattr(alert_hooks, "RUN_SYNC", True)
    calls = []
    monkeypatch.setattr(alert_hooks, "ops_alert", lambda code, *a, **k: calls.append(code))
    raised = ops_watch.check_once(None, now=T0, rss=100.0, latency_fn=lambda: (None, False),
                                  size_fn=lambda: (_ for _ in ()).throw(AssertionError("size must not be read when the DB is down")), in_grace=True)
    assert raised == [] and ops_watch.status()["db_ok"] is False


def test_failed_scans_then_recovery_resets_the_streak(monkeypatch):
    from paper_trading import alert_hooks, ops_watch
    monkeypatch.setattr(alert_hooks, "RUN_SYNC", True)
    calls = []
    monkeypatch.setattr(alert_hooks, "ops_alert", lambda code, *a, **k: calls.append(code))
    ops_watch._st["consecutive_failures"] = 0
    for _ in range(3):
        ops_watch.record_scan("error", "ConnectionError")
    assert calls == ["scan_failed"]
    ops_watch.record_scan("complete")
    assert ops_watch.status()["consecutive_failures"] == 0
