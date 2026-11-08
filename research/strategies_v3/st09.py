"""ST09 - Relative strength versus BTC, daily (frozen spec ST09.md, DECISIONS 9b).

ratio = coin close / BTC close (same daily candle).
- Entry signal (closed daily candle): ratio > max(ratio over the previous N candles)
  and coin close > SMA(50) and BTC close > SMA(200) (ST1 flag). Entry at the next open.
- Exit: ratio < min(ratio over the previous M candles) on a close -> exit at the next open;
  or a 3 x ATR(14) trailing stop (price level, intrabar) from the highest close since entry.
  Initial stop (before the first close in the trade) = entry - 3 x ATR at the signal candle;
  afterwards stop = max(previous stop, highest close since entry - 3 x ATR at that close).
Requires a BTC frame in ``frames``; BTC itself is not traded. Costs not applied here.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind2 import atr_wilder, find_symbol, make_trade, sma

SPEC_ID = "ST09"
GRID = [
    {"breakout_window": nb, "exit_window": m}
    for nb in (20, 40)
    for m in (10, 20)
]
TIMEFRAMES = {"signal": "1d", "entry": "1d"}
UNIVERSE_RULE = ("The eligible 50 excluding BTC (>= 365 days of history at the test start; "
                 "stablecoins and leveraged tokens excluded), daily; BTC frame required for the ratio")

ATR_MULT = 3.0


def _simulate_symbol(sym, df, btc_close, btc_regime, params):
    nb, m = int(params["breakout_window"]), int(params["exit_window"])
    bc = btc_close.reindex(df.index)
    ratio = df["close"] / bc
    r_hi = ratio.rolling(nb, min_periods=nb).max().shift(1)
    r_lo = ratio.rolling(m, min_periods=m).min().shift(1)
    sma50 = sma(df["close"], 50)
    regime = btc_regime.reindex(df.index).fillna(False).astype(bool)
    sig = ((ratio > r_hi) & (df["close"] > sma50) & regime).fillna(False).to_numpy(bool)
    rx = (ratio < r_lo).fillna(False).to_numpy(bool)
    atr = atr_wilder(df, 14).to_numpy(float)
    o = df["open"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    n = len(o)
    trades = []
    i = 0
    while i < n - 1:
        if not (sig[i] and np.isfinite(atr[i])):
            i += 1
            continue
        ei = i + 1
        entry = o[ei]
        init_stop = entry - ATR_MULT * atr[i]
        stop = init_stop
        hc = -np.inf
        xi = xp = reason = None
        k = ei
        while k < n:
            if l[k] <= stop:
                xi, xp, reason = k, min(o[k], stop), "trail_stop"
                break
            hc = max(hc, c[k])
            if np.isfinite(atr[k]):
                stop = max(stop, hc - ATR_MULT * atr[k])
            if rx[k]:
                if k + 1 < n:
                    xi, xp, reason = k + 1, o[k + 1], "ratio_exit"
                else:
                    xi, xp, reason = k, c[k], "end_of_data"
                break
            k += 1
        if xi is None:
            xi, xp, reason = n - 1, c[n - 1], "end_of_data"
        trades.append(make_trade(sym, df.index, ei, xi, entry, xp, init_stop, reason))
        # flat again: next signal may be on the exit bar's close (entry at the following open)
        i = xi
    return trades


def simulate(frames: dict, params: dict) -> list[dict]:
    btc = find_symbol(frames, "BTC")
    if btc is None:
        return []
    b1d = frames[btc]["1d"]
    btc_close = b1d["close"]
    btc_regime = (b1d["close"] > sma(b1d["close"], 200)).fillna(False)
    out = []
    for sym, sf in frames.items():
        if sym == btc or sf.get("1d") is None:
            continue
        out.extend(_simulate_symbol(sym, sf["1d"], btc_close, btc_regime, params))
    out.sort(key=lambda t: (t["entry_time"], t["symbol"]))
    return out
