"""Prompt 4 Part C: the permanent FRESH-DATA backtest framework. PAPER ONLY. Every strategy or concept must pass through `run()` before
it can leave shadow mode (docs/BACKTEST_RULES.md).

Enforced in code, not by convention:
  * FREEZE first: `freeze(config)` writes docs/backtests/frozen/<id>_<hash>.json (config hash + data version + code commit + time).
    `run()` refuses to start unless that file exists, matches, and the raw data has not changed since (same data version).
  * DESIGN / LOCKBOX split of the local 1m history: first ~9 months design, last ~3 months lockbox. The lockbox is opened ONCE per
    (strategy, config hash); a second opening of the same hash is refused; a changed hash is a NEW attempt, logged, maximum 2 attempts.
    Every opening is appended to docs/backtests/LOCKBOX_REGISTER.json.
  * Closed candles only (1m -> 4h / 1d, partial bars dropped), entry at the NEXT candle open, UTC everywhere,
    fee 0.10 % + slippage 0.05 % per side, net RR after costs (levels from research.p3.rules).
  * Benchmarks every run: random entry with the same stop/target distances, BTC buy-and-hold, equal-weight buy-and-hold of the tested coins.
  * Market regime of each period (BTC up / down / sideways, BTC vs its 200-day average) is stated next to every result.
Reads D:/sindhu_data READ-ONLY (pandas.read_parquet); writes only under the repo docs/backtests and its own cache folder."""
import glob
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

import numpy as np

from research.p3 import rules as R

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, "docs", "backtests")
FROZEN_DIR = os.path.join(DOCS, "frozen")
RESULT_DIR = os.path.join(DOCS, "results")
REGISTER = os.path.join(DOCS, "LOCKBOX_REGISTER.json")
DATA_ROOT = os.environ.get("SINDHU_P4_DATA", "D:/sindhu_data/candles/binance")
DAILY_ROOT = os.environ.get("SINDHU_P4_DAILY", "D:/sindhu_data/daily")
CACHE = os.environ.get("SINDHU_P4_CACHE", "D:/sindhu_p4_cache")
H4_MS, DAY_MS, MIN_MS = 14_400_000, 86_400_000, 60_000


def _bt_cfg(key, default):
    try:
        from paper_trading import config_v4
        return int(config_v4.get(key))
    except Exception:
        return default


MAX_ATTEMPTS = 2          # fallback; the live value is config bt_lockbox_max_attempts (stricter-only, max 2)
FEE, SLIP = 0.001, 0.0005
assert abs(R.SIDE_COST - (FEE + SLIP)) < 1e-12, "cost model must be 0.10 % fee + 0.05 % slippage per side"

STRATEGY_KINDS = {}      # kind -> signals(o, h, l, c, v, params) -> [(signal bar, reference low, ATR)]


def register_kind(kind, fn):
    STRATEGY_KINDS[kind] = fn


register_kind("ST-PB4H", lambda o, h, l, c, v, p: R.pb_signals(o, h, l, c, **p))
register_kind("ST-BR4H", lambda o, h, l, c, v, p: R.br_signals(o, h, l, c, v, **p))


def ms(day):
    return int(datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)


def utc(ms_):
    return datetime.fromtimestamp(ms_ / 1000, timezone.utc).strftime("%Y-%m-%d")


def low_priority():
    """Be nice to the parallel data job on this laptop (R2): below-normal CPU priority."""
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
    except Exception:
        pass


# ------------------------------------------------------------------ data
def coins_available():
    return sorted(os.listdir(DATA_ROOT))


def _raw_1m(sym):
    import pandas as pd
    fs = sorted(glob.glob(f"{DATA_ROOT}/{sym}/1m/*.parquet")) + sorted(glob.glob(f"{DATA_ROOT}/{sym}/1m_daily/*.parquet"))
    df = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    df = df.drop_duplicates("open_time").sort_values("open_time")
    return df


def _resample(df, bar_ms):
    """Closed, complete bars only: a bar needs every 1m minute and its end must be <= the last minute we hold + 1 m."""
    import pandas as pd
    t = df["open_time"].to_numpy("int64")
    start = (t // bar_ms) * bar_ms
    g = df.assign(bar=start).groupby("bar", sort=True)
    out = g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum"), n=("open", "size"))
    need = bar_ms // MIN_MS
    out = out[out["n"] == need].drop(columns="n")
    out = out[out.index + bar_ms <= int(t[-1]) + MIN_MS]
    out.index.name = "t_ms"
    return out


def load_frames(sym):
    """{'4h': df, '1d': df, 'meta': {...}} (index = bar open time, epoch ms UTC). Cached under CACHE (own folder)."""
    import pandas as pd
    os.makedirs(CACHE, exist_ok=True)
    meta_p = os.path.join(CACHE, f"{sym}.meta.json")
    fs = sorted(glob.glob(f"{DATA_ROOT}/{sym}/1m/*.parquet")) + sorted(glob.glob(f"{DATA_ROOT}/{sym}/1m_daily/*.parquet"))
    sig = [[os.path.basename(f), os.path.getsize(f)] for f in fs]
    if os.path.exists(meta_p):
        m = json.load(open(meta_p))
        if m.get("sig") == sig:
            return {"4h": pd.read_parquet(os.path.join(CACHE, f"{sym}_4h.parquet")), "1d": pd.read_parquet(os.path.join(CACHE, f"{sym}_1d.parquet")), "meta": m}
    raw = _raw_1m(sym)
    f4, f1 = _resample(raw, H4_MS), _resample(raw, DAY_MS)
    m = {"sig": sig, "rows_1m": int(len(raw)), "first_ms": int(raw["open_time"].iloc[0]), "last_ms": int(raw["open_time"].iloc[-1])}
    f4.to_parquet(os.path.join(CACHE, f"{sym}_4h.parquet"))
    f1.to_parquet(os.path.join(CACHE, f"{sym}_1d.parquet"))
    json.dump(m, open(meta_p, "w"))
    return {"4h": f4, "1d": f1, "meta": m}


def daily_long(sym, fallback):
    """Daily closes with long history for indicator warm-up: Binance daily file if present (read-only), else the resampled 1m daily.
    Only days that are CLOSED relative to the 1m data end are kept."""
    import pandas as pd
    p = f"{DAILY_ROOT}/{sym}_1d.parquet"
    if not os.path.exists(p):
        return fallback
    d = pd.read_parquet(p)
    d = d.drop_duplicates("open_time").sort_values("open_time").set_index("open_time")[["open", "high", "low", "close", "volume"]]
    last_closed = int(fallback.index[-1]) if len(fallback) else None
    if last_closed is not None:
        d = d[d.index <= last_closed]
    d.index.name = "t_ms"
    return d


def data_version(frames):
    h = hashlib.sha256()
    for s in sorted(frames):
        m = frames[s]["meta"]
        h.update(f"{s}|{m['rows_1m']}|{m['first_ms']}|{m['last_ms']}|".encode())
    return h.hexdigest()[:16]


# ------------------------------------------------------------------ config / freeze
def default_config(strategy_id, kind, grid, coins, name=""):
    return {"strategy_id": strategy_id, "name": name or strategy_id, "kind": kind, "grid": grid, "coins": sorted(coins),
            "selection_rule": "best design profit factor among grid points with >= 30 design trades; ties -> grid order; none -> grid[0]",
            "gates": "daily bias (close > EMA50 and EMA20 > EMA50 on the last CLOSED daily candle) and BTC close >= SMA200 (1d)",
            "design": ["2025-11-03", "2026-08-01"], "lockbox": ["2026-08-01", "2026-11-05"], "purge_bars": R.TIME_STOP_BARS,
            "costs": {"fee_per_side": FEE, "slippage_per_side": SLIP}, "random_seeds": 300, "random_seed_base": 20261117,
            "min_lockbox_trades": 50, "pass_rule": "lockbox trades >= 50 AND profit factor >= 1.2 AND expectancy R > 0 AND beats random entry (>= 90th percentile of expectancy R)"}


def config_hash(cfg):
    return hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:16]


def _git_commit():
    try:
        return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return "unknown"


def frozen_path(cfg):
    return os.path.join(FROZEN_DIR, f"{cfg['strategy_id']}_{config_hash(cfg)}.json")


def freeze(cfg, frames=None):
    """Write the frozen record BEFORE any run. Idempotent for an identical config + data version."""
    frames = frames or {s: load_frames(s) for s in cfg["coins"]}
    if cfg["kind"] not in STRATEGY_KINDS:
        raise ValueError(f"unknown strategy kind {cfg['kind']}")
    os.makedirs(FROZEN_DIR, exist_ok=True)
    p = frozen_path(cfg)
    if os.path.exists(p):
        return p, json.load(open(p))
    rec = {"strategy_id": cfg["strategy_id"], "config_hash": config_hash(cfg), "config": cfg, "data_version": data_version(frames),
           "frozen_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "code_commit": _git_commit()}
    json.dump(rec, open(p, "w", encoding="utf-8"), indent=1)
    return p, rec


def _check_frozen(cfg, frames):
    p = frozen_path(cfg)
    if not os.path.exists(p):
        raise PermissionError("config is not frozen: call freeze(config) before run() (rules must be fixed before the test)")
    rec = json.load(open(p))
    if rec["config_hash"] != config_hash(cfg) or rec["config"] != cfg:
        raise PermissionError("frozen record does not match this config")
    if rec["data_version"] != data_version(frames):
        raise PermissionError("the underlying data changed since the freeze: freeze again (new hash is not needed, but the freeze record must match)")
    return rec


# ------------------------------------------------------------------ lockbox register
def _load_register():
    return json.load(open(REGISTER)) if os.path.exists(REGISTER) else []


def lockbox_guard(strategy_id, chash):
    """Raise PermissionError when the lockbox may not be opened; return the attempt number (1 or 2) otherwise."""
    reg = [r for r in _load_register() if r["strategy_id"] == strategy_id]
    if any(r["config_hash"] == chash for r in reg):
        raise PermissionError(f"lockbox for {strategy_id} with config {chash} was already opened (once per frozen config)")
    mx = min(MAX_ATTEMPTS, _bt_cfg("bt_lockbox_max_attempts", MAX_ATTEMPTS))
    if len(reg) >= mx:
        raise PermissionError(f"lockbox for {strategy_id} already used {len(reg)} attempts (maximum {mx})")
    return len(reg) + 1


def lockbox_log(strategy_id, chash, attempt, summary):
    reg = _load_register()
    reg.append({"strategy_id": strategy_id, "config_hash": chash, "attempt": attempt, "opened_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), **summary})
    os.makedirs(DOCS, exist_ok=True)
    json.dump(reg, open(REGISTER, "w", encoding="utf-8"), indent=1)


def can_leave_shadow(strategy_id):
    """True only when the LATEST lockbox opening of this strategy has verdict PASS. (Leaving shadow additionally needs the forward test.)"""
    reg = [r for r in _load_register() if r["strategy_id"] == strategy_id]
    return bool(reg) and reg[-1].get("verdict") == "PASS"


# ------------------------------------------------------------------ simulation helpers
def day_gate(frames, coins, btc_gate=True):
    """{sym: (day_open_ms array, bool gate array)}: daily bias on that day's CLOSED candle AND BTC close >= SMA200."""
    btc = daily_long("BTCUSDT", frames["BTCUSDT"]["1d"])
    bc = btc["close"].to_numpy(float)
    sma = np.full(len(bc), np.nan)
    if len(bc) >= 200:
        cs = np.cumsum(np.insert(bc, 0, 0.0))
        sma[199:] = (cs[200:] - cs[:-200]) / 200
    btc_ok = dict(zip(btc.index.to_numpy("int64"), bc >= sma))
    out = {}
    for s in coins:
        d = daily_long(s, frames[s]["1d"])
        c = d["close"].to_numpy(float)
        e20, e50 = R.ema(c, 20), R.ema(c, 50)
        days = d.index.to_numpy("int64")
        out[s] = (days, np.array([bool(c[i] > e50[i] and e20[i] > e50[i] and (btc_ok.get(int(days[i]), False) or not btc_gate)) if not np.isnan(e50[i]) else False for i in range(len(c))]))
    return out


def trades_for(cfg, params, sym, f4, gate, a_ms, b_ms, first_ms):
    """Trades of one coin whose ENTRY is in [a_ms, b_ms). The series is cut at b_ms for the design period and trades that would run past the cut
    are dropped (purge: no design trade may use lockbox candles)."""
    t_all = f4.index.to_numpy("int64")
    cut = int(np.searchsorted(t_all, b_ms, side="left")) if b_ms is not None else len(t_all)
    t = t_all[:cut]
    if len(t) < 60:
        return []
    o, h, l, c, v = (f4[k].to_numpy(float)[:cut] for k in ("open", "high", "low", "close", "volume"))
    sig = STRATEGY_KINDS[cfg["kind"]](o, h, l, c, v, params)
    days, ok = gate

    def allowed(i):
        d = int(np.searchsorted(days + DAY_MS, int(t[i]) + H4_MS, side="right")) - 1      # last daily candle closed by the signal close
        return d >= 0 and bool(ok[d])
    tr = R.execute(o, h, l, c, t, sig, allowed, first_ms)
    out = []
    for x in tr:
        if x["entry_ms"] < a_ms or (b_ms is not None and x["entry_ms"] >= b_ms):
            continue
        if b_ms is not None and cut < len(t_all) and x["reason"] == "end":
            continue                                             # ran into the cut: purged
        out.append(dict(x, symbol=sym))
    return out


def metrics(trades):
    if not trades:
        return {"trades": 0, "win_pct": None, "profit_factor": None, "expectancy_r": None, "max_drawdown_pct": 0.0, "avg_rr_realised": None, "net_return_pct": 0.0}
    sel = sorted(trades, key=lambda x: x["exit_ms"])
    net = np.array([x["net"] for x in sel])
    r = np.array([x["r"] for x in sel])
    eq = np.cumprod(1 + np.array([x["fraction"] * x["net"] for x in sel]))
    s = np.concatenate([[1.0], eq])
    w, lo = net[net > 0].sum(), -net[net < 0].sum()
    pf = w / lo if lo > 0 else math.inf
    wins, losses = r[r > 0], r[r <= 0]
    return {"trades": len(sel), "win_pct": round(100 * float(np.mean(net > 0)), 1), "profit_factor": round(pf, 3) if math.isfinite(pf) else None,
            "expectancy_r": round(float(r.mean()), 3), "max_drawdown_pct": round(float(np.min(s / np.maximum.accumulate(s) - 1)) * 100, 2),
            "avg_rr_realised": round(float(wins.mean() / abs(losses.mean())), 2) if len(wins) and len(losses) and losses.mean() != 0 else None,
            "net_return_pct": round((eq[-1] - 1) * 100, 2), "avg_win_r": round(float(wins.mean()), 3) if len(wins) else None,
            "avg_loss_r": round(float(losses.mean()), 3) if len(losses) else None,
            "exits": {k: sum(1 for x in sel if x["reason"] == k) for k in ("stop", "target", "time", "end")}}


def split(trades):
    by_coin, by_month = {}, {}
    for x in trades:
        by_coin.setdefault(x["symbol"], []).append(x)
        by_month.setdefault(datetime.fromtimestamp(x["entry_ms"] / 1000, timezone.utc).strftime("%Y-%m"), []).append(x)
    f = lambda d: {k: {"trades": len(v), "win_pct": round(100 * float(np.mean([t["net"] > 0 for t in v])), 1), "sum_r": round(float(sum(t["r"] for t in v)), 2)}
                   for k, v in sorted(d.items())}
    return f(by_coin), f(by_month)


# ------------------------------------------------------------------ benchmarks
def random_entry(cfg, trades, frames, a_ms, b_ms):
    """Same number of trades per coin, SAME stop and target distances (as fractions of the entry), entry bar drawn uniformly inside the period,
    same exit logic (stop first, 30-bar time stop) and costs. Returns the distribution of expectancy R / profit factor over the seeds."""
    n_seed, base = cfg["random_seeds"], cfg["random_seed_base"]
    rng = np.random.default_rng(base)
    by = {}
    for x in trades:
        by.setdefault(x["symbol"], []).append(x)
    arrs = {}
    for s in by:
        f4 = frames[s]["4h"]
        t = f4.index.to_numpy("int64")
        lo_i, hi_i = int(np.searchsorted(t, a_ms)), int(np.searchsorted(t, b_ms))
        arrs[s] = (t, f4["open"].to_numpy(float), f4["high"].to_numpy(float), f4["low"].to_numpy(float), f4["close"].to_numpy(float), lo_i, hi_i)
    exp_r, pfs = [], []
    for _ in range(n_seed):
        rs, nets = [], []
        for s, lst in by.items():
            t, o, h, l, c, lo_i, hi_i = arrs[s]
            if hi_i - lo_i < 2:
                continue
            for x in lst:
                e = int(rng.integers(lo_i, hi_i - 1))
                entry = o[e]
                sf = (x["entry_price"] - x["stop"]) / x["entry_price"]
                tf = (x["target"] - x["entry_price"]) / x["entry_price"]
                stop, target = entry * (1 - sf), entry * (1 + tf)
                end = min(e + R.TIME_STOP_BARS, hi_i)
                px = c[end - 1]
                lw, hw = l[e:end], h[e:end]
                hit = np.where((lw <= stop) | (hw >= target))[0]
                if len(hit):
                    k = hit[0]
                    px = min(stop, o[e + k]) if lw[k] <= stop else max(target, o[e + k])
                net = px * (1 - R.SIDE_COST) / (entry * (1 + R.SIDE_COST)) - 1
                nets.append(net)
                rs.append(net / (sf + R.RT_COST))
        if not rs:
            continue
        nets = np.array(nets)
        w, lo = nets[nets > 0].sum(), -nets[nets < 0].sum()
        pfs.append(w / lo if lo > 0 else np.nan)
        exp_r.append(float(np.mean(rs)))
    return {"seeds": len(exp_r), "mean_expectancy_r": round(float(np.mean(exp_r)), 3) if exp_r else None,
            "p95_expectancy_r": round(float(np.percentile(exp_r, 95)), 3) if exp_r else None,
            "mean_profit_factor": round(float(np.nanmean(pfs)), 3) if pfs else None, "_exp_r": exp_r}


def buy_and_hold(frames, syms, a_ms, b_ms):
    """Net (one round trip of costs) buy-and-hold return per coin over [a_ms, b_ms) on closed 4h candles, plus max drawdown."""
    out = {}
    for s in syms:
        f4 = frames[s]["4h"]
        t = f4.index.to_numpy("int64")
        i0, i1 = int(np.searchsorted(t, a_ms)), int(np.searchsorted(t, b_ms)) - 1
        if i1 - i0 < 10:
            continue
        c = f4["close"].to_numpy(float)[i0:i1 + 1]
        o0 = float(f4["open"].to_numpy(float)[i0])
        ret = c[-1] * (1 - R.SIDE_COST) / (o0 * (1 + R.SIDE_COST)) - 1
        curve = np.concatenate([[o0], c])
        out[s] = {"return_pct": round(ret * 100, 2), "max_drawdown_pct": round(float(np.min(curve / np.maximum.accumulate(curve) - 1)) * 100, 2)}
    return out


def regime(frames, a_ms, b_ms):
    d = daily_long("BTCUSDT", frames["BTCUSDT"]["1d"])
    c = d["close"].to_numpy(float)
    days = d.index.to_numpy("int64")
    cs = np.cumsum(np.insert(c, 0, 0.0))
    sma = np.full(len(c), np.nan)
    sma[199:] = (cs[200:] - cs[:-200]) / 200
    i0, i1 = int(np.searchsorted(days, a_ms)), int(np.searchsorted(days, b_ms)) - 1
    seg, ss = c[i0:i1 + 1], sma[i0:i1 + 1]
    ret = seg[-1] / seg[0] - 1
    label = "UP" if ret > 0.10 else "DOWN" if ret < -0.10 else "SIDEWAYS"
    curve = seg
    return {"btc_return_pct": round(float(ret) * 100, 2), "label": label, "btc_max_drawdown_pct": round(float(np.min(curve / np.maximum.accumulate(curve) - 1)) * 100, 2),
            "days": int(len(seg)), "days_above_sma200_pct": round(100 * float(np.mean(seg >= ss)), 1), "btc_first": round(float(seg[0]), 2), "btc_last": round(float(seg[-1]), 2),
            "btc_vs_sma200_at_end": "above" if seg[-1] >= ss[-1] else "below"}


# ------------------------------------------------------------------ run
def run_period(cfg, params, frames, gates, a_ms, b_ms, first_ms, bench_end, bench=True):
    allt = []
    for s in cfg["coins"]:
        allt += trades_for(cfg, params, s, frames[s]["4h"], gates[s], a_ms, b_ms, first_ms)
    m = metrics(allt)
    pc, pm = split(allt)
    rnd = random_entry(cfg, allt, frames, a_ms, bench_end) if (allt and bench) else None
    pct = None
    if rnd and rnd["_exp_r"] and m["expectancy_r"] is not None:
        pct = round(100 * float(np.mean(np.array(rnd["_exp_r"]) < m["expectancy_r"])), 1)
    if rnd:
        rnd.pop("_exp_r")
        rnd["strategy_percentile_expectancy_r"] = pct
    bh = buy_and_hold(frames, cfg["coins"], a_ms, bench_end)
    ew = [v["return_pct"] for v in bh.values()]
    bench = {"random_entry_same_stop_target": rnd, "btc_buy_and_hold": bh.get("BTCUSDT"),
             "equal_weight_buy_and_hold": {"coins": len(ew), "mean_return_pct": round(float(np.mean(ew)), 2) if ew else None,
                                           "median_return_pct": round(float(np.median(ew)), 2) if ew else None}}
    return {"period": f"{utc(a_ms)}..{utc(bench_end)}", "metrics": m, "per_coin": pc, "per_month": pm, "benchmarks": bench,
            "regime": regime(frames, a_ms, bench_end)}, allt


def verdict(cfg, lock):
    m, b = lock["metrics"], lock["benchmarks"]["random_entry_same_stop_target"] or {}
    if m["trades"] < cfg["min_lockbox_trades"]:
        return "INCONCLUSIVE", f"only {m['trades']} lockbox trades (minimum {cfg['min_lockbox_trades']} needed for any conclusion)"
    pf = m["profit_factor"] if m["profit_factor"] is not None else math.inf
    pct = b.get("strategy_percentile_expectancy_r")
    ok = pf >= 1.2 and (m["expectancy_r"] or 0) > 0 and pct is not None and pct >= 90
    why = f"{m['trades']} trades, PF {m['profit_factor']}, expectancy {m['expectancy_r']} R, random-entry percentile {pct}"
    return ("PASS" if ok else "FAIL"), why


def run(cfg, only_design=False):
    low_priority()
    t0 = time.time()
    frames = {s: load_frames(s) for s in cfg["coins"] + (["BTCUSDT"] if "BTCUSDT" not in cfg["coins"] else [])}
    rec = _check_frozen(cfg, frames)
    chash = rec["config_hash"]
    a0, a1 = ms(cfg["design"][0]), ms(cfg["design"][1])
    b0, b1 = ms(cfg["lockbox"][0]), ms(cfg["lockbox"][1])
    gates = day_gate(frames, cfg["coins"], cfg.get("btc_sma200_gate", True))
    # DESIGN: every grid point, choose by the frozen rule
    rows = []
    for k, p in enumerate(cfg["grid"]):
        res, tr = run_period(cfg, p, frames, gates, a0, a1, a0, a1, bench=False)
        rows.append({"index": k, "params": p, "design": res})
        print(f"[design] {cfg['strategy_id']} grid {k}: {res['metrics']['trades']} trades PF {res['metrics']['profit_factor']} ({time.time() - t0:.0f}s)", flush=True)
    ok = [r for r in rows if r["design"]["metrics"]["trades"] >= 30 and r["design"]["metrics"]["profit_factor"] is not None]
    best = max(ok, key=lambda r: (r["design"]["metrics"]["profit_factor"], -r["index"])) if ok else rows[0]
    best_full, _ = run_period(cfg, best["params"], frames, gates, a0, a1, a0, a1)        # benchmarks only for the selected grid point
    best["design"] = best_full
    out = {"strategy_id": cfg["strategy_id"], "name": cfg["name"], "config_hash": chash, "data_version": rec["data_version"], "frozen_at_utc": rec["frozen_at_utc"],
           "code_commit": rec["code_commit"], "grid_design": rows, "selected_index": best["index"], "selected_params": best["params"],
           "selection_note": "by the frozen rule" if ok else "no grid point had >= 30 design trades: grid[0] used",
           "data_range_utc": {"design": cfg["design"], "lockbox": cfg["lockbox"]}, "mode": "SHADOW ONLY", "lockbox": None}
    if not only_design:
        attempt = lockbox_guard(cfg["strategy_id"], chash)           # raises PermissionError when refused
        lock, _ = run_period(cfg, best["params"], frames, gates, b0, b1, b0, b1)
        v, why = verdict(cfg, lock)
        lockbox_log(cfg["strategy_id"], chash, attempt, {"selected_params": best["params"], "verdict": v, "lockbox_trades": lock["metrics"]["trades"], "why": why})
        out["lockbox"] = dict(lock, attempt=attempt, verdict=v, why=why)
        out["verdict"], out["verdict_why"] = v, why
    out["runtime_s"] = round(time.time() - t0)
    os.makedirs(RESULT_DIR, exist_ok=True)
    json.dump(out, open(os.path.join(RESULT_DIR, f"{cfg['strategy_id']}_{chash}.json"), "w", encoding="utf-8"), indent=1, default=str)
    return out
