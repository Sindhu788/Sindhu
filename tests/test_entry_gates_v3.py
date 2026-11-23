"""Master plan V3 D2/X03 wiring: bad (BLOCKED) or late data rejects NEW entries before any reservation; nothing else changes."""
import types

from paper_trading import data_quality, feed_guard
from paper_trading.engine import PaperTradingEngine


def _stub():
    logged = []
    st = types.SimpleNamespace(_log_decision=lambda ex, sym, pick, dec, reason, snap: logged.append((dec, reason)),
                               _guards=types.SimpleNamespace(reserve=lambda *a: (_ for _ in ()).throw(AssertionError("must not reserve"))))
    return st, logged


def test_blocked_coin_gets_no_new_entry(monkeypatch):
    board = data_quality.QualityBoard()
    board.update("BAD/USDT", "15m", {"status": "BLOCKED", "issues": ["gap"]})
    monkeypatch.setattr(data_quality, "BOARD", board)
    monkeypatch.setattr(feed_guard, "GUARD", feed_guard.FeedGuard())
    st, logged = _stub()
    assert PaperTradingEngine._open_if_allowed(st, "book", "ex", "BAD/USDT", {}, {}, {}) == (0, 1)
    assert logged and "data quality BLOCKED" in logged[0][1]


def test_feed_pause_blocks_new_entries(monkeypatch):
    monkeypatch.setattr(data_quality, "BOARD", data_quality.QualityBoard())
    g = feed_guard.FeedGuard()
    g.observe_failure(0)
    g.observe_failure(10 * 60 * 1000)                      # ten minutes without data
    assert g.paused
    monkeypatch.setattr(feed_guard, "GUARD", g)
    st, logged = _stub()
    assert PaperTradingEngine._open_if_allowed(st, "book", "ex", "OK/USDT", {}, {}, {}) == (0, 1)
    assert logged[0][1] == feed_guard.PAUSED_MESSAGE


def test_details_show_quality_feed_and_clock(test_db):
    from paper_trading import self_check
    d = self_check.details()
    assert "data_quality" in d and "feed_guard" in d and "clock" in d


def test_event_window_blocks_new_entries(monkeypatch):
    from paper_trading import event_calendar, depeg_watch
    monkeypatch.setattr(data_quality, "BOARD", data_quality.QualityBoard())
    monkeypatch.setattr(feed_guard, "GUARD", feed_guard.FeedGuard())
    monkeypatch.setattr(event_calendar, "check", lambda *a, **k: (True, "CPI"))
    monkeypatch.setattr(depeg_watch, "refresh", lambda **k: None)
    st, logged = _stub()
    assert PaperTradingEngine._open_if_allowed(st, "book", "ex", "OK/USDT", {}, {}, {}) == (0, 1)
    assert logged[0][1].startswith("event_window")
    # setting off => event gate does not fire (falls through to reserve, which the stub forbids)
    import pytest
    with pytest.raises(AssertionError):
        PaperTradingEngine._open_if_allowed(st, "book", "ex", "OK/USDT", {}, {}, {"event_window_mode": "off"})


def test_depeg_blocks_new_entries(monkeypatch):
    from paper_trading import event_calendar, depeg_watch, risk_v3
    monkeypatch.setattr(data_quality, "BOARD", data_quality.QualityBoard())
    monkeypatch.setattr(feed_guard, "GUARD", feed_guard.FeedGuard())
    monkeypatch.setattr(event_calendar, "check", lambda *a, **k: (False, ""))
    monkeypatch.setattr(depeg_watch, "refresh", lambda **k: None)
    g = risk_v3.DepegGuard()
    g.paused, g.reason = True, "depeg test"
    monkeypatch.setattr(depeg_watch, "GUARD", g)
    st, logged = _stub()
    assert PaperTradingEngine._open_if_allowed(st, "book", "ex", "OK/USDT", {}, {}, {}) == (0, 1)
    assert logged[0][1].startswith("depeg_pause")


def test_details_include_event_and_depeg(test_db):
    from paper_trading import self_check
    d = self_check.details()
    assert "event_calendar" in d and "depeg" in d
