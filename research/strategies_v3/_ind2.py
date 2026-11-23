"""Shared plain-pandas indicators and exit helpers for ST06-ST10.

Research only (paper trading). Kept separate from ``_ind.py`` (ST01-ST05) so the
two parallel implementations do not collide.

Conventions
- Frames have a UTC DatetimeIndex of candle OPEN times and columns
  open/high/low/close/volume; every row is a CLOSED candle.
- All indicator values at row i use rows <= i only (causal).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

NS_PER_MIN = 60 * 1_000_000_000

TF_MINUTES = {"1m": 1, "5m": 5, "15m": 15, "1h": 60, "4h": 240, "1d": 1440}


# ---------------------------------------------------------------- indicators
def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False, min_periods=n).mean()


def sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n, min_periods=n).mean()


def atr_wilder(df: pd.DataFrame, n: int = 14) -> pd.Series:
    h, l, c = df["high"], df["low"], df["close"]
    pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    tr.iloc[:1] = (h - l).iloc[:1]
    return tr.ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()


def rsi_wilder(s: pd.Series, n: int = 14) -> pd.Series:
    d = s.diff()
    gain = d.clip(lower=0.0)
    loss = (-d).clip(lower=0.0)
    ag = gain.ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()
    al = loss.ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()
    rs = ag / al
    out = 100.0 - 100.0 / (1.0 + rs)
    out = out.where(al != 0, 100.0)
    return out.where(ag.notna() & al.notna())


# ---------------------------------------------------------------- time helpers
def ns(index: pd.DatetimeIndex) -> np.ndarray:
    """int64 nanoseconds of a DatetimeIndex, independent of its stored unit."""
    return np.asarray(pd.DatetimeIndex(index).as_unit("ns").asi8, dtype=np.int64)


def map_closed_htf(ltf_index, ltf_minutes, htf_index, htf_minutes, values) -> np.ndarray:
    """Value of the last CLOSED higher-timeframe bar at each lower-tf bar's close.

    An htf bar opening at T is known from T + htf_minutes. A ltf bar opening at t
    closes at t + ltf_minutes. Missing (no closed htf bar yet) -> NaN / False.
    """
    vals = np.asarray(values)
    avail = ns(htf_index) + htf_minutes * NS_PER_MIN
    close_t = ns(ltf_index) + ltf_minutes * NS_PER_MIN
    pos = np.searchsorted(avail, close_t, side="right") - 1
    ok = pos >= 0
    if vals.dtype == bool:
        out = np.zeros(len(close_t), dtype=bool)
    else:
        out = np.full(len(close_t), np.nan)
    out[ok] = vals[pos[ok]]
    return out


def last_closed_pos(ltf_index, ltf_minutes, htf_index, htf_minutes) -> np.ndarray:
    avail = ns(htf_index) + htf_minutes * NS_PER_MIN
    close_t = ns(ltf_index) + ltf_minutes * NS_PER_MIN
    return np.searchsorted(avail, close_t, side="right") - 1


def resample_closed(df: pd.DataFrame, src_minutes: int, dst_minutes: int) -> pd.DataFrame:
    """Resample closed candles (label=left, closed=left); drop an incomplete last bar."""
    rule = f"{dst_minutes}min"
    out = df.resample(rule, label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    ).dropna(subset=["open", "close"])
    if len(out) and len(df):
        last_close = df.index[-1] + pd.Timedelta(minutes=src_minutes)
        if out.index[-1] + pd.Timedelta(minutes=dst_minutes) > last_close:
            out = out.iloc[:-1]
    return out


def get_tf(sym_frames: dict, tf: str, fallback_tfs=("1m", "15m", "1h")) -> pd.DataFrame | None:
    """Frame for ``tf``; if absent, resample it from the finest available lower frame."""
    if tf in sym_frames and sym_frames[tf] is not None:
        return sym_frames[tf]
    dst = TF_MINUTES[tf]
    for src in fallback_tfs:
        if src in sym_frames and sym_frames[src] is not None and TF_MINUTES[src] < dst:
            return resample_closed(sym_frames[src], TF_MINUTES[src], dst)
    return None


def base_asset(symbol: str) -> str:
    s = symbol.upper().replace("-", "/").replace("_", "/")
    if "/" in s:
        return s.split("/")[0]
    for q in ("USDT", "USDC", "BUSD", "USD"):
        if s.endswith(q) and len(s) > len(q):
            return s[: -len(q)]
    return s


def find_symbol(frames: dict, base: str) -> str | None:
    for k in frames:
        if base_asset(k) == base:
            return k
    return None


# ---------------------------------------------------------------- exits
def run_exit(o, h, l, c, entry_i: int, stop: float, target, end_i: int | None):
    """Fixed stop / (scalar or per-bar array) target / time exit, from the entry bar on.

    - stop:   low <= stop -> exit at stop, or at the open if it gapped below.
    - target: high >= target -> exit at target.
    - both in one bar -> stop first (conservative).
    - end_i:  if still open at bar end_i, exit at that bar's open ("time").
    - otherwise close at the last bar's close ("end_of_data").
    Returns (exit_i, exit_price, reason).
    """
    n = len(o)
    stop_lim = n if end_i is None else min(end_i, n)
    sl = slice(entry_i, stop_lim)
    hit_s = l[sl] <= stop
    if target is None:
        hit_t = np.zeros(stop_lim - entry_i, dtype=bool)
        tgt = None
    else:
        tgt = target[sl] if isinstance(target, np.ndarray) else np.full(stop_lim - entry_i, float(target))
        hit_t = h[sl] >= tgt  # NaN targets never hit
    s_idx = np.flatnonzero(hit_s)
    t_idx = np.flatnonzero(hit_t)
    fs = s_idx[0] if len(s_idx) else None
    ft = t_idx[0] if len(t_idx) else None
    if fs is not None and (ft is None or fs <= ft):
        k = entry_i + int(fs)
        return k, float(min(o[k], stop)), "stop"
    if ft is not None:
        k = entry_i + int(ft)
        return k, float(tgt[ft]), "target"
    if end_i is not None and end_i < n:
        return end_i, float(o[end_i]), "time"
    return n - 1, float(c[n - 1]), "end_of_data"


def make_trade(symbol, index, entry_i, exit_i, entry_price, exit_price, stop_price, reason, **extra):
    t = {
        "symbol": symbol,
        "entry_time": index[entry_i],
        "exit_time": index[exit_i],
        "entry_price": float(entry_price),
        "exit_price": float(exit_price),
        "entry_i": int(entry_i),
        "exit_i": int(exit_i),
        "stop_price": float(stop_price),
        "reason_exit": reason,
    }
    t.update(extra)
    return t
