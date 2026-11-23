"""Master plan V4 V3-S1: tier_gate ("armed" coins). A strategy is skipped only while a pure higher-timeframe condition that every
entry path needs is false and cannot change before that role's next candle; everything else is evaluated exactly as before.
Synthetic deterministic candles (tests/test_tiered_scan_equivalence.py generator); no network, no database."""
import importlib.util
import os

import pandas as pd
import pytest

from backtest_engine.strategy_config import Condition, StrategyConfig

_spec = importlib.util.spec_from_file_location("tse", os.path.join(os.path.dirname(__file__), "test_tiered_scan_equivalence.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)


@pytest.fixture
def clock(monkeypatch):
    import time as _time
    import backtest_engine.mtf_context as mtf
    c = {"ms": 0}
    monkeypatch.setattr(_time, "time", lambda: c["ms"] / 1000.0)
    monkeypatch.setenv("SINDHU_RESAMPLE_CACHE", "0")

    def fake(exchange, symbol, tf, start_ms=None, end_ms=None):
        df = T._frame(tf)
        now = pd.Timestamp(c["ms"], unit="ms", tz="UTC")
        out = df[df.index <= now]
        if start_ms is not None:
            out = out[out.index >= pd.Timestamp(start_ms, unit="ms", tz="UTC")]
        return out.copy()
    monkeypatch.setattr(mtf, "get_ohlcv", fake)
    from paper_trading import candle_memo, tier_gate
    candle_memo.clear()
    tier_gate.clear()
    yield c
    tier_gate.clear()


def _strategy(sid, long=None, short=None, entry=None):
    cfg = StrategyConfig(name=sid, timeframes={"bias": "1h", "entry": "5m"},
                         indicators=[{"name": "ema", "params": {"period": 20}, "role": "bias"},
                                     {"name": "rsi", "params": {"period": 14}, "role": "entry"}],
                         entry_conditions=entry or [], long_entry_conditions=long or [], short_entry_conditions=short or [])
    return {"strategy_id": sid, "strategy_name": sid, "strategy_version": 1, "priority": 5, "config": cfg}


BIAS_FALSE = Condition(type="indicator_compare", indicator="ema", params={"period": 20}, op=">", value=1e12, role="bias")
BIAS_MIXED = Condition(type="price_compare", indicator="ema", params={"period": 20}, op=">", role="bias")       # reads entry close
RSI_ANY = Condition(type="indicator_compare", indicator="rsi", params={"period": 14}, op="<", value=101)


def _scan(clock, strategies, minute):
    from paper_trading import signal_generator
    t0 = T.T0 + pd.Timedelta(days=T.DAYS - 2)
    clock["ms"] = int((t0 + pd.Timedelta(minutes=minute, seconds=17)).timestamp() * 1000)
    return signal_generator.strategy_candidates("synthetic", "SYN/USDT", strategies, [], {"lookback_days": 20})


def test_pure_false_bias_disarms_until_the_next_bias_close(clock, monkeypatch):
    from paper_trading import tier_gate
    monkeypatch.setenv("SINDHU_TIER_ARMING", "1")
    s = [_strategy("pure", entry=[BIAS_FALSE, RSI_ANY])]
    for m in range(5, 60, 5):                       # one 1h bias candle: evaluated once, then skipped
        assert _scan(clock, s, m) == []
    st = tier_gate.stats()
    assert st["evaluated"] == 1 and st["disarmed"] == 1 and st["skipped"] == 10
    _scan(clock, s, 65)                             # a new 1h candle closed: evaluated again
    assert tier_gate.stats()["evaluated"] == 2 and tier_gate.stats()["expired"] == 1


def test_condition_reading_entry_data_is_never_skipped(clock, monkeypatch):
    from paper_trading import tier_gate
    monkeypatch.setenv("SINDHU_TIER_ARMING", "1")
    s = [_strategy("mixed", entry=[BIAS_MIXED, Condition(type="indicator_compare", indicator="rsi", params={"period": 14},
                                                         op=">", value=101)])]
    for m in range(5, 60, 5):
        _scan(clock, s, m)
    assert tier_gate.stats()["skipped"] == 0 and tier_gate.stats()["disarmed"] == 0


def test_only_one_direction_blocked_is_never_skipped(clock, monkeypatch):
    from paper_trading import tier_gate
    monkeypatch.setenv("SINDHU_TIER_ARMING", "1")
    never = Condition(type="indicator_compare", indicator="rsi", params={"period": 14}, op=">", value=101)
    s = [_strategy("half", long=[BIAS_FALSE, RSI_ANY], short=[never])]   # short side has no higher-timeframe killer
    for m in range(5, 60, 5):
        _scan(clock, s, m)
    assert tier_gate.stats()["skipped"] == 0


def test_default_off_and_switch(monkeypatch):
    from paper_trading import tier_gate
    monkeypatch.delenv("SINDHU_TIER_ARMING", raising=False)
    assert not tier_gate.enabled()
    monkeypatch.setenv("SINDHU_TIER_ARMING", "1")
    assert tier_gate.enabled()


def test_library_strategies_identical_with_and_without_the_gate(clock, monkeypatch):
    """Every enabled library strategy with a higher-timeframe condition in each entry path: same candidates in every scan."""
    from backtest_engine import strategy_library as lib
    from paper_trading import candle_memo, tier_gate
    import json
    monkeypatch.setattr(lib, "_LIBRARY_DIR", T.LIB)
    ids = ["b36687e8401a", "59978271c6ce", "b4caef4ee47d", "99fbf2454f8a", "86ceac60820b", "480cc42075a4", "8d527d2e0861",
           "d62e5015a93b", "45a238de1868", "6c9dddb14b67", "798166a860a3", "d3e441733525"]
    strategies = []
    for sid in ids:
        try:
            cfg = lib.load(sid)
        except Exception:
            continue
        if set(cfg.timeframes.values()) <= set(T.RULE):
            meta = json.load(open(os.path.join(T.LIB, sid, "meta.json"), encoding="utf-8"))
            strategies.append({"strategy_id": sid, "strategy_name": sid, "priority": 5,
                               "strategy_version": meta.get("current_version"), "config": cfg})
    assert len(strategies) >= 5

    def run(on):
        monkeypatch.setenv("SINDHU_TIER_ARMING", "1" if on else "0")
        candle_memo.clear()
        tier_gate.clear()
        out = []
        for m in range(0, 3 * 60, 10):
            out.append(sorted((c["strategy_id"], c["action"], round(c["entry_price"], 8), c.get("stop_loss"), c.get("take_profit"))
                              for c in _scan(clock, strategies, m)))
        return out, tier_gate.stats()
    off, _ = run(False)
    on, st = run(True)
    assert on == off
    print("gate", st, "signals", sum(map(len, off)))
