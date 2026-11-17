"""Prompt 3 Part A runner: ST-PB4H and ST-BR4H through the existing validation pipeline (walk-forward windows, BTC buy-and-hold,
random entry, Monte Carlo, BH FDR register, evidence gate). Rules: docs/STRATEGY_PREREG_ST_PB4H_ST_BR4H.md. SHADOW ONLY.

  D:/sindhu_venv_bt/Scripts/python.exe -m research.p3.run_p3 register <prereg_commit>
  D:/sindhu_venv_bt/Scripts/python.exe -m research.p3.run_p3 run <prereg_commit>
"""
import hashlib
import json
import math
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np

from research.p3 import rules as R

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "strategies_v4")
COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "ZECUSDT", "XRPUSDT", "BNBUSDT", "NEARUSDT", "TRXUSDT", "ADAUSDT", "AVAXUSDT"]
H4_MS, DAY_MS = 14_400_000, 86_400_000
FIRST_SIGNAL_MS = 1766275200000            # 2025-12-21 UTC (warm-up, pre-registered)
STRATS = {"ST-PB4H": R.PB_GRID, "ST-BR4H": R.BR_GRID}
GOAL_WIN_PCT = 45.0


def test_id(strat, k):
    return f"v4:{strat}:{k}"


def register_all(commit):
    from data_platform import test_register as reg
    n = 0
    for strat, grid in STRATS.items():
        for k, p in enumerate(grid):
            n += reg.add(test_id(strat, k), f"{strat} net 1:2 (4h, daily bias, BTC 200d)", p, "MAIN_WALLET allowlist (10 coins)",
                         "dev 2025-11-01..2026-07-08", f"research.p3 prereg {commit} (docs/STRATEGY_PREREG_ST_PB4H_ST_BR4H.md)")
    return n


def daily_gate(panel):
    """{symbol: bool array per day}: close > EMA50 and EMA20 > EMA50 on that day's CLOSED candle, and BTC close >= SMA200."""
    from research.r1 import engine as E
    bj = panel.symbols.index("BTCUSDT")
    btc_ok = panel.c[:, bj] >= E.sma(panel.c[:, bj:bj + 1], 200)[:, 0]
    out = {}
    for j, s in enumerate(panel.symbols):
        c = panel.c[:, j]
        e20, e50 = R.ema(c, 20), R.ema(c, 50)
        out[s] = (c > e50) & (e20 > e50) & btc_ok
    return out


def simulate(strat, params, frame, gate_ok, days):
    from research.concepts_v4.run_m2 import _arr, _ms
    o, h, l, c, v = _arr(frame)
    t = _ms(frame.index)
    sig = R.pb_signals(o, h, l, c, **params) if strat == "ST-PB4H" else R.br_signals(o, h, l, c, v, **params)

    def allowed(i):
        d = int(np.searchsorted(days + DAY_MS, int(t[i]) + H4_MS, side="right")) - 1     # last daily candle CLOSED by the signal close
        return d >= 0 and bool(gate_ok[d])
    return R.execute(o, h, l, c, t, sig, allowed, FIRST_SIGNAL_MS)


def stats(trades, a_ms, b_ms):
    sel = sorted([t for t in trades if a_ms <= t["entry_ms"] < b_ms], key=lambda t: t["exit_ms"])
    if not sel:
        return {"trades": 0, "profit_factor": None, "net_return_pct": 0.0, "max_drawdown_pct": 0.0, "win_rate_pct": None, "avg_r": None}, sel
    r = np.array([t["net"] for t in sel])
    eq = np.cumprod(1 + np.array([t["fraction"] * t["net"] for t in sel]))
    s = np.concatenate([[1.0], eq])
    w, lo = r[r > 0].sum(), -r[r < 0].sum()
    pf = w / lo if lo > 0 else math.inf
    return {"trades": len(sel), "profit_factor": round(pf, 3) if math.isfinite(pf) else pf, "net_return_pct": round((eq[-1] - 1) * 100, 2),
            "max_drawdown_pct": round(float(np.min(s / np.maximum.accumulate(s) - 1)) * 100, 2),
            "win_rate_pct": round(100 * float(np.mean(r > 0)), 1), "avg_r": round(float(np.mean([t["r"] for t in sel])), 3),
            "trades_per_day": round(len(sel) / ((b_ms - a_ms) / DAY_MS), 3),
            "exits": {k: sum(1 for t in sel if t["reason"] == k) for k in ("stop", "target", "time", "end")}}, sel


def run(commit):
    from data_platform import evidence_gate, monte_carlo_v4, test_register as reg
    from research import universe_v3 as u, walk_forward_v3 as wf
    from research.concepts_v4 import run_m2 as M
    from research.r1 import engine as E
    t0 = time.time()
    ids = {r["id"] for r in reg.load()}
    if any(test_id(s, k) not in ids for s, g in STRATS.items() for k in range(len(g))):
        raise SystemExit("not pre-registered")
    frames = {s: u.load(s, "4h") for s in COINS}
    panel = E.load_panel(symbols=COINS)
    gate = daily_gate(panel)
    win = wf.windows(purge_ms=R.TIME_STOP_BARS * H4_MS)
    oos_a, oos_b = win[0]["test"][0], win[-1]["test"][1]
    dev_a, dev_b = wf.DEV_START_MS, wf.DEV_END_MS
    fclose = {s: frames[s][["close"]] for s in COINS}
    btc = M.btc_hold(frames["BTCUSDT"], oos_a, oos_b)
    allt = {}
    for strat, grid in STRATS.items():
        for k, p in enumerate(grid):
            by = {s: simulate(strat, p, frames[s], gate[s], panel.days) for s in COINS}
            allt[(strat, k)] = by
            rf = M.random_entry(by, fclose, dev_a, dev_b, return_p=True)
            pv = rf.get("p_value") if rf and not rf.get("error") else None
            n_all = sum(len(x) for x in by.values())
            reg.set_result(test_id(strat, k), pv, {"trades": n_all})
            print(test_id(strat, k), "trades", n_all, "p", pv, flush=True)
    _, _, corr = reg.corrected()
    reg.render()
    try:
        import subprocess
        code = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        code = "unknown"
    results = {}
    for strat, grid in STRATS.items():
        rows = []
        for k, p in enumerate(grid):
            by = allt[(strat, k)]
            flat = [dict(t, symbol=s) for s, v in by.items() for t in v]
            is_s, _ = stats(flat, dev_a, oos_a)
            oos, sel = stats(flat, oos_a, oos_b)
            full, _ = stats(flat, dev_a, dev_b)
            rnd = M.random_entry(by, fclose, oos_a, oos_b)
            mc = monte_carlo_v4.reshuffle([t["fraction"] * t["net"] for t in sel])
            ipf, opf = is_s["profit_factor"], oos["profit_factor"]
            overfit = bool(ipf is not None and opf is not None and ((opf < 1 and ipf >= 1.3) or (math.isfinite(opf) and math.isfinite(ipf) and opf < 0.6 * ipf)))
            beats_btc = oos["net_return_pct"] > btc["total_return_pct"] and oos["max_drawdown_pct"] > btc["max_drawdown_pct"]
            beats_rand = bool(rnd and not rnd.get("error") and rnd["percentile_pf"] > 95 and rnd["percentile_return"] > 95)
            tid = test_id(strat, k)
            checks = {"OOS net return > 0": oos["net_return_pct"] > 0, "not overfit (IS vs OOS PF)": not overfit,
                      "beats BTC buy-and-hold (higher return AND smaller drawdown)": bool(beats_btc),
                      "beats random entry (> 95th pct PF and return)": beats_rand, "FDR pass": bool(corr.get(tid, {}).get("passes_fdr")),
                      ">= 100 OOS trades": oos["trades"] >= 100, "lockbox passed": False}
            if oos["trades"] < 30:
                label = "TOO EARLY"
            elif oos["net_return_pct"] <= 0 or (not beats_btc and not beats_rand):
                label = "NO EDGE DEMONSTRATED"
            elif all(checks.values()):
                label = "ROBUST"
            else:
                label = "PROMISING BUT FRAGILE"
            label, missing = evidence_gate.enforce(label, {"buy_and_hold": btc, "random_entry": rnd}, tid, fallback="TOO EARLY")
            rows.append({"register_id": tid, "params": p, "label": label, "evidence_missing": missing, "checks": checks, "in_sample": is_s, "oos": oos,
                         "full_dev_window": full, "overfit": overfit, "random_entry_oos": rnd, "monte_carlo": mc,
                         "goal_win_rate_45_met_oos": bool(oos["win_rate_pct"] is not None and oos["win_rate_pct"] >= GOAL_WIN_PCT),
                         "trades_per_coin": {s: len(v) for s, v in by.items()}})
        # headline = best grid point by IN-SAMPLE PF (pre-registered), ties -> grid order
        def key(i):
            pf = rows[i]["in_sample"]["profit_factor"]
            return (pf if isinstance(pf, (int, float)) and pf is not None and not math.isnan(pf) else -1, -i)
        head = max(range(len(rows)), key=key)

        def evaluate(params, a, b, _strat=strat, _grid=grid):
            by = allt[(_strat, _grid.index(params))]
            st, sel = stats([t for v in by.values() for t in v], a, b)
            return {"pf": st["profit_factor"], "n": st["trades"], "net_return": st["net_return_pct"], "trades": sel}
        w = wf.run(grid, evaluate, purge_ms=R.TIME_STOP_BARS * H4_MS)
        results[strat] = {"strategy": strat, "headline_index": head, "grid": rows, "btc_buy_and_hold_oos": btc,
                          "walk_forward": {k: w[k] for k in ("is_pf_mean", "oos_pf", "oos_n", "overfit", "verdict_line")},
                          "oos_period": f"{datetime.fromtimestamp(oos_a / 1000, timezone.utc):%Y-%m-%d}..{datetime.fromtimestamp(oos_b / 1000, timezone.utc):%Y-%m-%d}",
                          "repro": {"code_commit": code, "prereg_commit": commit, "run_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
                                    "config_hash": hashlib.sha256(json.dumps({"grid": grid, "coins": COINS}, sort_keys=True).encode()).hexdigest()[:16]},
                          "lockbox": "not opened", "mode": "SHADOW ONLY"}
    write(results)
    print(f"done in {time.time() - t0:.0f}s", flush=True)


def _f(x, d=2):
    if x is None:
        return "-"
    if isinstance(x, float) and not math.isfinite(x):
        return "inf"
    return f"{x:.{d}f}" if isinstance(x, (int, float)) and not isinstance(x, bool) else str(x)


def write(results):
    os.makedirs(OUT, exist_ok=True)
    json.dump(results, open(os.path.join(OUT, "P3_ST4H_RESULT.json"), "w", encoding="utf-8"), indent=1, default=str)
    L = ["# ST-PB4H and ST-BR4H result (4h, net RR 2.0 after costs; dev window; lockbox NOT opened; SHADOW ONLY)", ""]
    for strat, r in results.items():
        b = r["btc_buy_and_hold_oos"]
        L += [f"## {strat}", "", f"OOS {r['oos_period']}. BTC buy-and-hold OOS: {_f(b['total_return_pct'])} % (max DD {_f(b['max_drawdown_pct'])} %). {r['walk_forward']['verdict_line']}",
              f"prereg {r['repro']['prereg_commit']} | code {r['repro']['code_commit'][:10]} | run {r['repro']['run_at_utc']} UTC", "",
              "| # | Params | Class | IS trades / PF | OOS trades | OOS win % | OOS PF | OOS avg R | OOS return % | OOS max DD % | Random pct (PF/ret) | Win >= 45 % | Full-window trades / win % / PF |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, g in enumerate(r["grid"]):
            o, i, f, rn = g["oos"], g["in_sample"], g["full_dev_window"], g["random_entry_oos"] or {}
            L.append(f"| {k}{' (headline)' if k == r['headline_index'] else ''} | {g['params']} | **{g['label']}** | {i['trades']} / {_f(i['profit_factor'])} | {o['trades']} | "
                     f"{_f(o['win_rate_pct'], 1)} | {_f(o['profit_factor'])} | {_f(o.get('avg_r'), 3)} | {_f(o['net_return_pct'])} | {_f(o['max_drawdown_pct'])} | "
                     f"{_f(rn.get('percentile_pf'), 1)}/{_f(rn.get('percentile_return'), 1)} | {'yes' if g['goal_win_rate_45_met_oos'] else 'no'} | "
                     f"{f['trades']} / {_f(f['win_rate_pct'], 1)} / {_f(f['profit_factor'])} |")
        L.append("")
    L += ["Returns use 1 % risk per trade (position capped at 25 % of equity). Only ~8 months of 4h data exist, so every sample here is small.",
          "Both strategies stay SHADOW only; wallet eligibility is decided only by the existing validation-class gate (F1).", ""]
    open(os.path.join(OUT, "P3_ST4H_RESULT.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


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
