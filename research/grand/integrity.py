"""Grand plan R6 (report only) + R11 (fee drag): run the 42 g1 library strategies' STORED trades through R2 (DSR, PBO), R3 (walk-forward
folds) and R4 (cost floor model). Changes nothing: no verdict, config, MAIN or LAB row is touched. Reads trades from D:\\sindhu_g1_run\\trades
(written by research/g1/run_lib.py), the g1 result files for names/verdicts, and the P12 daily archive for liquidity/volatility.

Daily series: every trade's P&L is booked on its exit day; the strategy book = sum over coins / (1000 USD x coins traded), i.e. the
return of an equal-capital multi-coin book (each coin had its own 1000 USD account in the engine).
Usage: python -m research.grand.integrity  -> docs/backtests/results/grand_integrity.json"""
import glob
import gzip
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from research import cv, execution as X, overfit as O  # noqa: E402

TRADES = r"D:\sindhu_g1_run\trades"
RES = "docs/backtests/results"
START, END, LOCK = "2025-11-01", "2026-11-04", "2026-08-01"
N_TRIALS = 70                       # every config ever opened in docs/backtests/LOCKBOX_REGISTER.json (all strategies ever tested)
FALLBACK_ADV, FALLBACK_VOL = 2e6, 0.06   # coin missing from the free daily archive -> treat as illiquid + volatile (conservative)


def liquidity():
    from research.p12 import data as D
    out = {}
    for sym in sorted({os.path.basename(f).split(".")[0] for f in glob.glob(os.path.join(TRADES, "*", "*.json.gz"))}):
        d = D.load_coin(sym.replace("USDT", ""))
        if d is None or d.empty:
            continue
        d = d.loc[START:END]
        if len(d) > 30:
            out[sym] = (float(d["quote_volume"].mean()), float(d["close"].pct_change().std()))
    return out


def names():
    out = {}
    for f in glob.glob(os.path.join(RES, "g1_*_lockbox.json")):
        j = json.load(open(f, encoding="utf-8"))
        if "strategy_id" not in j or not os.path.isdir(os.path.join(TRADES, j["strategy_id"])):
            continue
        out[j["strategy_id"]] = {"name": j["name"], "tf": j["entry_tf"], "verdict": j["verdict"], "config_hash": j["config_hash"],
                                 "design_pf": j["design"]["metrics"].get("profit_factor"), "lockbox_pf": j["lockbox"]["metrics"].get("profit_factor"),
                                 "lockbox_trades": j["lockbox"]["metrics"].get("trades")}
    return out


def series(sid, liq):
    idx = pd.date_range(START, END, freq="D")
    net = pd.Series(0.0, index=idx)
    gross = net.copy()
    r4 = net.copy()
    files = sorted(glob.glob(os.path.join(TRADES, sid, "*.json.gz")))
    n_tr = 0
    eng_cost = r4_extra = 0.0
    for f in files:
        j = json.load(gzip.open(f, "rt", encoding="utf-8"))
        adv, vol = liq.get(j["symbol"], (FALLBACK_ADV, FALLBACK_VOL))
        for t in j["trades"]:
            day = pd.Timestamp(t["exit_time"], unit="ms").normalize()
            if day not in net.index:
                continue
            c_all = (t.get("commission_cost") or 0) + (t.get("slippage_cost") or 0) + (t.get("spread_cost") or 0)
            ep, xp = t["entry_price"] or 0, t["exit_price"] or 0
            n_in = (t.get("commission_cost") or 0) / (0.001 * (1 + (xp / ep if ep else 1))) if ep else 0.0
            n_out = n_in * (xp / ep) if ep else 0.0
            side_eng = c_all / (n_in + n_out) if (n_in + n_out) > 0 else X.FLOOR
            extra = max(0.0, X.cost_per_side(n_in, adv, vol) - side_eng) * (n_in + n_out)
            net[day] += t["pnl"]
            gross[day] += t["pnl"] + c_all
            r4[day] += t["pnl"] - extra
            eng_cost += c_all
            r4_extra += extra
            n_tr += 1
    cap = 1000.0 * max(len(files), 1)
    return net / cap, gross / cap, r4 / cap, n_tr, eng_cost / cap, r4_extra / cap, len(files)


def _sh(r):
    sd = r.std()
    return float(r.mean() / sd * np.sqrt(365)) if sd > 0 else 0.0


def _tot(r):
    return float((1 + r).prod() - 1)


def _dd(r):
    eq = (1 + r).cumprod()
    return float((eq / eq.cummax() - 1).min())


def run():
    liq = liquidity()
    meta = names()
    ids = sorted(meta)
    S = {}
    for sid in ids:
        S[sid] = series(sid, liq)
    mat = pd.DataFrame({sid: S[sid][2] for sid in ids})        # R4-costed daily returns, T x 42
    per_obs = {sid: O.moments(mat[sid].to_numpy())[0] for sid in ids}
    var_sr = float(np.var(list(per_obs.values()), ddof=1))
    pbo = O.pbo_cscv(mat.to_numpy(), n_splits=16)
    splits = cv.walk_forward_splits(len(mat), 1, 61, step=61)          # 6 consecutive ~2-month test folds (nothing is fitted)
    splits = [(np.array([], dtype=int), te) for _, te in splits]
    rows = []
    for sid in ids:
        net, gross, r4, n_tr, eng_cost, r4_extra, n_coins = S[sid]
        d = O.dsr_of_returns(r4.to_numpy(), N_TRIALS, var_sr)                 # cross-sectional variance (dominated by cost differences)
        dn = O.dsr_of_returns(r4.to_numpy(), N_TRIALS, 1.0 / (len(r4) - 1))   # variance of the SR estimator under the null (as amendment A1)
        wf = cv.evaluate_folds(r4.to_numpy(), splits)
        des, lb = r4.loc[:pd.Timestamp(LOCK) - pd.Timedelta(days=1)], r4.loc[LOCK:]
        g, n = _tot(gross), _tot(net)
        m = meta[sid]
        overfit = bool((m["design_pf"] or 0) >= 1.0 and (m["lockbox_pf"] or 0) < 1.0) or bool(_sh(des) > 0 and _sh(lb) <= 0)
        rows.append({"strategy_id": sid, **m, "coins": n_coins, "trades": n_tr, "gross_total": g, "net_total_engine": n, "net_total_r4": _tot(r4),
                     "cost_engine": eng_cost, "cost_r4_extra": r4_extra, "fee_drag_share": float((g - n) / abs(g)) if abs(g) > 1e-12 else None,
                     "sharpe_r4": _sh(r4), "maxdd_r4": _dd(r4), "design_sharpe_r4": _sh(des), "lockbox_sharpe_r4": _sh(lb),
                     "psr0": d["psr0"], "dsr": dn["dsr"], "dsr_xsec": d["dsr"], "skew": d["skew"], "kurt": d["kurt"], "wf_share_positive": wf["share_positive"],
                     "wf_folds": [round(f["total"], 5) for f in wf["folds"]], "overfit_suspect": overfit, "dsr_pass": bool(dn["dsr"] >= 0.95)})
    out = {"window": [START, END], "lockbox_from": LOCK, "n_trials": N_TRIALS, "var_sharpe_per_obs": var_sr, "sr0_per_obs": O.expected_max_sharpe(N_TRIALS, var_sr),
           "sr0_per_obs_null": O.expected_max_sharpe(N_TRIALS, 1.0 / (len(mat) - 1)),
           "library_pbo": {k: pbo[k] for k in ("pbo", "n_combinations", "n_splits", "T", "N")}, "cost_model": X.describe(),
           "per_obs_sharpe": per_obs, "strategies": rows,
           "summary": {"n": len(rows), "dsr_pass": sum(r["dsr_pass"] for r in rows), "overfit_suspect": sum(r["overfit_suspect"] for r in rows),
                       "net_positive_r4": sum(r["net_total_r4"] > 0 for r in rows), "gross_positive": sum(r["gross_total"] > 0 for r in rows),
                       "wf_70pct": sum(r["wf_share_positive"] >= 0.7 for r in rows)}}
    json.dump(out, open(os.path.join(RES, "grand_integrity.json"), "w", encoding="utf-8"), indent=1, default=float)
    mat.to_csv(os.path.join(RES, "grand_integrity_daily_r4.csv.gz"), compression="gzip", float_format="%.8g")
    return out


if __name__ == "__main__":
    o = run()
    print(json.dumps(o["summary"]), json.dumps(o["library_pbo"]), round(o["var_sharpe_per_obs"], 6))
