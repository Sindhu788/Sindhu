"""P12 strategies. Each returns (targets DataFrame[date x coin], rebal bool Series); decisions use data up to the close of the date."""
import numpy as np, pandas as pd

CORE = ["BTC", "ETH"]


def sma(s, n):
    return s.rolling(n).mean()


def universe_mask(P, top=20, win=90):
    """as-of mask: True if coin is in top-N by trailing mean quote volume (incl. today's close bar), has >= win bars, or is BTC/ETH."""
    qv = P["quote_volume"]
    cnt = qv.notna().rolling(win).sum()
    m90 = qv.rolling(win, min_periods=win).mean()
    rank = m90.rank(axis=1, ascending=False)
    mask = (rank <= top) & (cnt >= win)
    for c in CORE:
        if c in mask.columns:
            mask[c] = qv[c].notna()
    return mask


def _changed(T):
    return (T.fillna(0).diff().abs().sum(axis=1) > 1e-12)


def s_a(P, lookback=100, vt=False, vt_target=0.40, assets=None, mask=None):
    c = P["close"][list(assets) if assets else CORE]
    sig = ((c / c.shift(lookback) - 1 > 0) & (c > sma(c, 200))).astype(float)
    if mask is not None:
        sig = sig * mask.reindex(index=sig.index, columns=sig.columns).fillna(False).astype(float)
    w = sig * (1.0 / len(c.columns) if assets else 0.5)
    if vt:
        pr = (w.shift(1) * c.pct_change()).sum(axis=1)  # past realised portfolio return with prior weights
        vol = pr.rolling(30).std() * np.sqrt(365)
        scale = (vt_target / vol).clip(upper=1.0).fillna(1.0)
        wk = pd.Series(c.index.dayofweek == 6, index=c.index)  # Sunday close -> Monday open
        sc = scale.where(wk).ffill().fillna(1.0)
        w = w.mul(sc, axis=0)
        reb = _changed(sig) | wk
    else:
        reb = _changed(sig)
    return w, reb


def btc_ok(P):
    b = P["close"]["BTC"]
    return b > sma(b, 200)


def s_b(P, k=3, inv_vol=False, mom=60):
    c = P["close"]; mask = universe_mask(P)
    ret = c / c.shift(mom) - 1
    ret = ret.where(mask)
    wk = pd.Series(c.index.dayofweek == 6, index=c.index)
    vol = c.pct_change().rolling(30).std()
    rows = {}
    last = pd.Series(0.0, index=c.columns)
    for d in c.index:
        if wk[d]:
            r = ret.loc[d].dropna().sort_values(ascending=False).head(k)
            w = pd.Series(0.0, index=c.columns)
            if len(r):
                if inv_vol:
                    iv = 1 / vol.loc[d, r.index]
                    iv = iv.replace([np.inf], np.nan).dropna()
                    w[iv.index] = iv / iv.sum()
                else:
                    w[r.index] = 1.0 / k
            last = w
        rows[d] = last
    T = pd.DataFrame(rows).T
    ok = btc_ok(P).reindex(c.index).fillna(False)
    T = T.mul(ok.astype(float), axis=0)
    reb = wk | _changed(ok.astype(float).to_frame())
    return T, reb


def s_c(P, n=55, filt=True, maxpos=5, mom=60):
    c, h, l = P["close"], P["high"], P["low"]
    m = max(n // 2, 1)
    hi = h.shift(1).rolling(n).max(); lo = l.shift(1).rolling(m).min()
    mask = universe_mask(P); ok = btc_ok(P)
    ret = (c / c.shift(mom) - 1)
    held = set(); rows = {}
    for d in c.index:
        for s in list(held):
            if c.at[d, s] < lo.at[d, s]:
                held.discard(s)
        if len(held) < maxpos and (ok[d] or not filt):
            cand = [s for s in c.columns if s not in held and mask.at[d, s] and c.at[d, s] > hi.at[d, s]]
            cand.sort(key=lambda s: -(ret.at[d, s] if np.isfinite(ret.at[d, s]) else -9))
            for s in cand[: maxpos - len(held)]:
                held.add(s)
        w = pd.Series(0.0, index=c.columns)
        for s in held:
            w[s] = 1.0 / maxpos
        rows[d] = w
    T = pd.DataFrame(rows).T
    return T, _changed(T)


def s_e(Ta, Tb, Tc):
    cols = sorted(set(Ta.columns) | set(Tb.columns) | set(Tc.columns))
    idx = Tb.index
    A, B, C = [t.reindex(index=idx, columns=cols).fillna(0.0) for t in (Ta, Tb, Tc)]
    votes = (A > 0).astype(int) + (B > 0).astype(int) + (C > 0).astype(int)
    T = ((A + B + C) / 3.0).where(votes >= 2, 0.0)
    wk = pd.Series(idx.dayofweek == 6, index=idx)
    return T, _changed(T) | wk


def carry(P, F, thr=0.0, extra=0, cost_side=0.0015):
    """Delta-neutral carry paper sim. F: DataFrame(date x coin) daily funding fractions. Returns daily return Series (execution-day indexed).
    Per slot: 0.5 spot + 0.5 perp short -> earns 0.5*funding per slot capital. Entry/exit cost = slot * cost_side (both legs 0.5 each).
    Signal at close t (trailing 14d mean annualised funding > thr) -> position from day t+1. No margin/liquidation, no basis P&L."""
    names = [c for c in CORE if c in F.columns]
    roll14 = F.rolling(14, min_periods=10).mean() * 365
    roll30 = F.rolling(30, min_periods=20).mean() * 365
    idx = F.index
    prev = {}
    out = []
    for i in range(1, len(idx)):
        d0 = idx[i - 1]
        sel = [c for c in names if roll14.at[d0, c] > thr]
        if extra:
            others = [c for c in F.columns if c not in CORE and np.isfinite(roll30.at[d0, c])]
            others = sorted(others, key=lambda c: -roll30.at[d0, c])[:extra]
            sel += [c for c in others if roll14.at[d0, c] > thr]
        slots = len(names) + extra
        cur = {c: 1.0 / slots for c in sel}
        tov = sum(abs(cur.get(c, 0) - prev.get(c, 0)) for c in set(cur) | set(prev))
        cost = tov * cost_side
        fr = sum(cur[c] * 0.5 * (F.at[idx[i], c] if np.isfinite(F.at[idx[i], c]) else 0.0) for c in cur)
        out.append((idx[i], (1 - cost) * (1 + fr) - 1, cost, sum(cur.values())))
        prev = cur
    return pd.DataFrame(out, columns=["date", "ret", "cost", "exposure"]).set_index("date")
