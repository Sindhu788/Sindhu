"""Master plan V4 R1: the five pre-registered strategies as target-weight builders (docs/strategies_v4/PREREG.md).

Each builder returns (targets [day, coin], mode). Row t is known at the close of day t (causal indicators only, see engine.py) and is
executed at the open of day t+1 by engine.simulate. Long-only spot; weights are fractions of equity; cash otherwise."""
import numpy as np

from research.r1 import engine as E

N_SLOTS = 10            # per-coin strategies: one position = 1/10 of equity (x vol scalar where the rule says so)
MIN_HISTORY = 90        # a coin needs 90 days of candles before it can be traded (blocks new listings, X4)
BTC = "BTCUSDT"


def _eligible(p):
    T, J = p.c.shape
    age = np.arange(T)[:, None] - p.first_idx[None, :]
    return (~np.isnan(p.c)) & (age >= MIN_HISTORY) & (p.first_idx[None, :] >= 0)


def _cap_sum(w):
    s = np.nansum(w, axis=1, keepdims=True)
    return np.where(s > 1.0, w / np.where(s > 0, s, 1.0), w)


def donchian_state(p, n, m):
    """1 after close > max(high of the previous n days); back to 0 after close < min(low of the previous m days)."""
    hh = E.shift(E.rolling_max(p.h, n), 1)
    ll = E.shift(E.rolling_min(p.l, m), 1)
    T, J = p.c.shape
    st = np.zeros((T, J))
    cur = np.zeros(J)
    for t in range(T):
        up = ~np.isnan(hh[t]) & ~np.isnan(p.c[t]) & (p.c[t] > hh[t])
        dn = ~np.isnan(ll[t]) & ~np.isnan(p.c[t]) & (p.c[t] < ll[t])
        cur = np.where(up, 1.0, np.where(dn, 0.0, cur))
        st[t] = cur
    return st


def tsmom_state(p, lookback):
    r = p.c / E.shift(p.c, lookback) - 1
    return np.where(np.isnan(r), 0.0, (r > 0).astype(float))


def ichimoku_state(p, tenkan=9, kijun=26, senkou=52, disp=26):
    """1 when close > top of the cloud; the cloud at t is built from data up to t - disp (standard 26-day forward shift)."""
    tk = (E.rolling_max(p.h, tenkan) + E.rolling_min(p.l, tenkan)) / 2
    kj = (E.rolling_max(p.h, kijun) + E.rolling_min(p.l, kijun)) / 2
    span_a = E.shift((tk + kj) / 2, disp)
    span_b = E.shift((E.rolling_max(p.h, senkou) + E.rolling_min(p.l, senkou)) / 2, disp)
    top = np.fmax(span_a, span_b)
    return np.where(np.isnan(top) | np.isnan(p.c), 0.0, (p.c > top).astype(float))


def btc_regime(p, n=200, band=0.0):
    """1 while BTC is in the "on" regime: on after close > SMA_n x (1 + band), off after close < SMA_n x (1 - band). Shape [day]."""
    j = p.symbols.index(BTC)
    c = p.c[:, j:j + 1]
    s = E.sma(c, n)[:, 0]
    c = c[:, 0]
    out = np.zeros(len(c))
    cur = 0.0
    for t in range(len(c)):
        if not np.isnan(s[t]) and not np.isnan(c[t]):
            if c[t] > s[t] * (1 + band):
                cur = 1.0
            elif c[t] < s[t] * (1 - band):
                cur = 0.0
        else:
            cur = 0.0                     # average not warm -> off (never trade on an unwarmed filter)
        out[t] = cur
    return out


def vol_scalar(p, target_vol):
    v = E.vol_ann(p.c, 30)
    return np.where(np.isnan(v) | (v <= 0), 0.0, np.minimum(1.0, target_vol / np.where(v > 0, v, 1.0)))


def _apply_filter(w, p, regime):
    if regime is None:
        return w
    return w * regime[:, None]


def donchian(p, n, m, regime=None):
    st = donchian_state(p, n, m) * _eligible(p)
    return _apply_filter(st / N_SLOTS, p, regime), "hold"


def tsmom(p, lookback, target_vol, regime=None):
    st = tsmom_state(p, lookback) * _eligible(p)
    return _apply_filter(st * vol_scalar(p, target_vol) / N_SLOTS, p, regime), "hold"


def regime_alone(p, n, band):
    T, J = p.c.shape
    w = np.zeros((T, J))
    w[:, p.symbols.index(BTC)] = btc_regime(p, n, band)
    return w, "hold"


def xsmom(p, lookback, hold, regime=None, top_liquid=20):
    """Weekly: on the Sunday close rank eligible coins (top-20 by 30-day median quote volume, >= lookback + 30 days of history) by
    their lookback-day return; hold the top `hold` at 1/hold each; rebalanced at the Monday open. Other days: NaN (keep)."""
    T, J = p.c.shape
    w = np.full((T, J), np.nan)
    ret = p.c / E.shift(p.c, lookback) - 1
    mqv = E.median_qv30(p.qv)
    age = np.arange(T)[:, None] - p.first_idx[None, :]
    for t in range(T):
        if E.weekday(int(p.days[t])) != 6:
            continue
        ok = ~np.isnan(ret[t]) & ~np.isnan(mqv[t]) & (age[t] >= lookback + 30) & (p.last_idx > t)
        row = np.zeros(J)
        idx = np.where(ok)[0]
        if len(idx):
            liquid = idx[np.argsort(-mqv[t, idx], kind="stable")][:top_liquid]
            best = liquid[np.argsort(-ret[t, liquid], kind="stable")][:hold]
            row[best] = 1.0 / hold
        if regime is not None and regime[t] == 0:
            row[:] = 0.0
        w[t] = row
    if regime is not None:                # regime turning off mid-week also exits (filter = "only hold while BTC above its average")
        off = regime == 0
        w[off] = 0.0
    return w, "rebalance"


def ensemble(p, target_vol, min_votes=2):
    votes = donchian_state(p, 55, 20) + tsmom_state(p, 90) + ichimoku_state(p)
    st = (votes >= min_votes).astype(float) * _eligible(p)
    return st * vol_scalar(p, target_vol) / N_SLOTS, "hold"
