"""ST01 - BTC 200-day moving-average regime filter (frozen spec docs/strategies_v3/ST01.md).

Entry: daily close > SMA(L) * (1 + buffer); fill at the next daily open.
Exit:  daily close < SMA(L) * (1 - buffer) (fill at the next daily open), or an
       intrabar trailing stop at 3 x ATR(14) below the highest close since entry.
Also exports the regime flag ``btc_above_200d`` (BTC daily close > SMA(200)).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind import atr, run_long, sma

SPEC_ID = "ST01"
GRID = [{"L": L, "buffer": b} for L in (150, 200, 250) for b in (0.0, 0.02)]
TIMEFRAMES = {"entry": "1d"}
UNIVERSE_RULE = "BTC/USDT and ETH/USDT, daily."
TRAIL_ATR_MULT = 3.0
ATR_N = 14


def btc_above_200d(btc_daily: pd.DataFrame) -> pd.Series:
    """Regime flag per daily bar (indexed by candle open time), known at that
    bar's close: close > SMA(200). False while the SMA is undefined."""
    close = btc_daily["close"].astype(float)
    s = sma(close, 200)
    return (close > s).fillna(False).astype(bool)


def simulate_symbol(symbol: str, df: pd.DataFrame, params: dict) -> list:
    L = int(params["L"])
    b = float(params["buffer"])
    close = df["close"].astype(float)
    c = close.to_numpy(float)
    ma = sma(close, L).to_numpy(float)
    a = atr(df, ATR_N)
    with np.errstate(invalid="ignore"):
        entry_sig = c > ma * (1.0 + b)
        exit_sig = c < ma * (1.0 - b)

    def init_state(sig_i, entry_i, price):
        return {"hh": price, "stop_price": price - TRAIL_ATR_MULT * a[sig_i]}

    def stop_level(st, j):
        # highest close since entry (seeded with the entry price) minus 3 x ATR of the last closed bar
        return st["hh"] - TRAIL_ATR_MULT * a[j - 1]

    def close_exit(st, j):
        st["hh"] = max(st["hh"], c[j])
        return "ma_exit" if exit_sig[j] else None

    return run_long(symbol, df, entry_sig, init_state, stop_level, close_exit)


def simulate(frames: dict, params: dict) -> list:
    trades = []
    for sym in sorted(frames):
        df = frames[sym][TIMEFRAMES["entry"]]
        if len(df) == 0:
            continue
        trades.extend(simulate_symbol(sym, df, params))
    return trades
