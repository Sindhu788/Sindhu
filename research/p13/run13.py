"""P13 deep validation of the FROZEN S-A-vt. Stages: d1 (lockbox, opens the register) | rest (D2-D8, run only AFTER d1) | report.
Resumable: every stage writes docs/backtests/results/p13_*.json and is skipped when present."""
import glob, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from research.p12 import engine as E, strategies as S, data as D12
from research.p4 import framework as FW

RES = "docs/backtests/results"
D13, D12R = "D:/sindhu_p13_data", "D:/sindhu_p12_data"
LOCK = ("2018-03-06", "2019-12-31"); FULL = ("2018-03-06", "2026-10-31"); ROLL0 = "2020-01-01"; END = "2026-10-31"
CAND = "BTC ETH BNB XRP LTC ADA EOS TRX BCH XLM NEO".split()
COSTS = {"1x": 0.0015, "2x": 0.0030, "3x": 0.0045}
PREREG = open("docs/P13_STATE.md").read().split("sha256 (LF-normalised) ")[1][:64]
FROZEN = json.load(open("docs/backtests/frozen/p12_frozen.json"))["P12-SA-vt"]
assert FROZEN["hash"] == "f32140099158c1b3" and FROZEN["value"] == 60
_c = {}


def coin(sym):
    fs = sorted(glob.glob(f"{D13}/kl/{sym}USDT/*.parquet")) + sorted(glob.glob(f"{D12R}/kl/{sym}USDT/*.parquet"))
    if not fs: return None
    df = pd.concat([pd.read_parquet(f) for f in fs])
    t = df["open_time"].astype("int64"); t = np.where(t > 10**14, t // 1000, t)
    df["t"] = pd.to_datetime(t, unit="ms")
    return df.drop_duplicates("t").sort_values("t").set_index("t")[["open", "high", "low", "close", "quote_volume"]].astype(float)


def panel():
    if "P" not in _c:
        cs = {c: coin(c) for c in CAND}; cs = {k: v for k, v in cs.items() if v is not None}
        _c["P"] = {k: pd.DataFrame({c: v[k] for c, v in cs.items()}) for k in ["open", "high", "low", "close", "quote_volume"]}
    return _c["P"]


def weekly(idx): return pd.Series(idx.dayofweek == 6, index=idx)


def scale_vt(P, w, c, target):
    pr = (w.shift(1) * c.pct_change()).sum(axis=1)
    vol = pr.rolling(30).std() * np.sqrt(365)
    return (target / vol).clip(upper=1.0).fillna(1.0)


def sig_weights(P, sig, vt, target=0.40, n=2):
    """sig DataFrame 0/1 on CORE columns -> (weights, rebal) with the frozen vol-target logic (weekly Sunday refresh)."""
    c = P["close"][sig.columns]; w = sig.astype(float) / n
    chg = (sig.diff().abs().sum(axis=1) > 0)
    if not vt: return w, chg
    sc = scale_vt(P, w, c, target); wk = weekly(c.index)
    return w.mul(sc.where(wk).ffill().fillna(1.0), axis=0), chg | wk


def strat(P, name, lookback=60, target=0.40):
    c = P["close"][["BTC", "ETH"]]
    if name == "SAVT": return S.s_a(P, lookback, vt=True, vt_target=target)
    if name == "SA": return S.s_a(P, lookback, vt=False)
    if name == "VTONLY": return sig_weights(P, pd.DataFrame(1.0, index=c.index, columns=c.columns), True, 0.40)
    if name == "SMA200": return sig_weights(P, (c > c.rolling(200).mean()).astype(float), False)
    if name == "CROSS": return sig_weights(P, (c.rolling(50).mean() > c.rolling(200).mean()).astype(float), False)
    if name.startswith("U-"):
        u = name[2:]
        if u in ("BTC", "ETH"):
            s = (lambda x: x)(((c[u] / c[u].shift(lookback) - 1 > 0) & (c[u] > c[u].rolling(200).mean())).astype(float)).to_frame(u)
            return sig_weights(P, s, True, 0.40, n=1)
        if u == "TOP5":
            allc = P["close"]; qv = P["quote_volume"]
            r90 = qv.rolling(90, min_periods=60).mean(); rank = r90.rank(axis=1, ascending=False)
            mask = (rank <= 5) & allc.notna()
            return S.s_a(P, lookback, vt=True, vt_target=0.40, assets=list(allc.columns), mask=mask)
    raise KeyError(name)


def run(P, name, win, cost=0.0015, band=0.0, delay=0, lookback=60, target=0.40):
    T, reb = strat(P, name, lookback, target)
    return E.simulate(P["open"], T, reb, win[0], win[1], cost, band=band, delay=delay)


def btc_bh(P, win, cost=0.0015):
    idx = P["open"].index; rb = pd.Series(False, index=idx); rb.loc[pd.Timestamp(win[0]) - pd.Timedelta(days=1)] = True
    return E.simulate(P["open"], pd.DataFrame({"BTC": 1.0}, index=idx), rb, win[0], win[1], cost)


def m(r): return E.metrics(r["ret"])


def d1():
    path = f"{RES}/p13_lockbox.json"
    if os.path.exists(path): return json.load(open(path))
    P = panel(); out = {"window": LOCK, "prereg_sha256": PREREG, "results": {}}
    bt = btc_bh(P, LOCK); out["btc"] = m(bt)
    raw = coin("BTC"); indep = (1 - 0.0015) * raw.loc[LOCK[1], "open"] / raw.loc[LOCK[0], "open"] - 1
    out["btc_independent_total"] = float(indep); out["btc_engine_total"] = out["btc"]["total"]
    out["btc_check_ok"] = bool(abs(indep - out["btc"]["total"]) < 0.001)
    for sid, name in (("P13-SAVT-2018", "SAVT"), ("P13-SA-2018", "SA")):
        cfg = {"id": sid, "frozen_hash": FROZEN["hash"], "name": name, "window": LOCK, "prereg": PREREG}
        h = E.config_hash(cfg); att = FW.lockbox_guard(sid, h)
        r = run(P, name, LOCK); mm = m(r); mm["turnover_per_year"] = float(r["turnover"].sum() / (len(r) / 365)); mm["cost_drag_per_year"] = float(r["cost"].sum() / (len(r) / 365))
        mm["x2_cagr"] = m(run(P, name, LOCK, cost=0.003)).get("cagr"); mm["delay_cagr"] = m(run(P, name, LOCK, delay=1)).get("cagr")
        mm["exposure"] = float(r["exposure"].mean())
        FW.lockbox_log(sid, h, att, {"kind": "p13", "verdict": "OPENED"})
        r[["ret"]].to_parquet(f"{RES}/p13_ret_{sid}.parquet"); out["results"][sid] = mm
    bt[["ret"]].to_parquet(f"{RES}/p13_ret_BTC_2018.parquet")
    json.dump(out, open(path, "w"), indent=1); return out


def window_stats(rets, btc, months, starts):
    rows = []
    for s in starts:
        e = s + pd.DateOffset(months=months) - pd.Timedelta(days=1)
        if e > pd.Timestamp(END): break
        a = rets.loc[s:e]; b = btc.loc[s:e]
        if len(a) < months * 28: continue
        ma, mb = E.metrics(a), E.metrics(b)
        rows.append({"start": str(s.date()), "cagr": ma["cagr"], "btc_cagr": mb["cagr"], "dd": ma["maxdd"], "btc_dd": mb["maxdd"], "sharpe": ma["sharpe"], "btc_sharpe": mb["sharpe"], "calmar": ma["calmar"]})
    return rows


def rest():
    P = panel(); path = f"{RES}/p13_results.json"
    if os.path.exists(path): return json.load(open(path))
    assert os.path.exists(f"{RES}/p13_lockbox.json"), "run d1 first"
    o = {"count": {}}
    full = {n: run(P, n, FULL) for n in ["SAVT", "SA", "VTONLY", "SMA200", "CROSS", "U-BTC", "U-ETH", "U-TOP5"]}
    btc = btc_bh(P, FULL); o["full"] = {k: m(v) for k, v in full.items()}; o["full"]["BTC"] = m(btc)
    # D3 grid (30 cells)
    g = {}
    for lb in [40, 50, 60, 80, 100, 150]:
        for vtg in [0.2, 0.3, 0.4, 0.5, 0.6]:
            mm = m(run(P, "SAVT", FULL, lookback=lb, target=vtg)); g[f"{lb}|{vtg}"] = {k: mm[k] for k in ("cagr", "maxdd", "sharpe")}
    o["grid"] = g
    # D4 sensitivity (full and lockbox window)
    o["sens"] = {}
    for tag, win in (("full", FULL), ("lock", LOCK)):
        d = {}
        for k, c in COSTS.items(): r = run(P, "SAVT", win, cost=c); d[f"cost_{k}"] = {**{x: m(r)[x] for x in ("cagr", "maxdd", "sharpe")}, "turnover_yr": float(r["turnover"].sum() / (len(r) / 365)), "cost_drag_yr": float(r["cost"].sum() / (len(r) / 365))}
        r = run(P, "SAVT", win, delay=1); d["delay1"] = {x: m(r)[x] for x in ("cagr", "maxdd", "sharpe")}
        for b in (0.05, 0.10): r = run(P, "SAVT", win, band=b); d[f"band_{b}"] = {**{x: m(r)[x] for x in ("cagr", "maxdd", "sharpe")}, "turnover_yr": float(r["turnover"].sum() / (len(r) / 365)), "cost_drag_yr": float(r["cost"].sum() / (len(r) / 365))}
        o["sens"][tag] = d
    # D2 rolling windows on the continuous full-sample returns
    starts = list(pd.date_range(ROLL0, END, freq="MS")); o["rolling"] = {}
    names = ["SAVT", "SA", "VTONLY", "SMA200", "CROSS"]
    for months in (12, 24):
        stats = {n: window_stats(full[n]["ret"], btc["ret"], months, starts) for n in names}
        sv = stats["SAVT"]; ex = [w["sharpe"] - w["btc_sharpe"] for w in sv]
        o["rolling"][str(months)] = {"windows": len(sv), "share_lower_dd": float(np.mean([abs(w["dd"]) < abs(w["btc_dd"]) for w in sv])), "median_excess_sharpe": float(np.median(ex)),
                                     "median_cagr_diff": float(np.median([w["cagr"] - w["btc_cagr"] for w in sv])), "worst_cagr_diff": float(min(w["cagr"] - w["btc_cagr"] for w in sv)),
                                     "median_dd_ratio": float(np.median([abs(w["dd"]) / abs(w["btc_dd"]) for w in sv])), "median_calmar": {n: float(np.median([w["calmar"] for w in stats[n]])) for n in names},
                                     "series": [{"start": w["start"], "cagr_diff": w["cagr"] - w["btc_cagr"], "dd": w["dd"], "btc_dd": w["btc_dd"]} for w in sv]}
    # D7 Monte Carlo (paired block bootstrap, 3-year paths)
    a = full["SAVT"]["ret"].to_numpy(); b = btc["ret"].reindex(full["SAVT"].index).fillna(0).to_numpy(); L = 1095; rng = np.random.default_rng(13); blk = 20; nb = int(np.ceil(L / blk))
    worse = lo = neg = 0; N = 5000
    for _ in range(N):
        st = rng.integers(0, len(a) - blk + 1, nb); ix = (st[:, None] + np.arange(blk)).ravel()[:L]
        x, y = a[ix], b[ix]; ex, ey = np.cumprod(1 + x), np.cumprod(1 + y)
        dx, dy = (ex / np.maximum.accumulate(ex) - 1).min(), (ey / np.maximum.accumulate(ey) - 1).min()
        cx, cy = ex[-1] ** (365 / L) - 1, ey[-1] ** (365 / L) - 1
        worse += dx < dy; lo += cx < cy - 0.10; neg += ex[-1] < 1
    o["montecarlo"] = {"paths": N, "p_dd_worse_than_btc": worse / N, "p_cagr_below_btc_minus_10pp": lo / N, "p_negative_3y": neg / N}
    # D8 walk-forward: train 24m, test 6m, sub-grid
    sub = [(lb, t) for lb in (60, 100, 150) for t in (0.3, 0.4, 0.5)]; sr = {c: run(P, "SAVT", FULL, lookback=c[0], target=c[1])["ret"] for c in sub}
    wf = []; s = pd.Timestamp("2018-03-06")
    while s + pd.DateOffset(months=30) - pd.Timedelta(days=1) <= pd.Timestamp(END):
        te0, te1 = s + pd.DateOffset(months=24), s + pd.DateOffset(months=30) - pd.Timedelta(days=1)
        sh = {c: E.metrics(sr[c].loc[s:te0 - pd.Timedelta(days=1)])["sharpe"] for c in sub}; pick = max(sh, key=sh.get)
        wf.append({"train_start": str(s.date()), "pick": list(pick), "test_sharpe_pick": E.metrics(sr[pick].loc[te0:te1])["sharpe"], "test_sharpe_frozen": E.metrics(sr[(60, 0.4)].loc[te0:te1])["sharpe"]}); s += pd.DateOffset(months=6)
    o["walkforward"] = {"windows": wf, "frozen_picked_share": float(np.mean([w["pick"] == [60, 0.4] for w in wf])), "mean_test_sharpe_pick": float(np.mean([w["test_sharpe_pick"] for w in wf])), "mean_test_sharpe_frozen": float(np.mean([w["test_sharpe_frozen"] for w in wf]))}
    for n, r in full.items(): r[["ret"]].to_parquet(f"{RES}/p13_ret_full_{n}.parquet")
    btc[["ret"]].to_parquet(f"{RES}/p13_ret_full_BTC.parquet")
    json.dump(o, open(path, "w"), indent=1); return o


def verdict():
    lb = json.load(open(f"{RES}/p13_lockbox.json")); o = json.load(open(f"{RES}/p13_results.json")); b = lb["btc"]; v = lb["results"]["P13-SAVT-2018"]; crit = []
    ok1 = abs(v["maxdd"]) <= 0.6 * abs(b["maxdd"]) and v["sharpe"] >= b["sharpe"] and v["cagr"] >= b["cagr"] - 0.10
    crit.append({"name": "1. 2018 lockbox", "pass": bool(ok1), "detail": f"S-A-vt CAGR {v['cagr']*100:.1f}% DD {v['maxdd']*100:.1f}% Sharpe {v['sharpe']:.2f} vs BTC CAGR {b['cagr']*100:.1f}% DD {b['maxdd']*100:.1f}% Sharpe {b['sharpe']:.2f}"})
    r12, r24 = o["rolling"]["12"], o["rolling"]["24"]
    ok2 = all(r["share_lower_dd"] >= 0.70 and r["median_excess_sharpe"] > 0 for r in (r12, r24))
    crit.append({"name": "2. Rolling windows", "pass": bool(ok2), "detail": f"lower-DD share 12m {r12['share_lower_dd']*100:.0f}% / 24m {r24['share_lower_dd']*100:.0f}%; median excess Sharpe {r12['median_excess_sharpe']:.2f} / {r24['median_excess_sharpe']:.2f}"})
    f = o["full"]["SAVT"]; g = o["grid"]; nbs = ["50|0.4", "80|0.4", "60|0.3", "60|0.5"]; bdd = abs(o["full"]["BTC"]["maxdd"])
    bad = [k for k in nbs if not (g[k]["cagr"] > 0 and g[k]["sharpe"] >= 0.75 * f["sharpe"] and abs(g[k]["maxdd"]) <= 0.6 * bdd)]
    crit.append({"name": "3. Plateau", "pass": not bad, "detail": "neighbours failing: " + (", ".join(bad) or "none")})
    s = o["sens"]; ok4 = all((s[t]["cost_2x"]["cagr"] > 0 and s[t]["delay1"]["cagr"] > 0) for t in ("full", "lock"))
    crit.append({"name": "4. 2x costs and 1-day delay", "pass": bool(ok4), "detail": f"2x CAGR full {s['full']['cost_2x']['cagr']*100:.1f}% lock {s['lock']['cost_2x']['cagr']*100:.1f}%; delay full {s['full']['delay1']['cagr']*100:.1f}% lock {s['lock']['delay1']['cagr']*100:.1f}%"})
    ok5 = all(r["median_calmar"]["SAVT"] > r["median_calmar"]["VTONLY"] and r["median_calmar"]["SAVT"] > r["median_calmar"]["SMA200"] for r in (r12, r24))
    crit.append({"name": "5. Beats controls (median Calmar)", "pass": bool(ok5), "detail": " | ".join(f"{k}m: SAVT {r['median_calmar']['SAVT']:.2f}, vt-only {r['median_calmar']['VTONLY']:.2f}, SMA200 {r['median_calmar']['SMA200']:.2f}" for k, r in (("12", r12), ("24", r24)))})
    insufficient = lb["results"]["P13-SAVT-2018"]["days"] < 18 * 30 or r12["windows"] < 24
    ver = "INCONCLUSIVE" if insufficient else ("ROBUST" if all(c["pass"] for c in crit) else "NOT ROBUST")
    return ver, crit


if __name__ == "__main__":
    st = sys.argv[1]
    if st == "d1": print(json.dumps(d1()["results"]["P13-SAVT-2018"]), json.load(open(f"{RES}/p13_lockbox.json"))["btc"]["cagr"])
    elif st == "rest": rest(); print("rest done")
    elif st == "verdict": print(verdict())
