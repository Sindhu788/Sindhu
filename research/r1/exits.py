"""Master plan V4 X1: exit overlays on top of a per-coin "hold" strategy (pre-registered in docs/strategies_v4/X1_PREREG.md).

Input: base target levels [day, coin] (> 0 = the base rule wants the coin, 0 = it does not). Output: (targets, reduce) for
engine.simulate(mode="hold", reduce=...). Everything is decided at the close of day t (fill at the open of t+1):
- reference entry price = close of the decision day; ATR = simple 14-day average true range at that close
- "trail":   exit when close < highest close since entry - k x ATR(t)
- "time":    exit when N or more candles have passed since entry and close <= entry reference (no progress)
- "partial": initial stop = entry - k x ATR(entry); at close >= entry + 1R (R = k x ATR(entry)) sell 50 % and move the stop to
             break-even (entry); exit the rest when close < stop
The base rule's own exit always applies too. After an overlay exit the coin may be re-entered only after the base level went back to
0 and then above 0 again (otherwise a stop would be re-bought the next day). If the ATR is not known yet, the overlay does nothing."""
import numpy as np


def atr(p, n=14):
    pc = np.vstack([np.full((1, p.c.shape[1]), np.nan), p.c[:-1]])
    tr = np.fmax(p.h - p.l, np.fmax(np.abs(p.h - pc), np.abs(p.l - pc)))
    tr[0] = p.h[0] - p.l[0]
    from research.r1 import engine as E
    return E.sma(tr, n)


def apply(p, base, kind, param):
    T, J = base.shape
    a = atr(p)
    out = np.zeros((T, J))
    reduce = np.zeros((T, J))
    b_all = np.nan_to_num(base)
    for j in range(J):
        in_pos, blocked = False, False
        entry = hi = stop = r_unit = 0.0
        t0, partial_done = 0, False
        for t in range(T):
            b, c = b_all[t, j], p.c[t, j]
            if np.isnan(c):
                out[t, j] = b if in_pos else 0.0
                continue
            if not in_pos:
                if blocked and b == 0:
                    blocked = False
                if b > 0 and not blocked:
                    in_pos, entry, hi, t0, partial_done = True, c, c, t, False
                    r_unit = param * a[t, j] if not np.isnan(a[t, j]) else np.nan
                    stop = entry - r_unit if not np.isnan(r_unit) else -np.inf
                    out[t, j] = b
                continue
            if b == 0:
                in_pos = False
                continue
            hi = max(hi, c)
            ex = False
            if kind == "trail":
                ex = not np.isnan(a[t, j]) and c < hi - param * a[t, j]
            elif kind == "time":
                ex = (t - t0) >= param and c <= entry
            elif kind == "fixed":      # X7: stop = entry - k ATR, target = entry + 2 k ATR (close based)
                ex = not np.isnan(r_unit) and (c <= entry - r_unit or c >= entry + 2.0 * r_unit)
            elif kind == "partial":
                if not partial_done and not np.isnan(r_unit) and c >= entry + r_unit:
                    reduce[t, j] = 0.5
                    partial_done, stop = True, entry
                ex = c < stop
            else:
                raise ValueError(kind)
            if ex:
                in_pos, blocked = False, True
                reduce[t, j] = 0.0
                out[t, j] = 0.0
            else:
                out[t, j] = b
    return out, reduce
