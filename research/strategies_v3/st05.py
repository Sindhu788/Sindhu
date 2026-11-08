"""ST05 - Supertrend / ATR trailing trend, 4h (frozen spec docs/strategies_v3/ST05.md).

Entry: Supertrend(period, multiplier) flips up on a 4h close and the last
       closed daily close is above EMA(50) of daily closes; fill at the next 4h open.
Exit:  Supertrend flips down on a 4h close; fill at the next 4h open. No price stop.
Sizing stop (DECISIONS #2): entry - max(2 x ATR(14, 4h), entry - Supertrend line),
       values of the signal bar. Sizing only, not an exit.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind import align_htf, atr, ema, run_long, supertrend

SPEC_ID = "ST05"
GRID = [{"period": p, "multiplier": m} for p in (10, 14) for m in (2, 3)]
TIMEFRAMES = {"entry": "4h", "trend": "1d"}
UNIVERSE_RULE = ("Top 20 by average daily dollar volume, from coins with at least 365 days of "
                 "history at the test start; stablecoins and leveraged tokens excluded.")
EMA_N = 50
SIZING_ATR_MULT = 2.0
ATR_N = 14


def flips(dirn: np.ndarray):
    """(flip_up, flip_down) boolean arrays: direction changed on this bar's close."""
    d = np.asarray(dirn)
    prev = np.zeros_like(d)
    prev[1:] = d[:-1]
    return (d == 1) & (prev == -1), (d == -1) & (prev == 1)


def daily_ok(df_4h: pd.DataFrame, df_1d: pd.DataFrame) -> np.ndarray:
    c = df_1d["close"].astype(float)
    up = (c > ema(c, EMA_N)).to_numpy(float)
    al = align_htf(up, df_1d.index, TIMEFRAMES["trend"], df_4h.index, TIMEFRAMES["entry"])
    return np.nan_to_num(al, nan=0.0) > 0.5


def simulate_symbol(symbol: str, df: pd.DataFrame, df_1d: pd.DataFrame, params: dict) -> list:
    line, dirn = supertrend(df, int(params["period"]), float(params["multiplier"]))
    up, down = flips(dirn)
    a = atr(df, ATR_N)
    sig = up & daily_ok(df, df_1d) & ~np.isnan(a)

    def init_state(sig_i, entry_i, price):
        dist = max(SIZING_ATR_MULT * a[sig_i], price - line[sig_i])
        return {"stop_price": price - dist}

    def close_exit(st, j):
        return "supertrend_flip" if down[j] else None

    return run_long(symbol, df, sig, init_state, None, close_exit)


def simulate(frames: dict, params: dict) -> list:
    trades = []
    for sym in sorted(frames):
        df = frames[sym][TIMEFRAMES["entry"]]
        if len(df) == 0:
            continue
        trades.extend(simulate_symbol(sym, df, frames[sym][TIMEFRAMES["trend"]], params))
    return trades
