"""Master plan V4 M2: one pre-registered hypothesis per chart concept (docs/strategies_v4/M2_PREREG.md), R2 protocol, SHADOW ONLY.

  D:/sindhu_venv_bt/Scripts/python.exe -m research.concepts_v4.run_m2 register <prereg_commit>
  D:/sindhu_venv_bt/Scripts/python.exe -m research.concepts_v4.run_m2 run <prereg_commit>
Bias 4h (last CLOSED 4h bar: market-structure trend = +1), setup = the concept's bullish event on a closed 1h bar (+ volume
confirmation for breakout-type concepts), entry on 15m (1m/5m would be too heavy for the laptop: 15m is used and said so):
the first of the next 8 closed 15m bars that closes up AND above the 1h setup close -> fill at the next 15m open.
Exit: stop entry - 1.5 x ATR14(1h), target entry + 3 x ATR14(1h) (2R), time stop 96 15m bars; stop is assumed first when both
are touched in one bar. One position per coin. Data via research.universe_v3.load (lockbox guard, dev window 2025-11-01..2026-07-08).
Nothing is wired into the live engine; no trade is ever opened by this code."""
import hashlib
import json
import math
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DOCS = os.path.join(ROOT, "docs", "strategies_v4")
N_COINS = 10
FEE = 0.0010
STOP_ATR, TARGET_ATR, TIME_STOP_BARS, ENTRY_WINDOW_BARS = 1.5, 3.0, 96, 8
SIZE = 0.10                                   # each trade = 10 % of equity for the equity curve
H1_MS, M15_MS, H4_MS = 3_600_000, 900_000, 14_400_000
N_RANDOM = 1000


def test_id(concept):
    return f"v4:M2-{concept}:0"


def universe():
    rk = json.load(open(os.path.join(ROOT, "docs", "strategies_v3", "UNIVERSE_RANKING.json"), encoding="utf-8"))
    return [(s, (0.0005 if v >= 100e6 else 0.0010)) for s, v in rk[:N_COINS]]


def register_all(commit, register_path=None):
    from data_platform import test_register as reg
    from research.concepts_v4 import detectors as D
    n = 0
    for c in D.CONCEPTS:
        n += reg.add(test_id(c), f"M2 concept {c} (bias 4h, setup 1h, entry 15m)",
                     {"concept": c, "volume_confirm": c in D.NEEDS_VOLUME, "stop_atr": STOP_ATR, "target_atr": TARGET_ATR, "time_stop_15m": TIME_STOP_BARS},
                     f"top {N_COINS} of UNIVERSE_RANKING.json", "dev 2025-11-01..2026-07-08", f"research.concepts_v4 prereg {commit} (docs/strategies_v4/M2_PREREG.md)",
                     **({"path": register_path} if register_path else {}))
    return n


def _arr(df):
    return [df[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close", "volume")]


def _ms(idx):
    """Epoch milliseconds whatever the index unit (stored frames are datetime64[ms], test frames [ns]). Fix after run 1 crashed."""
    import pandas as pd
    return np.asarray(pd.DatetimeIndex(idx).as_unit("ms").asi8, dtype=np.int64)


def simulate_concept(concept, f1h, f4h, f15, slip):
    """Trades of one concept on one coin. Pure function of the three frames (closed candles only)."""
    from research.concepts_v4 import detectors as D
    o, h, l, c, v = _arr(f1h)
    ev = D.CONCEPTS[concept](o, h, l, c, v)
    if concept in D.NEEDS_VOLUME:
        ev = ev & D.volume_confirm(v)
    a = D.atr(h, l, c)
    o4, h4, l4, c4, _ = _arr(f4h)
    trend4 = D.structure(h4, l4, c4)["trend"]
    t1, t4, t15 = _ms(f1h.index), _ms(f4h.index), _ms(f15.index)
    q_o, q_h, q_l, q_c = (f15[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close"))
    trades, busy_until = [], -1
    for i in np.where(ev)[0]:
        close_ms = int(t1[i]) + H1_MS
        k4 = int(np.searchsorted(t4 + H4_MS, close_ms, side="right")) - 1          # last 4h bar CLOSED by the 1h close
        if k4 < 0 or trend4[k4] != 1 or np.isnan(a[i]):
            continue
        q0 = int(np.searchsorted(t15, close_ms, side="left"))
        if q0 <= busy_until:
            continue
        trig = None
        for q in range(q0, min(q0 + ENTRY_WINDOW_BARS, len(t15) - 1)):
            if q_c[q] > q_o[q] and q_c[q] > c[i]:
                trig = q
                break
        if trig is None:
            continue
        e = trig + 1
        entry = q_o[e]
        stop, target = entry - STOP_ATR * a[i], entry + TARGET_ATR * a[i]
        m, px, why = e, None, None
        while m < len(t15):
            if q_l[m] <= stop:
                px, why = min(stop, q_o[m]), "stop"
            elif q_h[m] >= target:
                px, why = max(target, q_o[m]), "target"
            elif m - e >= TIME_STOP_BARS or m == len(t15) - 1:
                px, why = q_c[m], "time" if m - e >= TIME_STOP_BARS else "end"
            if px is not None:
                break
            m += 1
        cst = FEE + slip
        net = px * (1 - cst) / (entry * (1 + cst)) - 1
        trades.append({"entry_i": trig, "exit_i": m, "entry_price": float(entry), "exit_price": float(px), "entry_ms": int(t15[e]),
                       "exit_ms": int(t15[m]), "net": float(net), "reason": why})
        busy_until = m
    return trades


def stats(trades, a_ms, b_ms):
    sel = sorted([t for t in trades if a_ms <= t["entry_ms"] < b_ms], key=lambda t: t["exit_ms"])
    if not sel:
        return {"trades": 0, "profit_factor": None, "net_return_pct": 0.0, "max_drawdown_pct": 0.0, "win_rate_pct": None}, sel
    r = np.array([t["net"] for t in sel])
    eq = np.cumprod(1 + SIZE * r)
    s = np.concatenate([[1.0], eq])
    w, lo = r[r > 0].sum(), -r[r < 0].sum()
    pf = w / lo if lo > 0 else math.inf
    days = (b_ms - a_ms) / 86_400_000
    return {"trades": len(sel), "profit_factor": round(pf, 3) if math.isfinite(pf) else pf, "net_return_pct": round((eq[-1] - 1) * 100, 2),
            "max_drawdown_pct": round(float(np.min(s / np.maximum.accumulate(s) - 1)) * 100, 2),
            "win_rate_pct": round(100 * float(np.mean(r > 0)), 1), "trades_per_day": round(len(sel) / days, 3),
            "exits": {k: sum(1 for t in sel if t["reason"] == k) for k in ("stop", "target", "time", "end")}}, sel


def random_entry(trades_by_sym, frames15, a_ms, b_ms, return_p=False):
    import pandas as pd
    from backtest_engine import benchmarks_v3 as bm
    tr = [dict(t, symbol=s) for s, ts in trades_by_sym.items() for t in ts if a_ms <= t["entry_ms"] < b_ms]
    if not tr:
        return None
    used = {t["symbol"] for t in tr}
    try:
        r = bm.random_entry_benchmark(tr, {s: frames15[s] for s in used}, n_runs=N_RANDOM, seed=7,
                                      start=pd.Timestamp(a_ms, unit="ms", tz="UTC"), end=pd.Timestamp(b_ms, unit="ms", tz="UTC"), return_runs=return_p)
    except Exception as e:
        return {"error": str(e)[:200]}
    out = {k: r[k] for k in ("n_runs", "n_trades", "strategy_profit_factor", "strategy_total_return", "percentile_pf", "percentile_return")}
    if return_p:
        out["p_value"] = float((np.sum(r["return_values"] >= r["strategy_total_return"]) + 1) / (r["n_runs"] + 1))
    return out


def btc_hold(f1h, a_ms, b_ms):
    t = _ms(f1h.index)
    sel = (t >= a_ms) & (t < b_ms)
    c = f1h["close"].to_numpy(dtype=float)[sel]
    cst = FEE + 0.0005
    eq = c / c[0] * (1 - cst) / (1 + cst)
    s = np.concatenate([[1.0], eq])
    return {"total_return_pct": round((eq[-1] - 1) * 100, 2), "max_drawdown_pct": round(float(np.min(s / np.maximum.accumulate(s) - 1)) * 100, 2)}


def run(commit):
    from data_platform import evidence_gate, monte_carlo_v4, test_register as reg
    from research import universe_v3 as u, walk_forward_v3 as wf
    from research.concepts_v4 import detectors as D
    t0 = time.time()
    ids = {r["id"] for r in reg.load()}
    if any(test_id(c) not in ids for c in D.CONCEPTS):
        raise SystemExit("not pre-registered")
    uni = universe()
    frames = {s: {tf: u.load(s, tf) for tf in ("15m", "1h", "4h")} for s, _ in uni}
    print(f"loaded {len(frames)} coins ({time.time() - t0:.0f}s)", flush=True)
    win = wf.windows(purge_ms=TIME_STOP_BARS * M15_MS + 2 * H1_MS)
    oos_a, oos_b = win[0]["test"][0], win[-1]["test"][1]
    dev_a, dev_b = wf.DEV_START_MS, wf.DEV_END_MS
    f15 = {s: frames[s]["15m"][["close"]] for s in frames}
    btc = btc_hold(frames["BTCUSDT"]["1h"], oos_a, oos_b)
    all_trades = {}
    for cpt in D.CONCEPTS:
        by_sym = {s: simulate_concept(cpt, frames[s]["1h"], frames[s]["4h"], frames[s]["15m"], sl) for s, sl in uni}
        all_trades[cpt] = by_sym
        rnd_full = random_entry(by_sym, f15, dev_a, dev_b, return_p=True)
        pv = rnd_full.get("p_value") if rnd_full and not rnd_full.get("error") else None
        n_all = sum(len(v) for v in by_sym.values())
        reg.set_result(test_id(cpt), pv, {"trades": n_all})
        print(f"{test_id(cpt)} trades={n_all} p={pv} ({time.time() - t0:.0f}s)", flush=True)
    _, _, corr = reg.corrected()
    reg.render()
    try:
        import subprocess
        code = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        code = "unknown"
    rows = []
    for cpt, by_sym in all_trades.items():
        flat = [t for v in by_sym.values() for t in v]
        is_s, _ = stats(flat, dev_a, oos_a)
        oos, sel = stats(flat, oos_a, oos_b)
        rnd = random_entry(by_sym, f15, oos_a, oos_b)
        mc = monte_carlo_v4.reshuffle([SIZE * t["net"] for t in sel])
        ipf, opf = is_s["profit_factor"], oos["profit_factor"]
        overfit = bool(ipf is not None and opf is not None and ((opf < 1 and ipf >= 1.3) or (math.isfinite(opf) and math.isfinite(ipf) and opf < 0.6 * ipf)))
        beats_btc = oos["net_return_pct"] > btc["total_return_pct"] and oos["max_drawdown_pct"] > btc["max_drawdown_pct"]
        beats_rand = bool(rnd and not rnd.get("error") and rnd["percentile_pf"] > 95 and rnd["percentile_return"] > 95)
        checks = {"OOS net return > 0": oos["net_return_pct"] > 0, "not overfit (IS vs OOS PF)": not overfit,
                  "beats BTC buy-and-hold (higher return AND smaller drawdown)": bool(beats_btc), "beats random entry (> 95th pct PF and return)": beats_rand,
                  "FDR pass": bool(corr.get(test_id(cpt), {}).get("passes_fdr")), ">= 100 OOS trades": oos["trades"] >= 100, "lockbox passed": False}
        if oos["trades"] < 30:
            label = "TOO EARLY"
        elif oos["net_return_pct"] <= 0 or (not beats_btc and not beats_rand):
            label = "NO EDGE DEMONSTRATED"
        elif all(checks.values()):
            label = "ROBUST"
        else:
            label = "PROMISING BUT FRAGILE"
        label, missing = evidence_gate.enforce(label, {"buy_and_hold": btc, "random_entry": rnd}, test_id(cpt), fallback="TOO EARLY")
        cfg = hashlib.sha256(json.dumps({"concept": cpt, "stop": STOP_ATR, "target": TARGET_ATR, "time": TIME_STOP_BARS, "entry_window": ENTRY_WINDOW_BARS,
                                         "vol": cpt in D.NEEDS_VOLUME, "uni": uni}, sort_keys=True).encode()).hexdigest()[:16]
        res = {"concept": cpt, "register_id": test_id(cpt), "label": label, "evidence_missing": missing, "checks": checks,
               "in_sample_2025-11-01..oos_start": is_s, "oos": dict(oos, period=f"{datetime.fromtimestamp(oos_a / 1000, timezone.utc):%Y-%m-%d}.."
                                                                         f"{datetime.fromtimestamp(oos_b / 1000, timezone.utc):%Y-%m-%d}"),
               "overfit": overfit, "benchmarks": {"btc_buy_and_hold_oos": btc, "random_entry_oos": rnd}, "monte_carlo": mc,
               "trades_per_coin": {s: len(v) for s, v in by_sym.items()},
               "repro": {"config_hash": cfg, "code_commit": code, "prereg_commit": commit, "data": "D:/sindhu_data candles via universe_v3.load (dev window)",
                         "run_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")},
               "lockbox": "not opened", "mode": "SHADOW ONLY - never wired to open trades"}
        write(cpt, res)
        rows.append(res)
        print(cpt, label, flush=True)
    summary(rows, corr)
    print(f"done in {time.time() - t0:.0f}s", flush=True)


def _f(x, d=2):
    return "-" if x is None else (("inf" if isinstance(x, float) and not math.isfinite(x) else f"{x:.{d}f}") if isinstance(x, (int, float)) and not isinstance(x, bool) else str(x))


def write(cpt, r):
    os.makedirs(OUT_DOCS, exist_ok=True)
    json.dump(r, open(os.path.join(OUT_DOCS, f"M2_{cpt}_RESULT.json"), "w", encoding="utf-8"), indent=1, default=str)
    o, b, rnd, mc = r["oos"], r["benchmarks"]["btc_buy_and_hold_oos"], r["benchmarks"]["random_entry_oos"] or {}, r["monte_carlo"]
    L = [f"# M2 concept {cpt}: result (bias 4h, setup 1h, entry 15m; development window; lockbox NOT opened; SHADOW ONLY)", "",
         f"**Label (R3): {r['label']}**" + (f" (evidence missing: {r['evidence_missing']})" if r["evidence_missing"] else ""), "",
         f"Register id {r['register_id']} | config {r['repro']['config_hash']} | code {r['repro']['code_commit']} | prereg {r['repro']['prereg_commit']}", "",
         f"| OOS {o['period']} | Concept (10 % per trade) | BTC buy-and-hold |", "|---|---|---|",
         f"| Net return | {_f(o['net_return_pct'])} % | {_f(b['total_return_pct'])} % |",
         f"| Max drawdown | {_f(o['max_drawdown_pct'])} % | {_f(b['max_drawdown_pct'])} % |", "",
         f"- OOS trades {o['trades']}, PF {_f(o['profit_factor'])}, win rate {_f(o.get('win_rate_pct'), 1)} %, trades/day {_f(o.get('trades_per_day'), 3)}, exits {o.get('exits')}",
         f"- In-sample (2025-11-01 .. OOS start): trades {r['in_sample_2025-11-01..oos_start']['trades']}, PF {_f(r['in_sample_2025-11-01..oos_start']['profit_factor'])}; overfit {r['overfit']}",
         f"- Random entry ({rnd.get('n_runs', '-')} runs): percentile PF {_f(rnd.get('percentile_pf'), 1)}, return {_f(rnd.get('percentile_return'), 1)}" + (f" error {rnd['error']}" if rnd.get("error") else ""),
         f"- Monte Carlo: risk of ruin {_f(mc.get('risk_of_ruin_pct'))} %, 95 % worst drawdown {_f(mc.get('worst_drawdown_95_pct'))} %" + ("" if mc.get("available") else f" ({mc.get('reason')})"), "",
         "| Check | Pass |", "|---|---|"] + [f"| {k} | {'yes' if v else 'no'} |" for k, v in r["checks"].items()] + [
         "", "Entry on 15m, not 1m/5m (1m/5m too heavy on the laptop). SHADOW ONLY: no engine wiring, no trades opened.",
         f"Hinglish: concept {cpt} ka nateeja **{r['label']}**. Sirf shadow/research; live me kuch on nahi.", ""]
    open(os.path.join(OUT_DOCS, f"M2_{cpt}_RESULT.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def summary(rows, corr):
    robust = [r for r in rows if r["label"] == "ROBUST"]
    L = ["# M2 chart concepts summary (bias 4h, setup 1h, entry 15m; dev window 2025-11-01..2026-07-08; lockbox NOT opened)", "",
         ("**No concept is ROBUST.**" if not robust else "ROBUST: " + ", ".join(r["concept"] for r in robust)) + " ROBUST needs the lockbox, which was not opened.", "",
         "| Concept | Label | OOS trades | OOS PF | OOS return % | OOS max DD % | BTC % | BTC DD % | Random pct (PF/ret) | Failed checks |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        o, b, rnd = r["oos"], r["benchmarks"]["btc_buy_and_hold_oos"], r["benchmarks"]["random_entry_oos"] or {}
        L.append(f"| {r['concept']} | **{r['label']}** | {o['trades']} | {_f(o['profit_factor'])} | {o['net_return_pct']} | {o['max_drawdown_pct']} | {b['total_return_pct']} | "
                 f"{b['max_drawdown_pct']} | {_f(rnd.get('percentile_pf'), 1)}/{_f(rnd.get('percentile_return'), 1)} | {'; '.join(k for k, v in r['checks'].items() if not v)} |")
    L += ["", "SHADOW ONLY: the detectors (research/concepts_v4/detectors.py, detect_all) are pure functions; nothing is wired into the engine and no trade is opened.",
          "Only ~8 months of intraday data exist (2025-11-01 ..), so OOS is the two walk-forward test windows (Mar..Jun 2026): small samples.", "",
          "## Hinglish", "", "Chart concepts (BOS, CHoCH, support/resistance, sweep, order block, FVG, breakout-retest, double bottom, range breakout, triangle) ko pehle "
          "register karke purane data par test kiya. Lockbox nahi khola, isliye koi bhi ROBUST nahi. Yeh sab sirf shadow/research hai - koi trade nahi khulta.", ""]
    open(os.path.join(OUT_DOCS, "M2_SUMMARY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.path.insert(0, ROOT)
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "register":
        from data_platform import test_register as reg
        print("registered", register_all(sys.argv[2]), "render", reg.render())
    elif cmd == "run":
        run(sys.argv[2])
    else:
        print("usage: register <commit> | run <commit>")
