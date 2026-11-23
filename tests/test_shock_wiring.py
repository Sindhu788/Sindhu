"""Master plan V3 X05: shock breaker fed by engine market data; pauses NEW entries with reason shock_pause."""
import time

import pytest

from paper_trading import shock_watch, wallet


@pytest.fixture
def sw(test_db, monkeypatch):
    shock_watch._reset_for_tests()
    wallet._reset_for_tests()
    from paper_trading import kill_switch, telegram_bot
    monkeypatch.setattr(kill_switch, "is_active", lambda: False)
    monkeypatch.setattr(telegram_bot, "validation_class", lambda sid: "ROBUST")
    sent = []
    monkeypatch.setattr(shock_watch, "_alert", lambda t: sent.append(t))
    wallet.ensure()
    yield sent
    shock_watch._reset_for_tests()
    wallet._reset_for_tests()


def feed(btc, others, now):
    shock_watch.record("BTCUSDT", btc, 1e9, now=now)
    for i, c in enumerate(others):
        shock_watch.record(f"C{i}USDT", c, 1e6 + i, now=now)


def test_calm_market_no_pause(sw):
    now = time.time()
    feed(0.5, [0.2] * 15, now)
    assert shock_watch.is_paused(now) == (False, "")


def test_btc_move_pauses_both_directions_and_alerts_once(sw):
    now = time.time()
    feed(-4.5, [0.0] * 12, now)
    paused, why = shock_watch.is_paused(now)
    assert paused and why.startswith("shock_pause")
    assert len(sw) == 1 and sw[0].startswith("WARN")
    shock_watch.is_paused(now + 60)
    assert len(sw) == 1
    shock_watch._reset_for_tests()
    feed(4.5, [0.0] * 12, now)
    assert shock_watch.is_paused(now)[0] is True


def test_breadth_shock(sw):
    now = time.time()
    feed(0.5, [-6.0] * 12 + [0.0] * 3, now)              # 12/16 = 75 % down more than 5 %
    assert shock_watch.is_paused(now)[0] is True


def test_breadth_not_judged_with_too_few_coins(sw):
    now = time.time()
    feed(0.5, [-9.0] * 4, now)                           # only 5 coins reported (incl. BTC): missing data, no verdict
    assert shock_watch.is_paused(now)[0] is False


def test_pause_expires_after_cooldown(sw):
    now = time.time()
    feed(-5.0, [0.0] * 12, now)
    assert shock_watch.is_paused(now)[0] is True
    later = now + 121 * 60
    feed(0.1, [0.0] * 12, later)
    assert shock_watch.is_paused(later)[0] is False


def test_thresholds_validated_stricter_only():
    d = shock_watch.DEFAULT_THRESHOLDS
    assert shock_watch.validated_thresholds({"btc_move_pct": 0}) == d
    assert shock_watch.validated_thresholds({"btc_move_pct": 15}) == d          # looser than default: refused
    assert shock_watch.validated_thresholds({"cooldown_min": 5})["cooldown_min"] == 120.0
    assert shock_watch.validated_thresholds({"btc_move_pct": 2.5})["btc_move_pct"] == 2.5
    assert shock_watch.validated_thresholds({"btc_move_pct": "x"}) == d


def test_wallet_rejects_with_shock_pause_marker(sw):
    now = time.time()
    feed(-6.0, [0.0] * 12, now)
    wallet.offer({"id": "s1", "symbol": "ETH/USDT", "entry_price": 100.0, "stop_loss": 92.0, "take_profit": 110.0, "direction": "long",
                  "strategy_id": "a", "strategy_name": "a", "exchange": "okx", "timeframe": "1h"}, None, {})
    d = wallet.settle(now)[0]
    assert d["decision"] == "rejected" and d["reason"].startswith("shock_pause")
    assert wallet.open_positions() == []
    assert any((r["reason"] or "").startswith("shock_pause") for r in wallet.journal(5))


def test_market_state_feeds_shock_watch(sw):
    import pandas as pd
    from paper_trading import market_state
    idx = pd.date_range("2026-11-01", periods=8, freq="15min", tz="UTC")
    df = pd.DataFrame({"close": [100, 100, 100, 100, 100, 101, 102, 105.0], "volume": [10.0] * 8}, index=idx)
    market_state._note_shock_inputs("BTCUSDT", df)
    btc, _ = shock_watch._inputs(time.time())
    assert abs(btc - 5.0) < 1e-9                         # 105 vs close 1 h (4 bars) earlier = 100
