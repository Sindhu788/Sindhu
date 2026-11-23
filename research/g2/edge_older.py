"""GRAND2 Part D (Prompt 9): edge research on OLDER unseen data. PAPER ONLY. LAB-only models: MAIN stays long-only.

Pre-registered (frozen BEFORE any test, see docs/research/EDGE_PREREGISTRATION.json + hash):
  E1  4h downtrend pullback SHORT            (EMA50 < EMA200, close < EMA50, bar high touches EMA21 then closes below it)
  E2  4h regime switching, both directions   (uptrend: pullback long; downtrend: pullback short; otherwise flat)
  E3  daily trend long                       (close breaks the previous 55-day high while above the 100-day average; exit below the 20-day low or 3 ATR stop)
Design period = the existing year (2025-11-01..2026-11-04, local 1m copy resampled to 4h): context only, nothing is tuned.
Lockbox = OLDER data 2023-11-01..2025-10-31 (D1 download), opened ONCE per frozen config (max 2 attempts, logged).
Costs: 0.10 %/side fee + 0.05 %/side slippage; shorts also pay funding 0.01 % per 8 h (conservative) and fill at the worse of stop and gap open.
Benchmarks: random entries (same side, same stop/target rule, K=100) and equal-weight buy-and-hold. Verdict needs >= 50 trades, PF >= 1.2,
expectancy > 0 and average R above the 95th percentile of random. Results are split by BTC regime (bull / bear / sideways).
Usage: python -m research.g2.edge_older --freeze | --run [--workers N]
"""
import argparse
import glob
import hashlib
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OLD = r"D:\sindhu_older_data\candles"
NEW = r"D:\sindhu_g1_run\dataroot\candles\binance"
OUT = os.path.join(ROOT, "docs", "research")
PREREG = os.path.join(OUT, "EDGE_PREREGISTRATION.json")
REGISTER = os.path.join(OUT, "EDGE_LOCKBOX_REGISTER.json")
H4 = 4 * 3600_000
CONFIG = {
    "version": 1, "fee_pct": 0.10, "slip_pct": 0.05, "funding_pct_per_8h_short": 0.01, "min_net_rr": 2.0, "target_r": 2.5, "stop_atr": 1.5,
    "max_hold_bars_4h": 24, "random_k": 100, "random_seed": 20261118, "min_trades": 50, "min_pf": 1.2, "pct_bar": 95,
    "ideas": {
        "E1": {"tf": "4h", "side": "short", "rule": "ema50<ema200 & close<ema50 & high>=ema21 & close<ema21, entry next open"},
        "E2": {"tf": "4h", "side": "both", "rule": "uptrend (ema50>ema200 & close>ema50): low<=ema21 & close>ema21 long; downtrend: E1 short; else flat"},
        "E3": {"tf": "1d", "side": "long", "rule": "close>prev 55d high & close>sma100; exit close<prev 20d low or 3*ATR14 initial stop; no time stop"},
    },
    "regime": "BTC 1d: bull = 90d return > +15% and close > sma200; bear = 90d return < -15% and close < sma200; else sideways (at entry date)",
    "periods": {"design": ["2025-11-01", "2026-11-04"], "lockbox": ["2023-11-01", "2025-10-31"]},
    "fee_levels_pct": [0.04, 0.075, 0.10],
}


def chash():
    return hashlib.sha256(json.dumps(CONFIG, sort_keys=True).encode()).hexdigest()[:16]


# ------------------------------------------------------------------ data
def _ms(d):
    return int(pd.Timestamp(d, tz="UTC").timestamp() * 1000)


def load_old(sym):
    f = os.path.join(OLD, sym, "4h.parquet")
    if not os.path.exists(f):
        return None
    t = pd.read_parquet(f)
    return t.rename(columns={"open_time_ms": "t"}).astype({"t": "int64"}).reset_index(drop=True)


def load_new(sym):
    fs = sorted(glob.glob(os.path.join(NEW, sym, "1m", "*.parquet")))
    if not fs:
        return None
    m = pd.concat([pd.read_parquet(f) for f in fs])
    tcol = next(c for c in m.columns if c in ("open_time_ms", "t", "ts", "open_time", "timestamp"))
    m = m.rename(columns={tcol: "t"})
    m["t"] = m["t"].astype("int64")
    if m["t"].max() > 1e14:
        m["t"] //= 1000
    m["b"] = (m["t"] // H4) * H4
    g = m.groupby("b")
    r = pd.DataFrame({"t": g["b"].first(), "open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last(), "volume": g["volume"].sum()})
    cnt = g.size()
    return r[cnt.values >= 200].reset_index(drop=True)      # complete 4h bars only (closed candles)


def daily_from4h(d):
    b = (d["t"] // 86_400_000) * 86_400_000
    g = d.groupby(b)
    r = pd.DataFrame({"t": g["t"].first() // 86_400_000 * 86_400_000, "open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last()})
    return r[g.size().values == 6].reset_index(drop=True)


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def atr(h, l, c, n=14):
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    return pd.Series(tr).ewm(alpha=1 / n, adjust=False).mean().to_numpy()


# ------------------------------------------------------------------ regime
def btc_regime_fn(btc4h):
    d = daily_from4h(btc4h)
    c = d["close"].to_numpy()
    s200 = pd.Series(c).rolling(200, min_periods=100).mean().to_numpy()
    ret = np.r_[np.full(90, np.nan), c[90:] / c[:-90] - 1]
    lab = np.where((ret > 0.15) & (c > s200), "bull", np.where((ret < -0.15) & (c < s200), "bear", "sideways"))
    tt = d["t"].to_numpy()

    def f(t_ms):
        i = np.searchsorted(tt, t_ms, side="right") - 2        # last CLOSED day before t
        return lab[i] if i >= 0 else "sideways"
    return f


# ------------------------------------------------------------------ simulation (one coin)
def _cost(fee_pct, slip_pct):
    return 2 * (fee_pct + slip_pct) / 100.0


def sim_trade(side, o, h, l, c, i, stop_dist, bars_max, target_r, fee, slip, funding, entry_i):
    """Entry at open[entry_i]. stop/target as distances from entry. Stop checked first inside a bar (conservative); a gap through the stop fills at the open."""
    e = o[entry_i]
    sgn = 1 if side == "long" else -1
    stop = e - sgn * stop_dist
    tgt = e + sgn * stop_dist * target_r
    risk_pct = stop_dist / e
    last = min(len(o) - 1, entry_i + bars_max - 1)
    exit_p, k, why = c[last], last, "time"
    for k in range(entry_i, last + 1):
        if sgn == 1:
            if o[k] <= stop and k > entry_i: exit_p, why = o[k], "gap_stop"; break
            if l[k] <= stop: exit_p, why = stop, "stop"; break
            if h[k] >= tgt: exit_p, why = tgt, "target"; break
        else:
            if o[k] >= stop and k > entry_i: exit_p, why = o[k], "gap_stop"; break
            if h[k] >= stop: exit_p, why = stop, "stop"; break
            if l[k] <= tgt: exit_p, why = tgt, "target"; break
    else:
        k = last
    gross = sgn * (exit_p - e) / e
    fund = (funding / 100.0) * ((k - entry_i + 1) * 0.5) if side == "short" else 0.0      # 4h bar = half of an 8h funding period
    net = gross - _cost(fee, slip) - fund
    return {"r": net / (risk_pct + _cost(fee, slip)) if risk_pct > 0 else 0.0, "bars": k - entry_i + 1, "why": why, "k": k}


def signals_4h(d, idea):
    o, h, l, c = (d[x].to_numpy() for x in ("open", "high", "low", "close"))
    e21, e50, e200 = ema(c, 21), ema(c, 50), ema(c, 200)
    a = atr(h, l, c)
    up = (e50 > e200) & (c > e50)
    dn = (e50 < e200) & (c < e50)
    short = dn & (h >= e21) & (c < e21)
    long_ = up & (l <= e21) & (c > e21)
    out = []
    for i in range(210, len(c) - 1):
        if idea == "E1" and short[i]: out.append((i, "short"))
        elif idea == "E2":
            if short[i]: out.append((i, "short"))
            elif long_[i]: out.append((i, "long"))
    return out, o, h, l, c, a


def run_4h(d, idea, fee, slip, funding, t0, t1, regime, rng=None, random_n=None):
    sigs, o, h, l, c, a = signals_4h(d, idea)
    t = d["t"].to_numpy()
    trades, busy = [], -1
    if rng is not None:                           # random entries: same sides/stop rule, positions at random bars in the window
        idx = np.where((t >= t0) & (t < t1))[0]
        idx = idx[(idx > 210) & (idx < len(c) - 2)]
        if len(idx) == 0 or not random_n:
            return []
        pick = np.sort(rng.choice(idx, size=min(random_n, len(idx)), replace=False))
        sides = [s for _, s in sigs] or ["short"]
        sigs = [(int(i), sides[rng.integers(len(sides))]) for i in pick]
    for i, side in sigs:
        if not (t0 <= t[i] < t1) or i <= busy:
            continue
        sd = CONFIG["stop_atr"] * a[i]
        net_rr = (CONFIG["target_r"] * sd / o[i + 1] - _cost(fee, slip)) / (sd / o[i + 1] + _cost(fee, slip))
        if net_rr < CONFIG["min_net_rr"]:
            continue
        r = sim_trade(side, o, h, l, c, i, sd, CONFIG["max_hold_bars_4h"], CONFIG["target_r"], fee, slip, funding, i + 1)
        busy = i + r["k"]
        trades.append({"t": int(t[i + 1]), "side": side, "r": r["r"], "why": r["why"], "regime": regime(int(t[i + 1]))})
    return trades


def run_e3(d4, fee, slip, t0, t1, regime, rng=None, random_n=None):
    d = daily_from4h(d4)
    if len(d) < 220:
        return []
    o, h, l, c = (d[x].to_numpy() for x in ("open", "high", "low", "close"))
    t = d["t"].to_numpy()
    a = atr(h, l, c)
    hh = pd.Series(h).rolling(55).max().shift(1).to_numpy()
    ll = pd.Series(l).rolling(20).min().shift(1).to_numpy()
    s100 = pd.Series(c).rolling(100).mean().to_numpy()
    entries = [i for i in range(110, len(c) - 2) if c[i] > hh[i] and c[i] > s100[i]]
    if rng is not None:
        idx = np.where((t >= t0) & (t < t1))[0]
        idx = idx[(idx > 110) & (idx < len(c) - 2)]
        if len(idx) == 0 or not random_n:
            return []
        entries = [int(i) for i in np.sort(rng.choice(idx, size=min(random_n, len(idx)), replace=False))]
    trades, busy = [], -1
    cost = _cost(fee, slip)
    for i in entries:
        if not (t0 <= t[i] < t1) or i <= busy:
            continue
        e = o[i + 1]
        sd = 3 * a[i]
        stop = e - sd
        j, exit_p = i + 1, c[-1]
        for j in range(i + 1, len(c)):
            if o[j] <= stop and j > i + 1: exit_p = o[j]; break
            if l[j] <= stop: exit_p = stop; break
            if c[j] < ll[j]: exit_p = c[j]; break
        else:
            j = len(c) - 1
            exit_p = c[j]
        risk = sd / e
        net = (exit_p - e) / e - cost
        trades.append({"t": int(t[i + 1]), "side": "long", "r": net / (risk + cost), "why": "exit", "regime": regime(int(t[i + 1]))})
        busy = j
    return trades


# ------------------------------------------------------------------ metrics
def metrics(tr):
    r = np.array([x["r"] for x in tr], dtype=float)
    n = len(r)
    if n == 0:
        return {"trades": 0, "pf": None, "exp_r": None, "win_pct": None}
    w, ls = r[r > 0].sum(), -r[r <= 0].sum()
    return {"trades": n, "pf": round(float(w / ls), 3) if ls > 0 else None, "exp_r": round(float(r.mean()), 4), "win_pct": round(100 * float((r > 0).mean()), 1)}


def by_regime(tr):
    return {k: metrics([x for x in tr if x["regime"] == k]) for k in ("bull", "bear", "sideways")}


def one_coin(args):
    sym, idea, period, fee, kbench = args
    d = load_old(sym) if period == "lockbox" else load_new(sym)
    if d is None or len(d) < 400:
        return sym, None
    btc = load_old("BTCUSDT") if period == "lockbox" else load_new("BTCUSDT")
    reg = btc_regime_fn(btc)
    t0, t1 = (_ms(x) for x in CONFIG["periods"][period])
    t1 += 86_400_000
    slip, fund = CONFIG["slip_pct"], CONFIG["funding_pct_per_8h_short"]
    if idea == "E3":
        real = run_e3(d, fee, slip, t0, t1, reg)
    else:
        real = run_4h(d, idea, fee, slip, fund, t0, t1, reg)
    rand = []
    if kbench:
        rng = np.random.default_rng(CONFIG["random_seed"] + abs(hash(sym)) % 1000)
        n = max(len(real), 1)
        for _ in range(CONFIG["random_k"]):
            rt = run_e3(d, fee, slip, t0, t1, reg, rng, n) if idea == "E3" else run_4h(d, idea, fee, slip, fund, t0, t1, reg, rng, n)
            rand.append([x["r"] for x in rt])
    w = d[(d["t"] >= t0) & (d["t"] < t1)]
    bh = float(w["close"].iloc[-1] / w["open"].iloc[0] - 1) if len(w) > 10 else None
    return sym, {"trades": real, "random": rand, "bh": bh, "less_history": bool(len(w) < 0.8 * (t1 - t0) / H4), "coin_bars": int(len(w))}


def evaluate(idea, period, workers, fee=None, kbench=True):
    from multiprocessing import Pool
    fee = CONFIG["fee_pct"] if fee is None else fee
    coins = sorted(os.path.basename(p) for p in glob.glob(os.path.join(OLD, "*")))
    if period == "design":
        coins = [c for c in coins if os.path.isdir(os.path.join(NEW, c))]
    with Pool(workers, initializer=_lowprio) as pool:
        res = dict(pool.map(one_coin, [(c, idea, period, fee, kbench) for c in coins]))
    ok = {k: v for k, v in res.items() if v}
    trades = [x for v in ok.values() for x in v["trades"]]
    m = metrics(trades)
    out = {"idea": idea, "period": period, "fee_pct": fee, "coins": len(ok), "less_history_coins": sorted(k for k, v in ok.items() if v["less_history"]),
           "overall": m, "by_regime": by_regime(trades), "buy_and_hold_equal_weight_pct": round(100 * float(np.mean([v["bh"] for v in ok.values() if v["bh"] is not None])), 1)}
    if kbench:
        kk = CONFIG["random_k"]
        means = []
        for k in range(kk):
            rr = [r for v in ok.values() if len(v["random"]) > k for r in v["random"][k]]
            if rr:
                means.append(float(np.mean(rr)))
        p95 = float(np.percentile(means, CONFIG["pct_bar"])) if means else None
        out["random"] = {"mean_exp_r": round(float(np.mean(means)), 4) if means else None, "p95_exp_r": round(p95, 4) if p95 is not None else None}
        out["beats_random_pct"] = round(100 * float(np.mean([m["exp_r"] is not None and m["exp_r"] > x for x in means])), 1) if means else None
        ok_v = m["trades"] >= CONFIG["min_trades"] and (m["pf"] or 0) >= CONFIG["min_pf"] and (m["exp_r"] or 0) > 0 and p95 is not None and m["exp_r"] > p95
        out["verdict"] = "INCONCLUSIVE" if m["trades"] < CONFIG["min_trades"] else ("PASS" if ok_v else "FAIL")
        rv = {}
        for reg in ("bull", "bear", "sideways"):
            sub = by_regime(trades)[reg]
            rmeans = []
            for k in range(kk):
                rr = [r for c_, v in ok.items() if len(v["random"]) > k for r in v["random"][k]]
                if rr: rmeans.append(float(np.mean(rr)))
            rp95 = float(np.percentile(rmeans, 95)) if rmeans else None
            rv[reg] = "INCONCLUSIVE" if sub["trades"] < CONFIG["min_trades"] else ("PASS" if (sub["pf"] or 0) >= CONFIG["min_pf"] and (sub["exp_r"] or 0) > 0 and rp95 is not None and sub["exp_r"] > rp95 else "FAIL")
        out["regime_verdict_note"] = "regime verdicts use the overall random p95 bar as an approximation; treat PASS here as a candidate only"
        out["regime_verdict"] = rv
    return out


def _lowprio():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
    except Exception:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.freeze:
        json.dump({"config_hash": chash(), "frozen_at_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "config": CONFIG}, open(PREREG, "w", encoding="utf-8"), indent=1)
        print("frozen", chash())
        return
    if a.run:
        pre = json.load(open(PREREG, encoding="utf-8"))
        if pre["config_hash"] != chash():
            print("CONFIG CHANGED AFTER FREEZE: refusing (a changed config is a new pre-registration)"); sys.exit(3)
        reg = json.load(open(REGISTER, encoding="utf-8")) if os.path.exists(REGISTER) else []
        results = []
        for idea in CONFIG["ideas"]:
            attempts = [x for x in reg if x["idea"] == idea and x["config_hash"] == chash()]
            if len(attempts) >= 2:
                print(idea, "lockbox already opened twice: refusing"); continue
            t0 = time.time()
            design = evaluate(idea, "design", a.workers, kbench=False)
            lock = evaluate(idea, "lockbox", a.workers)
            fees = {str(f): evaluate(idea, "lockbox", a.workers, fee=f, kbench=False)["overall"] for f in CONFIG["fee_levels_pct"]}
            res = {"idea": idea, "config_hash": chash(), "design": design, "lockbox": lock, "lockbox_by_fee_level": fees, "minutes": round((time.time() - t0) / 60, 1)}
            json.dump(res, open(os.path.join(OUT, f"edge_{idea}.json"), "w", encoding="utf-8"), indent=1)
            reg.append({"idea": idea, "config_hash": chash(), "opened_at_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "attempt": len(attempts) + 1, "verdict": lock["verdict"]})
            json.dump(reg, open(REGISTER, "w", encoding="utf-8"), indent=1)
            print(idea, lock["verdict"], lock["overall"], flush=True)
            results.append(res)
        json.dump({"config_hash": chash(), "ideas": {r["idea"]: {"verdict": r["lockbox"]["verdict"], "overall": r["lockbox"]["overall"], "by_regime": r["lockbox"]["by_regime"],
                   "regime_verdict": r["lockbox"].get("regime_verdict"), "random": r["lockbox"].get("random"), "bh_pct": r["lockbox"]["buy_and_hold_equal_weight_pct"]} for r in results}},
                  open(os.path.join(OUT, "edge_summary.json"), "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
