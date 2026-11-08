"""Master plan V3: turn ST1-ST10 simulation results into honest verdicts (V1 benchmarks, V2 walk-forward, V3 register + FDR).

Input per strategy: for every grid combination k, the list of trades from research.run_st (entry/exit prices and bar positions in the
entry-timeframe frame) and the entry-timeframe close frames per symbol (development window only).
Costs: fee 0.1 % + slippage 0.05 % per side on every trade (benchmarks_v3.net_return; never lower).
Per combination: stats on the whole development window and a one-sided random-entry p-value (share of >= 1,000 random-entry runs with
a profit factor at least as high) - that p-value is written to docs/TEST_REGISTER.json. The FDR correction then runs over EVERY
registered test (project rigor.bh_fdr, q = 0.05, unchanged).
Class (labelled "V3 class": FDR + V1/V2 rules; the legacy backtest validator was not run on these simulations):
  INSUFFICIENT_DATA  fewer than 100 trades for the walk-forward choice on the development window
  ROBUST             chosen combination passes FDR AND beats buy-and-hold AND sits above the random 95th percentile AND walk-forward
                     OOS PF > 1 AND not overfit
  FRAGILE            OOS PF > 1 (or beats a benchmark) but at least one ROBUST condition fails
  FAILED             otherwise
Nothing here promotes anything: promotion to the MAIN_WALLET is the owner's decision."""
import math

from backtest_engine import benchmarks_v3 as bm
from data_platform import test_register as reg
from research import walk_forward_v3 as wf


def with_net(trades):
    out = []
    for t in trades:
        t = dict(t)
        t["net"] = bm.net_return(t["entry_price"], t["exit_price"], bm.DEFAULT_FEE_PCT, bm.DEFAULT_SLIPPAGE_PCT)
        out.append(t)
    return out


def _ms(t, key):
    v = t[key]
    if isinstance(v, (int, float)):
        return int(v)
    import pandas as pd
    return int(pd.Timestamp(v).timestamp() * 1000)


def window_stats(trades, start_ms, end_ms):
    sel = [t for t in trades if start_ms <= _ms(t, "entry_time") < end_ms]
    s = bm.trade_stats(sel) if sel else {"n": 0, "profit_factor": None, "total_return": 0.0}
    return {"pf": s.get("profit_factor"), "n": s.get("n", 0), "net_return": s.get("total_return", 0.0), "trades": sel}


def analyze(spec_id, grid, trades_by_combo, closes_by_symbol, ohlc_by_symbol, max_hold_ms, n_runs=1000, register_path=reg.REGISTER):
    """trades_by_combo: {k: [trade, ...]} (raw, no costs). Returns a result dict; registers p-values (tests must already be registered
    under ids f"v3:{spec_id}:{k}" BEFORE the simulations ran)."""
    trades_by_combo = {int(k): with_net(v) for k, v in trades_by_combo.items()}
    per_combo = {}
    for k, params in enumerate(grid):
        tr = trades_by_combo.get(k, [])
        full = window_stats(tr, wf.DEV_START_MS, wf.DEV_END_MS)
        p = None
        if len(tr) >= 10:
            try:
                rb = bm.random_entry_benchmark(tr, ohlc_by_symbol, n_runs=n_runs)
                p = max(0.0, min(1.0, 1 - rb["percentile_pf"] / 100.0))
                per_combo[k] = {"params": params, "n": full["n"], "pf": full["pf"], "random_pct_pf": rb["percentile_pf"],
                                "random_pct_return": rb["percentile_return"], "p": p}
            except Exception as e:                       # e.g. trades that cannot be re-placed at random
                per_combo[k] = {"params": params, "n": full["n"], "pf": full["pf"], "random_error": str(e)[:120], "p": None}
        else:
            per_combo[k] = {"params": params, "n": full["n"], "pf": full["pf"], "p": None}
        reg.set_result(f"v3:{spec_id}:{k}", p, {"n": full["n"], "pf": full["pf"]}, path=register_path)

    def evaluate(params, start, end):
        k = grid.index(params)
        return window_stats(trades_by_combo.get(k, []), start, end)

    walk = wf.run(grid, evaluate, purge_ms=max_hold_ms)
    chosen = max(walk["windows"], key=lambda w: w["test"][0])["chosen"] if walk["windows"] else grid[0]
    kc = grid.index(chosen)
    chosen_trades = trades_by_combo.get(kc, [])
    cmp_ = None
    if chosen_trades:
        try:
            cmp_ = bm.compare(chosen_trades, ohlc_by_symbol, n_runs=n_runs)
        except Exception as e:
            cmp_ = {"error": str(e)[:200]}
    _, _, corr = reg.corrected(path=register_path)
    fdr_ok = bool(corr.get(f"v3:{spec_id}:{kc}", {}).get("passes_fdr"))
    oos_pf = walk["oos_pf"]
    n_chosen = per_combo[kc]["n"]
    beats_bh = bool(cmp_ and cmp_.get("beats_buy_and_hold"))
    beats_rand = bool(cmp_ and cmp_.get("beats_random"))
    if n_chosen < 100:
        cls = "INSUFFICIENT_DATA"
    elif fdr_ok and beats_bh and beats_rand and oos_pf is not None and oos_pf > 1 and not walk["overfit"]:
        cls = "ROBUST"
    elif (oos_pf is not None and oos_pf > 1) or beats_bh or beats_rand:
        cls = "FRAGILE"
    else:
        cls = "FAILED"
    # V4 V3-VAL: ROBUST / FRAGILE need both benchmark results and the register entry, else INSUFFICIENT_DATA (stricter only).
    from data_platform import evidence_gate
    bench = {"buy_and_hold": (cmp_ or {}).get("buy_and_hold"), "random_entry": (cmp_ or {}).get("random_entry")}
    cls, missing = evidence_gate.enforce(cls, bench, f"v3:{spec_id}:{kc}", register_path)
    return {"spec_id": spec_id, "class": cls, "evidence_missing": missing, "chosen": chosen, "chosen_k": kc, "per_combo": per_combo, "walk_forward": walk,
            "compare": {k: v for k, v in (cmp_ or {}).items() if k not in ("buy_and_hold_equity",)}, "fdr_pass": fdr_ok}


def fmt(x, d=2):
    if x is None:
        return "-"
    if isinstance(x, float) and not math.isfinite(x):
        return "inf"
    return f"{x:.{d}f}" if isinstance(x, float) else str(x)
