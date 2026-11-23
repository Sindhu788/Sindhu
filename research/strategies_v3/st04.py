"""ST04 - Volatility squeeze breakout, 4h (frozen spec docs/strategies_v3/ST04.md).

Squeeze (DECISIONS 9a, the signal bar is excluded): the Bollinger(20, 2)
bandwidth of the bar before the signal bar is at or below the P-th percentile
of the bandwidths of the previous 120 bars (bars i-120 .. i-1).
Entry: squeeze, then a 4h close above the upper band with volume >= 1.5 x the
       average volume of the previous 20 bars (i-20 .. i-1); fill at the next 4h open.
Exit:  close below the middle band (fill at the next 4h open), or the stop.
Stop:  initial = entry - d, d = max(min(entry - middle band, 2 x ATR), 1 x ATR)
       (middle band or 2 x ATR, whichever is closer to entry, not closer than
       1 x ATR; values of the signal bar). Trailing = highest close since entry
       (seeded with the entry price) - 3 x ATR(14) of the last closed bar.
       The active stop is the higher of the two, checked intrabar.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind import atr, bollinger, run_long

SPEC_ID = "ST04"
GRID = [{"P": p} for p in (10, 20)]
TIMEFRAMES = {"entry": "4h"}
UNIVERSE_RULE = ("Top 20 by average daily dollar volume, from coins with at least 365 days of "
                 "history at the test start; stablecoins and leveraged tokens excluded.")
BB_N = 20
BB_K = 2.0
PCT_WINDOW = 120
VOL_WINDOW = 20
VOL_MULT = 1.5
ATR_N = 14
TRAIL_ATR_MULT = 3.0
INIT_ATR_MULT = 2.0
MIN_ATR_MULT = 1.0


def squeeze_flags(bw: np.ndarray, P: float) -> np.ndarray:
    """flag[i] = bw[i-1] <= P-th percentile (numpy linear) of bw[i-120 .. i-1].
    The signal bar i itself is never used."""
    bw = np.asarray(bw, dtype=float)
    n = len(bw)
    out = np.zeros(n, dtype=bool)
    for i in range(PCT_WINDOW, n):
        win = bw[i - PCT_WINDOW:i]
        if np.isnan(win).any():
            continue
        out[i] = bw[i - 1] <= np.percentile(win, P)
    return out


def volume_flags(vol: np.ndarray) -> np.ndarray:
    """flag[i] = vol[i] >= 1.5 x mean(vol[i-20 .. i-1]) (signal bar excluded from the average)."""
    v = pd.Series(np.asarray(vol, dtype=float))
    avg_prev = v.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).mean().shift(1).to_numpy(float)
    with np.errstate(invalid="ignore"):
        return v.to_numpy(float) >= VOL_MULT * avg_prev


def entry_signals(df: pd.DataFrame, P: float) -> np.ndarray:
    close = df["close"].astype(float)
    mid, up, lo, bw = bollinger(close, BB_N, BB_K)
    a = atr(df, ATR_N)
    c = close.to_numpy(float)
    with np.errstate(invalid="ignore"):
        brk = c > up
    return squeeze_flags(bw, P) & brk & volume_flags(df["volume"].to_numpy(float)) & ~np.isnan(a)


def initial_stop(entry: float, mid: float, a: float) -> float:
    d = max(min(entry - mid, INIT_ATR_MULT * a), MIN_ATR_MULT * a)
    return entry - d


def simulate_symbol(symbol: str, df: pd.DataFrame, params: dict) -> list:
    P = float(params["P"])
    close = df["close"].astype(float)
    c = close.to_numpy(float)
    mid, _, _, _ = bollinger(close, BB_N, BB_K)
    a = atr(df, ATR_N)
    sig = entry_signals(df, P)

    def init_state(sig_i, entry_i, price):
        s0 = initial_stop(price, mid[sig_i], a[sig_i])
        return {"stop_price": s0, "init": s0, "hh": price}

    def stop_level(st, j):
        return max(st["init"], st["hh"] - TRAIL_ATR_MULT * a[j - 1])

    def close_exit(st, j):
        st["hh"] = max(st["hh"], c[j])
        return "mid_exit" if c[j] < mid[j] else None

    return run_long(symbol, df, sig, init_state, stop_level, close_exit)


def simulate(frames: dict, params: dict) -> list:
    trades = []
    for sym in sorted(frames):
        df = frames[sym][TIMEFRAMES["entry"]]
        if len(df) == 0:
            continue
        trades.extend(simulate_symbol(sym, df, params))
    return trades
