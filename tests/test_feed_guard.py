"""Tests for paper_trading.feed_guard (X03): pure, fast, no network."""
from paper_trading.feed_guard import PAUSED_MESSAGE, FeedGuard

T0 = 1_767_225_600_000  # 2026-01-01T00:00:00Z
MIN = 60_000


def healthy(guard, minute, tf_ms=MIN, tf="1m"):
    """Observe a fully up-to-date feed at minute `minute` (newest closed candle opened one period ago)."""
    now = T0 + minute * MIN + 5_000
    newest = (now // tf_ms) * tf_ms - tf_ms
    return guard.observe(newest, tf, now)


def test_outage_longer_than_limit_pauses():
    g = FeedGuard()
    assert healthy(g, 10) is None
    events = [g.observe_failure(T0 + 10 * MIN + s * 1000) for s in range(10, 400, 10)]
    assert events.count("paused") == 1
    st = g.status()
    assert st["paused"] is True and st["message"] == PAUSED_MESSAGE and st["since"].startswith("2026-01-01")
    assert "unreachable" in st["reason"]


def test_short_blip_does_not_pause():
    g = FeedGuard()
    healthy(g, 10)
    for s in (10, 40, 70, 100):
        assert g.observe_failure(T0 + 10 * MIN + s * 1000) is None
    assert healthy(g, 12) is None
    assert g.paused is False and g.status()["message"] == ""


def test_recovery_needs_two_fresh_checks():
    g = FeedGuard()
    healthy(g, 10)
    assert g.observe_failure(T0 + 20 * MIN) == "paused"
    assert healthy(g, 21) is None and g.paused is True
    assert healthy(g, 21) == "resumed" and g.paused is False
    assert g.status() == {"paused": False, "reason": "", "since": None, "message": ""}


def test_streak_resets_on_failure():
    g = FeedGuard()
    healthy(g, 10)
    g.observe_failure(T0 + 20 * MIN)
    healthy(g, 21)
    g.observe_failure(T0 + 21 * MIN + 10_000)
    assert healthy(g, 21) is None and g.paused is True
    assert healthy(g, 22) == "resumed"


def test_frozen_candle_counts_as_no_data():
    g = FeedGuard()
    healthy(g, 10)
    newest = T0 + 9 * MIN
    # next candle (00:10 open) was due to close at 00:11
    assert g.observe(newest, "1m", T0 + 12 * MIN) is None  # 60 s late: not yet
    assert g.observe(newest, "1m", T0 + 14 * MIN) is None  # exactly 180 s late: not yet
    assert g.observe(newest, "1m", T0 + 14 * MIN + 1_000) == "paused"  # 181 s late > 180 s
    assert "feed behind" in g.status()["reason"]


def test_failures_with_no_history_pause():
    g = FeedGuard()
    assert g.observe_failure(T0) is None
    assert g.observe_failure(T0 + 100_000) is None
    assert g.observe_failure(T0 + 181_000) == "paused"


def test_15m_uses_one_candle_period():
    g = FeedGuard()
    p = 15 * MIN
    newest = T0  # candle 00:00-00:15 closed; next one due to close at 00:30
    assert g.observe(newest, "15m", T0 + p + 10_000) is None
    assert g.limit_ms("15m") == p
    # 10 minutes past the due close: > 180 s but < one 15m period -> still running
    assert g.observe(newest, "15m", T0 + 2 * p + 10 * MIN) is None and g.paused is False
    assert g.observe(newest, "15m", T0 + 3 * p + 1_000) == "paused"
