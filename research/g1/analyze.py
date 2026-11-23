"""Grand Phase 1 analysis of the library backtest (trades from research/g1/run_lib.py).

  python -m research.g1.analyze freeze     # writes one frozen record per strategy BEFORE any trade file is read
  python -m research.g1.analyze design     # design period only (2025-11-01 .. 2026-07-31 UTC); lockbox trades are not touched
  python -m research.g1.analyze lockbox    # opens the lockbox (2026-08-01 .. 2026-11-04) ONCE per strategy+config (register), writes results
Rules (R5): costs are the engine cost model (commission 0.10 % + spread + slippage per side, >= 0.14 %/side), entries at the next candle, closed
candles only, UTC. Verdict: PASS needs >=50 lockbox trades AND PF >= 1.2 AND expectancy R > 0 AND >= 90th percentile versus random entry
(same coin, same side, same holding time). <50 trades -> INCONCLUSIVE. Nothing is tuned."""
import glob
import gzip
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
RUN = r"D:\sindhu_g1_run"
os.environ.setdefault("SINDHU_P4_DATA", os.path.join(RUN, "dataroot", "candles", "binance"))
os.environ.setdefault("SINDHU_P4_DAILY", os.path.join(RUN, "dataroot", "daily"))
os.environ.setdefault("SINDHU_P4_CACHE", r"D:\sindhu_g1_cache")
os.environ["SINDHU_STRATEGY_LIBRARY_DIR"] = os.path.join(RUN, "library")
from research.p4 import framework as F  # noqa: E402

OUT = os.path.join(ROOT, "docs", "backtests")
FROZEN = os.path.join(OUT, "frozen")
RESULTS = os.path.join(OUT, "results")
A_MS = F.ms("2025-11-01")
SPLIT_MS = F.ms("2026-08-01")
END_MS = F.ms("2026-11-05")
MIN_TRADES = 50
N_RANDOM = 1000
HOUR = 3_600_000


def ids():
    return [s["id"] for s in json.load(open(r"D:\sindhu_data\experiments\strategies_42.json", encoding="utf-8"))]


def lib_cfg(sid):
    from backtest_engine import strategy_library
    from data_platform import experiments
    cfg = strategy_library.load(sid)
    d = cfg.to_dict()
    return cfg, d, experiments.config_hash(d)


def data_version(coins):
    h = hashlib.sha256()
    for s in sorted(coins):
        m = F.load_frames(s)["meta"]
        h.update(f"{s}|{m['rows_1m']}|{m['first_ms']}|{m['last_ms']}|".encode())
    return h.hexdigest()[:16]


def coins():
    return [c for c in F.coins_available()]


def freeze():
    os.makedirs(FROZEN, exist_ok=True)
    dv = data_version(coins())
    out = {}
    for sid in ids():
        cfg, d, h = lib_cfg(sid)
        rec = {"strategy_id": sid, "name": cfg.name, "config_hash": h, "data_version": dv, "design": "2025-11-01..2026-07-31", "lockbox": "2026-08-01..2026-11-04",
               "costs": "engine cost model: commission 0.10 % + spread + slippage per side", "frozen_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "code_commit": F._git_commit(), "min_lockbox_trades": MIN_TRADES, "random_runs": N_RANDOM}
        p = os.path.join(FROZEN, f"g1_{sid}_{h[:12]}.json")
        if not os.path.exists(p):                            # never overwritten: a frozen record is final
            json.dump(rec, open(p, "w"), indent=1)
        out[sid] = h
    print("frozen", len(out), "strategies, data version", dv)
    return out


# ------------------------------------------------------------------ trades and metrics
def load_trades(sid):
    rows, coins_done, errors = [], [], []
    for p in sorted(glob.glob(os.path.join(RUN, "trades", sid, "*.json.gz"))):
        d = json.load(gzip.open(p, "rt"))
        c = d["costs"]
        side_cost = (c["commission_pct"] + c["spread_pct"] + c["slippage_pct"]) / 100
        coins_done.append(d["symbol"])
        for t in d["trades"]:
            if t.get("entry_time") is None or t.get("exit_time") is None or not t.get("risk_amount"):
                continue
            sgn = 1.0 if t["side"] == "long" else -1.0
            rows.append({"sym": d["symbol"], "e": int(t["entry_time"]), "x": int(t["exit_time"]), "sgn": sgn, "pnl": float(t["pnl"]), "r": float(t["pnl"]) / float(t["risk_amount"]),
                         "ret": sgn * (t["exit_price"] / t["entry_price"] - 1) - 2 * c["commission_pct"] / 100, "cost": side_cost, "reason": t.get("exit_reason")})
    return rows, coins_done


def metrics(tr):
    n = len(tr)
    if n == 0:
        return {"trades": 0, "win_pct": None, "profit_factor": None, "expectancy_r": None, "avg_rr_realised": None, "max_drawdown_r": None, "net_r": 0.0}
    pnl = np.array([t["pnl"] for t in tr])
    r = np.array([t["r"] for t in tr])
    w, lo = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum()
    order = np.argsort([t["x"] for t in tr], kind="stable")
    cum = np.cumsum(r[order])
    dd = float(np.max(np.maximum.accumulate(np.concatenate([[0.0], cum]))[1:] - cum))
    wr, lr = r[r > 0], r[r < 0]
    return {"trades": n, "win_pct": round(100 * float(np.mean(pnl > 0)), 1), "profit_factor": round(float(w / lo), 3) if lo > 0 else None,
            "expectancy_r": round(float(r.mean()), 4), "avg_rr_realised": round(float(wr.mean() / -lr.mean()), 2) if len(wr) and len(lr) else None,
            "max_drawdown_r": round(dd, 1), "net_r": round(float(r.sum()), 1)}


def splits(tr):
    byc, bym = {}, {}
    for t in tr:
        byc.setdefault(t["sym"], []).append(t)
        bym.setdefault(datetime.fromtimestamp(t["e"] / 1000, timezone.utc).strftime("%Y-%m"), []).append(t)
    f = lambda d: {k: {kk: v for kk, v in metrics(x).items() if kk in ("trades", "win_pct", "profit_factor", "net_r")} for k, x in sorted(d.items())}
    return f(byc), f(bym)


_HOURLY = {}


def hourly(sym):
    if sym in _HOURLY:
        return _HOURLY[sym]
    raw = F._raw_1m(sym)
    t = raw["open_time"].to_numpy("int64")
    hs = (t // HOUR) * HOUR
    import pandas as pd
    s = pd.Series(raw["open"].to_numpy(float), index=hs).groupby(level=0).first()
    idx = np.arange(s.index[0], s.index[-1] + HOUR, HOUR)
    s = s.reindex(idx).ffill()
    _HOURLY[sym] = (idx[0], s.to_numpy(float))
    return _HOURLY[sym]


def random_entry(tr, a_ms, b_ms, seed=7):
    """Same coin, same side, same holding time (whole hours, >= 1) and same costs, entry hour uniform in the period. Distribution of the
    MEAN net return per trade over N_RANDOM runs."""
    rng = np.random.default_rng(seed)
    by = {}
    for t in tr:
        by.setdefault(t["sym"], []).append(t)
    tot = np.zeros(N_RANDOM)
    n = 0
    for s, lst in by.items():
        t0, p = hourly(s)
        lo = max(0, int((a_ms - t0) // HOUR))
        hi = min(len(p), int((b_ms - t0) // HOUR))
        if hi - lo < 10:
            continue
        hold = np.array([max(1, int(round((t["x"] - t["e"]) / HOUR))) for t in lst])
        sgn = np.array([t["sgn"] for t in lst])
        cost = np.array([2 * t["cost"] for t in lst])
        st = rng.integers(lo, hi - 1, size=(N_RANDOM, len(lst)))
        en = np.minimum(st + hold[None, :], len(p) - 1)
        ret = sgn[None, :] * (p[en] / p[st] - 1) - cost[None, :]
        tot += np.nansum(ret, axis=1)
        n += len(lst)
    return (tot / n) if n else None


def bench_period(a_ms, b_ms, cs):
    frames = {s: F.load_frames(s) for s in cs}
    bh = F.buy_and_hold(frames, cs, a_ms, b_ms)
    ew = [v["return_pct"] for v in bh.values()]
    return {"btc_buy_and_hold": bh.get("BTCUSDT"), "equal_weight_buy_and_hold": {"coins": len(ew), "mean_return_pct": round(float(np.mean(ew)), 2), "median_return_pct": round(float(np.median(ew)), 2)},
            "regime": F.regime(frames, a_ms, b_ms)}


_BTC = {}


def btc_flags():
    """{day_start_ms: True/False} BTC daily close >= SMA200 (known at that day's close, so applied to entries from the NEXT day on)."""
    if _BTC:
        return _BTC
    d = F.daily_long("BTCUSDT", F.load_frames("BTCUSDT")["1d"])
    c = d["close"].to_numpy(float)
    cs = np.cumsum(np.insert(c, 0, 0.0))
    sma = np.full(len(c), np.nan)
    sma[199:] = (cs[200:] - cs[:-200]) / 200
    days = d.index.to_numpy("int64")
    for i in range(1, len(days)):                   # decision uses the PREVIOUS closed day
        _BTC[int(days[i])] = bool(c[i - 1] >= sma[i - 1]) if not np.isnan(sma[i - 1]) else None
    return _BTC


def by_btc_regime(tr):
    fl = btc_flags()
    g = {"above_sma200": [], "below_sma200": []}
    for t in tr:
        v = fl.get((t["e"] // 86_400_000) * 86_400_000)
        if v is True:
            g["above_sma200"].append(t)
        elif v is False:
            g["below_sma200"].append(t)
    return {k: {kk: vv for kk, vv in metrics(x).items() if kk in ("trades", "win_pct", "profit_factor", "expectancy_r")} for k, x in g.items()}


def period_result(tr, a_ms, b_ms, bench):
    m = metrics(tr)
    pc, pm = splits(tr)
    out = {"period": f"{F.utc(a_ms)}..{F.utc(b_ms)}", "metrics": m, "per_coin": pc, "per_month": pm, "benchmarks": {"btc_buy_and_hold": bench["btc_buy_and_hold"], "equal_weight_buy_and_hold": bench["equal_weight_buy_and_hold"]},
           "regime": bench["regime"]}
    rnd = random_entry(tr, a_ms, b_ms) if tr else None
    if rnd is not None and len(tr):
        mine = float(np.mean([t["ret"] for t in tr]))
        out["benchmarks"]["random_entry_same_side_hold"] = {"runs": N_RANDOM, "mean_net_return_pct_per_trade_random": round(float(rnd.mean()) * 100, 4),
                                                              "strategy_mean_net_return_pct_per_trade": round(mine * 100, 4),
                                                              "strategy_percentile": round(100 * float(np.mean(rnd < mine)), 1)}
    else:
        out["benchmarks"]["random_entry_same_side_hold"] = None
    return out


def verdict(lock, partial):
    m = lock["metrics"]
    if m["trades"] < MIN_TRADES:
        return "INCONCLUSIVE", f"sampling too small: {m['trades']} lockbox trades (minimum {MIN_TRADES})"
    r = lock["benchmarks"]["random_entry_same_side_hold"] or {}
    pct = r.get("strategy_percentile")
    pf = m["profit_factor"] if m["profit_factor"] is not None else float("inf")
    ok = pf >= 1.2 and (m["expectancy_r"] or 0) > 0 and pct is not None and pct >= 90
    why = f"{m['trades']} trades, PF {m['profit_factor']}, expectancy {m['expectancy_r']} R, beats {pct} % of random entries"
    if partial:
        why += " [PARTIAL: not every coin finished]"
    return ("PASS" if ok else "FAIL"), why


def run_stage(stage):
    os.makedirs(RESULTS, exist_ok=True)
    cs = coins()
    bench_d = bench_period(A_MS, SPLIT_MS, cs)
    bench_l = bench_period(SPLIT_MS, END_MS, cs)
    prog = json.load(open(os.path.join(RUN, "progress.json"))) if os.path.exists(os.path.join(RUN, "progress.json")) else {}
    all_res = {}
    for sid in ids():
        cfg, d, h = lib_cfg(sid)
        rows, done = load_trades(sid)
        partial = len(done) < 40                              # 50 coins in the universe, 3 have no data; fewer than 40 files = unfinished
        design_tr = [t for t in rows if t["e"] < SPLIT_MS]
        rec = {"strategy_id": sid, "name": cfg.name, "entry_tf": cfg.timeframes.get("entry"), "config_hash": h, "coins_finished": len(done), "partial": partial, "whole_year_by_btc_regime": by_btc_regime(rows),
               "design": period_result(design_tr, A_MS, SPLIT_MS, bench_d)}
        if stage == "lockbox":
            try:
                F.lockbox_guard("g1:" + sid, h)
            except Exception as e:
                rec["lockbox"] = None
                rec["verdict"], rec["why"] = "NOT RUN", f"lockbox guard: {e}"
                all_res[sid] = rec
                continue
            lock_tr = [t for t in rows if SPLIT_MS <= t["e"] < END_MS]
            rec["lockbox"] = period_result(lock_tr, SPLIT_MS, END_MS, bench_l)
            rec["verdict"], rec["why"] = verdict(rec["lockbox"], partial)
            F.lockbox_log("g1:" + sid, h, 1, {"verdict": rec["verdict"], "trades": rec["lockbox"]["metrics"]["trades"]})
        all_res[sid] = rec
        print(sid, rec["name"][:40], "design", rec["design"]["metrics"]["trades"], rec["design"]["metrics"]["profit_factor"],
              "| lockbox", (rec.get("lockbox") or {}).get("metrics", {}).get("trades"), (rec.get("lockbox") or {}).get("metrics", {}).get("profit_factor"), rec.get("verdict"), flush=True)
        json.dump(rec, open(os.path.join(RESULTS, f"g1_{sid}_{h[:12]}_{stage}.json"), "w"), indent=1)
    json.dump({"stage": stage, "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "progress": prog, "results": all_res}, open(os.path.join(RESULTS, f"g1_all_{stage}.json"), "w"), indent=1)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    F.low_priority()
    if cmd == "freeze":
        freeze()
    elif cmd in ("design", "lockbox"):
        run_stage(cmd)
    else:
        print(__doc__)
