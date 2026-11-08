"""Master plan V3 S3: the in-memory resampled-candle cache must return exactly what the uncached path returns."""
import numpy as np
import pandas as pd
import pytest

from data_engine import resample, storage
from paper_trading import resample_cache as rc

COINS = [f"C{i}/USDT" for i in range(10)]
TFS = ["5m", "15m", "1h", "4h", "1d"]
T0 = 1_760_000_000_000 // 60_000 * 60_000
N = 3 * 1440 + 37


def _rows(seed, n=N):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.001, n)))
    out = []
    for k in range(n):
        o = close[k - 1] if k else close[0]
        c = close[k]
        t = T0 + k * 60_000
        out.append((t, o, max(o, c) * 1.0005, min(o, c) * 0.9995, c, float(rng.uniform(1, 9)), t + 59_999, float(rng.uniform(1, 9)), int(rng.integers(1, 50))))
    return out


@pytest.fixture
def fake_store(monkeypatch):
    data = {c: _rows(i) for i, c in enumerate(COINS)}
    calls = {"n": 0}

    def get_klines_range(exchange, symbol, start_ms, end_ms):
        calls["n"] += 1
        return [r for r in data[symbol] if (start_ms is None or r[0] >= start_ms) and (end_ms is None or r[0] <= end_ms)]

    def bounds(exchange, symbol):
        d = data[symbol]
        return (d[0][0], d[-1][0]) if d else (None, None)

    monkeypatch.setattr(storage, "get_klines_range", get_klines_range)
    monkeypatch.setattr(storage, "get_symbol_time_bounds", bounds)
    monkeypatch.setattr(resample.resample_cache, "load", lambda *a, **k: None)      # disk cache out of the picture
    monkeypatch.setattr(resample.resample_cache, "save", lambda *a, **k: None)
    monkeypatch.setattr(resample, "LIVE_CANDLES_ONLY", False)
    monkeypatch.delenv("SINDHU_BACKTEST_SOURCE", raising=False)
    monkeypatch.delenv("SINDHU_LIVE_CANDLES", raising=False)
    monkeypatch.delenv("SINDHU_RESAMPLE_CACHE", raising=False)
    rc.clear()
    return data, calls


def _same(a, b):
    pd.testing.assert_frame_equal(a, b, check_exact=True, check_freq=True)
    assert a.index.equals(b.index) and a.dtypes.equals(b.dtypes)


def test_equivalence_10_coins_x_5_timeframes_miss_and_hit(fake_store):
    start = T0 + 5 * 3_600_000 + 7 * 60_000        # deliberately splits the boundary bucket
    end = T0 + 2 * 86_400_000 + 13 * 60_000
    for coin in COINS:
        for tf in TFS:
            for s, e in ((None, None), (start, None), (start, end)):
                ref = resample.get_ohlcv("x", coin, tf, s, e)
                first = rc.get_ohlcv("x", coin, tf, s, e)        # miss
                second = rc.get_ohlcv("x", coin, tf, s, e)       # hit
                _same(ref, first)
                _same(ref, second)
    st = rc.stats()
    assert st["hits"] >= 150 and st["misses"] >= 150


def test_hit_saves_the_resampling_work(fake_store):
    _, calls = fake_store
    rc.get_ohlcv("x", COINS[0], "1h")
    n = calls["n"]
    rc.get_ohlcv("x", COINS[0], "1h")
    assert calls["n"] == n


def test_returned_frames_are_private_copies(fake_store):
    a = rc.get_ohlcv("x", COINS[0], "1h")
    a["rsi"] = 1.0
    a.iloc[0, 0] = -1.0
    b = rc.get_ohlcv("x", COINS[0], "1h")
    assert "rsi" not in b.columns and b.iloc[0, 0] != -1.0
    _same(b, resample.get_ohlcv("x", COINS[0], "1h"))


def test_new_base_candles_invalidate(fake_store):
    data, _ = fake_store
    rc.get_ohlcv("x", COINS[0], "1h")
    last = data[COINS[0]][-1]
    t = last[0] + 60_000
    data[COINS[0]].append((t, last[4], last[4] + 1, last[4] - 1, last[4] + 0.5, 3.0, t + 59_999, 3.0, 4))
    fresh = rc.get_ohlcv("x", COINS[0], "1h")
    _same(fresh, resample.get_ohlcv("x", COINS[0], "1h"))
    assert rc.stats()["entries"] == 1                       # stale entry replaced, not accumulated


def test_cache_is_bounded(fake_store, monkeypatch):
    monkeypatch.setattr(rc, "MAX_ENTRIES", 5)
    for coin in COINS:
        for tf in TFS:
            rc.get_ohlcv("x", coin, tf)
    assert rc.stats()["entries"] <= 5
    monkeypatch.setattr(rc, "MAX_BYTES", 20_000)
    rc.clear()
    for coin in COINS[:4]:
        rc.get_ohlcv("x", coin, "5m")
    assert rc.stats()["bytes"] <= 20_000


def test_env_switch_and_bypasses(fake_store, monkeypatch):
    monkeypatch.setenv("SINDHU_RESAMPLE_CACHE", "0")
    rc.get_ohlcv("x", COINS[0], "1h")
    assert rc.stats()["entries"] == 0
    monkeypatch.delenv("SINDHU_RESAMPLE_CACHE")
    rc.get_ohlcv("x", COINS[0], "1m")
    assert rc.stats()["entries"] == 0
    monkeypatch.setenv("SINDHU_LIVE_CANDLES", "1")
    calls = []
    rc.get_ohlcv("x", COINS[0], "1h", base=lambda *a: calls.append(a) or pd.DataFrame())
    assert calls and rc.stats()["entries"] == 0


def test_no_data_passes_through(fake_store, monkeypatch):
    monkeypatch.setattr(storage, "get_symbol_time_bounds", lambda e, s: (None, None))
    out = rc.get_ohlcv("x", COINS[0], "1h")
    assert out.empty and rc.stats()["entries"] == 0
