"""ST03 - Mean reversion inside an uptrend, RSI(2) (frozen spec docs/strategies_v3/ST03.md).

Entry: last closed 4h close > EMA(100) of 4h closes, and 1h RSI(2) < T at the
       close of a 1h candle; fill at the next 1h open.
Exit:  RSI(2) > 60 on a 1h close (fill at the next 1h open), or 24 hours
       elapsed (DECISIONS 9d: exit at the first 1h open at or after entry + 24 h),
       or the stop.
Stop:  entry - 2 x ATR(14, 1h) (ATR of the signal candle), intrabar price level.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind import align_htf, atr, ema, rsi, run_long

SPEC_ID = "ST03"
GRID = [{"T": t} for t in (5, 10, 15)]
TIMEFRAMES = {"entry": "1h", "trend": "4h"}
UNIVERSE_RULE = ("Top 20 by average daily dollar volume, from coins with at least 365 days of "
                 "history at the test start; stablecoins and leveraged tokens excluded.")
EMA_N = 100
RSI_N = 2
RSI_EXIT = 60.0
STOP_ATR_MULT = 2.0
ATR_N = 14
TIME_EXIT = pd.Timedelta(hours=24)


def trend_ok(df_1h: pd.DataFrame, df_4h: pd.DataFrame) -> np.ndarray:
    c4 = df_4h["close"].astype(float)
    up = (c4 > ema(c4, EMA_N)).to_numpy(float)  # NaN EMA -> False -> 0.0
    al = align_htf(up, df_4h.index, TIMEFRAMES["trend"], df_1h.index, TIMEFRAMES["entry"])
    return np.nan_to_num(al, nan=0.0) > 0.5


def simulate_symbol(symbol: str, df: pd.DataFrame, df_4h: pd.DataFrame, params: dict) -> list:
    T = float(params["T"])
    r = rsi(df["close"].astype(float), RSI_N)
    a = atr(df, ATR_N)
    idx = df.index
    with np.errstate(invalid="ignore"):
        entry_sig = trend_ok(df, df_4h) & (r < T) & ~np.isnan(a)

    def init_state(sig_i, entry_i, price):
        return {"stop_price": price - STOP_ATR_MULT * a[sig_i], "t0": idx[entry_i]}

    def stop_level(st, j):
        return st["stop_price"]

    def close_exit(st, j):
        return "rsi_exit" if r[j] > RSI_EXIT else None

    def open_exit(st, j):
        return "time" if idx[j] >= st["t0"] + TIME_EXIT else None

    return run_long(symbol, df, entry_sig, init_state, stop_level, close_exit, open_exit)


def simulate(frames: dict, params: dict) -> list:
    trades = []
    for sym in sorted(frames):
        df = frames[sym][TIMEFRAMES["entry"]]
        if len(df) == 0:
            continue
        trades.extend(simulate_symbol(sym, df, frames[sym][TIMEFRAMES["trend"]], params))
    return trades
