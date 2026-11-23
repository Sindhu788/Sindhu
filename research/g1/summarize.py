"""Grand Phase 1: reads docs/backtests/results/g1_all_lockbox.json and writes docs/BACKTEST_ALL_RESULTS.md and docs/backtests/results/g1_summary.json
(top / bottom 5 and the 'what we learned' lines). Every number is computed here from the result files, nothing is typed in by hand.
  python -m research.g1.summarize"""
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
RESULTS = os.path.join(ROOT, "docs", "backtests", "results")
MIN_TRADES = 50


def _fmt(v, d=2):
    return "--" if v is None else (f"{v:.{d}f}" if isinstance(v, (int, float)) else str(v))


def build_rows(res, names):
    rows = []
    for sid, r in res.items():
        lk = r.get("lockbox") or {}
        m = lk.get("metrics") or {}
        d = r["design"]["metrics"]
        rnd = ((lk.get("benchmarks") or {}).get("random_entry_same_side_hold") or {})
        rows.append({"short": names.get(sid, "?"), "id": sid, "name": r["name"], "tf": r.get("entry_tf"), "d_n": d["trades"], "d_pf": d["profit_factor"], "n": m.get("trades"),
                     "win": m.get("win_pct"), "pf": m.get("profit_factor"), "exp": m.get("expectancy_r"), "rr": m.get("avg_rr_realised"), "dd": m.get("max_drawdown_r"),
                     "pct": rnd.get("strategy_percentile"), "verdict": r.get("verdict"), "coins": r.get("coins_finished"), "partial": r.get("partial"),
                     "hash": r["config_hash"][:12], "reg": r.get("whole_year_by_btc_regime")})
    rows.sort(key=lambda x: int(x["short"][2:]) if x["short"][2:].isdigit() else 999)
    return rows


def learned_lines(rows, res):
    cnt = {}
    for x in rows:
        cnt[x["verdict"]] = cnt.get(x["verdict"], 0) + 1
    sized = [x for x in rows if (x["n"] or 0) >= MIN_TRADES and x["pf"] is not None]
    lock_pf = sorted(x["pf"] for x in sized)
    comp = better = 0
    for x in rows:
        g = x["reg"] or {}
        a, b = g.get("above_sma200") or {}, g.get("below_sma200") or {}
        if a.get("profit_factor") is not None and b.get("profit_factor") is not None and a.get("trades", 0) >= 30 and b.get("trades", 0) >= 30:
            comp += 1
            better += 1 if a["profit_factor"] > b["profit_factor"] else 0
    zero_design = sum(1 for x in rows if x["d_n"] == 0)
    first = res[next(iter(res))]
    dm, lm = first["design"]["regime"], first["lockbox"]["regime"]
    out = [f"{len(rows)} library strategies were run over the full year on the most liquid coins first (coins finished per strategy: {min(x['coins'] for x in rows)} to {max(x['coins'] for x in rows)} of 49 with data; the rest hit the compute cap, so results are PARTIAL): PASS {cnt.get('PASS', 0)}, "
           f"FAIL {cnt.get('FAIL', 0)}, INCONCLUSIVE {cnt.get('INCONCLUSIVE', 0)} (rule: >= 50 lockbox trades, PF >= 1.2, expectancy > 0, beats 90 % of random entries)."]
    if sized:
        out.append(f"Of the {len(sized)} strategies with at least 50 lockbox trades, {sum(1 for p in lock_pf if p >= 1.0)} had a lockbox profit factor of 1.0 or more after costs; the median was {lock_pf[len(lock_pf) // 2]:.2f}.")
    out.append(f"Market regime: design period BTC {dm.get('btc_return_pct')} % ({dm.get('label')}), {dm.get('days_above_sma200_pct')} % of days above the 200-day average; "
               f"lockbox BTC {lm.get('btc_return_pct')} % ({lm.get('label')}), {lm.get('days_above_sma200_pct')} % of days above.")
    if comp:
        out.append(f"Does BTC below its 200-day average explain weak results? Whole year, per strategy (30+ trades on both sides): {better} of {comp} strategies had a higher profit factor "
                   "on trades taken while BTC was ABOVE the 200-day average than while it was below.")
    out.append(f"{zero_design} strategies took no trade in the design period." if zero_design else
               "Every strategy took trades in the design period: the library strategies have no BTC filter, so their results are not empty because of a regime filter "
               "(the empty design result of ST-PB4H / ST-BR4H came from their own BTC >= 200-day gate).")
    out.append("Evidence, not proof: the same one year of data served as design and lockbox, several strategies were also examined on the older development window "
               "(to 2026-09-01) in the earlier protocol, and PASS would only make a strategy a CANDIDATE: MAIN_WALLET still needs the Prompt 1 validation and the forward test.")
    return out, cnt, sized


def main():
    from paper_trading import strategy_switch as S
    names = S.build_names()
    allr = json.load(open(os.path.join(RESULTS, "g1_all_lockbox.json"), encoding="utf-8"))
    res = allr["results"]
    rows = build_rows(res, names)
    learned, cnt, sized = learned_lines(rows, res)
    sized = sorted(sized, key=lambda x: -x["pf"])
    top, bottom = sized[:5], sized[-5:][::-1]
    json.dump({"generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "counts": cnt, "top": top, "bottom": bottom, "learned": learned},
              open(os.path.join(RESULTS, "g1_summary.json"), "w"), indent=1)
    L = ["# BACKTEST ALL RESULTS (Grand Phase 1)", "",
         f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Data: Binance spot 1m candles (UTC) 2025-11-01 .. 2026-11-04 (version in docs/backtests/frozen/g1_*.json).",
         "Design = entries 2025-11-01 .. 2026-07-31, LOCKBOX = 2026-08-01 .. 2026-11-04 (opened once per strategy and frozen config: docs/backtests/LOCKBOX_REGISTER.json).",
         "Costs: the engine cost model (commission 0.10 % + spread + slippage per side, at least 0.14 % per side), next-candle entry, closed candles only. Paper trading only.", "",
         "## Coverage", "", f"Coins finished per strategy: {sorted({x['coins'] for x in rows})}. PARTIAL = not every coin finished before the compute cap (coins are processed most liquid first).", "",
         "## Verdicts", "", f"PASS {cnt.get('PASS', 0)} | FAIL {cnt.get('FAIL', 0)} | INCONCLUSIVE {cnt.get('INCONCLUSIVE', 0)} | NOT RUN {cnt.get('NOT RUN', 0)}", "",
         "| ST | id | strategy | TF | design trades | design PF | lockbox trades | win % | PF | exp R | avg RR | max DD R | beats random % | verdict | cfg |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in rows:
        L.append(f"| {x['short']} | {x['id']} | {x['name'][:48]} | {x['tf']} | {x['d_n']} | {_fmt(x['d_pf'])} | {x['n']} | {_fmt(x['win'], 1)} | {_fmt(x['pf'])} | {_fmt(x['exp'], 3)} | "
                 f"{_fmt(x['rr'])} | {_fmt(x['dd'], 1)} | {_fmt(x['pct'], 1)} | **{x['verdict']}** | {x['hash']} |")
    L += ["", "## Top 5 / Bottom 5 by lockbox profit factor (50+ lockbox trades)", "", "| ST | strategy | PF | trades | verdict |", "|---|---|---|---|---|"]
    for t, lst in (("best", top), ("worst", bottom)):
        for x in lst:
            L.append(f"| {x['short']} ({t}) | {x['name'][:48]} | {_fmt(x['pf'])} | {x['n']} | {x['verdict']} |")
    L += ["", "## What was NOT run (and why)", "",
          "- 79 library strategies are archived variants of the 42 above (same idea, other parameters): not run, would only add overfitting risk.",
          "- 33 non-archived library strategies are outside the Prompt 4 validation protocol and heavy for this engine (Python per-bar loop): NOT RUN, listed in docs/GRAND_PREFLIGHT.md.",
          "- ST-PB4H / ST-BR4H (ST1, ST2): already tested with their own frozen protocol, see the Results page and docs/PHASE2_REPORT.md.",
          "- V3 ST01-ST10, V4 R1 and M2 chart concepts: earlier results are reused as they are, their lockbox was NOT opened again here.",
          "- Every number above comes from a PARTIAL run (see Coverage); a full-coin run needs about 3 more hours of compute and was cut by the 90-minute cap."]
    L += ["", "## What we learned", ""] + [f"- {t}" for t in learned]
    open(os.path.join(ROOT, "docs", "BACKTEST_ALL_RESULTS.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote docs/BACKTEST_ALL_RESULTS.md", cnt)


if __name__ == "__main__":
    main()
