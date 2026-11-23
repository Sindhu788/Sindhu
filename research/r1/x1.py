"""Master plan V4 X1: pre-registered exit variants on R1-DON and R1-TSM-F (docs/strategies_v4/X1_PREREG.md), same R2 protocol.

  D:/sindhu_venv_bt/Scripts/python.exe -m research.r1.x1 register <prereg_commit>
  D:/sindhu_venv_bt/Scripts/python.exe -m research.r1.x1 run <prereg_commit>
Grid of each X1 family = every grid point of the base family x the exit parameter values (walk-forward chooses jointly, by train
Sharpe). Test ids v4:<family>:<k>. Lockbox never opened; nothing is promoted or enabled."""
import itertools
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np

EXITS = {"TRAIL": ("trail", (2.0, 3.0, 4.0), "ATR trailing stop: exit when close < highest close since entry - k x ATR14 (k)"),
         "TIME": ("time", (10, 20, 40), "time stop: exit after N candles if close <= entry (N)"),
         "PTP": ("partial", (1.5, 2.0, 3.0), "initial stop entry - k x ATR14; 50 % off at +1R, stop to break-even (k)")}
BASES = {"DON": "R1-DON", "TSMF": "R1-TSM-F"}


def families():
    from research.r1 import prereg as PR
    out = {}
    for bname, base in BASES.items():
        for ename, (kind, values, desc) in EXITS.items():
            grid = [dict(base_k=k, **bp, exit=kind, param=v) for (k, bp), v in itertools.product(enumerate(PR.FAMILIES[base]["grid"]), values)]
            out[f"X1-{bname}-{ename}"] = {"name": f"{PR.FAMILIES[base]['name']} + {desc}", "base": base, "grid": grid}
    return out


def register_all(prereg_commit, register_path=None):
    from data_platform import test_register as reg
    from research.r1 import prereg as PR
    n = 0
    for fam, spec in families().items():
        for k, params in enumerate(spec["grid"]):
            n += reg.add(PR.test_id(fam, k), f"{fam} {spec['name']}", params, "universe_v2 (20 coins, daily)",
                         "dev 2019-01-01..2026-07-07 (warm-up from 2018-01-01)", f"research.r1.x1 prereg {prereg_commit} (docs/strategies_v4/X1_PREREG.md)",
                         **({"path": register_path} if register_path else {}))
    return n


def run(prereg_commit):
    from data_platform import test_register as reg
    from research.r1 import engine as E, exits as X, prereg as PR, run_r1 as R, strategies as S
    t0 = time.time()
    fams = families()
    p = E.load_panel()
    e0 = p.idx(E.EVAL_START)
    slip = E.slippage(p)
    regime200 = S.btc_regime(p, PR.FILTER["n"], PR.FILTER["band"])
    ids = {r["id"] for r in reg.load()}
    missing = [PR.test_id(f, k) for f, s in fams.items() for k in range(len(s["grid"])) if PR.test_id(f, k) not in ids]
    if missing:
        raise SystemExit(f"not pre-registered: {missing[:3]}")
    base_cache, sims = {}, {}
    for fam, spec in fams.items():
        for k, params in enumerate(spec["grid"]):
            key = (spec["base"], params["base_k"])
            if key not in base_cache:
                base_cache[key] = R.build(p, spec["base"], PR.FAMILIES[spec["base"]]["grid"][params["base_k"]], regime200)[0]
            w, red = X.apply(p, base_cache[key], params["exit"], params["param"])
            sim = E.simulate(p, w, "hold", e0, slip=slip, reduce=red)
            rnd = R.random_entry(p, [x for x in sim["positions"] if x["entry_t"] >= e0], e0, sim["end_idx"], return_p=True)
            pv = rnd.get("p_value") if rnd and not rnd.get("error") else None
            sim["p_value"] = pv
            reg.set_result(PR.test_id(fam, k), pv, {"trades": len(sim["positions"]), "final_equity": round(float(sim["equity"][sim["end_idx"]]), 4)})
            sims.setdefault(fam, {})[k] = sim
            print(f"{PR.test_id(fam, k)} trades={len(sim['positions'])} eq={sim['equity'][sim['end_idx']]:.3f} p={pv} ({time.time() - t0:.0f}s)", flush=True)
    _, _, corr = reg.corrected()
    reg.render()
    wins = R.windows(p)
    repro = {"run_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), "code_commit": R.code_commit(), "prereg_commit": prereg_commit,
             "data_version": E.data_version(p.symbols), "data": f"{E.DATA_DIR} {E.day_str(int(p.days[0]))}..{E.day_str(int(p.days[-1]))}"}
    import hashlib
    import json
    summary = []
    for bname in BASES:
        names = [f for f in fams if f.startswith(f"X1-{bname}-")]
        res = [R.evaluate_family(p, f, sims[f], wins, corr, "X1 exit overlay; base rule unchanged", families=fams) for f in names]
        cfg = hashlib.sha256(json.dumps({f: fams[f] for f in names}, sort_keys=True).encode()).hexdigest()[:16]
        R.write_result(bname.lower(), res, dict(repro, config_hash=cfg), prefix="X1")
        summary += res
        print(bname, [(r["family"], r["label"]) for r in res], flush=True)
    write_summary(summary, repro, reg)
    print(f"done in {time.time() - t0:.0f}s", flush=True)


def write_summary(res, repro, reg):
    from research.r1 import run_r1 as R
    n, n_p, corr = reg.corrected()
    passed = sum(1 for v in corr.values() if v["passes_fdr"])
    robust = [r for r in res if r["label"] == "ROBUST"]
    L = ["# X1 exits summary (master plan V4; development window 2019-01-01..2026-07-07; lockbox NOT opened)", "",
         f"Run {repro['run_at_utc']} UTC | code {repro['code_commit']} | prereg {repro['prereg_commit']} | data {repro['data_version']}", "",
         ("**No exit variant is ROBUST** (ROBUST needs the lockbox, not opened)." if not robust else "ROBUST: " + ", ".join(r["family"] for r in robust)), "",
         "Base results for comparison (R1, same OOS): R1-DON +5638 %, max DD -65.8 %, Sharpe 1.41; R1-TSM-F +5428 %, max DD -43.5 %, Sharpe 1.58; BTC buy-and-hold +118 %, -76.6 %.", "",
         "| Family | Label | OOS return % | OOS max DD % | OOS Sharpe | OOS trades | Trades/day | Fee share % | Random pct (PF/ret) | MC ruin % | MC 95% DD % | Failed checks |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        o, rnd, mc = r["oos"], r["benchmarks"]["random_entry_oos"] or {}, r["monte_carlo"]
        L.append(f"| {r['family']} | **{r['label']}** | {o['total_return_pct']} | {o['max_drawdown_pct']} | {o['sharpe']} | {o['trades']} | {o['trades_per_day']} | "
                 f"{o['costs_share_of_gross_pnl_pct']} | {R.fnum(rnd.get('percentile_pf'), 1)}/{R.fnum(rnd.get('percentile_return'), 1)} | "
                 f"{R.fnum(mc.get('risk_of_ruin_pct'))} | {R.fnum(mc.get('worst_drawdown_95_pct'))} | {'; '.join(k for k, v in r['checks'].items() if not v)} |")
    L += ["", f"Register: {n} tests, {n_p} with a p-value, {passed} pass BH q = 0.05 over all of them.",
          "Same limitations as R1 (survivorship-biased 20-coin universe, trade-level random entry ignores size).", "",
          "## Hinglish", "",
          "Exit ke teen tareeke (ATR trailing stop, time stop, 50 % partial profit + break-even) DON aur TSM-F par pehle register karke test kiye. "
          "Lockbox nahi khola, isliye koi bhi ROBUST nahi ho sakta. Kuch bhi live me on nahi kiya gaya.", ""]
    open(os.path.join(R.OUT_DOCS, "X1_SUMMARY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "register":
        from data_platform import test_register as reg
        print("registered", register_all(sys.argv[2]), "render", reg.render())
    elif cmd == "run":
        run(sys.argv[2])
    else:
        print("usage: register <commit> | run <commit>")
