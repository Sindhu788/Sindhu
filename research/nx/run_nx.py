"""NX N4.5 runner for the pre-registration docs/research/PREREG_NX.md (P1-P6). Research only: paper, no orders, MAIN/tracker untouched.

Refuses to run unless the pre-registration file hash equals docs/research/PREREG_NX.sha256 AND the file is committed unchanged.
Reads ONLY the archive folders D:\\sindhu_p12_data (2019-01 .. 2026-10-31) and D:\\sindhu_p13_data (2017-08 .. 2019-12); never the sealed fresh-window candle table.
Stages: main (writes docs/research/NX_RESULTS_main.json) -> lockbox (once; guard file NX_LOCKBOX_OPENED.json) -> report.
Usage (venv with pandas+pyarrow):  python research/nx/run_nx.py main | lockbox | report | all"""
import hashlib
import itertools
import json
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from research import overfit as O                                    # noqa: E402
from research.p12 import data as D, engine as E, strategies as S     # noqa: E402

DOCS = os.path.join(ROOT, "docs", "research")
PREREG, SHAFILE = os.path.join(DOCS, "PREREG_NX.md"), os.path.join(DOCS, "PREREG_NX.sha256")
MAIN_WIN, LOCK_WIN = ("2020-01-01", "2026-10-31"), ("2017-08-17", "2019-12-31")
N_TRIALS = 87
LOOKBACKS = (5, 10, 20, 30, 60, 90, 150, 250, 360)
COST, COST2 = E.BASE_COST, 2 * E.BASE_COST
MAIN_COINS = ("BTC ETH BNB XRP ADA DOGE SOL TRX DOT MATIC LINK LTC BCH AVAX UNI ATOM XLM ETC FIL NEAR ALGO VET ICP THETA EOS XTZ AAVE SAND MANA AXS FTM EGLD CHZ GRT KSM MKR SNX COMP "
              "YFI ZEC DASH NEO IOTA ONT QTUM BAT ENJ CRV 1INCH RUNE LUNA FTT HBAR APE SHIB FLOW KAVA ZIL ARB OP APT INJ SUI FET RNDR IMX LDO PEPE TIA AR STX GALA CAKE WAVES XMR").split()
LOCK_COINS = "BTC ETH BNB XRP LTC ADA EOS TRX BCH XLM NEO".split()
FUND = "BTC ETH BNB SOL XRP ADA DOGE LINK LTC AVAX DOT MATIC ATOM NEAR FIL UNI TRX ETC".split()
MIN_QV = 20e6
VARIANTS = ["P1", "P2", "P3", "P4", "P5", "P6"]
RNG_SEED = 12


# ------------------------------------------------------------------ pre-registration guard
def _norm_sha(path):
    return hashlib.sha256(open(path, "rb").read().replace(b"\r\n", b"\n")).hexdigest()


def check_prereg():
    rec = open(SHAFILE, encoding="utf-8").read().split()[0]
    cur = _norm_sha(PREREG)
    if rec != cur:
        raise SystemExit("REFUSED: pre-registration hash differs from the recorded one")
    git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout.strip()
    if not git("log", "-1", "--format=%H", "--", "docs/research/PREREG_NX.md"):
        raise SystemExit("REFUSED: pre-registration is not committed")
    if git("status", "--porcelain", "--", "docs/research/PREREG_NX.md"):
        raise SystemExit("REFUSED: pre-registration has uncommitted changes")
    return {"sha256": cur, "commit": git("log", "-1", "--format=%H", "--", "docs/research/PREREG_NX.md")}


# ------------------------------------------------------------------ data
def load(data_root, coins, with_funding=True):
    D.ROOT = data_root
    P = D.panel(coins)
    F = None
    if with_funding:
        fd = {c: D.funding_daily(c) for c in FUND}
        F = pd.DataFrame({c: v for c, v in fd.items() if v is not None})
    return P, F


def eligible(P):
    m = S.universe_mask(P)
    qv90 = P["quote_volume"].rolling(90, min_periods=90).mean()
    return m & (qv90 >= MIN_QV)


# ------------------------------------------------------------------ rules
def donchian_pos(C, L, block=None):
    """position_L in {0,1} per coin. Enter when close > highest close of the previous L days; hold while close >= midpoint of the last L closes' high/low."""
    hh_prev = C.shift(1).rolling(L).max()
    mid = (C.rolling(L).max() + C.rolling(L).min()) / 2
    enter = (C > hh_prev).to_numpy()
    if block is not None:
        enter = enter & ~block.reindex(index=C.index, columns=C.columns).fillna(False).to_numpy()
    keep = (C >= mid).to_numpy()
    pos = np.zeros(C.shape, dtype=bool)
    prev = np.zeros(C.shape[1], dtype=bool)
    for t in range(C.shape[0]):
        cur = enter[t] | (prev & keep[t])
        pos[t] = cur
        prev = cur
    return pd.DataFrame(pos.astype(float), index=C.index, columns=C.columns)


def p1_targets(P, mask, block=None, only_L=None, gate=None):
    C = P["close"]
    Ls = (only_L,) if only_L else LOOKBACKS
    sig = sum(donchian_pos(C, L, block) for L in Ls) / len(Ls)
    sig = sig.where(mask.reindex(index=C.index, columns=C.columns).fillna(False), 0.0)
    if gate is not None:
        sig = sig.mul(gate.reindex(C.index).fillna(False).astype(float), axis=0)
    nopen = (sig > 0).sum(axis=1).replace(0, np.nan)
    raw = sig.div(nopen, axis=0).fillna(0.0)
    R = C.pct_change().fillna(0.0).to_numpy()
    W = raw.to_numpy()
    scale = np.ones(len(C))
    for t in range(len(C)):
        if W[t].sum() <= 0 or t < 20:
            continue
        lo = max(0, t - 89)
        pr = R[lo:t + 1] @ W[t]
        sd = pr.std() * np.sqrt(365)
        scale[t] = min(1.0, 0.25 / sd) if sd > 0 else 1.0
    return raw.mul(scale, axis=0)


def p3_targets(P):
    b = P["close"]["BTC"]
    sd = b.pct_change().rolling(90).std() * np.sqrt(365)
    w = (0.25 / sd).clip(upper=1.0).fillna(0.0)
    T = pd.DataFrame({"BTC": w}, index=b.index)
    sun = pd.Series(b.index.dayofweek == 6, index=b.index)
    return T, sun


def p4_targets(P, mask):
    C = P["close"]
    r21 = (C / C.shift(21) - 1).where(mask.reindex(index=C.index, columns=C.columns).fillna(False))
    sun = pd.Series(C.index.dayofweek == 6, index=C.index)
    T = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    last = np.zeros(C.shape[1])
    arr = r21.to_numpy()
    out = np.zeros(C.shape)
    for t in range(len(C)):
        if sun.iloc[t]:
            row = arr[t]
            last = np.zeros(C.shape[1])
            ok = np.where(np.isfinite(row) & (row > 0))[0]
            if len(ok):
                top = ok[np.argsort(-row[ok])[:5]]
                last[top] = 0.2
        out[t] = last
    return pd.DataFrame(out, index=C.index, columns=C.columns), sun


def build(P, F, mask):
    """All counted series definitions -> {name: (targets, rebal Series, band)}. Members M<L> are P1 with a single look-back."""
    C = P["close"]
    idx = C.index
    daily = pd.Series(True, index=idx)
    btc_ok = (C["BTC"] > C["BTC"].rolling(200).mean())
    breadth_n = (C > C.rolling(100).mean()).where(mask.reindex(index=idx, columns=C.columns).fillna(False)).sum(axis=1)
    breadth = breadth_n / mask.reindex(index=idx, columns=C.columns).fillna(False).sum(axis=1).replace(0, np.nan)
    f7 = (F.rolling(7, min_periods=5).mean() > 0.0006) if F is not None and len(F.columns) else None
    out = {}
    out["P1"] = (p1_targets(P, mask), daily, 0.01)
    out["P2"] = (p1_targets(P, mask, gate=btc_ok), daily, 0.01)
    t3, r3 = p3_targets(P)
    out["P3"] = (t3, r3, 0.05)
    t4, r4 = p4_targets(P, mask)
    out["P4"] = (t4, r4, 0.01)
    out["P5"] = (p1_targets(P, mask, block=f7), daily, 0.01)
    out["P6"] = (p1_targets(P, mask, gate=(breadth >= 0.5)), daily, 0.01)
    for L in LOOKBACKS:
        out[f"M{L}"] = (p1_targets(P, mask, only_L=L), daily, 0.01)
    return out


def run(P, T, reb, band, win, cost=COST):
    return E.simulate(P["open"], T, reb, win[0], win[1], cost, band=band)


def trips(T, O, win):
    """Round trips from the target path (decision day a..b of T>0 -> fill open a+1, exit open b+2). Returns list of gross returns."""
    idx = O.index
    s, e = idx.searchsorted(pd.Timestamp(win[0])), idx.searchsorted(pd.Timestamp(win[1]), side="right") - 1
    Tm = (T.reindex(idx).fillna(0.0) > 0).to_numpy()
    On = O[T.columns].to_numpy()
    res = []
    for j in range(Tm.shape[1]):
        col = Tm[:, j]
        t = max(s - 1, 0)
        while t < e:
            if col[t] and (t == 0 or not col[t - 1] or t == max(s - 1, 0)):
                a = t
                b = a
                while b + 1 < e and col[b + 1]:
                    b += 1
                en, ex = a + 1, min(b + 2, e)
                if np.isfinite(On[en, j]) and np.isfinite(On[ex, j]) and On[en, j] > 0:
                    res.append(On[ex, j] / On[en, j] - 1)
                t = b + 1
            else:
                t += 1
    return res


def benchmarks(P, win):
    op = P["open"]
    idx = op.index
    out = {}
    bt = pd.DataFrame({"BTC": 1.0}, index=idx)
    rb = pd.Series(False, index=idx)
    rb.loc[pd.Timestamp(win[0]) - pd.Timedelta(days=1)] = True
    out["BTC_buy_hold"] = E.simulate(op, bt, rb, win[0], win[1], COST)
    half = pd.DataFrame({"BTC": 0.5}, index=idx)
    mo = pd.Series(idx.is_month_start, index=idx).shift(-1).fillna(False)
    mo.loc[pd.Timestamp(win[0]) - pd.Timedelta(days=1)] = True
    out["BTC_cash_50_50_monthly"] = E.simulate(op, half, mo, win[0], win[1], COST)
    o = op["BTC"].loc[win[0]:win[1]]
    firsts = o[o.index.is_month_start]
    units = (1.0 / firsts).sum()
    invested = float(len(firsts))
    out["BTC_monthly_DCA"] = {"total_on_invested": float(units * o.iloc[-1] / invested - 1), "months": int(invested)}
    return out


# ------------------------------------------------------------------ statistics
def stats(df):
    m = E.metrics(df["ret"])
    m["turnover_sum"] = float(df["turnover"].sum())
    m["cost_drag_sum"] = float(df["cost"].sum())
    m["rebalance_days"] = int((df["turnover"] > 0).sum())
    return m


def cpcv(ret, groups=10):
    r = ret.dropna().to_numpy()
    blocks = np.array_split(np.arange(len(r)), groups)
    rows = []
    for a, b in itertools.combinations(range(groups), 2):
        x = np.concatenate([r[blocks[a]], r[blocks[b]]])
        sd = x.std()
        rows.append({"sharpe": float(x.mean() / sd * np.sqrt(365)) if sd > 0 else 0.0, "total": float(np.prod(1 + x) - 1)})
    sh = np.array([q["sharpe"] for q in rows])
    return {"splits": len(rows), "share_positive": float(np.mean([q["total"] > 0 for q in rows])),
            "sharpe_median": float(np.median(sh)), "sharpe_p5": float(np.percentile(sh, 5))}


def random_timing(P, T, reb, band, win, real_sharpe, real_total, n=1000, seed=RNG_SEED):
    rng = np.random.default_rng(seed)
    idx = T.index
    Tn = T.reindex(idx).fillna(0.0).to_numpy()
    rn = reb.reindex(idx).fillna(False).to_numpy()
    sh, tot = [], []
    for _ in range(n):
        k = int(rng.integers(60, len(idx) - 60))
        Ts = pd.DataFrame(np.roll(Tn, k, axis=0), index=idx, columns=T.columns)
        rs = pd.Series(np.roll(rn, k), index=idx)
        d = E.simulate(P["open"], Ts, rs, win[0], win[1], COST, band=band)
        r = d["ret"]
        sd = r.std()
        sh.append(float(r.mean() / sd * np.sqrt(365)) if sd > 0 else 0.0)
        tot.append(float((1 + r).prod() - 1))
    sh, tot = np.array(sh), np.array(tot)
    return {"n": n, "sharpe_pctile": float((sh < real_sharpe).mean() * 100), "total_pctile": float((tot < real_total).mean() * 100),
            "sharpe_p95": float(np.percentile(sh, 95)), "random_sharpe_median": float(np.median(sh))}


def dsr(ret):
    r = ret.dropna().to_numpy()
    return O.dsr_of_returns(r, N_TRIALS, 1.0 / max(len(r) - 1, 1))


# ------------------------------------------------------------------ stages
def stage_main(prereg):
    t0 = time.time()
    P, F = load(r"D:/sindhu_p12_data", MAIN_COINS)
    mask = eligible(P)
    defs = build(P, F, mask)
    print("built", len(defs), "series", round(time.time() - t0), "s", flush=True)
    base = benchmarks(P, MAIN_WIN)
    bm = {k: (stats(v) if isinstance(v, pd.DataFrame) else v) for k, v in base.items()}
    bt = base["BTC_buy_hold"]
    res, mat = {}, {}
    for name, (T, reb, band) in defs.items():
        df = run(P, T, reb, band, MAIN_WIN)
        df2 = run(P, T, reb, band, MAIN_WIN, COST2)
        st = stats(df)
        mat[name] = df["ret"]
        gross = trips(T, P["open"], MAIN_WIN)
        r = {"stats": st, "stats_2x_cost": {k: v for k, v in stats(df2).items() if k in ("total", "sharpe", "maxdd", "cagr")},
             "trips": len(gross), "gross_edge_per_trip": float(np.mean(gross)) if gross else None,
             "net_edge_per_trip": float(np.mean(gross) - 0.003) if gross else None,
             "avg_exposure": float(df["exposure"].mean()), "dsr": dsr(df["ret"])}
        if name in VARIANTS:
            r["cpcv"] = cpcv(df["ret"])
        res[name] = r
        print("done", name, round(st.get("sharpe", 0), 2), round(st.get("total", 0), 2), round(time.time() - t0), "s", flush=True)
    # random timing (6 registered variants) and PBO over the 15 counted series
    # performance only (same maths, same per-variant seed, identical numbers to a serial run - tests/test_nx_run.py): variants in parallel processes
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=min(5, os.cpu_count() or 2)) as ex:
        futs = {name: ex.submit(random_timing, P, *defs[name], MAIN_WIN, res[name]["stats"]["sharpe"], res[name]["stats"]["total"]) for name in VARIANTS}
        for name in VARIANTS:
            res[name]["random_timing"] = futs[name].result()
            print("random", name, res[name]["random_timing"]["sharpe_pctile"], round(time.time() - t0), "s", flush=True)
    M = pd.DataFrame(mat).dropna(how="any")
    pbo = O.pbo_cscv(M.to_numpy(), n_splits=16)
    out = {"prereg": prereg, "window": MAIN_WIN, "n_trials": N_TRIALS, "benchmarks": bm, "variants": res,
           "pbo": {k: v for k, v in pbo.items() if k != "logits"}, "universe_eligible_avg": float(mask.sum(axis=1).loc[MAIN_WIN[0]:MAIN_WIN[1]].mean()),
           "created": time.strftime("%Y-%m-%d %H:%M:%S")}
    json.dump(out, open(os.path.join(DOCS, "NX_RESULTS_main.json"), "w"), indent=1)
    print("main written", round(time.time() - t0), "s")


def stage_lockbox(prereg):
    guard = os.path.join(DOCS, "NX_LOCKBOX_OPENED.json")
    if os.path.exists(guard):
        raise SystemExit("REFUSED: the NX lockbox was already opened once (see NX_LOCKBOX_OPENED.json)")
    if not os.path.exists(os.path.join(DOCS, "NX_RESULTS_main.json")):
        raise SystemExit("REFUSED: write the main result first")
    json.dump({"opened": time.strftime("%Y-%m-%d %H:%M:%S"), "prereg": prereg, "window": LOCK_WIN}, open(guard, "w"), indent=1)
    P, F = load(r"D:/sindhu_p13_data", LOCK_COINS, with_funding=False)
    mask = eligible(P)
    defs = {k: v for k, v in build(P, None, mask).items() if k in VARIANTS}
    base = benchmarks(P, LOCK_WIN)
    res = {}
    for name, (T, reb, band) in defs.items():
        df = run(P, T, reb, band, LOCK_WIN)
        res[name] = stats(df)
        res[name]["avg_exposure"] = float(df["exposure"].mean())
    out = {"prereg": prereg, "window": LOCK_WIN, "coins": LOCK_COINS, "variants": res,
           "benchmarks": {k: (stats(v) if isinstance(v, pd.DataFrame) else v) for k, v in base.items()}}
    json.dump(out, open(os.path.join(DOCS, "NX_RESULTS_lockbox.json"), "w"), indent=1)
    print("lockbox written")


def verdicts():
    main = json.load(open(os.path.join(DOCS, "NX_RESULTS_main.json")))
    lock = json.load(open(os.path.join(DOCS, "NX_RESULTS_lockbox.json")))
    bt = main["benchmarks"]["BTC_buy_hold"]
    out = {}
    for n in VARIANTS:
        v, s = main["variants"][n], main["variants"][n]["stats"]
        crit = {
            "1 net>0 and Sharpe>BTC": s.get("total", -1) > 0 and s.get("sharpe", -9) > bt.get("sharpe", 9),
            "2 DSR>=0.95 (N=87)": v["dsr"]["dsr"] >= 0.95,
            "3 PBO<0.5": main["pbo"]["pbo"] < 0.5,
            "4 CPCV>=60% paths positive": v["cpcv"]["share_positive"] >= 0.6,
            "5 >=30 trades (or rebalances)": (v["trips"] >= 30) or (n in ("P3", "P4") and s.get("rebalance_days", 0) >= 30),
            "6 maxDD no worse than BTC": s.get("maxdd", -1) >= bt.get("maxdd", -1),
            "7 gross edge/trip>=0.60% (n/a for continuous P3)": True if n == "P3" else bool(v["gross_edge_per_trip"] is not None and v["gross_edge_per_trip"] >= 0.006),
            "8 Sharpe>95th pct random timing": v["random_timing"]["sharpe_pctile"] >= 95,
            "9 net>0 at 2x costs": v["stats_2x_cost"].get("total", -1) > 0,
            "10 lockbox net>0": lock["variants"][n].get("total", -1) > 0,
        }
        out[n] = {"criteria": crit, "passed": sum(crit.values()), "all_pass": all(crit.values())}
    return main, lock, out


def stage_report():
    main, lock, vd = verdicts()
    json.dump(vd, open(os.path.join(DOCS, "NX_VERDICTS.json"), "w"), indent=1)
    f = lambda x, p=1: "n/a" if x is None else f"{x * 100:.{p}f} %"
    L = ["# NX-1 results (P1-P6) - run exactly as pre-registered", "",
         f"Pre-registration: commit `{main['prereg']['commit'][:10]}`, SHA-256 `{main['prereg']['sha256']}`. Window {main['window'][0]} .. {main['window'][1]}; after fees (0.15 %/side). DSR N = {main['n_trials']}; PBO (CSCV 16 splits, 15 series) = **{main['pbo']['pbo']:.2f}**.",
         "Paper / research only. Backtest numbers are not a promise; nothing here changes MAIN or any official verdict.", "",
         "| variant | total | CAGR | Sharpe | maxDD | trips | gross/trip | DSR | CPCV +paths | random-timing pctile (Sharpe) | 2x-cost total | lockbox total | criteria passed |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in VARIANTS:
        v, s = main["variants"][n], main["variants"][n]["stats"]
        L.append(f"| {n} | {f(s.get('total'))} | {f(s.get('cagr'))} | {s.get('sharpe', 0):.2f} | {f(s.get('maxdd'))} | {v['trips']} | {f(v['gross_edge_per_trip'], 2)} | {v['dsr']['dsr']:.3f} | "
                 f"{f(v['cpcv']['share_positive'], 0)} | {v['random_timing']['sharpe_pctile']:.0f} | {f(v['stats_2x_cost'].get('total'))} | {f(lock['variants'][n].get('total'))} | {vd[n]['passed']}/10 |")
    b = main["benchmarks"]
    L += ["", "Benchmarks (same window, after fees): " + "; ".join(
        [f"BTC buy-and-hold total {f(b['BTC_buy_hold'].get('total'))}, Sharpe {b['BTC_buy_hold'].get('sharpe', 0):.2f}, maxDD {f(b['BTC_buy_hold'].get('maxdd'))}",
         f"BTC/cash 50-50 monthly total {f(b['BTC_cash_50_50_monthly'].get('total'))}, Sharpe {b['BTC_cash_50_50_monthly'].get('sharpe', 0):.2f}, maxDD {f(b['BTC_cash_50_50_monthly'].get('maxdd'))}",
         f"monthly DCA into BTC: {f(b['BTC_monthly_DCA']['total_on_invested'])} on money invested ({b['BTC_monthly_DCA']['months']} months)"]), "",
         "Lockbox (2017-08-17 .. 2019-12-31, 11 coins, opened once): " + "; ".join(f"{n} {f(lock['variants'][n].get('total'))}" for n in VARIANTS) + f"; BTC buy-and-hold {f(lock['benchmarks']['BTC_buy_hold'].get('total'))}.", "",
         "## Criteria (every one must hold)"]
    for n in VARIANTS:
        L.append(f"- **{n}** ({'PASS-CANDIDATE' if vd[n]['all_pass'] else 'no pass'}, {vd[n]['passed']}/10): " + ", ".join(("OK " if ok else "FAIL ") + k for k, ok in vd[n]["criteria"].items()))
    L += ["", "## P1 members (appendix, each counted as a trial)", "| look-back | total | Sharpe | maxDD | trips |", "|---|---|---|---|---|"]
    for Lb in LOOKBACKS:
        v = main["variants"][f"M{Lb}"]
        s = v["stats"]
        L.append(f"| {Lb} | {f(s.get('total'))} | {s.get('sharpe', 0):.2f} | {f(s.get('maxdd'))} | {v['trips']} |")
    L += ["", "## Per calendar year (net, after fees)", "| variant | " + " | ".join(str(y) for y in range(2020, 2027)) + " |", "|---|" + "---|" * 7]
    for n in VARIANTS:
        py = main["variants"][n]["stats"].get("per_year", {})
        L.append(f"| {n} | " + " | ".join(f(py.get(str(y))) for y in range(2020, 2027)) + " |")
    open(os.path.join(DOCS, "NX_RESULTS.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("report written")


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    pr = check_prereg()
    print("prereg ok", pr["commit"][:10], pr["sha256"][:12], flush=True)
    if stage in ("main", "all"):
        stage_main(pr)
    if stage in ("lockbox", "all"):
        stage_lockbox(pr)
    if stage in ("report", "all"):
        stage_report()
