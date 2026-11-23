"""ST07 - Trend pullback with multi-timeframe entry 1h -> 15m -> 1m (frozen spec ST07.md).

- 1h bias: EMA(20) > EMA(50) and close > EMA(50) on the last CLOSED 1h candle.
- 15m arm: on a closed 15m candle, |close - EMA(20)| <= 0.5 x ATR(14) and RSI(14) in
  the grid band, with the 1h bias true at that 15m close. The coin is armed from that
  15m close for the next 8 15m candles (a new arming candle restarts the count), and
  disarmed as soon as the 1h bias (last closed 1h at a 1m close) is false.
- 1m trigger: while armed, first closed 1m candle with close > previous 1m high and
  close > EMA(9, 1m). Entry at the next 1m open.
- Stop: max(lowest low of the last 8 closed 15m candles, entry - 1.5 x ATR15), then
  never closer than 0.5 x ATR15: stop = min(that, entry - 0.5 x ATR15).
- Target entry + R x (entry - stop); time stop: exit at the first 1m open >= entry + 4 h.
Higher-timeframe states are mapped with "last bar whose close <= the 1m bar's close".
Costs not applied here.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind2 import (NS_PER_MIN, atr_wilder, ema, get_tf, last_closed_pos, make_trade,
                    map_closed_htf, ns, rsi_wilder, run_exit)

SPEC_ID = "ST07"
GRID = [
    {"rsi_band": band, "target_r": r}
    for band in ((35.0, 50.0), (30.0, 45.0))
    for r in (1.5, 2.0, 3.0)
]
TIMEFRAMES = {"bias": "1h", "analysis": "15m", "entry": "1m"}
UNIVERSE_RULE = ("Top 10 by average daily dollar volume (DECISIONS #6) from coins with >= 365 days "
                 "of history at the test start; stablecoins and leveraged tokens excluded")

ARM_BARS_15M = 8
PULLBACK_LOOKBACK_15M = 8
TIME_STOP_MIN = 240


def _bias_1h(h1: pd.DataFrame) -> np.ndarray:
    e20, e50 = ema(h1["close"], 20), ema(h1["close"], 50)
    return ((e20 > e50) & (h1["close"] > e50)).fillna(False).to_numpy(dtype=bool)


def _simulate_symbol(sym: str, sf: dict, params: dict) -> list[dict]:
    m1 = sf.get("1m")
    if m1 is None or len(m1) < 3:
        return []
    h1 = get_tf(sf, "1h")
    m15 = get_tf(sf, "15m")
    if h1 is None or m15 is None or len(h1) == 0 or len(m15) == 0:
        return []
    lo_b, hi_b = params["rsi_band"]
    r_mult = float(params["target_r"])

    bias_h = _bias_1h(h1)
    # 15m state
    c15 = m15["close"]
    e20_15 = ema(c15, 20)
    atr15 = atr_wilder(m15, 14)
    rsi15 = rsi_wilder(c15, 14)
    low8 = m15["low"].rolling(PULLBACK_LOOKBACK_15M, min_periods=PULLBACK_LOOKBACK_15M).min()
    bias_at_15 = map_closed_htf(m15.index, 15, h1.index, 60, bias_h)
    arm = ((c15 - e20_15).abs() <= 0.5 * atr15) & (rsi15 >= lo_b) & (rsi15 <= hi_b)
    arm = arm.fillna(False).to_numpy(dtype=bool) & bias_at_15
    arm_avail = ns(m15.index)[arm] + 15 * NS_PER_MIN  # time the arming becomes known

    # 1m state
    o = m1["open"].to_numpy(float)
    h = m1["high"].to_numpy(float)
    l = m1["low"].to_numpy(float)
    c = m1["close"].to_numpy(float)
    n = len(o)
    t1 = ns(m1.index)
    ema9 = ema(m1["close"], 9).to_numpy(float)
    prev_h = np.concatenate([[np.nan], h[:-1]])
    trig = (c > prev_h) & (c > ema9)
    bias_1m = map_closed_htf(m1.index, 1, h1.index, 60, bias_h)
    j15_at_1m = last_closed_pos(m1.index, 1, m15.index, 15)
    atr15_a = atr15.to_numpy(float)
    low8_a = low8.to_numpy(float)

    starts = np.searchsorted(t1, arm_avail, side="left")
    ends = np.searchsorted(t1, arm_avail + ARM_BARS_15M * 15 * NS_PER_MIN, side="left")
    trades: list[dict] = []
    last_exit = -1
    n_ev = len(starts)
    for e in range(n_ev):
        s = int(starts[e])
        if s <= last_exit or s >= n:
            continue  # arming while in a position is ignored (one position per symbol)
        stop_at = int(ends[e])
        if e + 1 < n_ev:
            stop_at = min(stop_at, int(starts[e + 1]))  # next arming restarts the count
        if stop_at <= s:
            continue
        b = bias_1m[s:stop_at]
        nb = np.flatnonzero(~b)
        cut = s + int(nb[0]) if len(nb) else stop_at
        cand = np.flatnonzero(trig[s:cut])
        if not len(cand):
            continue
        k = s + int(cand[0])
        ei = k + 1
        if ei >= n:
            continue
        j = int(j15_at_1m[k])
        if j < 0:
            continue
        a = atr15_a[j]
        lw = low8_a[j]
        entry = o[ei]
        if not (np.isfinite(a) and np.isfinite(lw) and a > 0):
            continue
        stop = max(lw, entry - 1.5 * a)
        stop = min(stop, entry - 0.5 * a)
        target = entry + r_mult * (entry - stop)
        end_i = int(np.searchsorted(t1, t1[ei] + TIME_STOP_MIN * NS_PER_MIN, side="left"))
        xi, xp, reason = run_exit(o, h, l, c, ei, stop, target, end_i)
        trades.append(make_trade(sym, m1.index, ei, xi, entry, xp, stop, reason))
        last_exit = xi
    return trades


def simulate(frames: dict, params: dict) -> list[dict]:
    out: list[dict] = []
    for sym, sf in frames.items():
        out.extend(_simulate_symbol(sym, sf, params))
    out.sort(key=lambda t: (t["entry_time"], t["symbol"]))
    return out
