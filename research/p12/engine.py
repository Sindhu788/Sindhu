"""P12 deterministic daily weights backtester. Signals use data up to the close of day t; trades fill at the OPEN of day t+1;
position return is open(t+1) -> open(t+2). Cash earns 0. Costs = cost_side * traded notional."""
import hashlib, json
import numpy as np, pandas as pd

BASE_COST = 0.0015       # 0.10% fee + 0.05% slippage per side
COSTS = {"base": 0.0015, "bnb": 0.00105, "x2": 0.0030}   # sensitivity (a) 0.075%+0.03%, (b) 2x


def simulate(opens, targets, rebal, start, end, cost_side=BASE_COST, band=0.0, delay=0):
    """opens: DataFrame(date x coin); targets: DataFrame of target weights decided at close of each date (NaN=0);
    rebal: bool Series (date) - trade towards targets at next open only when True.
    Returns DataFrame(equity, ret, cost, turnover, exposure) indexed by execution day (open) in [start, end]."""
    cols = list(targets.columns)
    op = opens[cols].astype(float)
    idx = op.index
    T = targets.reindex(idx).fillna(0.0).shift(delay).fillna(0.0).to_numpy()
    R = rebal.reindex(idx).fillna(False).shift(delay).fillna(False).to_numpy()
    O = op.to_numpy()
    s_i = idx.searchsorted(pd.Timestamp(start)); e_i = idx.searchsorted(pd.Timestamp(end), side="right") - 1
    n = len(cols)
    w = np.zeros(n); eq = 1.0
    out = []
    for i in range(s_i, e_i):   # day i open -> day i+1 open; decision from close of day i-1
        cost = tov = 0.0
        if i > s_i or True:
            if i - 1 >= 0 and R[i - 1]:
                tgt = np.nan_to_num(T[i - 1])
                if band > 0:
                    tgt = np.where((tgt > 0) & (w > 0) & (np.abs(tgt - w) < band), w, tgt)
                tov = float(np.abs(tgt - w).sum())
                cost = tov * cost_side
                w = tgt
        prev = eq
        eq *= (1 - cost)
        px = O[i + 1] / O[i]
        px = np.where(np.isfinite(px) & (w > 0), px, 1.0)   # a held coin without price data stays flat
        gross = float((w * (px - 1)).sum())
        eq_new = eq * (1 + gross)
        w = np.where(w > 0, w * px / (1 + gross), 0.0)       # drift
        out.append((idx[i], eq_new, eq_new / prev - 1, cost, tov, float(w.sum())))
        eq = eq_new
    df = pd.DataFrame(out, columns=["date", "equity", "ret", "cost", "turnover", "exposure"]).set_index("date")
    return df


def metrics(ret, rebalances=None):
    r = ret.dropna()
    n = len(r)
    if n < 30:
        return {"days": n}
    eq = (1 + r).cumprod()
    yrs = n / 365.0
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    vol = r.std() * np.sqrt(365)
    sharpe = r.mean() / r.std() * np.sqrt(365) if r.std() > 0 else 0.0
    dn = r[r < 0].std()
    sortino = r.mean() / dn * np.sqrt(365) if dn and dn > 0 else 0.0
    mdd = float((eq / eq.cummax() - 1).min())
    mon = (1 + r).resample("MS").prod() - 1
    yr = (1 + r).groupby(r.index.year).prod() - 1
    return {"days": n, "cagr": float(cagr), "vol": float(vol), "sharpe": float(sharpe), "sortino": float(sortino), "maxdd": mdd,
            "calmar": float(cagr / abs(mdd)) if mdd < 0 else 0.0, "worst_month": float(mon.min()), "per_year": {int(k): float(v) for k, v in yr.items()},
            "total": float(eq.iloc[-1] - 1)}


def block_bootstrap(a, b, fn, n=2000, block=20, seed=12):
    """Moving-block bootstrap of paired daily series (a strategy, b benchmark); fn(a,b)->float. Returns (lo, hi)."""
    a = np.asarray(a); b = np.asarray(b); L = len(a)
    if L < 2 * block:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(L / block))
    vals = []
    for _ in range(n):
        st = rng.integers(0, L - block + 1, nb)
        ix = (st[:, None] + np.arange(block)).ravel()[:L]
        vals.append(fn(a[ix], b[ix]))
    return (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5)))


def _sh(x):
    return x.mean() / x.std() * np.sqrt(365) if x.std() > 0 else 0.0


def sharpe_diff(a, b):
    return _sh(a) - _sh(b)


def cagr_fn(a, b):
    return float(np.prod(1 + a) ** (365.0 / len(a)) - 1)


def regime_of(btc_close):
    sma = btc_close.rolling(200).mean()
    d = btc_close / sma - 1
    return pd.Series(np.where(d > 0.05, "bull", np.where(d < -0.05, "bear", "sideways")), index=btc_close.index).where(sma.notna())


def config_hash(cfg):
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, default=str).encode()).hexdigest()[:16]
