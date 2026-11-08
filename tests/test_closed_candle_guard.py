"""Master plan V3 D1: every live decision reads CLOSED candles only, and the live path equals the backtest path at every closed candle.

1. closed_recent_frame drops a still-forming last candle (and refuses future timestamps).
2. Replay: at many moments inside an 8-hour window the live path (feed INCLUDING the forming candle of every timeframe) must give the
   same decision as the backtest code (ConfiguredStrategy on closed-only frames cut at the same moment, same window start)."""
import os

import pandas as pd
import pytest

import test_tiered_scan_equivalence as T


def test_forming_candle_is_dropped_and_future_rejected():
    from paper_trading.market_data_guard import closed_recent_frame
    idx = pd.date_range("2026-11-08T09:00:00Z", periods=3, freq="1h")
    df = pd.DataFrame({"open": [1, 2, 3], "high": [1, 2, 3], "low": [1, 2, 3], "close": [1, 2, 3], "volume": [1, 1, 1]}, index=idx, dtype=float)
    now = int(pd.Timestamp("2026-11-08T11:30:00Z").timestamp() * 1000)          # the 11:00 candle is still forming
    closed, _ = closed_recent_frame(df, "1h", now_ms=now)
    assert closed.index[-1] == pd.Timestamp("2026-11-08T10:00:00Z") and len(closed) == 2
    at_close = int(pd.Timestamp("2026-11-08T12:00:00Z").timestamp() * 1000)     # exactly at close time it counts as closed
    assert closed_recent_frame(df, "1h", now_ms=at_close)[0].index[-1] == pd.Timestamp("2026-11-08T11:00:00Z")
    with pytest.raises(Exception):
        closed_recent_frame(df, "1h", now_ms=int(pd.Timestamp("2026-11-08T10:30:00Z").timestamp() * 1000))   # 11:00 is in the future


def test_live_path_equals_backtest_path_at_every_closed_candle(replay, monkeypatch):
    from paper_trading import signal_generator
    from backtest_engine.configured_strategy import ConfiguredStrategy
    from backtest_engine.mtf_context import MultiTimeframeContext
    monkeypatch.setenv("SINDHU_TIERED_SCAN", "0")
    strategies = T._pick_strategies()
    assert len(strategies) >= 3
    start = T.T0 + pd.Timedelta(days=T.DAYS - 1)
    checked = signals = 0
    for k in range(0, 8 * 60, 7):
        now = start + pd.Timedelta(minutes=k, seconds=41)
        replay["ms"] = int(now.timestamp() * 1000)
        live = {c["strategy_id"]: (c["action"], c.get("stop_loss"), c.get("take_profit"))
                for c in signal_generator.strategy_candidates("synthetic", "SYN/USDT", strategies, [], {"lookback_days": 20})}
        settings = {"lookback_days": 20}
        for s in strategies:
            cfg = s["config"]
            frames = {}
            for role, tf in cfg.timeframes.items():                       # backtest view: only candles CLOSED at `now`
                df = T._frame(tf)
                closes = df.index + pd.Timedelta(milliseconds=T_PERIOD[tf])
                start_ms = signal_generator.role_start_ms(settings, tf)          # same per-role window as the live path (S9)
                df = df[(closes <= now) & (df.index >= pd.Timestamp(start_ms, unit="ms", tz="UTC"))]
                frames[role] = df.copy()
            strat = ConfiguredStrategy(cfg)
            merged = strat.prepare(strat.prepare_context(MultiTimeframeContext.from_frames(frames, dict(cfg.timeframes))))
            sig = strat.on_bar(merged, len(merged) - 1, position=None)
            expect = (sig.action, sig.stop_loss, sig.take_profit) if sig is not None and sig.action in ("buy", "sell") else None
            assert live.get(s["strategy_id"]) == expect, (s["strategy_id"], str(now))
            checked += 1
            signals += expect is not None
    assert checked > 100
    print("checked", checked, "signals", signals)


T_PERIOD = {"1m": 60_000, "5m": 300_000, "15m": 900_000, "1h": 3_600_000, "4h": 14_400_000, "1d": 86_400_000}
replay = T.replay


def test_fast_roles_use_the_shorter_window_and_never_more_than_lookback_days():
    from paper_trading import signal_generator as sg
    assert sg.role_lookback_days({"lookback_days": 20}, "1m") == 7
    assert sg.role_lookback_days({"lookback_days": 20}, "15m") == 7
    assert sg.role_lookback_days({"lookback_days": 20}, "1h") == 20
    assert sg.role_lookback_days({"lookback_days": 5}, "5m") == 5                     # never longer than the main window
    assert sg.role_lookback_days({"lookback_days": 20, "fast_lookback_days": 10}, "5m") == 10
