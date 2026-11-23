"""ST08 - Session open-range breakout, 15m (frozen spec ST08.md, DECISIONS #7).

Sessions (UTC): Asia 00:00-08:00, London 07:00-16:00, New York 13:00-21:00.
- Range: high/low of the first four 15m candles from the session start (all four must exist).
- Signal: a 15m close above the range high with volume >= 1.3 x the average volume of
  the previous 20 15m candles (signal candle excluded, as DECISIONS 9a), on a candle that
  closes within 3 hours after the range forms (close <= start + 4 h). First signal only.
- Entry at the next 15m open. Stop = max(range low, entry - 1.5 x ATR(14, 15m) at the
  signal candle). Target = entry + R x (entry - stop).
- Time exit: first 15m open >= session end + 2 h.
One position per symbol (overlapping sessions skip while a position is open).
Costs not applied here.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind2 import NS_PER_MIN, atr_wilder, make_trade, ns, run_exit

SPEC_ID = "ST08"
SESSIONS = {"asia": (0, 8), "london": (7, 16), "new_york": (13, 21)}  # (start hour, end hour) UTC
GRID = [
    {"target_r": r, "sessions": ss}
    for r in (1.5, 2.0)
    for ss in (("asia", "london", "new_york"), ("london", "new_york"))
]
TIMEFRAMES = {"entry": "15m"}
UNIVERSE_RULE = "BTC, ETH, SOL, BNB, XRP USDT pairs (the most liquid), 15m"

RANGE_BARS = 4
ENTRY_WINDOW_MIN = 180
TIME_EXIT_AFTER_END_MIN = 120
VOL_MULT = 1.3
VOL_AVG_BARS = 20


def session_starts(index: pd.DatetimeIndex, names) -> list[tuple[pd.Timestamp, str]]:
    if len(index) == 0:
        return []
    days = pd.date_range(index[0].floor("D"), index[-1].floor("D"), freq="D")
    out = [(d + pd.Timedelta(hours=SESSIONS[nm][0]), nm) for d in days for nm in names]
    out.sort()
    return out


def _simulate_symbol(sym: str, df: pd.DataFrame, params: dict) -> list[dict]:
    if df is None or len(df) < VOL_AVG_BARS + RANGE_BARS + 2:
        return []
    r_mult = float(params["target_r"])
    o = df["open"].to_numpy(float)
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    v = df["volume"].to_numpy(float)
    n = len(o)
    t = ns(df.index)
    atr = atr_wilder(df, 14).to_numpy(float)
    vavg = df["volume"].rolling(VOL_AVG_BARS, min_periods=VOL_AVG_BARS).mean().shift(1).to_numpy(float)
    vol_ok = v >= VOL_MULT * vavg  # NaN average -> False
    trades: list[dict] = []
    last_exit = -1
    q = 15 * NS_PER_MIN
    for start, nm in session_starts(df.index, params["sessions"]):
        s_ns = int(pd.Timestamp(start).as_unit("ns").value)
        rpos = np.searchsorted(t, s_ns + np.arange(RANGE_BARS) * q, side="left")
        if rpos[-1] >= n or not np.array_equal(t[rpos], s_ns + np.arange(RANGE_BARS) * q):
            continue
        rh = float(h[rpos].max())
        rl = float(l[rpos].min())
        range_end = s_ns + RANGE_BARS * q
        a0 = int(np.searchsorted(t, range_end, side="left"))
        a1 = int(np.searchsorted(t, range_end + ENTRY_WINDOW_MIN * NS_PER_MIN - q, side="right"))
        a0 = max(a0, last_exit)  # flat at the next open: signal bar index >= last exit bar
        if a0 >= a1:
            continue
        sig = (c[a0:a1] > rh) & vol_ok[a0:a1]
        hits = np.flatnonzero(sig)
        if not len(hits):
            continue
        j = a0 + int(hits[0])
        ei = j + 1
        if ei >= n or not np.isfinite(atr[j]):
            continue
        entry = o[ei]
        stop = max(rl, entry - 1.5 * atr[j])
        if not stop < entry:
            continue
        target = entry + r_mult * (entry - stop)
        end_ns = s_ns + (SESSIONS[nm][1] - SESSIONS[nm][0]) * 60 * NS_PER_MIN + TIME_EXIT_AFTER_END_MIN * NS_PER_MIN
        end_i = int(np.searchsorted(t, end_ns, side="left"))
        xi, xp, reason = run_exit(o, h, l, c, ei, stop, target, end_i)
        trades.append(make_trade(sym, df.index, ei, xi, entry, xp, stop, reason, session=nm))
        last_exit = xi
    return trades


def simulate(frames: dict, params: dict) -> list[dict]:
    out: list[dict] = []
    for sym, sf in frames.items():
        out.extend(_simulate_symbol(sym, sf.get("15m"), params))
    out.sort(key=lambda t: (t["entry_time"], t["symbol"]))
    return out
