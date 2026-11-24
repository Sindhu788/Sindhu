"""P9 runner for the pre-registration docs/research/PREREG_P9_2026-11-24.md (14 new trials, N = 101). Research only: paper, no orders, MAIN/tracker untouched.

Refuses to run unless the pre-registration hash equals docs/research/PREREG_P9_2026-11-24.sha256 AND the file is committed unchanged.
Reads ONLY the archive folders D:\\sindhu_p12_data (2019-01 .. 2026-10-31) and D:\\sindhu_p13_data (lockbox) and the FRED CSV snapshots in D:\\sindhu_p9_data\\macro.
Never the sealed fresh-window candle table. Re-uses the NX-1 machinery (research/nx/run_nx.py) unchanged.
Stages: main (docs/research/P9_RESULTS_main.json) -> lockbox (once; guard P9_LOCKBOX_OPENED.json) -> report.
Usage (venv with pandas+pyarrow):  python research/p9/run_p9.py main | lockbox | report | all"""
import hashlib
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
from research.nx import run_nx as NX                                 # noqa: E402
from research.p12 import engine as E                                 # noqa: E402

DOCS = os.path.join(ROOT, "docs", "research")
OUT = os.path.join(DOCS, "p9")
PREREG, SHAFILE = os.path.join(DOCS, "PREREG_P9_2026-11-24.md"), os.path.join(DOCS, "PREREG_P9_2026-11-24.sha256")
MACRO_DIR = os.environ.get("P9_MACRO", r"D:\sindhu_p9_data\macro")
MAIN_WIN, LOCK_WIN = NX.MAIN_WIN, NX.LOCK_WIN
N_TRIALS = 101
COSTS = {"c075": 0.00075, "c150": 0.0015, "c300": 0.003}
NEW = ["A1_30", "A1_90", "A1_180", "A1_ENS", "A2", "A3", "B_15", "B_25", "B_35", "B_ENS", "C1", "C2", "D1", "E1"]
NX_COUNTED = ["P1", "P2", "P3", "P4", "P5", "P6"] + [f"M{L}" for L in NX.LOOKBACKS]
RNG_SEED = 12


# ------------------------------------------------------------------ pre-registration guard
def check_prereg(prereg=PREREG, shafile=SHAFILE, repo=ROOT):
    rec = open(shafile, encoding="utf-8").read().split()[0]
    cur = hashlib.sha256(open(prereg, "rb").read().replace(b"\r\n", b"\n")).hexdigest()
    if rec != cur:
        raise SystemExit("REFUSED: pre-registration hash differs from the recorded one")
    rel = os.path.relpath(prereg, repo).replace("\\", "/")
    git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout.strip()
    if not git("log", "-1", "--format=%H", "--", rel):
        raise SystemExit("REFUSED: pre-registration is not committed")
    if git("status", "--porcelain", "--", rel):
        raise SystemExit("REFUSED: pre-registration has uncommitted changes")
    return {"sha256": cur, "commit": git("log", "-1", "--format=%H", "--", rel)}


# ------------------------------------------------------------------ rules
def targets_from_signal(P, sig, mask, gate=None):
    """Portfolio construction of NX P1 applied to a coin signal in [0,1] (identical lines to research.nx.run_nx.p1_targets after the signal)."""
    C = P["close"]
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


def donchian_signal(C):
    return sum(NX.donchian_pos(C, L) for L in NX.LOOKBACKS) / len(NX.LOOKBACKS)


def donchian_trail_pos(C, L, k):
    """Enter when close > highest close of the previous L days; exit when close < (highest close since entry) x (1 - k). Missing close = exit."""
    hh_prev = C.shift(1).rolling(L).max()
    enter = (C > hh_prev).to_numpy()
    X = C.to_numpy()
    n = X.shape[1]
    pos = np.zeros(X.shape, dtype=bool)
    prev = np.zeros(n, dtype=bool)
    peak = np.full(n, np.nan)
    for t in range(X.shape[0]):
        x = X[t]
        peak = np.where(prev, np.fmax(peak, x), np.nan)
        with np.errstate(invalid="ignore"):
            stop = prev & (~np.isfinite(x) | (x < peak * (1.0 - k)))
        keep = prev & ~stop
        new = enter[t] & ~prev
        cur = keep | new
        peak = np.where(new, x, np.where(keep, peak, np.nan))
        pos[t] = cur
        prev = cur
    return pd.DataFrame(pos.astype(float), index=C.index, columns=C.columns)


def trail_signal(C, k):
    return sum(donchian_trail_pos(C, L, k) for L in NX.LOOKBACKS) / len(NX.LOOKBACKS)


def known_series(path, lag_days, idx):
    """FRED CSV -> daily series on idx using only values published by day t (observation date + lag_days)."""
    df = pd.read_csv(path)
    col = df.columns[1]
    s = pd.Series(pd.to_numeric(df[col], errors="coerce").to_numpy(), index=pd.to_datetime(df.iloc[:, 0])).dropna()
    s.index = s.index + pd.Timedelta(days=lag_days)
    full = pd.date_range(min(s.index.min(), idx.min()) - pd.Timedelta(days=400), idx.max(), freq="D")
    return s.reindex(s.index.union(full)).sort_index().ffill().reindex(full)


def macro_gate(kind, idx, folder=MACRO_DIR):
    if kind == "C1":
        d = known_series(os.path.join(folder, "WALCL.csv"), 2, idx)
        days = 91
    else:
        d = known_series(os.path.join(folder, "M2SL.csv"), 45, idx)
        days = 365
    now = d.reindex(idx)
    prev = pd.Series(d.reindex(idx - pd.Timedelta(days=days)).to_numpy(), index=idx)
    return ((now / prev - 1) > 0).fillna(False)


def funding_gate(F, idx):
    if F is None or not len(F.columns):
        return pd.Series(True, index=idx)
    F = F.reindex(idx)
    cnt = F.notna().sum(axis=1)
    m7 = F.mean(axis=1).rolling(7, min_periods=5).mean()
    return ((m7 < 0.0006) | m7.isna() | (cnt < 5)).astype(bool)


def e1_targets(P, mask):
    C = P["close"]
    qv90 = P["quote_volume"].rolling(90, min_periods=90).mean()
    el = mask.reindex(index=C.index, columns=C.columns).fillna(False)
    top5 = qv90.where(el).rank(axis=1, ascending=False) <= 5
    above = (C > C.rolling(100).mean())
    held = top5 & above
    active = held.sum(axis=1) >= 3
    w = held.astype(float).mul(0.2).mul(active.astype(float), axis=0)
    sun = pd.Series(C.index.dayofweek == 6, index=C.index)
    return w.where(sun).ffill().fillna(0.0), sun


def build_new(P, F, mask, macro=True):
    """The 14 counted P9 series -> {name: (targets, rebal Series, band)}. Series that cannot be built are returned in the second dict with a reason."""
    C = P["close"]
    idx = C.index
    daily = pd.Series(True, index=idx)
    btc = C["BTC"]
    out, blocked = {}, {}
    for h in (30, 90, 180):
        out[f"A1_{h}"] = (pd.DataFrame({"BTC": (btc > btc.shift(h)).astype(float)}, index=idx), daily, 0.05)
    out["A1_ENS"] = (pd.DataFrame({"BTC": sum(out[f"A1_{h}"][0]["BTC"] for h in (30, 90, 180)) / 3}, index=idx), daily, 0.05)
    a2 = (btc > btc.rolling(200).mean()).astype(float)
    out["A2"] = (pd.DataFrame({"BTC": a2}, index=idx), daily, 0.05)
    sd = btc.pct_change().rolling(90).std() * np.sqrt(365)
    out["A3"] = (pd.DataFrame({"BTC": a2 * (0.25 / sd).clip(upper=1.0).fillna(0.0)}, index=idx), daily, 0.05)
    sigs = {k: trail_signal(C, k / 100.0) for k in (15, 25, 35)}
    for k, sg in sigs.items():
        out[f"B_{k}"] = (targets_from_signal(P, sg, mask), daily, 0.01)
    out["B_ENS"] = (targets_from_signal(P, sum(sigs.values()) / 3, mask), daily, 0.01)
    p1sig = donchian_signal(C)
    for name in ("C1", "C2"):
        try:
            out[name] = (targets_from_signal(P, p1sig, mask, gate=macro_gate(name, idx)), daily, 0.01) if macro else None
            if out[name] is None:
                del out[name]
                blocked[name] = "macro data not requested"
        except Exception as e:                                  # missing/unreadable file -> BLOCKED, never fabricated
            out.pop(name, None)
            blocked[name] = f"BLOCKED: {type(e).__name__}"
    out["D1"] = (targets_from_signal(P, p1sig, mask, gate=funding_gate(F, idx)), daily, 0.01)
    t, r = e1_targets(P, mask)
    out["E1"] = (t, r, 0.01)
    return out, blocked


# ------------------------------------------------------------------ statistics
def dsr(ret):
    r = ret.dropna().to_numpy()
    return O.dsr_of_returns(r, N_TRIALS, 1.0 / max(len(r) - 1, 1))


def regime_table(ret, btc_close):
    reg = E.regime_of(btc_close).reindex(ret.index)
    rows = {}
    for lab in ("bull", "sideways", "bear"):
        x = ret[reg == lab].dropna()
        rows[lab] = {"days": int(len(x)), "mean_daily": float(x.mean()) if len(x) else None,
                     "sharpe": float(x.mean() / x.std() * np.sqrt(365)) if len(x) > 30 and x.std() > 0 else None}
    return rows


def fast_ret(opens, targets, rebal, start, end, cost_side=E.BASE_COST, band=0.0):
    """Pure-numpy replica of research.p12.engine.simulate (same arithmetic, same order); returns the daily return array. Used only to make the 1,000
    random-timing runs fast (tests/test_p9_runner.py proves it equals the engine to 1e-12)."""
    cols = list(targets.columns)
    idx = opens.index
    T = targets.reindex(idx).fillna(0.0).to_numpy()
    R = rebal.reindex(idx).fillna(False).to_numpy()
    O = opens[cols].astype(float).to_numpy()
    s_i = idx.searchsorted(pd.Timestamp(start))
    e_i = idx.searchsorted(pd.Timestamp(end), side="right") - 1
    w = np.zeros(len(cols))
    eq = 1.0
    out = np.empty(max(e_i - s_i, 0))
    for i in range(s_i, e_i):
        cost = 0.0
        if i - 1 >= 0 and R[i - 1]:
            tgt = np.nan_to_num(T[i - 1])
            if band > 0:
                tgt = np.where((tgt > 0) & (w > 0) & (np.abs(tgt - w) < band), w, tgt)
            cost = float(np.abs(tgt - w).sum()) * cost_side
            w = tgt
        prev = eq
        eq *= (1 - cost)
        px = O[i + 1] / O[i]
        px = np.where(np.isfinite(px) & (w > 0), px, 1.0)
        gross = float((w * (px - 1)).sum())
        eq_new = eq * (1 + gross)
        w = np.where(w > 0, w * px / (1 + gross), 0.0)
        out[i - s_i] = eq_new / prev - 1
        eq = eq_new
    return out


def fast_random_timing(P, T, reb, band, win, real_sharpe, real_total, n=1000, seed=RNG_SEED):
    """Same procedure, seed and statistics as research.nx.run_nx.random_timing (circular shift >= 60 days), with fast_ret instead of engine.simulate."""
    rng = np.random.default_rng(seed)
    idx = T.index
    Tn = T.reindex(idx).fillna(0.0).to_numpy()
    rn = reb.reindex(idx).fillna(False).to_numpy()
    sh, tot = [], []
    for _ in range(n):
        k = int(rng.integers(60, len(idx) - 60))
        Ts = pd.DataFrame(np.roll(Tn, k, axis=0), index=idx, columns=T.columns)
        rs = pd.Series(np.roll(rn, k), index=idx)
        r = fast_ret(P["open"], Ts, rs, win[0], win[1], NX.COST, band)
        sd = r.std(ddof=1)
        sh.append(float(r.mean() / sd * np.sqrt(365)) if sd > 0 else 0.0)
        tot.append(float(np.prod(1 + r) - 1))
    sh, tot = np.array(sh), np.array(tot)
    return {"n": n, "sharpe_pctile": float((sh < real_sharpe).mean() * 100), "total_pctile": float((tot < real_total).mean() * 100),
            "sharpe_p95": float(np.percentile(sh, 95)), "random_sharpe_median": float(np.median(sh))}


def evaluate(P, name, T, reb, band, win, with_random=False):
    res = {}
    for key, c in COSTS.items():
        df = NX.run(P, T, reb, band, win, c)
        if key == "c150":
            base = df
            st = NX.stats(df)
        res[key] = {k: v for k, v in NX.stats(df).items() if k in ("total", "sharpe", "maxdd", "cagr")}
    gross = NX.trips(T, P["open"], win)
    r = {"stats": st, "cost_sensitivity": res, "trips": len(gross), "gross_edge_per_trip": float(np.mean(gross)) if gross else None,
         "avg_exposure": float(base["exposure"].mean()), "dsr": dsr(base["ret"]), "cpcv": NX.cpcv(base["ret"]),
         "regimes": regime_table(base["ret"], P["close"]["BTC"])}
    return r, base


def pbo_over(mat):
    M = pd.DataFrame(mat).dropna(how="any")
    p = O.pbo_cscv(M.to_numpy(), n_splits=16)
    return {k: v for k, v in p.items() if k != "logits"}, int(M.shape[1]), int(M.shape[0])


# ------------------------------------------------------------------ stages
def svg_curves(path, title, series, bench):
    """Dependency-free SVG of log equity curves (series: {name: Series})."""
    W, H, L, B = 900, 380, 60, 30
    allv = pd.concat(list(series.values()) + [bench]).replace(0, np.nan).dropna()
    lo, hi = np.log(max(allv.min(), 1e-3)), np.log(allv.max())
    idx = bench.index
    x = lambda i: L + (W - L - 10) * i / max(len(idx) - 1, 1)
    y = lambda v: 10 + (H - 10 - B) * (1 - (np.log(max(v, 1e-3)) - lo) / (hi - lo or 1))
    cols = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e", "#8c564b", "#17becf", "#bcbd22"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="11"><rect width="{W}" height="{H}" fill="#fff"/>',
           f'<text x="{L}" y="12" font-weight="bold">{title}</text>']
    for g in np.linspace(lo, hi, 5):
        out.append(f'<line x1="{L}" x2="{W - 10}" y1="{y(np.exp(g)):.1f}" y2="{y(np.exp(g)):.1f}" stroke="#ddd"/><text x="4" y="{y(np.exp(g)) + 4:.1f}">{np.exp(g):.2f}x</text>')
    def line(s, col, w, dash=""):
        s = s.reindex(idx).ffill()
        pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(s.to_numpy()) if np.isfinite(v))
        return f'<polyline fill="none" stroke="{col}" stroke-width="{w}" {dash} points="{pts}"/>'
    out.append(line(bench, "#000", 2, 'stroke-dasharray="5,3"'))
    out.append(f'<text x="{L + 8}" y="{H - 8}" fill="#000">black dashed = BTC buy-and-hold</text>')
    for i, (n, s) in enumerate(series.items()):
        out.append(line(s, cols[i % len(cols)], 1.4))
        out.append(f'<text x="{L + 260 + 90 * i}" y="{H - 8}" fill="{cols[i % len(cols)]}">{n}</text>')
    out.append(f'<text x="{L}" y="{H - 18}" fill="#555">{idx[0].date()} .. {idx[-1].date()}, after costs (0.15 % per side), log scale</text></svg>')
    open(path, "w", encoding="utf-8").write("\n".join(out))


def stage_main(prereg):
    t0 = time.time()
    P, F = NX.load(r"D:/sindhu_p12_data", NX.MAIN_COINS)
    mask = NX.eligible(P)
    new, blocked = build_new(P, F, mask)
    assert set(new) | set(blocked) == set(NEW), (set(new), set(blocked))
    nxdefs = NX.build(P, F, mask)
    print("built", len(new), "new +", len(nxdefs), "NX series", round(time.time() - t0), "s", flush=True)
    base = NX.benchmarks(P, MAIN_WIN)
    bm = {k: (NX.stats(v) if isinstance(v, pd.DataFrame) else v) for k, v in base.items()}
    bt = base["BTC_buy_hold"]
    btc_total = float(bm["BTC_buy_hold"]["total"])
    res, mat, eq = {}, {}, {}
    for name, (T, reb, band) in new.items():
        r, df = evaluate(P, name, T, reb, band, MAIN_WIN)
        r["btc_denominated_total"] = (1 + r["stats"].get("total", -1)) / (1 + btc_total) - 1
        res[name] = r
        mat[name] = df["ret"]
        eq[name] = df["equity"]
        print("done", name, round(r["stats"].get("sharpe", 0), 2), round(r["stats"].get("total", 0), 2), round(time.time() - t0), "s", flush=True)
    nxcheck = {}
    old = json.load(open(os.path.join(DOCS, "NX_RESULTS_main.json")))["variants"]
    for name in NX_COUNTED:
        T, reb, band = nxdefs[name]
        df = NX.run(P, T, reb, band, MAIN_WIN)
        mat[name] = df["ret"]
        eq[name] = df["equity"]
        s = NX.stats(df)
        nxcheck[name] = {"total_now": s.get("total"), "total_nx": old[name]["stats"].get("total"),
                         "same": bool(abs(s.get("total", 0) - old[name]["stats"].get("total", 1)) < 1e-9)}
    # random timing for every new candidate (same maths and seed as NX; processes in parallel only for speed)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=min(5, os.cpu_count() or 2)) as ex:
        futs = {n: ex.submit(fast_random_timing, P, *new[n], MAIN_WIN, res[n]["stats"]["sharpe"], res[n]["stats"]["total"]) for n in new}
        for n in new:
            res[n]["random_timing"] = futs[n].result()
            print("random", n, round(res[n]["random_timing"]["sharpe_pctile"]), round(time.time() - t0), "s", flush=True)
    pbo, n_series, n_rows = pbo_over(mat)
    os.makedirs(OUT, exist_ok=True)
    eqdf = pd.DataFrame(eq)
    eqdf.index.name = "date"
    eqdf.round(6).to_csv(os.path.join(OUT, "equity_curves.csv"))
    bte = bt["equity"]
    groups = {"A_btc_trend": ["A1_30", "A1_90", "A1_180", "A1_ENS", "A2", "A3"], "B_hold_longer": ["B_15", "B_25", "B_35", "B_ENS", "P1"],
              "C_D_E_filters": ["C1", "C2", "D1", "E1", "P1", "P2"], "NX_baselines": ["P1", "P2", "P3", "P4", "P5", "P6"]}
    for g, names in groups.items():
        svg_curves(os.path.join(OUT, f"equity_{g}.svg"), g.replace("_", " "), {n: eq[n] for n in names if n in eq}, bte)
    macro_hash = {}
    for f in ("WALCL.csv", "M2SL.csv"):
        pth = os.path.join(MACRO_DIR, f)
        if os.path.exists(pth):
            macro_hash[f] = hashlib.sha256(open(pth, "rb").read()).hexdigest()
    out = {"prereg": prereg, "window": MAIN_WIN, "n_trials": N_TRIALS, "benchmarks": bm, "variants": res, "blocked": blocked,
           "pbo": pbo, "pbo_series": n_series, "pbo_rows": n_rows, "nx_reproduction": nxcheck, "macro_sha256": macro_hash,
           "universe_eligible_avg": float(mask.sum(axis=1).loc[MAIN_WIN[0]:MAIN_WIN[1]].mean()), "created": time.strftime("%Y-%m-%d %H:%M:%S")}
    json.dump(out, open(os.path.join(DOCS, "P9_RESULTS_main.json"), "w"), indent=1)
    print("main written", round(time.time() - t0), "s")


def stage_lockbox(prereg):
    guard = os.path.join(DOCS, "P9_LOCKBOX_OPENED.json")
    if os.path.exists(guard):
        raise SystemExit("REFUSED: the P9 lockbox was already opened once (see P9_LOCKBOX_OPENED.json)")
    if not os.path.exists(os.path.join(DOCS, "P9_RESULTS_main.json")):
        raise SystemExit("REFUSED: write the main result first")
    json.dump({"opened": time.strftime("%Y-%m-%d %H:%M:%S"), "prereg": prereg, "window": LOCK_WIN}, open(guard, "w"), indent=1)
    P, _ = NX.load(r"D:/sindhu_p13_data", NX.LOCK_COINS, with_funding=False)
    mask = NX.eligible(P)
    new, blocked = build_new(P, None, mask)
    res = {}
    for name, (T, reb, band) in new.items():
        if name == "D1":
            res[name] = {"unverified": "no funding history before 2019-12"}
            continue
        df = NX.run(P, T, reb, band, LOCK_WIN)
        res[name] = NX.stats(df)
        res[name]["avg_exposure"] = float(df["exposure"].mean())
    base = NX.benchmarks(P, LOCK_WIN)
    out = {"prereg": prereg, "window": LOCK_WIN, "coins": NX.LOCK_COINS, "variants": res, "blocked": blocked,
           "benchmarks": {k: (NX.stats(v) if isinstance(v, pd.DataFrame) else v) for k, v in base.items()}}
    json.dump(out, open(os.path.join(DOCS, "P9_RESULTS_lockbox.json"), "w"), indent=1)
    print("lockbox written")


def verdicts():
    main = json.load(open(os.path.join(DOCS, "P9_RESULTS_main.json")))
    lock = json.load(open(os.path.join(DOCS, "P9_RESULTS_lockbox.json")))
    bt = main["benchmarks"]["BTC_buy_hold"]
    out = {}
    for n in NEW:
        if n in main["blocked"]:
            out[n] = {"label": "BLOCKED", "reason": main["blocked"][n], "criteria": {}, "passed": 0}
            continue
        v, s = main["variants"][n], main["variants"][n]["stats"]
        lk = lock["variants"].get(n, {})
        crit = {
            "1 net>0 and Sharpe>BTC": s.get("total", -1) > 0 and s.get("sharpe", -9) > bt.get("sharpe", 9),
            f"2 DSR>=0.95 (N={N_TRIALS})": v["dsr"]["dsr"] >= 0.95,
            "3 PBO<0.5": main["pbo"]["pbo"] < 0.5,
            "4 CPCV>=60% paths positive": v["cpcv"]["share_positive"] >= 0.6,
            "5 >=30 round trips": v["trips"] >= 30,
            "6 maxDD no worse than BTC": s.get("maxdd", -1) >= bt.get("maxdd", -1),
            "7 gross edge/trip>=0.60% (2x cost)": bool(v["gross_edge_per_trip"] is not None and v["gross_edge_per_trip"] >= 0.006),
            "8 Sharpe>95th pct random timing": v["random_timing"]["sharpe_pctile"] >= 95,
            "9 net>0 at 0.30%/side": v["cost_sensitivity"]["c300"].get("total", -1) > 0,
            "10 lockbox net>0": ("total" in lk) and lk["total"] > 0,
        }
        passed = sum(crit.values())
        label = "PASS-ALL-10" if all(crit.values()) else "FAIL"
        out[n] = {"label": label, "criteria": crit, "passed": passed, "failed": [k for k, ok in crit.items() if not ok],
                  "too_few_trades": v["trips"] < 30, "lockbox_unverified": "unverified" in lk}
    return main, lock, out


def stage_report():
    main, lock, vd = verdicts()
    json.dump(vd, open(os.path.join(DOCS, "P9_VERDICTS.json"), "w"), indent=1)
    f = lambda x, p=1: "n/a" if x is None else f"{x * 100:.{p}f} %"
    b = main["benchmarks"]
    L = ["# P9-1 results (14 new trials) - run exactly as pre-registered", "",
         f"Pre-registration: commit `{main['prereg']['commit'][:10]}`, SHA-256 `{main['prereg']['sha256']}`. Window {main['window'][0]} .. {main['window'][1]}; after fees (0.15 %/side). DSR N = {main['n_trials']}; "
         f"PBO (CSCV 16 splits, {main['pbo_series']} series) = **{main['pbo']['pbo']:.2f}**. Paper / research only; backtests are not a promise; nothing here changes MAIN or any official verdict.", "",
         "| candidate | verdict | total | CAGR | Sharpe | maxDD | trips | gross/trip | DSR | CPCV +paths | random pctile | 0.075% | 0.30% | BTC-denominated | lockbox | checks |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in NEW:
        if vd[n]["label"] == "BLOCKED":
            L.append(f"| {n} | BLOCKED | | | | | | | | | | | | | | {vd[n]['reason']} |")
            continue
        v, s = main["variants"][n], main["variants"][n]["stats"]
        lk = lock["variants"].get(n, {})
        L.append(f"| {n} | {vd[n]['label']}{' (too few trades)' if vd[n]['too_few_trades'] else ''} | {f(s.get('total'))} | {f(s.get('cagr'))} | {s.get('sharpe', 0):.2f} | {f(s.get('maxdd'))} | {v['trips']} | "
                 f"{f(v['gross_edge_per_trip'], 2)} | {v['dsr']['dsr']:.3f} | {f(v['cpcv']['share_positive'], 0)} | {v['random_timing']['sharpe_pctile']:.0f} | "
                 f"{f(v['cost_sensitivity']['c075'].get('total'))} | {f(v['cost_sensitivity']['c300'].get('total'))} | {f(v['btc_denominated_total'])} | "
                 f"{'UNVERIFIED' if 'unverified' in lk else f(lk.get('total'))} | {vd[n]['passed']}/10 |")
    L += ["", f"Benchmarks (same window, after fees): BTC buy-and-hold total {f(b['BTC_buy_hold'].get('total'))}, Sharpe {b['BTC_buy_hold'].get('sharpe', 0):.2f}, maxDD {f(b['BTC_buy_hold'].get('maxdd'))}; "
          f"BTC/cash 50-50 monthly total {f(b['BTC_cash_50_50_monthly'].get('total'))}, Sharpe {b['BTC_cash_50_50_monthly'].get('sharpe', 0):.2f}; monthly DCA into BTC {f(b['BTC_monthly_DCA']['total_on_invested'])} on money invested.",
          f"Lockbox benchmark BTC buy-and-hold: {f(lock['benchmarks']['BTC_buy_hold'].get('total'))}. NX baselines P1..P6 and M5..M360 reproduced exactly: "
          f"{sum(1 for v in main['nx_reproduction'].values() if v['same'])}/{len(main['nx_reproduction'])}.", "", "## Failed checks per candidate"]
    for n in NEW:
        d = vd[n]
        L.append(f"- **{n}** {d['label']}" + (f": {d['reason']}" if d["label"] == "BLOCKED" else f" ({d['passed']}/10), failed: " + ("; ".join(d["failed"]) or "none")))
    L += ["", "## Per calendar year (net, after fees)", "| candidate | " + " | ".join(str(y) for y in range(2020, 2027)) + " |", "|---|" + "---|" * 7]
    for n in NEW:
        if n in main["variants"]:
            py = main["variants"][n]["stats"].get("per_year", {})
            L.append(f"| {n} | " + " | ".join(f(py.get(str(y))) for y in range(2020, 2027)) + " |")
    L += ["", "## Regime breakdown (daily Sharpe by BTC regime: bull > +5 % over SMA200, bear < -5 %)", "| candidate | bull | sideways | bear |", "|---|---|---|---|"]
    for n in NEW:
        if n in main["variants"]:
            r = main["variants"][n]["regimes"]
            L.append(f"| {n} | " + " | ".join("n/a" if r[k]["sharpe"] is None else f"{r[k]['sharpe']:.2f}" for k in ("bull", "sideways", "bear")) + " |")
    L += ["", "Equity curves: `docs/research/p9/equity_*.svg`, data `docs/research/p9/equity_curves.csv`.", "",
          f"Macro snapshots (SHA-256): {json.dumps(main['macro_sha256'])}"]
    open(os.path.join(DOCS, "P9_RESULTS.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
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
