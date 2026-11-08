"""ST10 - VWAP reversion, 15m (frozen spec ST10.md, DECISIONS 9c).

- VWAP anchored at 00:00 UTC: cumulative(typical price x volume) / cumulative(volume)
  within each UTC day, typical price = (high + low + close) / 3.
- sigma = std of (close - VWAP) over the previous 96 15m candles (signal candle excluded,
  window runs across the 00:00 reset).
- Signal (closed 15m candle): close < VWAP - k x sigma, last closed 1h close > EMA(50, 1h),
  and none of the last 3 15m candles (signal candle included) made a new 24-hour low
  (low < min low of the previous 96 candles). Entry at the next 15m open.
- Stop: entry - 1.5 x ATR(14, 15m) at the signal candle.
- VWAP exit: high >= VWAP -> exit at VWAP. The level used in bar k is the VWAP known at
  its open (value through bar k-1). Stop first if both in one bar.
- Time exit: after 12 candles (entry candle counted) exit at the open of candle entry+12.
Costs not applied here.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind2 import atr_wilder, ema, get_tf, make_trade, map_closed_htf, run_exit

SPEC_ID = "ST10"
GRID = [{"k": 1.5}, {"k": 2.0}, {"k": 2.5}]
TIMEFRAMES = {"entry": "15m", "trend": "1h"}
UNIVERSE_RULE = ("Top 15 by average daily dollar volume (DECISIONS #6) from coins with >= 365 days "
                 "of history at the test start; stablecoins and leveraged tokens excluded")

SIGMA_BARS = 96
LOW_LOOKBACK = 96
NO_NEW_LOW_BARS = 3
TIME_EXIT_BARS = 12


def daily_vwap(df: pd.DataFrame) -> pd.Series:
    tp = (df["high"] + df["low"] + df["close"]) / 3.0
    day = df.index.floor("D")
    pv = (tp * df["volume"]).groupby(day).cumsum()
    vv = df["volume"].groupby(day).cumsum()
    return (pv / vv.where(vv > 0)).rename("vwap")


def signals(df: pd.DataFrame, h1: pd.DataFrame, k: float) -> pd.DataFrame:
    vwap = daily_vwap(df)
    sigma = (df["close"] - vwap).rolling(SIGMA_BARS, min_periods=SIGMA_BARS).std().shift(1)
    lower = vwap - k * sigma
    trend_h = (h1["close"] > ema(h1["close"], 50)).fillna(False).to_numpy(bool)
    trend = map_closed_htf(df.index, 15, h1.index, 60, trend_h)
    new_low = (df["low"] < df["low"].rolling(LOW_LOOKBACK, min_periods=LOW_LOOKBACK).min().shift(1))
    recent_low = new_low.astype(float).rolling(NO_NEW_LOW_BARS, min_periods=1).max() > 0
    atr = atr_wilder(df, 14)
    sig = (df["close"] < lower) & pd.Series(trend, index=df.index) & ~recent_low & atr.notna()
    return pd.DataFrame({"vwap": vwap, "sigma": sigma, "lower": lower, "atr": atr,
                         "signal": sig.fillna(False)}, index=df.index)


def _simulate_symbol(sym: str, sf: dict, params: dict) -> list[dict]:
    df = sf.get("15m")
    if df is None or len(df) < SIGMA_BARS + 2:
        return []
    h1 = get_tf(sf, "1h", fallback_tfs=("1m", "15m"))
    if h1 is None or len(h1) == 0:
        return []
    s = signals(df, h1, float(params["k"]))
    o = df["open"].to_numpy(float)
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    n = len(o)
    level = np.concatenate([[np.nan], s["vwap"].to_numpy(float)[:-1]])  # VWAP known at bar open
    sig = s["signal"].to_numpy(bool)
    atr = s["atr"].to_numpy(float)
    trades: list[dict] = []
    i = 0
    while i < n - 1:
        if not sig[i]:
            i += 1
            continue
        ei = i + 1
        entry = o[ei]
        stop = entry - 1.5 * atr[i]
        xi, xp, reason = run_exit(o, h, l, c, ei, stop, level, ei + TIME_EXIT_BARS)
        if reason == "target":
            reason = "vwap"
        trades.append(make_trade(sym, df.index, ei, xi, entry, xp, stop, reason))
        i = xi
    return trades


def simulate(frames: dict, params: dict) -> list[dict]:
    out: list[dict] = []
    for sym, sf in frames.items():
        out.extend(_simulate_symbol(sym, sf, params))
    out.sort(key=lambda t: (t["entry_time"], t["symbol"]))
    return out
