"""Master plan V3 S1: the candle-close memo must not change any signal.

Replays live scans (every 3 minutes over 8 hours of synthetic but deterministic candles) for real strategies from the repo library
with different entry timeframes, once with SINDHU_TIERED_SCAN off and once on, and requires the candidate list of EVERY scan to be
identical. The memo must also have saved work (hits > 0). The longer replay on stored market data is tools/tiered_equivalence.py."""
import json
import os

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "strategies", "library")
T0 = pd.Timestamp("2026-10-01T00:00:00Z")
DAYS = 24


def _base_1m():
    rng = np.random.default_rng(7)
    n = DAYS * 1440 + 600
    ret = rng.normal(0, 0.0012, n) + 0.00002 * np.sin(np.arange(n) / 700.0)
    close = 100 * np.exp(np.cumsum(ret))
    open_ = np.r_[close[0], close[:-1]]
    wig = np.abs(rng.normal(0, 0.0008, n)) * close
    idx = pd.date_range(T0, periods=n, freq="1min", tz="UTC")
    return pd.DataFrame({"open": open_, "high": np.maximum(open_, close) + wig, "low": np.minimum(open_, close) - wig,
                         "close": close, "volume": rng.uniform(50, 500, n)}, index=idx)


BASE = _base_1m()
RULE = {"1m": "1min", "5m": "5min", "15m": "15min", "1h": "1h", "4h": "4h", "1d": "1D"}
_CACHE = {}


def _frame(tf):
    if tf not in _CACHE:
        _CACHE[tf] = BASE if tf == "1m" else BASE.resample(RULE[tf], label="left", closed="left").agg(
            {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
    return _CACHE[tf]


def _pick_strategies():
    """Enabled-in-production style picks: one per entry timeframe that the synthetic data can serve."""
    from backtest_engine import strategy_library as lib
    want, out = ["5m", "15m", "1h", "4h", "1d"], []
    for sid in sorted(os.listdir(LIB)):
        try:
            meta = json.load(open(os.path.join(LIB, sid, "meta.json"), encoding="utf-8"))
            cfg = lib.load(sid)
        except Exception:
            continue
        tfs = dict(cfg.timeframes)
        if not set(tfs.values()) <= set(RULE) or meta.get("archived"):
            continue
        e = tfs.get("entry")
        if e in want and (len(tfs) > 1 or e in ("4h", "1d")):
            want.remove(e)
            out.append({"strategy_id": sid, "strategy_name": meta.get("name", sid), "priority": 5,
                        "strategy_version": meta.get("current_version"), "config": cfg})
        if not want:
            break
    return out


@pytest.fixture
def replay(monkeypatch):
    from backtest_engine import strategy_library as lib
    monkeypatch.setattr(lib, "_LIBRARY_DIR", LIB)
    clock = {"ms": 0}
    import time as _time
    monkeypatch.setattr(_time, "time", lambda: clock["ms"] / 1000.0)

    def fake_get_ohlcv(exchange, symbol, tf, start_ms=None, end_ms=None):
        df = _frame(tf)
        now = pd.Timestamp(clock["ms"], unit="ms", tz="UTC")
        out = df[df.index <= now]                                  # includes the still-forming candle, like the live feed
        if start_ms is not None:
            out = out[out.index >= pd.Timestamp(start_ms, unit="ms", tz="UTC")]
        return out.copy()

    import backtest_engine.mtf_context as mtf
    monkeypatch.setattr(mtf, "get_ohlcv", fake_get_ohlcv)
    return clock


def _run(clock, strategies, memo_on, monkeypatch):
    from paper_trading import signal_generator, candle_memo
    candle_memo.clear()
    if memo_on:
        monkeypatch.setenv("SINDHU_TIERED_SCAN", "1")
    else:
        monkeypatch.setenv("SINDHU_TIERED_SCAN", "0")
    results = []
    start = T0 + pd.Timedelta(days=DAYS - 1)
    for k in range(0, 8 * 60, 3):                                  # a scan every 3 minutes for 8 hours
        clock["ms"] = int((start + pd.Timedelta(minutes=k, seconds=17)).timestamp() * 1000)
        cands = signal_generator.strategy_candidates("synthetic", "SYN/USDT", strategies, [], {"lookback_days": 20})
        results.append(sorted((c["strategy_id"], c["action"], round(c["entry_price"], 8), c.get("stop_loss"), c.get("take_profit"))
                              for c in cands))
    return results, candle_memo.stats()


def test_memo_on_gives_exactly_the_same_candidates_as_off(replay, monkeypatch):
    strategies = _pick_strategies()
    assert len(strategies) >= 3, "need real strategies with several entry timeframes"
    off, _ = _run(replay, strategies, False, monkeypatch)
    on, st = _run(replay, strategies, True, monkeypatch)
    assert on == off
    assert st["hits"] > st["misses"]                               # most scans reuse the result
    print("strategies", [s["config"].timeframes for s in strategies], "signals", sum(len(r) for r in off), "memo", st)


def test_expected_last_closed_candle_and_keys():
    from paper_trading import candle_memo as cm
    now = int(pd.Timestamp("2026-11-08T10:07:30Z").timestamp() * 1000)
    assert cm.expected_last_closed_open_ms("1h", now) == int(pd.Timestamp("2026-11-08T09:00:00Z").timestamp() * 1000)
    assert cm.expected_last_closed_open_ms("5m", now) == int(pd.Timestamp("2026-11-08T10:00:00Z").timestamp() * 1000)
    assert cm.expected_last_closed_open_ms("1d", now) == int(pd.Timestamp("2026-11-07T00:00:00Z").timestamp() * 1000)
    assert cm.expected_last_closed_open_ms("1w", now) is None and cm.expected_last_closed_open_ms("1M", now) is None


def test_memo_is_on_by_default_can_be_switched_off_and_stores_only_up_to_date_data(monkeypatch):
    from paper_trading import candle_memo as cm
    monkeypatch.delenv("SINDHU_TIERED_SCAN", raising=False)
    assert cm.enabled()
    monkeypatch.setenv("SINDHU_TIERED_SCAN", "0")
    assert not cm.enabled()

    class Cfg:
        timeframes = {"entry": "1h"}
    s = {"strategy_id": "x", "strategy_version": 1, "config": Cfg()}
    now = int(pd.Timestamp("2026-11-08T10:07:30Z").timestamp() * 1000)
    stale = pd.DataFrame({"close": [1.0]}, index=[pd.Timestamp("2026-11-08T08:00:00Z")])     # exchange lagging one candle
    assert cm.store("ex", "A", s, {"entry": stale}, [], None, now_ms=now) is False
    fresh = pd.DataFrame({"close": [1.0]}, index=[pd.Timestamp("2026-11-08T09:00:00Z")])
    cm.clear()
    assert cm.store("ex", "A", s, {"entry": fresh}, [], {"strategy_id": "x"}, now_ms=now) is True
    assert cm.lookup("ex", "A", s, Cfg.timeframes, [], now_ms=now + 60_000) == (True, {"strategy_id": "x"})
    assert cm.lookup("ex", "A", s, Cfg.timeframes, [], now_ms=now + 3_600_000)[0] is False       # a new 1h candle closed
