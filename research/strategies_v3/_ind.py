"""Shared indicators and the single-position long-only bar engine for ST01-ST05.

Plain pandas/numpy implementations. Every value at bar ``i`` uses only data of
bars ``<= i`` (closed candles). Frames are indexed by candle OPEN time (UTC).
"""
from __future__ import annotations

import math
import re
from typing import Callable, Optional

import numpy as np
import pandas as pd


# --------------------------------------------------------------------------- indicators
def sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n, min_periods=n).mean()


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False, min_periods=n).mean()


def wilder(x: np.ndarray, n: int) -> np.ndarray:
    """Wilder smoothing: seed = mean of the first n valid values, then
    s_t = s_{t-1} + (x_t - s_{t-1}) / n."""
    x = np.asarray(x, dtype=float)
    out = np.full(len(x), np.nan)
    valid = np.where(~np.isnan(x))[0]
    if len(valid) < n:
        return out
    start = valid[0]
    seed_end = start + n - 1
    if np.isnan(x[start:seed_end + 1]).any():
        return out
    out[seed_end] = x[start:seed_end + 1].mean()
    for t in range(seed_end + 1, len(x)):
        out[t] = out[t - 1] + (x[t] - out[t - 1]) / n
    return out


def true_range(df: pd.DataFrame) -> np.ndarray:
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    pc = np.empty_like(c)
    pc[0] = np.nan
    pc[1:] = c[:-1]
    tr = h - l
    with np.errstate(invalid="ignore"):
        tr[1:] = np.maximum.reduce([h[1:] - l[1:], np.abs(h[1:] - pc[1:]), np.abs(l[1:] - pc[1:])])
    return tr


def atr(df: pd.DataFrame, n: int = 14) -> np.ndarray:
    """ATR(n), Wilder smoothing of the true range (first TR = high - low)."""
    return wilder(true_range(df), n)


def rsi(close: pd.Series, n: int = 2) -> np.ndarray:
    """RSI(n), Wilder smoothing. avg_loss == 0 -> 100 (or 50 if avg_gain is 0 too)."""
    c = close.to_numpy(float)
    d = np.full(len(c), np.nan)
    d[1:] = np.diff(c)
    gain = np.where(np.isnan(d), np.nan, np.maximum(d, 0.0))
    loss = np.where(np.isnan(d), np.nan, np.maximum(-d, 0.0))
    ag = wilder(gain, n)
    al = wilder(loss, n)
    out = np.full(len(c), np.nan)
    ok = ~np.isnan(ag) & ~np.isnan(al)
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = ag / al
        val = 100.0 - 100.0 / (1.0 + rs)
    val = np.where(al == 0, np.where(ag == 0, 50.0, 100.0), val)
    out[ok] = val[ok]
    return out


def bollinger(close: pd.Series, n: int = 20, k: float = 2.0):
    """Returns (mid, upper, lower, bandwidth) as numpy arrays.
    Population standard deviation (ddof=0); bandwidth = (upper - lower) / mid."""
    mid = close.rolling(n, min_periods=n).mean()
    sd = close.rolling(n, min_periods=n).std(ddof=0)
    up = mid + k * sd
    lo = mid - k * sd
    bw = (up - lo) / mid
    return mid.to_numpy(float), up.to_numpy(float), lo.to_numpy(float), bw.to_numpy(float)


def supertrend(df: pd.DataFrame, period: int, mult: float):
    """Classic Supertrend on hl2 with Wilder ATR(period).

    Returns (line, direction) numpy arrays; direction is +1 (up), -1 (down),
    0 where undefined. The first defined bar starts as down (-1)."""
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    a = atr(df, period)
    n = len(c)
    line = np.full(n, np.nan)
    dirn = np.zeros(n, dtype=int)
    hl2 = (h + l) / 2.0
    fu = fl = np.nan
    prev_dir = 0
    for i in range(n):
        if np.isnan(a[i]):
            continue
        bu = hl2[i] + mult * a[i]
        bl = hl2[i] - mult * a[i]
        if prev_dir == 0:
            fu, fl, d = bu, bl, -1
        else:
            fu = bu if (bu < fu or c[i - 1] > fu) else fu
            fl = bl if (bl > fl or c[i - 1] < fl) else fl
            if prev_dir == -1:
                d = 1 if c[i] > fu else -1
            else:
                d = -1 if c[i] < fl else 1
        dirn[i] = d
        line[i] = fl if d == 1 else fu
        prev_dir = d
    return line, dirn


# --------------------------------------------------------------------------- alignment
_UNITS = {"m": "minutes", "h": "hours", "d": "days", "w": "weeks"}


def tf_delta(tf: str) -> pd.Timedelta:
    """'15m' / '1h' / '4h' / '1d' -> Timedelta."""
    m = re.fullmatch(r"(\d+)\s*([mhdwMHDW])", tf.strip())
    if not m:
        raise ValueError(f"unknown timeframe {tf!r}")
    return pd.Timedelta(**{_UNITS[m.group(2).lower()]: int(m.group(1))})


def align_htf(values: np.ndarray, htf_index: pd.DatetimeIndex, htf: str,
              target_index: pd.DatetimeIndex, target_tf: str) -> np.ndarray:
    """For each target bar, the value of the last higher-timeframe bar that is
    CLOSED at the target bar's close (htf close time <= target close time).
    NaN where none exists."""
    htf_close = (htf_index + tf_delta(htf)).as_unit("ns").asi8
    tgt_close = (target_index + tf_delta(target_tf)).as_unit("ns").asi8
    pos = np.searchsorted(htf_close, tgt_close, side="right") - 1
    vals = np.asarray(values, dtype=float)
    out = np.full(len(target_index), np.nan)
    ok = pos >= 0
    out[ok] = vals[pos[ok]]
    return out


# --------------------------------------------------------------------------- engine
def make_trade(symbol, idx, entry_i, exit_i, entry_price, exit_price, stop_price, reason):
    return {
        "symbol": symbol,
        "entry_time": idx[entry_i],
        "exit_time": idx[exit_i],
        "entry_price": float(entry_price),
        "exit_price": float(exit_price),
        "entry_i": int(entry_i),
        "exit_i": int(exit_i),
        "stop_price": float(stop_price),
        "reason_exit": reason,
    }


def run_long(symbol: str, df: pd.DataFrame, entry_signal: np.ndarray,
             init_state: Callable[[int, int, float], dict],
             stop_level: Optional[Callable[[dict, int], float]] = None,
             close_exit: Optional[Callable[[dict, int], Optional[str]]] = None,
             open_exit: Optional[Callable[[dict, int], Optional[str]]] = None) -> list:
    """One long position at a time, bar by bar.

    Order inside bar j:
      1. a pending close-signalled exit (or ``open_exit``) fills at open[j];
      2. a pending entry (signal on bar j-1 close) fills at open[j];
      3. intrabar stop: if open <= stop -> exit at open, elif low <= stop -> exit at stop;
      4. at the close: ``close_exit`` may schedule an exit for open[j+1]; if flat,
         ``entry_signal[j]`` schedules an entry for open[j+1].
    A position still open after the last bar is closed at the last close
    (reason ``end_of_data``).

    ``init_state(signal_i, entry_i, entry_price)`` returns a dict that must hold
    ``stop_price`` (the sizing stop)."""
    idx = df.index
    o = df["open"].to_numpy(float)
    lo = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    n = len(df)
    trades: list = []
    st = None
    pend_entry = False
    pend_exit = None

    def close_pos(j, price, reason):
        trades.append(make_trade(symbol, idx, st["entry_i"], j, st["entry_price"],
                                 price, st["stop_price"], reason))

    for j in range(n):
        if st is not None:
            reason = pend_exit or (open_exit(st, j) if open_exit else None)
            if reason:
                close_pos(j, o[j], reason)
                st = None
            pend_exit = None
        if st is None and pend_entry:
            st = init_state(j - 1, j, o[j])
            st["entry_i"] = j
            st["entry_price"] = o[j]
        pend_entry = False
        if st is not None and stop_level is not None:
            s = stop_level(st, j)
            if s is not None and not math.isnan(s):
                if o[j] <= s:
                    close_pos(j, o[j], "stop")
                    st = None
                elif lo[j] <= s:
                    close_pos(j, s, "stop")
                    st = None
        if st is not None:
            if close_exit is not None:
                pend_exit = close_exit(st, j)
        elif j + 1 < n and bool(entry_signal[j]):
            pend_entry = True
    if st is not None:
        close_pos(n - 1, c[n - 1], "end_of_data")
    return trades
