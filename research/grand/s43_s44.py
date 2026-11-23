"""Grand plan R8-R10: ONE evaluation run of the pre-registered S43 (relative-strength rotation) and S44 (dip-in-uptrend).
Rules, window, costs and pass criteria: docs/preregistration/S43_S44.md (+ amendment A1). Nothing here is tuned; the frozen configs and
their 9-variant neighbourhoods are fixed in FROZEN / GRID below exactly as pre-registered. Refuses to run twice (lockbox register guard +
results file). Paper research only: no order code, no MAIN / LAB write.
Usage (needs pyarrow: the data venv): python -m research.grand.s43_s44 run"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from research import cv, execution as X, overfit as O, survivorship as SV  # noqa: E402

RES = "docs/backtests/results"
OUT = os.path.join(RES, "grand_s43_s44.json")
WIN = ("2019-08-01", "2026-10-31")
ACCOUNT = 10_000.0
N_TRIALS = 44
PREREG = "docs/preregistration/S43_S44.md"
FROZEN = {
    "GP-S43": {"id": "GP-S43", "lookback": 90, "top_n": 3, "universe_top": 20, "universe_win": 90, "btc_sma": 200, "rebalance": "monthly"},
    "GP-S44": {"id": "GP-S44", "rsi_n": 2, "rsi_entry": 10, "sma_trend": 200, "sma_slope": 50, "slope_lag": 5, "sma_exit": 5, "max_hold": 10,
               "vol_target": 0.40, "vol_n": 20, "cap": 0.5},
}
GRID = {"GP-S43": [{"lookback": a, "top_n": b} for a in (60, 90, 120) for b in (2, 3, 4)],
        "GP-S44": [{"rsi_entry": a, "sma_trend": b} for a in (5, 10, 15) for b in (150, 200, 250)]}


# ------------------------------------------------------------------ data
def load_panel():
    from research.p12 import data as D, run as P12
    P = D.panel(P12.COINS)
    close = SV.apply_gap_rule(P["close"])
    keep = close.notna()
    return {k: v.where(keep) for k, v in P.items()}


# ------------------------------------------------------------------ simulator (p12 engine logic + per-coin R4 cost + trade count + gross)
def simulate(P, targets, rebal, start, end, account=ACCOUNT):
    cols = list(targets.columns)
    op = P["open"][cols].astype(float)
    idx = op.index
    T = targets.reindex(idx).fillna(0.0).to_numpy()
    R = rebal.reindex(idx).fillna(False).to_numpy()
    O_ = op.to_numpy()
    adv = P["quote_volume"][cols].rolling(30, min_periods=5).mean().to_numpy()
    vol = P["close"][cols].pct_change(fill_method=None).rolling(30, min_periods=5).std().to_numpy()
    s_i = idx.searchsorted(pd.Timestamp(start))
    e_i = idx.searchsorted(pd.Timestamp(end), side="right") - 1
    n = len(cols)
    w = np.zeros(n)
    eq = geq = 1.0
    trades = 0
    rows = []
    for i in range(s_i, e_i):
        cost = 0.0
        if i - 1 >= 0 and R[i - 1]:
            tgt = np.nan_to_num(T[i - 1])
            tradable = np.isfinite(O_[i])
            tgt = np.where(tradable, tgt, w)                       # no price today -> cannot trade that coin
            dw = np.abs(tgt - w)
            for j in np.nonzero(dw > 1e-12)[0]:
                a = adv[i - 1, j] if np.isfinite(adv[i - 1, j]) else 0.0
                v = vol[i - 1, j] if np.isfinite(vol[i - 1, j]) else 0.10
                cost += dw[j] * X.cost_per_side(dw[j] * account * eq, a, v)
            trades += int(((w <= 1e-12) & (tgt > 1e-12)).sum())
            w = tgt
        prev, gprev = eq, geq
        eq *= (1 - cost)
        px = O_[i + 1] / O_[i]
        px = np.where(np.isfinite(px) & (w > 0), px, 1.0)
        gross = float((w * (px - 1)).sum())
        eq *= (1 + gross)
        geq *= (1 + gross)
        w = np.where(w > 0, w * px / (1 + gross), 0.0)
        rows.append((idx[i], eq / prev - 1, geq / gprev - 1, cost, float(w.sum())))
    df = pd.DataFrame(rows, columns=["date", "ret", "gross_ret", "cost", "exposure"]).set_index("date")
    df.attrs["trades"] = trades
    return df


# ------------------------------------------------------------------ strategies
def s43_targets(P, lookback=90, top_n=3, universe_top=20, universe_win=90, btc_sma=200, **_):
    from research.p12 import strategies as S
    c = P["close"]
    mask = S.universe_mask(P, top=universe_top, win=universe_win)
    sd = c.pct_change(fill_method=None).rolling(lookback, min_periods=lookback).std()
    score = (c / c.shift(lookback) - 1) / (sd * np.sqrt(lookback))
    score = score.where(mask & (score > 0) & sd.gt(0))
    me = pd.Series(c.index.is_month_end, index=c.index)
    picks = pd.DataFrame(np.nan, index=c.index, columns=c.columns)
    for d in c.index[me.to_numpy()]:
        s = score.loc[d].dropna().sort_values(ascending=False).head(top_n)
        row = pd.Series(0.0, index=c.columns)
        if len(s):
            inv = 1.0 / sd.loc[d, s.index]
            row[s.index] = (inv / inv.sum()).to_numpy()
        picks.loc[d] = row
    picks = picks.ffill().fillna(0.0)
    b = c["BTC"]
    on = (b > b.rolling(btc_sma).mean()).astype(float)
    T = picks.mul(on, axis=0)
    reb = (T.diff().abs().sum(axis=1) > 1e-12) | me
    return T, reb


def _rsi(c, n):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = up / dn.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(100.0)


def s44_targets(P, rsi_n=2, rsi_entry=10, sma_trend=200, sma_slope=50, slope_lag=5, sma_exit=5, max_hold=10, vol_target=0.40, vol_n=20,
                cap=0.5, **_):
    out = {}
    for a in ("BTC", "ETH"):
        c = P["close"][a]
        st, ss, sx = c.rolling(sma_trend).mean(), c.rolling(sma_slope).mean(), c.rolling(sma_exit).mean()
        r = _rsi(c, rsi_n)
        rv = c.pct_change(fill_method=None).rolling(vol_n).std() * np.sqrt(365)
        w = np.zeros(len(c))
        inpos, held, cur = False, 0, 0.0
        C, ST, SS, SX, RR, RV = (x.to_numpy() for x in (c, st, ss, sx, r, rv))
        for i in range(len(c)):
            if not np.isfinite(C[i]) or not np.isfinite(ST[i]):
                inpos, cur = False, 0.0
            elif inpos:
                held += 1
                if C[i] > SX[i] or C[i] < ST[i] or held >= max_hold:
                    inpos, cur = False, 0.0
            elif (C[i] > ST[i] and i >= slope_lag and np.isfinite(SS[i - slope_lag]) and SS[i] > SS[i - slope_lag] and RR[i] < rsi_entry
                  and np.isfinite(RV[i]) and RV[i] > 0):
                inpos, held, cur = True, 0, cap * min(1.0, vol_target / RV[i])
            w[i] = cur
        out[a] = w
    T = pd.DataFrame(out, index=P["close"].index)
    reb = T.diff().abs().sum(axis=1) > 1e-12
    return T, reb


def btc_bh(P, start, end):
    from research.p12 import engine as E
    idx = P["open"].index
    rb = pd.Series(False, index=idx)
    rb.loc[pd.Timestamp(start) - pd.Timedelta(days=1)] = True
    return E.simulate(P["open"], pd.DataFrame({"BTC": 1.0}, index=idx), rb, start, end)


# ------------------------------------------------------------------ evaluation
def metrics(df):
    from research.p12 import engine as E
    m = E.metrics(df["ret"])
    g = E.metrics(df["gross_ret"])
    m.update({"trades": int(df.attrs.get("trades", 0)), "exposure_mean": float(df["exposure"].mean()), "gross_total": g.get("total"),
              "gross_sharpe": g.get("sharpe"), "cost_total_frac": float(df["cost"].sum()),
              "cost_drag": (g.get("total", 0) - m.get("total", 0))})
    return m


def run_strategy(P, sid):
    fn = s43_targets if sid == "GP-S43" else s44_targets
    base = FROZEN[sid]
    frozen = simulate(P, *fn(P, **base), *WIN)
    variants = []
    for g in GRID[sid]:
        cfg = {**base, **g}
        df = frozen if all(cfg[k] == base[k] for k in g) else simulate(P, *fn(P, **cfg), *WIN)
        variants.append((cfg, df))
    return frozen, variants


def verdict(sid, frozen, variants, btc, var_sr_orig):
    m = metrics(frozen)
    b = metrics(btc.assign(gross_ret=btc["ret"]))
    r = frozen["ret"].to_numpy()
    T = len(r)
    d_amended = O.dsr_of_returns(r, N_TRIALS, 1.0 / (T - 1))
    d_orig = O.dsr_of_returns(r, N_TRIALS, var_sr_orig)
    mat = pd.concat([df["ret"].rename(i) for i, (_, df) in enumerate(variants)], axis=1).fillna(0.0).to_numpy()
    pbo = O.pbo_cscv(mat, n_splits=16)
    splits = cv.walk_forward_splits(T, 0, 182)
    wf = cv.evaluate_folds(r, splits)
    expo = frozen["exposure"].to_numpy()
    pos = [f["total"] > 0 and expo[f["test_from"]:f["test_to"] + 1].sum() > 0 for f in wf["folds"]]
    vm = [metrics(df) for _, df in variants]
    ok_var = sum(1 for x in vm if x.get("total", 0) > 0 and x.get("sharpe", 0) > 0)
    med_sh = float(np.median([x.get("sharpe", 0) for x in vm]))
    crit = [
        {"id": 1, "name": ">= 50 trades", "value": m["trades"], "pass": m["trades"] >= 50},
        {"id": 2, "name": "Sharpe > BTC buy-hold AND smaller max drawdown", "value": {"sharpe": m.get("sharpe"), "btc_sharpe": b.get("sharpe"),
         "maxdd": m.get("maxdd"), "btc_maxdd": b.get("maxdd")}, "pass": bool(m.get("sharpe", -9) > b.get("sharpe", 9) and abs(m.get("maxdd", -1)) < abs(b.get("maxdd", 0)))},
        {"id": 3, "name": "DSR >= 0.95 (trials 44, amendment A1: V = 1/(T-1))", "value": d_amended["dsr"], "pass": bool(d_amended["dsr"] >= 0.95),
         "original_rule_value": d_orig["dsr"], "original_rule_pass": bool(d_orig["dsr"] >= 0.95)},
        {"id": 4, "name": "PBO <= 0.20 (CSCV, S=16, 9 variants)", "value": pbo["pbo"], "pass": bool(pbo["pbo"] <= 0.20)},
        {"id": 5, "name": "walk-forward: positive in >= 70 % of 6-month folds", "value": float(np.mean(pos)) if pos else 0.0,
         "folds": [round(f["total"], 4) for f in wf["folds"]], "pass": bool(pos and np.mean(pos) >= 0.70)},
        {"id": 6, "name": ">= 7 of 9 neighbours positive AND median Sharpe >= 50 % of frozen", "value": {"positive": ok_var, "median_sharpe": med_sh,
         "frozen_sharpe": m.get("sharpe")}, "pass": bool(ok_var >= 7 and med_sh >= 0.5 * m.get("sharpe", 0) and m.get("sharpe", 0) > 0)},
    ]
    if m["trades"] < 50:
        v = "INCONCLUSIVE"
    else:
        v = "PASS" if all(c["pass"] for c in crit) else "FAIL"
    return {"verdict": v, "criteria": crit, "metrics": m, "btc": b, "dsr_amended": d_amended, "dsr_original": d_orig,
            "pbo": {k: pbo[k] for k in ("pbo", "n_combinations", "n_splits", "T", "N")},
            "neighbourhood": [{"config": {k: c[k] for k in GRID[sid][0]}, "total": x.get("total"), "sharpe": x.get("sharpe"), "maxdd": x.get("maxdd"),
                               "trades": x.get("trades")} for (c, _), x in zip(variants, vm)]}


def main():
    from research.p4 import framework as FW
    if os.path.exists(OUT):
        raise SystemExit("grand_s43_s44.json exists: the one evaluation run was already done")
    import subprocess
    commit = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True).stdout.strip()
    prereg_commit = subprocess.run(["git", "log", "-1", "--format=%h", "--abbrev=12", "--", PREREG], capture_output=True, text=True).stdout.strip()
    attempts = {}
    for sid, cfg in FROZEN.items():
        h = O_hash(cfg)
        attempts[sid] = (h, FW.lockbox_guard(sid, h))
    P = load_panel()
    integ = json.load(open(os.path.join(RES, "grand_integrity.json"), encoding="utf-8"))
    btc = btc_bh(P, *WIN)
    runs = {sid: run_strategy(P, sid) for sid in FROZEN}
    per_obs = list(integ["per_obs_sharpe"].values()) + [O.moments(runs[s][0]["ret"].to_numpy())[0] for s in FROZEN]
    var_orig = float(np.var(per_obs, ddof=1))
    out = {"prereg": PREREG, "prereg_commit": prereg_commit, "code_commit": commit, "window": WIN, "account_usd": ACCOUNT,
           "cost_model": X.describe(), "var_sr_original_rule": var_orig, "survivorship": SV.report(), "results": {}}
    for sid, (frozen, variants) in runs.items():
        v = verdict(sid, frozen, variants, btc, var_orig)
        v["config"] = FROZEN[sid]
        v["config_hash"] = attempts[sid][0]
        v["survivorship_risk"] = sid == "GP-S43"
        out["results"][sid] = v
        FW.lockbox_log(sid, attempts[sid][0], attempts[sid][1], {"kind": "grand_prereg", "verdict": v["verdict"], "prereg_commit": prereg_commit})
        frozen[["ret", "gross_ret", "exposure"]].to_csv(os.path.join(RES, f"grand_{sid}_daily.csv.gz"), compression="gzip", float_format="%.8g")
    btc[["ret"]].to_csv(os.path.join(RES, "grand_btc_bh_daily.csv.gz"), compression="gzip", float_format="%.8g")
    json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, default=float)
    return out


def O_hash(cfg):
    import hashlib
    return hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:16]


if __name__ == "__main__":
    if sys.argv[1:] == ["run"]:
        o = main()
        for sid, v in o["results"].items():
            print(sid, v["verdict"], [(c["id"], c["pass"]) for c in v["criteria"]])
