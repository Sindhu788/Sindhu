"""Prompt 3 Part A: ST-PB4H (trend pullback) and ST-BR4H (breakout and retest), net 1:2 after costs. Pure functions on closed 4h
candles (numpy arrays). Rules are frozen in docs/STRATEGY_PREREG_ST_PB4H_ST_BR4H.md. SHADOW ONLY: nothing here opens a trade."""
import numpy as np

SIDE_COST = 0.0015            # fee 0.10 % + slippage 0.05 % per side
RT_COST = 2 * SIDE_COST       # 0.30 % round trip
STOP_BUFFER_ATR, MIN_STOP_ATR, MAX_STOP_ATR = 0.25, 1.0, 2.5
TIME_STOP_BARS, COOLDOWN_BARS = 30, 2
RISK, MAX_FRACTION = 0.01, 0.25
PB_GRID = [{"rsi_lo": lo, "rsi_hi": hi, "dist": p} for (lo, hi) in ((40, 55), (35, 50)) for p in (0.5, 0.75)]
BR_GRID = [{"lookback": L, "window": W} for L in (20, 30) for W in (6, 10)]
BR_VOL_MULT, BR_VOL_N, BR_RETEST_ATR = 1.5, 20, 0.3
PB_SWING_BARS = 6


def ema(x, n):
    x = np.asarray(x, dtype=float)
    out = np.full(x.shape, np.nan)
    ok = np.where(~np.isnan(x))[0]
    if len(ok) < n:
        return out
    s = ok[0]
    a = 2.0 / (n + 1)
    out[s + n - 1] = x[s:s + n].mean()
    for i in range(s + n, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out


def atr(h, l, c, n=14):
    h, l, c = (np.asarray(a, dtype=float) for a in (h, l, c))
    tr = np.maximum(h - l, np.maximum(np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    out = np.full(c.shape, np.nan)
    if len(c) < n:
        return out
    out[n - 1] = tr[:n].mean()
    for i in range(n, len(c)):
        out[i] = (out[i - 1] * (n - 1) + tr[i]) / n
    return out


def rsi(c, n=14):
    c = np.asarray(c, dtype=float)
    out = np.full(c.shape, np.nan)
    if len(c) <= n:
        return out
    d = np.diff(c)
    up, dn = np.maximum(d, 0), np.maximum(-d, 0)
    au, ad = up[:n].mean(), dn[:n].mean()
    out[n] = 100.0 if ad == 0 else 100 - 100 / (1 + au / ad)
    for i in range(n + 1, len(c)):
        au, ad = (au * (n - 1) + up[i - 1]) / n, (ad * (n - 1) + dn[i - 1]) / n
        out[i] = 100.0 if ad == 0 else 100 - 100 / (1 + au / ad)
    return out


def levels(entry, ref_low, atr_value):
    """(stop, target) or None when the stop would be wider than 2.5 x ATR. Target = entry + 2 x stop distance + 3 x round-trip cost,
    so the net reward/risk after costs is 2.0."""
    stop = ref_low - STOP_BUFFER_ATR * atr_value
    if entry - stop < MIN_STOP_ATR * atr_value:
        stop = entry - MIN_STOP_ATR * atr_value
    dist = entry - stop
    if dist > MAX_STOP_ATR * atr_value or dist <= 0:
        return None
    return stop, entry + 2 * dist + 3 * RT_COST * entry


def net_rr(entry, stop, target):
    c = RT_COST * entry
    return (target - entry - c) / (entry - stop + c)


def pb_signals(o, h, l, c, rsi_lo=40, rsi_hi=55, dist=0.5):
    """[(signal bar t, reference low, ATR at t)]: setup on bar t-1 (close within dist x ATR of EMA20, RSI in band), trigger = bar t
    closes above the high of bar t-1."""
    e20, a, r = ema(c, 20), atr(h, l, c), rsi(c)
    out = []
    for t in range(max(PB_SWING_BARS, 21), len(c)):
        s = t - 1
        if np.isnan(e20[s]) or np.isnan(a[s]) or np.isnan(r[s]) or np.isnan(a[t]):
            continue
        if abs(c[s] - e20[s]) <= dist * a[s] and rsi_lo <= r[s] <= rsi_hi and c[t] > h[s]:
            out.append((t, float(np.min(l[t - PB_SWING_BARS + 1:t + 1])), float(a[t])))
    return out


def br_signals(o, h, l, c, v, lookback=20, window=6):
    """[(signal bar j, reference low, ATR at j)]: breakout bar b closes above the highest high of the previous `lookback` bars with
    volume >= 1.5 x the 20-bar average; first bar j in b+1..b+window with low <= level + 0.3 x ATR and close > level."""
    a = atr(h, l, c)
    out, n = [], len(c)
    for b in range(max(lookback, BR_VOL_N), n):
        level = float(np.max(h[b - lookback:b]))
        if not (c[b] > level and v[b] >= BR_VOL_MULT * float(np.mean(v[b - BR_VOL_N:b]))):
            continue
        for j in range(b + 1, min(b + window, n - 1) + 1):
            if np.isnan(a[j]):
                break
            if l[j] <= level + BR_RETEST_ATR * a[j] and c[j] > level:
                out.append((j, float(np.min(l[b + 1:j + 1])), float(a[j])))
                break
    return out


def execute(o, h, l, c, t_ms, signals, allowed=None, first_ms=0):
    """Turn signals into trades: fill at the next open, stop first inside a bar, time stop at the close of the 30th bar, one position at
    a time, 2 bars cooldown after a stop. `allowed(signal_bar_index) -> bool` is the daily-bias / regime gate."""
    trades, busy_until, n = [], -1, len(c)
    for t, ref_low, a in sorted(signals):
        e = t + 1
        if e >= n or e <= busy_until or t_ms[t] < first_ms or (allowed is not None and not allowed(t)):
            continue
        entry = float(o[e])
        lv = levels(entry, ref_low, a)
        if lv is None:
            continue
        stop, target = lv
        m, px, why = e, None, None
        while m < n:
            if l[m] <= stop:
                px, why = min(stop, float(o[m])), "stop"
            elif h[m] >= target:
                px, why = max(target, float(o[m])), "target"
            elif m - e >= TIME_STOP_BARS - 1:
                px, why = float(c[m]), "time"
            elif m == n - 1:
                px, why = float(c[m]), "end"
            if px is not None:
                break
            m += 1
        net = px * (1 - SIDE_COST) / (entry * (1 + SIDE_COST)) - 1
        stop_frac = (entry - stop) / entry
        trades.append({"signal_i": int(t), "entry_i": int(e), "exit_i": int(m), "entry_price": entry, "exit_price": float(px),
                       "stop": float(stop), "target": float(target), "entry_ms": int(t_ms[e]), "exit_ms": int(t_ms[m]), "net": float(net),
                       "r": float(net / (stop_frac + RT_COST)), "fraction": float(min(RISK / stop_frac, MAX_FRACTION)), "reason": why})
        busy_until = m + (COOLDOWN_BARS if why == "stop" else 0)
    return trades
