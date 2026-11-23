"""SINDHU School exams (research venv, local laptop only; never on Render). One exam unit = one concept at one timeframe, pooled over the coins.

  python -m school.exam freeze            # writes docs/backtests/frozen/school_<unit>_<hash>.json BEFORE any result is looked at
  python -m school.exam prep [--workers 2] [--cap-min 120]   # detects concepts + simulates every signal on the whole year (resumable, nice'd)
  python -m school.exam design            # design period (2025-11-01 .. 2026-07-31) results
  python -m school.exam lockbox           # LOCKBOX (2026-08-01 .. 2026-11-04): opened ONCE per frozen unit hash (register), max 2 attempts
  python -m school.exam mistakes          # mistake tags + suggested rules from the DESIGN period only

Rules: closed candles, UTC, next-candle entry, 0.15 % per side, net RR >= 2.0 after costs else WAIT, stop first, concept parameters frozen by hash.
Answers: Long / Short when the concept fires and net RR passes; WAIT when it fires but net RR fails (correct if the trade would have lost net).
Verdict: < 50 taken exam trades = INCONCLUSIVE; PASS = PF >= 1.2 AND expectancy > 0 AND average R above the 95th percentile of K random entries with the same
coin, side, stop distance and target multiple. A LICENCE is granted per market condition (uptrend / downtrend / sideways) only by a LOCKBOX pass with the same test.
"""
import glob
import hashlib
import json
import os
import pickle
import sys
import time
from datetime import datetime, timezone

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
RUN = r"D:\sindhu_school_run"
os.environ.setdefault("SINDHU_P4_DATA", r"D:\sindhu_g1_run\dataroot\candles\binance")
os.environ.setdefault("SINDHU_P4_DAILY", r"D:\sindhu_g1_run\dataroot\daily")
os.environ.setdefault("SINDHU_P4_CACHE", os.path.join(RUN, "p4cache"))
from research.p4 import framework as F  # noqa: E402
from school import concepts as K, signals as S  # noqa: E402

OUT = os.path.join(ROOT, "docs", "school")
FROZEN = os.path.join(ROOT, "docs", "backtests", "frozen")
TFS = {"1h": 3_600_000, "4h": 14_400_000}
A_MS, SPLIT_MS, END_MS = F.ms("2025-11-01"), F.ms("2026-08-01"), F.ms("2026-11-05")
DAY = 86_400_000
MIN_TRADES, K_RANDOM, PCT_NEED = 50, 400, 95.0
COND = {1: "uptrend", -1: "downtrend", 0: "sideways"}
CACHE = os.path.join(RUN, "cache")
ITEMS = os.path.join(RUN, "items")


def units():
    """6 concept classes x 2 timeframes, plus the LAB-only experiment 'combo' (a trade is taken only when another concept agreed within 3 candles)."""
    return [f"{c}@{tf}" for c in list(K.CLASS_ORDER) + ["combo"] for tf in TFS]


def combo_items(items, window=3):
    """The later signal of two DIFFERENT concepts agreeing on side and coin within `window` candles; trade = the later signal's own trade."""
    out, by = [], {}
    for x in items:
        if x["u"] != "combo":
            by.setdefault((x["coin"], x["side"]), []).append(x)
    for lst in by.values():
        lst.sort(key=lambda x: (x["i"], x["u"]))
        for k, x in enumerate(lst):
            if x["gated"]:
                continue
            if any(y["u"] != x["u"] and 0 < x["i"] - y["i"] <= window for y in lst[max(0, k - 40):k]):
                out.append(dict(x, u="combo"))
    seen, uniq = set(), []
    for x in out:
        key = (x["coin"], x["e"], x["side"])
        if key not in seen:
            seen.add(key)
            uniq.append(x)
    return uniq


# ------------------------------------------------------------------ data
def coins():
    return sorted(c for c in os.listdir(F.DATA_ROOT) if glob.glob(f"{F.DATA_ROOT}/{c}/1m/*.parquet"))


def frame(sym, tf):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f"{sym}_{tf}.npz")
    if os.path.exists(p):
        z = np.load(p)
        return {k: z[k] for k in z.files}
    raw = F._raw_1m(sym)
    f = F._resample(raw, TFS[tf])
    f = f[f.index < END_MS]
    d = {"t": f.index.to_numpy("int64"), "o": f["open"].to_numpy(float), "h": f["high"].to_numpy(float), "l": f["low"].to_numpy(float), "c": f["close"].to_numpy(float),
         "v": f["volume"].to_numpy(float)}
    np.savez(p, **d)
    return d


def candles(sym, tf):
    d = frame(sym, tf)
    return K.make_candles(d["t"], d["o"], d["h"], d["l"], d["c"], d["v"], TFS[tf])


def btc_master_by_day():
    d = frame("BTCUSDT", "1h")
    day = (d["t"] // DAY) * DAY
    uniq, first = np.unique(day, return_index=True)
    last = np.append(first[1:], len(day)) - 1
    close = d["c"][last]
    flag = K.btc_master(close)
    return dict(zip(uniq.tolist(), flag.tolist()))


def data_version():
    h = hashlib.sha256()
    for c in coins():
        for f in sorted(glob.glob(f"{F.DATA_ROOT}/{c}/1m/*.parquet")):
            h.update(f"{c}/{os.path.basename(f)}:{os.path.getsize(f)}".encode())
    return h.hexdigest()[:16]


# ------------------------------------------------------------------ freeze
def unit_record(unit, cfg, ch, dv):
    concept, tf = unit.split("@")
    rec = {"unit": unit, "concept": concept, "tf": tf, "concept_config_hash": ch, "trade_rules": cfg["trade"], "concept_params": cfg.get(concept) if concept != "combo" else {"window_candles": 3, "rule": "later signal of two different concepts agreeing on side and coin"},
           "common": {"atr_n": cfg["atr_n"], "pivot_n": cfg["pivot_n"]}, "coins": coins(), "design": "2025-11-01 .. 2026-07-31 UTC (decisions)", "lockbox": "2026-08-01 .. 2026-11-04 UTC",
           "data_version": dv, "random_runs": K_RANDOM, "pass_rule": f">= {MIN_TRADES} taken trades, PF >= 1.2, expectancy R > 0, average R above the {PCT_NEED:.0f}th percentile of random entries"}
    rec["unit_hash"] = hashlib.sha256(json.dumps(rec, sort_keys=True, default=str).encode()).hexdigest()[:16]
    return rec


def freeze():
    cfg = K.load_config()
    ch, dv = K.config_hash(cfg), data_version()
    os.makedirs(FROZEN, exist_ok=True)
    for u in units():
        rec = unit_record(u, cfg, ch, dv)
        p = os.path.join(FROZEN, f"school_{u.replace('@', '_')}_{rec['unit_hash'][:12]}.json")
        if not os.path.exists(p):
            rec["frozen_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            json.dump(rec, open(p, "w", encoding="utf-8"), indent=1)
        print(u, rec["unit_hash"])
    print("concept config hash", ch, "data version", dv)


def frozen_hash(unit):
    cfg = K.load_config()
    rec = unit_record(unit, cfg, K.config_hash(cfg), data_version())
    ok = glob.glob(os.path.join(FROZEN, f"school_{unit.replace('@', '_')}_{rec['unit_hash'][:12]}.json"))
    if not ok:
        raise SystemExit(f"unit {unit} is not frozen (config or data changed since freeze): run `freeze` first and accept the new hash")
    return rec["unit_hash"]


# ------------------------------------------------------------------ prep: signals + simulated trades on the whole year
def prep_one(args):
    sym, tf = args
    out = os.path.join(ITEMS, tf, sym + ".pkl")
    if os.path.exists(out):
        return sym, tf, "cached", 0
    cfg = K.load_config()
    c = candles(sym, tf)
    if len(c["c"]) < 400:
        return sym, tf, "too_short", 0
    rs = K.regime_series(c, cfg)
    anns = K.detect_all(c, cfg, classes=["sr", "sweep", "ob", "fvg", "candle"])   # the regime class works through its own pullback rule (signals.py), not through its segments
    sigs = S.make_signals(c, cfg, anns, rs)
    at = rs["atr"]
    t = c["t"]
    master = MASTER
    items = []
    for sg in sigs:
        ev = S.evaluate(c, sg, cfg["trade"], force=True)
        if "entry" not in ev or ev.get("open"):
            continue
        i = sg["idx"]
        dec_t = int(t[i]) + TFS[tf]
        if not (A_MS <= dec_t < END_MS):
            continue
        en = ev["entry"]
        items.append({"u": sg["concept"], "coin": sym, "a": sg["ann_id"], "i": i, "e": int(ev["entry_idx"]), "t": dec_t, "side": sg["side"], "gated": bool(ev.get("gated")), "r": ev["r"],
                      "reason": ev["reason"], "stop_pct": abs(en - sg["stop"]) / en, "net_rr": ev.get("net_rr"), "exit_t": int(t[ev["exit_idx"]]) + TFS[tf], "bars": ev["bars"],
                      "st": int(rs["state"][i]), "ab200": int(rs["above200"][i]), "vol": int(rs["vol"][i]), "atrp": float(at[i] / c["c"][i] * 100),
                      "rng_atr": float((c["h"][i] - c["l"][i]) / at[i]), "stop_atr": float(abs(en - sg["stop"]) / at[i]), "hr": int((dec_t // 3_600_000) % 24),
                      "btc": int(master.get(((dec_t // DAY) * DAY) - DAY, 0)), "name": sg["name"]})
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        pickle.dump(items, f)
    return sym, tf, "ok", len(items)


MASTER = {}


def _init():
    global MASTER
    F.low_priority()
    MASTER = btc_master_by_day()


def prep(workers=2, cap_min=120):
    import multiprocessing as mp
    t0 = time.time()
    jobs = [(c, tf) for c in coins() for tf in TFS]
    done, n_items, partial = 0, 0, False
    os.makedirs(ITEMS, exist_ok=True)
    with mp.Pool(workers, initializer=_init) as pool:
        for sym, tf, status, n in pool.imap_unordered(prep_one, jobs):
            done += 1
            n_items += n
            print(f"[{done}/{len(jobs)}] {sym} {tf} {status} {n} items ({(time.time() - t0) / 60:.1f} min)", flush=True)
            json.dump({"done": done, "total": len(jobs), "elapsed_min": round((time.time() - t0) / 60, 1)}, open(os.path.join(RUN, "progress.json"), "w"))
            if (time.time() - t0) / 60 > cap_min:
                print("TIME CAP reached: PARTIAL", flush=True)
                partial = True
                pool.terminate()
                break
    json.dump({"done": done, "total": len(jobs), "partial": partial}, open(os.path.join(RUN, "prep_done.json"), "w"))


# ------------------------------------------------------------------ analysis
def load_items(tf):
    out = []
    for p in sorted(glob.glob(os.path.join(ITEMS, tf, "*.pkl"))):
        out.extend(pickle.load(open(p, "rb")))
    return out


def metrics(rs):
    """rs: list of R values in exit order."""
    n = len(rs)
    if n == 0:
        return {"trades": 0, "win_pct": None, "profit_factor": None, "expectancy_r": None, "avg_rr_realised": None, "max_drawdown_r": None, "net_r": 0.0}
    r = np.asarray(rs, float)
    w, lo = r[r > 0].sum(), -r[r < 0].sum()
    cum = np.cumsum(r)
    dd = float(np.max(np.maximum.accumulate(np.concatenate([[0.0], cum]))[1:] - cum))
    wr, lr = r[r > 0], r[r < 0]
    return {"trades": n, "win_pct": round(100 * float(np.mean(r > 0)), 1), "profit_factor": round(float(w / lo), 3) if lo > 0 else None, "expectancy_r": round(float(r.mean()), 4),
            "avg_rr_realised": round(float(wr.mean() / -lr.mean()), 2) if len(wr) and len(lr) else None, "max_drawdown_r": round(dd, 1), "net_r": round(float(r.sum()), 1)}


def sim_random(d, e, side, sp, rr, hold, sc):
    """Vectorised R of random entries: e entry indices, side, sp stop distance as a fraction of the entry, same target multiple/costs. Stop first."""
    n = len(d["c"])
    e = np.asarray(e)
    idx = np.minimum(e[:, None] + np.arange(hold)[None, :], n - 1)
    H, L = d["h"][idx], d["l"][idx]
    en = d["o"][e]
    long_ = side == "long"
    stop = en * (1 - sp) if long_ else en * (1 + sp)
    tgt = en + rr * (en - stop) if long_ else en - rr * (stop - en)
    hs = (L <= stop[:, None]) if long_ else (H >= stop[:, None])
    ht = (H >= tgt[:, None]) if long_ else (L <= tgt[:, None])
    fs, ft = hs.argmax(1), ht.argmax(1)
    has_s, has_t = hs.any(1), ht.any(1)
    stop_first = has_s & (~has_t | (fs <= ft))
    tgt_first = has_t & ~stop_first
    last = d["c"][idx[:, -1]]
    px = np.where(stop_first, stop, np.where(tgt_first, tgt, last))
    if long_:
        fill, risk = en * (1 + sc), en * (1 + sc) - stop * (1 - sc)
        pnl = px * (1 - sc) - fill
    else:
        fill, risk = en * (1 - sc), stop * (1 + sc) - en * (1 - sc)
        pnl = fill - px * (1 + sc)
    return pnl / risk


_CD = {}


def cdata(sym, tf):
    k = (sym, tf)
    if k not in _CD:
        _CD[k] = frame(sym, tf)
    return _CD[k]


def random_matrix(taken, tf, a_ms, b_ms, rng, kk=K_RANDOM):
    """-> R matrix [len(taken), kk]: for every taken trade kk random alternative entries (same coin, side, stop %, target multiple) inside the period."""
    cfg = K.load_config()["trade"]
    M = np.zeros((len(taken), kk), dtype=np.float32)
    byc = {}
    for j, it in enumerate(taken):
        byc.setdefault(it["coin"], []).append(j)
    for coin, js in byc.items():
        d = cdata(coin, tf)
        i0, i1 = int(np.searchsorted(d["t"], a_ms)), int(np.searchsorted(d["t"], b_ms)) - cfg["max_hold"] - 2
        if i1 <= i0 + 5:
            M[js, :] = np.nan
            continue
        for j in js:
            e = rng.integers(i0, i1, kk)
            M[j] = sim_random(d, e, taken[j]["side"], taken[j]["stop_pct"], cfg["rr"], cfg["max_hold"], cfg["side_cost"])
    return M


def percentile(mean_r, col_means):
    col = col_means[~np.isnan(col_means)]
    return round(100.0 * float(np.mean(col < mean_r)), 1) if len(col) else None


def judge(m, pct):
    if m["trades"] < MIN_TRADES:
        return "INCONCLUSIVE", f"only {m['trades']} taken exam trades (minimum {MIN_TRADES})"
    pf = m["profit_factor"] if m["profit_factor"] is not None else float("inf")
    ok = pf >= 1.2 and (m["expectancy_r"] or 0) > 0 and pct is not None and pct >= PCT_NEED
    return ("PASS" if ok else "FAIL"), f"{m['trades']} trades, PF {m['profit_factor']}, expectancy {m['expectancy_r']} R, better than {pct} % of random entries (need {PCT_NEED:.0f} %)"


def stage_unit(unit, items, a_ms, b_ms, stage):
    concept, tf = unit.split("@")
    pool = combo_items(items) if concept == "combo" else items
    its = [x for x in pool if x["u"] == concept and a_ms <= x["t"] < b_ms]
    taken = sorted([x for x in its if not x["gated"]], key=lambda x: x["exit_t"])
    waits = [x for x in its if x["gated"]]
    rng = np.random.default_rng(int(hashlib.sha256((unit + stage).encode()).hexdigest()[:8], 16))
    M = random_matrix(taken, tf, a_ms, b_ms, rng) if taken else np.zeros((0, K_RANDOM), np.float32)
    m = metrics([x["r"] for x in taken])
    colm = np.nanmean(M, axis=0) if len(taken) else np.array([])
    pct = percentile(m["expectancy_r"], colm) if m["trades"] else None
    verdict, why = judge(m, pct)
    cond = {}
    licence = {}
    for k, name in COND.items():
        idx = [j for j, x in enumerate(taken) if x["st"] == k]
        mc = metrics([taken[j]["r"] for j in idx])
        pc = percentile(mc["expectancy_r"], np.nanmean(M[idx], axis=0)) if idx and mc["trades"] else None
        vc, wc = judge(mc, pc)
        wc_n = [x for x in waits if x["st"] == k]
        cond[name] = dict(mc, random_percentile=pc, verdict=vc, why=wc, waits=len(wc_n), waits_correct_pct=round(100 * float(np.mean([x["r"] <= 0 for x in wc_n])), 1) if wc_n else None)
        if stage == "lockbox" and vc == "PASS":
            licence[name] = {"trades": mc["trades"], "profit_factor": mc["profit_factor"], "random_percentile": pc}
    wins_ok = sum(1 for x in taken if x["r"] > 0)
    wait_ok = sum(1 for x in waits if x["r"] <= 0)
    total = len(taken) + len(waits)
    sample = sorted(taken + waits, key=lambda x: x["t"])
    step = max(1, len(sample) // 300)
    items_out = [{"coin": x["coin"], "t": datetime.fromtimestamp(x["t"] / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M"), "side": x["side"], "answer": "wait" if x["gated"] else x["side"],
                  "correct": (x["r"] <= 0) if x["gated"] else (x["r"] > 0), "r": round(x["r"], 3), "cond": COND[x["st"]], "why": (f"net RR {x['net_rr']} < 2.0" if x["gated"] else x["reason"])}
                 for x in sample[::step]][:300]
    coinsn = len({x["coin"] for x in its})
    return {"metrics": m, "random": {"runs": K_RANDOM, "percentile": pct, "random_mean_r_p50": round(float(np.nanpercentile(colm, 50)), 4) if len(colm) else None,
                                     "random_mean_r_p95": round(float(np.nanpercentile(colm, 95)), 4) if len(colm) else None},
            "conditions": cond, "waits": {"n": len(waits), "correct_pct": round(100 * wait_ok / len(waits), 1) if waits else None},
            "answers": {"total": total, "correct": wins_ok + wait_ok, "accuracy_pct": round(100 * (wins_ok + wait_ok) / total, 1) if total else None},
            "verdict": verdict, "why": why, "licence": licence, "items": items_out, "coins_with_signals": coinsn}


def benchmarks(a_ms, b_ms):
    sc = K.load_config()["trade"]["side_cost"]
    rets = []
    for c in coins():
        d = frame(c, "4h")
        i0, i1 = int(np.searchsorted(d["t"], a_ms)), int(np.searchsorted(d["t"], b_ms)) - 1
        if i1 - i0 < 10:
            continue
        rets.append(d["c"][i1] * (1 - sc) / (d["o"][i0] * (1 + sc)) - 1)
    b = {"buy_and_hold_avg_pct": round(100 * float(np.mean(rets)), 2) if rets else None, "buy_and_hold_median_pct": round(100 * float(np.median(rets)), 2) if rets else None, "coins": len(rets)}
    try:
        b["btc_regime"] = F.regime({"BTCUSDT": F.load_frames("BTCUSDT")}, a_ms, b_ms)
    except Exception as e:
        b["btc_regime"] = {"error": type(e).__name__}
    return b


def run_stage(stage):
    os.makedirs(OUT, exist_ok=True)
    a_ms, b_ms = (A_MS, SPLIT_MS) if stage == "design" else (SPLIT_MS, END_MS)
    done = json.load(open(os.path.join(RUN, "prep_done.json"))) if os.path.exists(os.path.join(RUN, "prep_done.json")) else {}
    partial = bool(done.get("partial"))
    bench = benchmarks(a_ms, b_ms)
    allitems = {tf: load_items(tf) for tf in TFS}
    summary = []
    for u in units():
        concept, tf = u.split("@")
        uh = frozen_hash(u)
        attempt = 1
        if stage == "lockbox":
            attempt = F.lockbox_guard("school:" + u, uh)             # PermissionError when already opened / attempts used
        res = stage_unit(u, allitems[tf], a_ms, b_ms, stage)
        rec = {"id": f"{u.replace('@', '_')}_{uh[:12]}_{stage}", "unit": u, "concept": concept, "tf": tf, "stage": stage, "attempt": attempt, "unit_hash": uh,
               "period": f"{datetime.fromtimestamp(a_ms / 1000, timezone.utc):%Y-%m-%d} .. {datetime.fromtimestamp((b_ms - 1) / 1000, timezone.utc):%Y-%m-%d} UTC", "partial": partial,
               "benchmarks": bench, "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), **res}
        if stage == "lockbox":
            rec["opened_at"] = rec["created_at"]
            F.lockbox_log("school:" + u, uh, attempt, {"verdict": rec["verdict"], "trades": res["metrics"]["trades"], "profit_factor": res["metrics"]["profit_factor"]})
        json.dump(rec, open(os.path.join(OUT, f"exam_{rec['id']}.json"), "w"), indent=1)
        m = res["metrics"]
        print(f"{u:12s} {stage} trades {m['trades']:5d} win {m['win_pct']} PF {m['profit_factor']} exp {m['expectancy_r']} pct {res['random']['percentile']} -> {res['verdict']}", flush=True)
        summary.append({k: rec[k] for k in ("unit", "stage", "verdict", "why")} | {"trades": m["trades"], "profit_factor": m["profit_factor"], "expectancy_r": m["expectancy_r"],
                                                                                   "percentile": res["random"]["percentile"], "licence": list(res["licence"])})
    json.dump({"stage": stage, "partial": partial, "units": summary, "benchmarks": bench}, open(os.path.join(OUT, f"summary_{stage}.json"), "w"), indent=1)


# ------------------------------------------------------------------ mistakes (design period only)
TAGS = {
    "counter_trend": ("Trade trend ke khilaf (long in downtrend / short in uptrend)", lambda x: (x["side"] == "long" and x["st"] == -1) or (x["side"] == "short" and x["st"] == 1)),
    "no_regime_support": ("Sideways market mein trade, trend ka support nahi", lambda x: x["st"] == 0),
    "btc_against": ("BTC 200-din average ke khilaf (long jab BTC neeche)", lambda x: x["side"] == "long" and x["btc"] == -1),
    "stop_too_tight": ("Stop 1 ATR se chhota", lambda x: x["stop_atr"] < 1.0),
    "chased_candle": ("Bahut bade signal candle ke baad entry (range > 2 ATR)", lambda x: x["rng_atr"] > 2.0),
    "low_liquidity_hour": ("Raat ke kam-liquidity ghante (22:00 to 04:00 UTC)", lambda x: x["hr"] >= 22 or x["hr"] < 4),
    "high_volatility": ("Bahut high volatility mein entry", lambda x: x["vol"] == 1),
}


def mistakes():
    os.makedirs(OUT, exist_ok=True)
    week = datetime.now(timezone.utc).strftime("%Y-W%W")
    allitems = {tf: load_items(tf) for tf in TFS}
    for u in units():
        concept, tf = u.split("@")
        pool = combo_items(allitems[tf]) if concept == "combo" else allitems[tf]
        its = [x for x in pool if x["u"] == concept and A_MS <= x["t"] < SPLIT_MS and not x["gated"]]
        if len(its) < 20:
            continue
        losers = [x for x in its if x["r"] <= 0]
        base = metrics([x["r"] for x in sorted(its, key=lambda x: x["exit_t"])])
        rows = []
        for tag, (label, fn) in TAGS.items():
            hit = [x for x in losers if fn(x)]
            if not hit:
                continue
            keep = [x for x in sorted(its, key=lambda x: x["exit_t"]) if not fn(x)]
            share_all = sum(1 for x in its if fn(x)) / len(its)
            rows.append({"tag": tag, "label": label, "losing_trades": len(hit), "share_of_losers_pct": round(100 * len(hit) / len(losers), 1), "share_of_all_pct": round(100 * share_all, 1),
                         "suggested_rule": "Skip: " + label, "what_if_design": metrics([x["r"] for x in keep]), "applied": False,
                         "note": "Suggestion only. Test it on the What-If page; applying needs the owner's approval, nothing is applied automatically."})
        rows.sort(key=lambda r: -r["losing_trades"])
        json.dump({"unit": u, "week": week, "period": "design only", "baseline": base, "losers": len(losers), "top3": rows[:3], "all": rows}, open(os.path.join(OUT, f"mistakes_{u.replace('@', '_')}.json"), "w"), indent=1)
        print(u, [r["tag"] for r in rows[:3]])


if __name__ == "__main__":
    F.low_priority()
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    args = {a.split("=")[0]: a.split("=")[1] for a in sys.argv[2:] if "=" in a}
    if cmd == "freeze":
        freeze()
    elif cmd == "prep":
        prep(int(args.get("--workers", 2)), float(args.get("--cap-min", 120)))
    elif cmd in ("design", "lockbox"):
        run_stage(cmd)
    elif cmd == "mistakes":
        mistakes()
    else:
        print(__doc__)
