"""Master plan V3 O2: daily digest and weekly scorecard verified with stubbed senders (no real Telegram)."""
import os
from datetime import datetime, timezone

import pytest

from data_engine import config as base_config
from paper_trading import alerts_v3 as a
from paper_trading import scorecard, telegram_bot

_SAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "samples")


@pytest.fixture(autouse=True)
def isolated_config(tmp_path, monkeypatch):
    monkeypatch.setattr(base_config, "CONFIG_DIR", str(tmp_path))
    a._last_warn.clear()


def _trades():
    out = []
    for i in range(40):
        out.append({"symbol": "BTCUSDT", "entry": None, "pnl": -2.0 if i % 4 else 1.0, "strategy_id": "s1",
                    "strategy": "Sample Strategy A", "confidence": 60.0, "group": "g"})
    return out


EDGE = {"s1": {"status": "NO EDGE DEMONSTRATED"}, "__SYSTEM__": {"status": "NO EDGE DEMONSTRATED"}}
LIMITS = {"level": "WARN", "reasons": ["memory 430 MB (free plan 512 MB)"]}


def _msg(**kw):
    card = scorecard.build(_trades())
    args = dict(edge=EDGE, drift_line="Drift: 1 of 3 strategies flagged: s1.", limits=LIMITS,
                strategy_counts={"active": 3, "paused": 1}, drift_flagged=["s1"],
                now=datetime(2026, 11, 8, 18, 0, tzinfo=timezone.utc))
    args.update(kw)
    return scorecard.build_weekly_message(card, **args)


def test_weekly_message_content_and_sample():
    m = _msg()
    for part in ("Strategies:", "Closed trades 40", "Edge:", "Drift: 1 of 3", "Limits: WARN", "Top issues:"):
        assert part in m
    assert len([l for l in m.splitlines() if l[:2] in ("1.", "2.", "3.")]) <= 3
    os.makedirs(_SAMPLES, exist_ok=True)
    with open(os.path.join(_SAMPLES, "weekly_scorecard_SAMPLE.txt"), "w", encoding="utf-8") as f:
        f.write("SAMPLE - generated from stubbed data, not real results\n\n" + m + "\n")


def test_weekly_missing_inputs_not_verified_and_no_secrets():
    m = scorecard.build_weekly_message({"overall": {}, "recommendations": {}}, now=datetime(2026, 11, 8, tzinfo=timezone.utc))
    assert "Edge: NOT VERIFIED" in m and "Drift: NOT VERIFIED" in m and "Limits: NOT VERIFIED" in m
    s = _msg(limits={"level": "WARN", "reasons": ["token=123456:ABCDEFGHIJKLMNOPQRSTUVWX"]})
    assert "ABCDEFGHIJ" not in s


def test_weekly_schedule_once_per_week_and_failure_retries():
    box = []
    sat = datetime(2026, 11, 7, 19, tzinfo=timezone.utc)
    early = datetime(2026, 11, 8, 10, tzinfo=timezone.utc)
    sun = datetime(2026, 11, 8, 18, 5, tzinfo=timezone.utc)
    ok = lambda t: box.append(t) or {"ok": True}
    assert a.send_weekly_if_due(ok, lambda: "x", now=sat)["reason"] == "not yet"
    assert a.send_weekly_if_due(ok, lambda: "x", now=early)["reason"] == "not yet"
    assert a.send_weekly_if_due(lambda t: {"ok": False}, lambda: "x", now=sun)["sent"] is False
    assert a.send_weekly_if_due(ok, lambda: "x", now=sun)["sent"] is True
    assert a.send_weekly_if_due(ok, lambda: "x", now=sun)["sent"] is False
    assert len(box) == 1


def test_weekly_builder_failure_is_soft():
    def boom():
        raise RuntimeError("x")
    assert a.send_weekly_if_due(lambda t: {"ok": True}, boom, now=datetime(2026, 11, 8, 19, tzinfo=timezone.utc))["sent"] is False


def test_telegram_wrappers_private_only(monkeypatch):
    calls = []
    monkeypatch.setattr(telegram_bot, "send_private_message", lambda t: calls.append(t) or {"ok": True})
    monkeypatch.setattr(telegram_bot, "_raw_send", lambda *a_, **k: (_ for _ in ()).throw(AssertionError("public path")))
    monkeypatch.setattr(scorecard, "gather_weekly_message", lambda: "weekly body")
    monkeypatch.setattr(a, "_now", lambda: datetime(2026, 11, 8, 19, tzinfo=timezone.utc))
    assert telegram_bot.send_weekly_scorecard_if_due()["sent"] is True
    assert calls == ["weekly body"]


def test_gather_runs_failsoft(test_db):
    assert "SINDHU weekly scorecard" in scorecard.gather_weekly_message()


def test_daily_digest_sample_and_hour():
    assert a.DIGEST_HOUR_UTC == 18
    box = []
    a.queue_info("Report ready", "weekly report generated")
    a.queue_info("Backup done", "ok", )
    a.queue_info("Backup done", "ok 2")
    day = datetime(2026, 11, 8, 18, 1, tzinfo=timezone.utc)
    assert a.send_digest_if_due(lambda t: box.append(t) or {"ok": True}, now=day)["sent"] is True
    os.makedirs(_SAMPLES, exist_ok=True)
    with open(os.path.join(_SAMPLES, "daily_digest_SAMPLE.txt"), "w", encoding="utf-8") as f:
        f.write("SAMPLE - generated from stubbed data, not real events\n\n" + box[0] + "\n")
