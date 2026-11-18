"""P12 runner. Stages: design | freeze | lockbox. Resumable: results cached in docs/backtests/results/p12_*.json.
Lockbox is opened once per frozen config through the P4 register guard."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from research.p12 import data as D, engine as E, strategies as S
from research.p4 import framework as FW

RES = "docs/backtests/results"
DES = ("2023-11-01", "2026-10-31"); LOCK = ("2020-01-01", "2023-10-31")
COINS = "BTC ETH BNB XRP ADA DOGE SOL TRX DOT MATIC LINK LTC BCH AVAX UNI ATOM XLM ETC FIL NEAR ALGO VET ICP THETA EOS XTZ AAVE SAND MANA AXS FTM EGLD CHZ GRT KSM MKR SNX COMP YFI ZEC DASH NEO IOTA ONT QTUM BAT ENJ CRV 1INCH RUNE LUNA FTT HBAR APE SHIB FLOW KAVA ZIL ARB OP APT INJ SUI FET RNDR IMX LDO PEPE TIA AR STX GALA CAKE WAVES XMR".split()
FUND = "BTC ETH BNB SOL XRP ADA DOGE LINK LTC AVAX DOT MATIC ATOM NEAR FIL UNI TRX ETC".split()
GRIDS = {"SA": ("lookback", [60, 100, 150]), "SB": ("k", [3, 5]), "SC": ("n", [35, 55, 90]), "SD": ("thr", [0.0, 0.05, 0.10])}
VARIANTS = {"SA": [("P12-SA", {}), ("P12-SA-vt", {"vt": True})], "SB": [("P12-SB", {}), ("P12-SB-iv", {"inv_vol": True})],
            "SC": [("P12-SC", {}), ("P12-SC-nf", {"filt": False})], "SD": [("P12-SD", {}), ("P12-SD-top3", {"extra": 3})]}
_cache = {}


def load():
    if "P" not in _cache:
        _cache["P"] = D.panel(COINS)
        fd = {c: D.funding_daily(c) for c in FUND}
        _cache["F"] = pd.DataFrame({c: v for c, v in fd.items() if v is not None})
    return _cache["P"], _cache["F"]


def targets(P, fam, val, kw):
    if fam == "SA": return S.s_a(P, val, **kw)
    if fam == "SB": return S.s_b(P, val, **kw)
    if fam == "SC": return S.s_c(P, val, **kw)


def run_cfg(P, F, fam, val, kw, win, cost=E.BASE_COST):
    """DataFrame with ret, turnover, cost, exposure indexed by execution day"""
    if fam == "SD":
        r = S.carry(P, F, thr=val, extra=kw.get("extra", 0), cost_side=cost)
        r = r.loc[win[0]:win[1]].copy(); r["turnover"] = (r["cost"] > 0).astype(float)
        return r
    T, reb = targets(P, fam, val, kw)
    return E.simulate(P["open"], T, reb, win[0], win[1], cost)


def baselines(P, win):
    op = P["open"]; idx = op.index
    out = {}
    bt = pd.DataFrame({"BTC": 1.0}, index=idx); rb = pd.Series(False, index=idx); rb.loc[pd.Timestamp(win[0]) - pd.Timedelta(days=1)] = True
    out["BTC_buy_hold"] = E.simulate(op, bt, rb, win[0], win[1])
    m = S.universe_mask(P).astype(float); ew = m.div(m.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    mo = pd.Series(idx.is_month_start, index=idx).shift(-1).fillna(False)  # decide on the last day of the month, trade the 1st
    out["EW_top20_monthly"] = E.simulate(op, ew, mo | (idx == pd.Timestamp(win[0]) - pd.Timedelta(days=1)), win[0], win[1])
    return out


def sharpe(r):
    return float(E.metrics(r["ret"]).get("sharpe", float("nan")))


def design():
    P, F = load(); out = {"window": DES, "variants": {}}
    for fam, (pname, vals) in GRIDS.items():
        for vid, kw in VARIANTS[fam]:
            sh = {v: sharpe(run_cfg(P, F, fam, v, kw, DES)) for v in vals}
            score = {}
            for i, v in enumerate(vals):
                nb = [vals[j] for j in (i - 1, i, i + 1) if 0 <= j < len(vals)]
                score[v] = float(np.mean([sh[x] for x in nb]))
            best = max(score.values()); cand = [v for v in vals if abs(score[v] - best) < 1e-9]
            pick = vals[1] if (len(cand) > 1 and len(vals) == 3) else cand[0]
            out["variants"][vid] = {"fam": fam, "param": pname, "sharpe": {str(k): v for k, v in sh.items()}, "plateau_score": {str(k): v for k, v in score.items()}, "pick": pick, "kw": kw}
    json.dump(out, open(f"{RES}/p12_design.json", "w"), indent=1)
    return out


def freeze():
    d = json.load(open(f"{RES}/p12_design.json"))
    sha = open("docs/P12_STATE.md").read().split("sha256 ")[1][:64]
    fr = {}
    for vid, v in d["variants"].items():
        vals = GRIDS[v["fam"]][1]
        i = vals.index(v["pick"]); nb = [vals[j] for j in (i - 1, i + 1) if 0 <= j < len(vals)]
        cfg = {"id": vid, "fam": v["fam"], "param": v["param"], "value": v["pick"], "neighbours": nb, "kw": v["kw"], "costs": E.COSTS, "lock": LOCK, "prereg_sha256": sha}
        cfg["hash"] = E.config_hash(cfg); fr[vid] = cfg
    sa, sb, sc = fr["P12-SA"], fr["P12-SB"], fr["P12-SC"]
    cfg = {"id": "P12-SE", "fam": "SE", "members": [[sa["value"], sa["kw"]], [sb["value"], sb["kw"]], [sc["value"], sc["kw"]]], "neighbours": [], "costs": E.COSTS, "lock": LOCK, "prereg_sha256": sha}
    cfg["hash"] = E.config_hash(cfg); fr["P12-SE"] = cfg
    os.makedirs("docs/backtests/frozen", exist_ok=True)
    json.dump(fr, open("docs/backtests/frozen/p12_frozen.json", "w"), indent=1)
    return fr


def _ens(P, cfg, win, cost):
    (va, ka), (vb, kb), (vc, kc) = cfg["members"]
    Ta, _ = S.s_a(P, va, **ka); Tb, _ = S.s_b(P, vb, **kb); Tc, _ = S.s_c(P, vc, **kc)
    T, reb = S.s_e(Ta, Tb, Tc)
    return E.simulate(P["open"], T, reb, win[0], win[1], cost)


def summarize(r, btc, regime):
    m = E.metrics(r["ret"])
    if "cagr" not in m: return m
    m["turnover_per_year"] = float(r["turnover"].sum() / (len(r) / 365)); m["cost_drag_per_year"] = float(r["cost"].sum() / (len(r) / 365))
    m["exposure"] = float(r["exposure"].mean()); m["trade_days"] = int((r["turnover"] > 0).sum())
    a, b = r["ret"].to_numpy(), btc["ret"].reindex(r.index).fillna(0).to_numpy()
    m["ci_sharpe_diff"] = E.block_bootstrap(a, b, E.sharpe_diff); m["ci_cagr"] = E.block_bootstrap(a, b, E.cagr_fn)
    rg = regime.shift(1).reindex(r.index)
    m["regime"] = {k: {"days": int((rg == k).sum()), "ann_return": float((1 + r["ret"][rg == k]).prod() ** (365 / max((rg == k).sum(), 1)) - 1) if (rg == k).sum() > 20 else None} for k in ["bull", "bear", "sideways"]}
    return m


def lockbox():
    P, F = load(); fr = json.load(open("docs/backtests/frozen/p12_frozen.json"))
    path = f"{RES}/p12_lockbox.json"; res = json.load(open(path)) if os.path.exists(path) else {"window": LOCK, "results": {}}
    base = baselines(P, LOCK); regime = E.regime_of(P["close"]["BTC"])
    res["baselines"] = {k: summarize(v, base["BTC_buy_hold"], regime) for k, v in base.items()}
    res["baselines"]["Cash"] = {"cagr": 0.0, "maxdd": 0.0, "sharpe": 0.0}
    for vid, cfg in fr.items():
        if vid in res["results"]: continue
        attempt = FW.lockbox_guard(vid, cfg["hash"])      # raises if already opened
        if cfg["fam"] == "SE":
            runs = {k: _ens(P, cfg, LOCK, c) for k, c in E.COSTS.items()}; nbm = {}
        else:
            runs = {k: run_cfg(P, F, cfg["fam"], cfg["value"], cfg["kw"], LOCK, c) for k, c in E.COSTS.items()}
            nbm = {str(v): E.metrics(run_cfg(P, F, cfg["fam"], v, cfg["kw"], LOCK)["ret"]).get("cagr") for v in cfg["neighbours"]}
        row = {"main": summarize(runs["base"], base["BTC_buy_hold"], regime), "cost_sens": {k: E.metrics(runs[k]["ret"]).get("cagr") for k in runs}, "neighbour_cagr": nbm}
        FW.lockbox_log(vid, cfg["hash"], attempt, {"kind": "p12", "verdict": "OPENED"})
        runs["base"][["ret"]].to_parquet(f"{RES}/p12_ret_{vid}.parquet")
        res["results"][vid] = row
        json.dump(res, open(path, "w"), indent=1)
    for k, v in base.items(): v[["ret"]].to_parquet(f"{RES}/p12_ret_{k}.parquet")
    json.dump(res, open(path, "w"), indent=1)


def verdict(row, btc):
    m = row["main"]
    if "cagr" not in m or m["days"] < 3 * 365 or m.get("trade_days", 0) < 20: return "INCONCLUSIVE", ["too little data or too few trades"]
    why = []
    if not m["cagr"] > 0: why.append("CAGR<=0")
    if not m["maxdd"] >= 0.6 * btc["maxdd"]: why.append("drawdown above 0.6x BTC")
    if not m["sharpe"] > btc["sharpe"]: why.append("Sharpe<=BTC")
    if not (row["cost_sens"].get("x2") or -1) > 0: why.append("CAGR<=0 at 2x costs")
    if any((v is None or v <= 0) for v in row["neighbour_cagr"].values()): why.append("neighbour grid value not positive")
    if why: return "FAIL", why
    return ("PASS (weak: CI includes 0)" if m["ci_sharpe_diff"][0] <= 0 else "PASS"), []


if __name__ == "__main__":
    st = sys.argv[1]
    if st == "design": print(json.dumps({k: (v["pick"], v["sharpe"]) for k, v in design()["variants"].items()}))
    elif st == "freeze": print({k: (v.get("value"), v["hash"]) for k, v in freeze().items()})
    elif st == "lockbox": lockbox()
