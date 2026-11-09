"""Master plan V4 R1: run the pre-registered strategies (research/r1/prereg.py, docs/strategies_v4/PREREG.md) and write the results.

  D:/sindhu_venv_bt/Scripts/python.exe -m research.r1.run_r1 register <prereg_commit>   # once, right after the prereg commit
  D:/sindhu_venv_bt/Scripts/python.exe -m research.r1.run_r1 run                        # backtests + results (laptop, background)
Development window only; the lockbox (2026-07-08 .. 2026-11-04) is never opened. Nothing is promoted or enabled anywhere."""
import json
import math
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DOCS = os.path.join(ROOT, "docs", "strategies_v4")
WF_TEST_YEARS = (2021, 2022, 2023, 2024, 2025, 2026)
SWITCH_CHARGE = 0.005
N_RANDOM = 1000
RANDOM_SEED = 7


def code_commit():
    try:
        h = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=20).stdout.strip()
        dirty = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "research", "data_platform"], capture_output=True,
                               text=True, timeout=20).stdout.strip()
        return h + ("+dirty" if dirty else "")
    except Exception:
        return "unknown"


def build(p, fam, params, regime200):
    from research.r1 import prereg as PR, strategies as S
    spec = PR.FAMILIES[fam]
    reg = regime200 if spec.get("filter") else None
    b = spec["builder"]
    if b == "donchian":
        return S.donchian(p, params["n"], params["m"], reg)
    if b == "tsmom":
        return S.tsmom(p, params["lookback"], params["target_vol"], reg)
    if b == "regime_alone":
        return S.regime_alone(p, params["n"], params["band"])
    if b == "xsmom":
        return S.xsmom(p, params["lookback"], params["hold"], reg)
    if b == "ensemble":
        return S.ensemble(p, params["target_vol"])
    raise ValueError(b)


def windows(p):
    from research.r1 import engine as E
    out = []
    for y in WF_TEST_YEARS:
        a = p.idx(f"{y}-01-01")
        b = min(p.idx(f"{y + 1}-01-01") - 1, len(p.days) - 1)
        out.append({"year": y, "train": (p.idx(f"{y - 2}-01-01"), a - 1), "test": (a, b),
                    "test_dates": (E.day_str(int(p.days[a])), E.day_str(int(p.days[b])))})
    return out


def sharpe(r):
    sd = float(np.std(r, ddof=1)) if len(r) > 1 else 0.0
    return float(np.mean(r)) / sd * math.sqrt(365) if sd > 0 else 0.0


def bm_trades(p, positions):
    """engine positions -> benchmarks_v3 trades (positional bars in each symbol's own frame; entry bar = signal day)."""
    import pandas as pd
    frames, local_days = {}, {}
    for j, s in enumerate(p.symbols):
        ok = ~np.isnan(p.c[:, j])
        idx = pd.to_datetime(p.days[ok], unit="ms", utc=True)
        frames[s] = pd.DataFrame({"close": p.c[ok, j]}, index=idx)
        local_days[s] = p.days[ok]
    out = []
    for x in positions:
        d = local_days[x["coin"]]
        e_day = p.days[x["entry_t"] - 1]
        x_day = p.days[x["exit_t"] - 1] if x.get("exit_kind") == "open" else p.days[x["exit_t"]]
        ei = int(np.searchsorted(d, e_day, side="right") - 1)
        xi = int(np.searchsorted(d, x_day, side="right") - 1)
        if ei < 0:
            ei = 0
        out.append({"symbol": x["coin"], "entry_i": ei, "exit_i": max(ei, xi), "entry_price": x["entry_price"], "exit_price": x["exit_price"]})
    return out, frames


def random_entry(p, positions, a, b, return_p=False):
    from backtest_engine import benchmarks_v3 as bm
    from research.r1 import engine as E
    if not positions:
        return None
    tr, frames = bm_trades(p, positions)
    used = {t["symbol"] for t in tr}
    import pandas as pd                                       # fix after run 1: tz-aware bounds (frames have a UTC index)
    start, end = pd.Timestamp(int(p.days[max(0, a - 1)]), unit="ms", tz="UTC"), pd.Timestamp(int(p.days[b]), unit="ms", tz="UTC")
    try:
        r = bm.random_entry_benchmark(tr, {s: frames[s] for s in used}, n_runs=N_RANDOM, seed=RANDOM_SEED, start=start, end=end,
                                      return_runs=return_p)
    except Exception as e:
        return {"error": str(e)[:200]}
    out = {k: r[k] for k in ("n_runs", "seed", "n_trades", "strategy_profit_factor", "strategy_total_return", "percentile_pf",
                             "percentile_return", "inside_central_90")}
    out["pf_dist"] = {k: r["pf_dist"][k] for k in ("p5", "p50", "p95")}
    out["return_dist"] = {k: r["return_dist"][k] for k in ("p5", "p50", "p95")}
    if return_p:
        out["p_value"] = float((np.sum(r["return_values"] >= r["strategy_total_return"]) + 1) / (r["n_runs"] + 1))
    return out


def btc_hold(p, a, b):
    from research.r1 import engine as E
    T, J = p.c.shape
    w = np.full((T, J), np.nan)
    w[:, :] = 0.0
    w[:, p.symbols.index("BTCUSDT")] = 1.0
    sim = E.simulate(p, w, "hold", a, end_idx=b)
    return E.series_metrics(sim["equity"], sim["gross"], a, b)


def fnum(x, d=2):
    if x is None:
        return "-"
    if isinstance(x, float) and not math.isfinite(x):
        return "inf"
    return f"{x:.{d}f}" if isinstance(x, (float, int)) and not isinstance(x, bool) else str(x)


def evaluate_family(p, fam, sims, wins, corr, regime_note, families=None):
    from data_platform import evidence_gate, monte_carlo_v4
    from research.r1 import engine as E, prereg as PR
    families = families or PR.FAMILIES
    grid = families[fam]["grid"]
    rows, oos_r, oos_g, oos_pos, prev_k, is_sh = [], [], [], [], None, []
    for w in wins:
        tr_a, tr_b = w["train"]
        scores = [sharpe(E.daily_returns(sims[k]["equity"], tr_a, tr_b)) for k in range(len(grid))]
        k = int(max(range(len(grid)), key=lambda i: (round(scores[i], 12), -i)))
        a, b = w["test"]
        r = E.daily_returns(sims[k]["equity"], a, b).copy()
        if prev_k is not None and k != prev_k:
            r[0] = (1 + r[0]) * (1 - SWITCH_CHARGE) - 1
        oos_r.append(r)
        oos_g.append(sims[k]["gross"][a:b + 1])
        oos_pos += [x for x in sims[k]["positions"] if a <= x["entry_t"] <= b]
        is_sh.append(scores[k])
        rows.append({"test_year": w["year"], "test": w["test_dates"], "chosen_k": k, "chosen": grid[k], "train_sharpe": round(scores[k], 3),
                     "test_return_pct": round(float(np.prod(1 + r) - 1) * 100, 2), "test_sharpe": round(sharpe(r), 3)})
        prev_k = k
    r = np.concatenate(oos_r)
    eq = np.cumprod(1 + r)
    s = np.concatenate([[1.0], eq])
    a0, b0 = wins[0]["test"][0], wins[-1]["test"][1]
    oos = {"period": f"{E.day_str(int(p.days[a0]))}..{E.day_str(int(p.days[b0]))}", "total_return_pct": round((eq[-1] - 1) * 100, 2),
           "sharpe": round(sharpe(r), 3), "max_drawdown_pct": round(float(np.min(s / np.maximum.accumulate(s) - 1)) * 100, 2),
           "exposure_pct": round(float(np.mean(np.concatenate(oos_g))) * 100, 1)}
    oos.update(E.position_stats(oos_pos, a0, b0))
    is_mean = float(np.mean(is_sh))
    overfit = bool((oos["sharpe"] < 0 and is_mean >= 1.0) or (is_mean > 0 and oos["sharpe"] < 0.5 * is_mean))
    btc = btc_hold(p, a0, b0)
    rnd = random_entry(p, oos_pos, a0, b0)
    mc = monte_carlo_v4.reshuffle([x["contribution"] for x in oos_pos])
    beats_btc = bool(oos["total_return_pct"] > btc["total_return_pct"] and oos["max_drawdown_pct"] > btc["max_drawdown_pct"])
    beats_rand = bool(rnd and not rnd.get("error") and rnd["percentile_pf"] > 95 and rnd["percentile_return"] > 95)
    chosen_ids = sorted({PR.test_id(fam, x["chosen_k"]) for x in rows})
    fdr_ok = all(corr.get(i, {}).get("passes_fdr") for i in chosen_ids)
    lockbox_passed = None                                    # NOT OPENED in this run
    checks = {"OOS net return > 0": oos["total_return_pct"] > 0, "walk-forward not overfit": not overfit,
              "beats BTC buy-and-hold (higher return AND smaller drawdown)": beats_btc,
              "beats random entry (> 95th pct for PF and return)": beats_rand, "FDR pass (every chosen setting)": fdr_ok,
              ">= 100 OOS trades": oos["trades"] >= 100, "lockbox passed": bool(lockbox_passed)}
    if oos["trades"] < 30:
        label = "TOO EARLY"
    elif oos["total_return_pct"] <= 0 or (not beats_btc and not beats_rand):
        label = "NO EDGE DEMONSTRATED"
    elif all(checks.values()):
        label = "ROBUST"
    else:
        label = "PROMISING BUT FRAGILE"
    label, missing = evidence_gate.enforce(label, {"buy_and_hold": btc, "random_entry": rnd}, PR.test_id(fam, rows[-1]["chosen_k"]),
                                           fallback="TOO EARLY")
    per_combo = []
    for k, params in enumerate(grid):
        sim = sims[k]
        e0 = p.idx("2019-01-01")
        m = E.series_metrics(sim["equity"], sim["gross"], e0, sim["end_idx"])
        m.update(E.position_stats(sim["positions"], e0, sim["end_idx"]))
        c = corr.get(PR.test_id(fam, k), {})
        per_combo.append({"id": PR.test_id(fam, k), "params": params, "eval_2019_2026": m, "p_value": sim.get("p_value"),
                          "passes_fdr": c.get("passes_fdr")})
    return {"family": fam, "name": families[fam]["name"], "label": label, "evidence_missing": missing, "checks": checks,
            "register_ids": [PR.test_id(fam, k) for k in range(len(grid))], "chosen_ids": chosen_ids,
            "walk_forward": rows, "is_sharpe_mean": round(is_mean, 3), "overfit": overfit, "oos": oos,
            "benchmarks": {"btc_buy_and_hold_oos": btc, "random_entry_oos": rnd}, "monte_carlo": mc, "per_combo": per_combo,
            "lockbox": "not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation)",
            "notes": regime_note}


HINGLISH = {"ROBUST": "sab shartein paas", "PROMISING BUT FRAGILE": "kuch achha dikha lekin sab shartein paas nahi",
            "NO EDGE DEMONSTRATED": "benchmark se behtar saabit nahi hua", "TOO EARLY": "abhi data/trades kam hain"}


def write_result(name, results, repro, prefix="R1"):
    os.makedirs(OUT_DOCS, exist_ok=True)
    body = {"result": name, "repro": repro, "families": results}
    path = os.path.join(OUT_DOCS, f"{prefix}_{name}_RESULT.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(body, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    L = [f"# {prefix} {name}: result (development window; lockbox NOT opened)", "",
         f"Run {repro['run_at_utc']} | code {repro['code_commit']} | config {repro['config_hash']} | data {repro['data_version']} | "
         f"prereg {repro['prereg_commit']}", ""]
    for r in results:
        o, b, rnd, mc = r["oos"], r["benchmarks"]["btc_buy_and_hold_oos"], r["benchmarks"]["random_entry_oos"] or {}, r["monte_carlo"]
        L += [f"## {r['family']} - {r['name']}", "", f"**Label (R3): {r['label']}**" + (f" (evidence missing: {r['evidence_missing']})" if r["evidence_missing"] else ""), "",
              f"Register ids: {', '.join(r['register_ids'])}. Lockbox: {r['lockbox']}.", "",
              "| Walk-forward OOS " + o["period"] + " | Strategy | BTC buy-and-hold |", "|---|---|---|",
              f"| Net return | {fnum(o['total_return_pct'])} % | {fnum(b['total_return_pct'])} % |",
              f"| Sharpe | {fnum(o['sharpe'])} | {fnum(b['sharpe'])} |",
              f"| Max drawdown | {fnum(o['max_drawdown_pct'])} % | {fnum(b['max_drawdown_pct'])} % |",
              f"| Exposure | {fnum(o['exposure_pct'], 1)} % | {fnum(b['exposure_pct'], 1)} % |", "",
              f"- OOS trades {o['trades']} (coins {o['coins']}), profit factor {fnum(o['profit_factor'])}, win rate {fnum(o['win_rate_pct'], 1)} %, "
              f"trades/day {fnum(o['trades_per_day'], 3)}, avg hold {fnum(o['avg_hold_days'], 1)} d, costs share of gross P&L {fnum(o['costs_share_of_gross_pnl_pct'], 1)} %",
              f"- Random entry ({rnd.get('n_runs', '-')} runs, same trades per coin + holding times): percentile PF {fnum(rnd.get('percentile_pf'), 1)}, "
              f"percentile return {fnum(rnd.get('percentile_return'), 1)}" + (f" (error: {rnd['error']})" if rnd.get("error") else ""),
              f"- Monte Carlo ({mc.get('n', '-')} reshuffles): risk of ruin {fnum(mc.get('risk_of_ruin_pct'))} %, 95 % worst drawdown {fnum(mc.get('worst_drawdown_95_pct'))} %"
              + ("" if mc.get("available") else f" - {mc.get('reason')}"),
              f"- In-sample (train) Sharpe mean {fnum(r['is_sharpe_mean'])}; overfit flag {r['overfit']}", "",
              "| Check | Pass |", "|---|---|"] + [f"| {k} | {'yes' if v else 'no'} |" for k, v in r["checks"].items()] + [
              "", "| Test year | Chosen | Train Sharpe | Test return % | Test Sharpe |", "|---|---|---|---|---|"] + [
              f"| {w['test_year']} | `{json.dumps(w['chosen'])}` | {w['train_sharpe']} | {w['test_return_pct']} | {w['test_sharpe']} |" for w in r["walk_forward"]] + [
              "", "| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |", "|---|---|---|---|---|---|---|---|---|"] + [
              f"| {c['id']} | `{json.dumps(c['params'])}` | {c['eval_2019_2026']['total_return_pct']} | {c['eval_2019_2026']['sharpe']} | "
              f"{c['eval_2019_2026']['max_drawdown_pct']} | {c['eval_2019_2026']['trades']} | {fnum(c['eval_2019_2026']['profit_factor'])} | "
              f"{fnum(c['p_value'], 4)} | {'yes' if c['passes_fdr'] else 'no'} |" for c in r["per_combo"]] + [
              "", f"Notes: {r['notes']}", "",
              f"Hinglish: {r['family']} ka nateeja **{r['label']}** - {HINGLISH.get(r['label'], '')}. Lockbox abhi khola nahi gaya, "
              "isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.", ""]
    L += ["Nothing here is promoted or enabled. Paper trading only; shadow mode (>= 2 weeks signals only) would come before any paper trade."]
    with open(os.path.join(OUT_DOCS, f"{prefix}_{name}_RESULT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return path


def run(prereg_commit):
    from data_platform import test_register as reg
    from research.r1 import engine as E, prereg as PR, strategies as S
    t0 = time.time()
    p = E.load_panel()
    print(f"panel {len(p.days)} days x {len(p.symbols)} coins, {E.day_str(int(p.days[0]))}..{E.day_str(int(p.days[-1]))}", flush=True)
    e0 = p.idx(E.EVAL_START)
    slip = E.slippage(p)
    regime200 = S.btc_regime(p, PR.FILTER["n"], PR.FILTER["band"])
    first_on = int(np.argmax(regime200 > 0)) if regime200.any() else None
    warm = int(np.argmax(~np.isnan(E.sma(p.c[:, [p.symbols.index("BTCUSDT")]], 200)[:, 0])))
    regime_note = (f"BTC 200-day average warm from {E.day_str(int(p.days[warm]))} (data loaded from {E.DATA_START}, trading from {E.EVAL_START}); "
                   f"regime first on {E.day_str(int(p.days[first_on])) if first_on is not None else 'never'}; "
                   f"share of evaluation days with the regime on: {round(float(regime200[e0:].mean()) * 100, 1)} %.")
    ids = {r["id"] for r in reg.load()}
    missing = [PR.test_id(f, k) for f, k, _ in PR.all_tests() if PR.test_id(f, k) not in ids]
    if missing:
        raise SystemExit(f"not pre-registered: {missing[:5]}... run `register` first")
    sims = {}
    for fam, k, params in PR.all_tests():
        w, mode = build(p, fam, params, regime200)
        sim = E.simulate(p, w, mode, e0, slip=slip)
        rnd = random_entry(p, [x for x in sim["positions"] if x["entry_t"] >= e0], e0, sim["end_idx"], return_p=True)
        pv = rnd.get("p_value") if rnd and not rnd.get("error") else None
        sim["p_value"] = pv
        reg.set_result(PR.test_id(fam, k), pv, {"trades": len(sim["positions"]), "final_equity": round(float(sim["equity"][sim["end_idx"]]), 4)})
        sims.setdefault(fam, {})[k] = sim
        print(f"{PR.test_id(fam, k)} trades={len(sim['positions'])} eq={sim['equity'][sim['end_idx']]:.3f} p={pv} ({time.time() - t0:.0f}s)", flush=True)
    _, _, corr = reg.corrected()
    reg.render()
    wins = windows(p)
    repro_base = {"run_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), "code_commit": code_commit(),
                  "prereg_commit": prereg_commit, "data_version": E.data_version(p.symbols),
                  "data": f"{E.DATA_DIR} {E.day_str(int(p.days[0]))}..{E.day_str(int(p.days[-1]))}, {len(p.symbols)} coins"}
    summary = []
    for name, fams in PR.RESULT_FILES.items():
        res = [evaluate_family(p, f, sims[f], wins, corr, regime_note) for f in fams]
        repro = dict(repro_base, config_hash="+".join(PR.config_hash(f) for f in fams))
        write_result(name, res, repro)
        summary += [(name, r) for r in res]
        print(name, [(r["family"], r["label"]) for r in res], flush=True)
    write_summary(summary, repro_base, regime_note, reg)
    print(f"done in {time.time() - t0:.0f}s", flush=True)


def write_summary(summary, repro, regime_note, reg):
    n, n_p, corr = reg.corrected()
    passed = sum(1 for v in corr.values() if v["passes_fdr"])
    robust = [r for _, r in summary if r["label"] == "ROBUST"]
    L = ["# R1 summary (master plan V4, development window 2019-01-01..2026-07-07; lockbox NOT opened)", "",
         f"Run {repro['run_at_utc']} UTC | code {repro['code_commit']} | prereg {repro['prereg_commit']} | data {repro['data_version']}", "",
         ("**No strategy is ROBUST.**" if not robust else f"ROBUST: {', '.join(r['family'] for r in robust)}") +
         " ROBUST also needs the lockbox, which was not opened in this run, so ROBUST was impossible by design.", "",
         "| Family | Name | Label | OOS return % | BTC B&H % | OOS max DD % | BTC max DD % | OOS Sharpe | OOS trades | Random pct (PF/ret) | MC ruin % | MC 95% DD % |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, r in summary:
        o, b, rnd, mc = r["oos"], r["benchmarks"]["btc_buy_and_hold_oos"], r["benchmarks"]["random_entry_oos"] or {}, r["monte_carlo"]
        L.append(f"| {r['family']} | {r['name']} | **{r['label']}** | {o['total_return_pct']} | {b['total_return_pct']} | {o['max_drawdown_pct']} | "
                 f"{b['max_drawdown_pct']} | {o['sharpe']} | {o['trades']} | {fnum(rnd.get('percentile_pf'), 1)}/{fnum(rnd.get('percentile_return'), 1)} | "
                 f"{fnum(mc.get('risk_of_ruin_pct'))} | {fnum(mc.get('worst_drawdown_95_pct'))} |")
    L += ["", f"Multiple testing: {n} tests in docs/TEST_REGISTER.json, {n_p} with a p-value; {passed} pass Benjamini-Hochberg q = 0.05 over all of them.", "",
          f"Warm-up: {regime_note}", "",
          "OOS = stitched walk-forward test years 2021..2026-07-07 (train = the 2 years before each test year, choice by train Sharpe).",
          "Benchmarks: BTC buy-and-hold over the same OOS period with the same costs; 1,000 random-entry runs with the same trades per coin and holding times.",
          "Limitations: universe = 20 coins chosen by their Nov-2026 rank (survivorship bias, optimistic for every long strategy); trade-level random entry ignores position size; "
          "Monte Carlo treats overlapping trades as sequential; Donchian and TSMOM daily were already tested in V2 on data that overlaps this window (counted again in the register).", "",
          "## Hinglish", "",
          ("Seedhi baat: in 5 strategies me se koi bhi ROBUST nahi hai. " if not robust else "") +
          "Har strategy ko pehle register kiya gaya (rules + parameter grid), phir purane data (2019 se July 2026) par fees aur slippage ke saath test kiya gaya, "
          "aur BTC buy-and-hold aur 1,000 random-entry runs se compare kiya gaya. Aakhri 120 din ka lockbox khola hi nahi gaya, isliye ROBUST abhi mumkin nahi tha. "
          "Jo 'PROMISING BUT FRAGILE' hai woh sirf agla test (lockbox, phir 2 hafte shadow mode) deserve karta hai - paisa lagane ka signal nahi. "
          "Live engine me kuch bhi on ya promote nahi kiya gaya.", ""]
    with open(os.path.join(OUT_DOCS, "R1_SUMMARY.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.path.insert(0, ROOT)
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "register":
        from research.r1 import prereg as PR
        from data_platform import test_register as reg
        print("registered", PR.register_all(sys.argv[2]), "new tests")
        print("render", reg.render())
    elif cmd == "run":
        run(sys.argv[2] if len(sys.argv) > 2 else "see PREREG.md")
    else:
        print("usage: register <prereg_commit> | run [prereg_commit]")
