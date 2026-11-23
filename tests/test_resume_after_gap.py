"""Master plan V3 O3: the laptop sleeps ~30 minutes mid-run. On wake the next scan must (a) repair the candle gap with an INCREMENTAL
fetch (no cold re-download, no holes) and (b) not double-enter a position that was opened before the pause (duplicate guard).
Fake exchange and fake clocks only; no network."""
import time

import pytest

from data_engine import live_candles
from paper_trading import wallet

M = 60_000
T0 = 1_790_000_000_000 - (1_790_000_000_000 % M)


class FakeExchange:
    def __init__(self):
        self.now = T0
        self.calls = []

    def get_ohlcv(self, symbol, interval, since_ms=None, limit=1000):
        start = max(since_ms, T0 - 5 * 1440 * M)
        start = start - (start % M) + (M if start % M else 0)
        rows, t = [], start
        while t + M <= self.now and len(rows) < limit:      # closed candles only
            rows.append([t, 100.0, 101.0, 99.0, 100.5, 10.0, t + M - 1, 10.0, 5])
            t += M
        self.calls.append((since_ms, len(rows)))
        return rows


@pytest.fixture
def fake(monkeypatch):
    ex = FakeExchange()
    live_candles.clear_cache()
    monkeypatch.setattr(live_candles, "get_exchange_client", lambda name: ex)
    monkeypatch.setattr(live_candles, "REQUEST_DELAY_SECONDS", 0)
    yield ex
    live_candles.clear_cache()


def test_30_minute_pause_gap_is_repaired_incrementally(fake):
    start = T0 - 2 * 1440 * M
    fake.now = T0 + 5 * M
    live_candles.get_ohlcv_live("binance", "BTC/USDT", "1m", start, fake.now)
    cold = len(fake.calls)
    assert cold >= 2
    fake.calls.clear()
    fake.now += 30 * M                                       # laptop slept 30 minutes; no scan ran meanwhile
    df = live_candles.get_ohlcv_live("binance", "BTC/USDT", "1m", start, fake.now)
    assert 1 <= len(fake.calls) <= 2, fake.calls             # incremental, not a cold re-download
    assert fake.calls[0][0] >= T0 - M                        # asked only from near the old edge, not from the window start
    idx = [t.value // 1_000_000 for t in df.index]
    assert idx == sorted(set(idx))                           # no duplicate candles
    assert all(b - a == M for a, b in zip(idx, idx[1:]))     # no hole left by the pause
    assert idx[-1] >= fake.now - 2 * M                       # newest closed candle is present


@pytest.fixture
def w(test_db, monkeypatch):
    wallet._reset_for_tests()
    from paper_trading import kill_switch, telegram_bot
    monkeypatch.setattr(kill_switch, "is_active", lambda: False)
    monkeypatch.setattr(telegram_bot, "validation_class", lambda sid: "ROBUST")
    wallet.ensure()
    yield wallet
    wallet._reset_for_tests()


_n = [0]


def _pos():
    _n[0] += 1
    return {"id": f"gap{_n[0]}", "symbol": "SOL/USDT", "entry_price": 100.0, "stop_loss": 90.0, "take_profit": 110.0,
            "direction": "long", "strategy_id": "s1", "strategy_name": "s1", "exchange": "okx", "timeframe": "1h", "confidence": 60}


def test_same_signal_after_30_minute_pause_does_not_double_enter(w):
    w.offer(_pos())
    assert w.settle()[0]["decision"] == "opened"
    before = len(w.open_positions())
    w.offer(_pos())                                          # first scan after wake re-offers the same coin and direction
    out = w.settle(now=time.time() + 30 * 60)                # fake clock: 30 minutes later
    assert out[0]["decision"] == "rejected" and "duplicate" in out[0]["reason"]
    assert len(w.open_positions()) == before == 1
