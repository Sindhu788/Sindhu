"""Master plan V3 X15: alert priority and daily digest."""
from datetime import datetime, timezone

import pytest

from data_engine import config as base_config
from paper_trading import alerts_v3 as a
from paper_trading import telegram_bot


@pytest.fixture(autouse=True)
def isolated_config(tmp_path, monkeypatch):
    monkeypatch.setattr(base_config, "CONFIG_DIR", str(tmp_path))
    a._last_warn.clear()


def _sender(box, ok=True):
    def s(text):
        box.append(text)
        return {"ok": ok}
    return s


def test_levels():
    assert a.classify_level("Kill switch ON") == "CRITICAL"
    assert a.classify_level("Feed stale") == "WARN"
    assert a.classify_level("Report ready") == "INFO"
    assert a.classify_level("Report ready", level="critical") == "CRITICAL"


def test_critical_immediate_info_queued(test_db):
    sent = []
    assert a.route_alert(_sender(sent), "Kill switch ON")["action"] == "sent"
    assert a.route_alert(_sender(sent), "Report ready", "weekly")["action"] == "queued"
    assert len(sent) == 1 and sent[0].startswith("[CRITICAL]")


def test_warn_dedupe(test_db):
    a._last_warn.clear()
    sent = []
    assert a.route_alert(_sender(sent), "Feed stale", now_ts=1000)["action"] == "sent"
    assert a.route_alert(_sender(sent), "Feed stale", now_ts=1100)["action"] == "suppressed"
    assert a.route_alert(_sender(sent), "Feed stale", now_ts=1000 + a.WARN_DEDUPE_S + 1)["action"] == "sent"


def test_failed_warn_not_deduped(test_db):
    a._last_warn.clear()
    assert a.route_alert(_sender([], ok=False), "Feed stale", now_ts=1)["action"] == "failed"
    assert a.route_alert(_sender([]), "Feed stale", now_ts=2)["action"] == "sent"


def test_digest_once_per_day_and_after_hour(test_db):
    sent = []
    a.queue_info("Report ready", "w1")
    a.queue_info("Report ready", "w2")
    a.queue_info("Backup ok")
    early = datetime(2026, 11, 8, 9, tzinfo=timezone.utc)
    late = datetime(2026, 11, 8, 19, tzinfo=timezone.utc)
    assert a.send_digest_if_due(_sender(sent), now=early)["sent"] is False
    assert a.send_digest_if_due(_sender(sent), now=late)["sent"] is True
    assert "Report ready x2" in sent[0] and "3 routine" in sent[0]
    a.queue_info("Another")
    assert a.send_digest_if_due(_sender(sent), now=late)["sent"] is False     # already sent today
    assert a.send_digest_if_due(_sender(sent), now=datetime(2026, 11, 9, 19, tzinfo=timezone.utc))["sent"] is True


def test_digest_kept_when_send_fails(test_db):
    a.queue_info("x")
    late = datetime(2026, 11, 10, 19, tzinfo=timezone.utc)
    assert a.send_digest_if_due(_sender([], ok=False), now=late)["sent"] is False
    assert a.send_digest_if_due(_sender([]), now=late)["sent"] is True


def test_secrets_redacted(test_db):
    sent = []
    a.route_alert(_sender(sent), "Kill switch", "url postgres://u:pw@h/db token=abc123 123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    a.queue_info("note", "password: hunter2")
    txt = sent[0] + a.build_digest(a._load_state()["items"])
    for bad in ("pw@h", "abc123", "ABCDEFGHIJ", "hunter2"):
        assert bad not in txt


def test_telegram_wrappers_use_private_path_only(test_db, monkeypatch):
    calls = []
    monkeypatch.setattr(telegram_bot, "send_private_message", lambda t: calls.append(t) or {"ok": True})
    monkeypatch.setattr(telegram_bot, "_raw_send", lambda *a, **k: (_ for _ in ()).throw(AssertionError("public path")))
    assert telegram_bot.send_priority_alert("Kill switch ON")["action"] == "sent"
    assert calls
