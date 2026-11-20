"""Grand plan R6 / R10 / R11: write docs/RESEARCH_INTEGRITY_REPORT.md and docs/SURVIVORSHIP.md from the stored result files (every
number comes from docs/backtests/results/grand_*.json). Usage: python -m research.grand.report"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from research import survivorship as SV  # noqa: E402

RES = "docs/backtests/results"


def pct(x, d=1):
    return "-" if x is None else f"{x * 100:.{d}f} %"


def num(x, d=2):
    return "-" if x is None else f"{x:.{d}f}"


def main(lab_fee_rows=None):
    I = json.load(open(os.path.join(RES, "grand_integrity.json"), encoding="utf-8"))
    E = json.load(open(os.path.join(RES, "grand_s43_s44.json"), encoding="utf-8"))
    s = I["summary"]
    L = ["# Research integrity report (Grand plan R6, R10, R11)\n",
         "Report only. No official verdict, frozen config, MAIN row or LAB membership was changed. Every number below is read from "
         "`docs/backtests/results/grand_integrity.json` and `grand_s43_s44.json` (generator: `python -m research.grand.report`).\n",
         "## Plain summary (Hinglish)\n",
         f"- 42 purani library strategies ko teen naye tests se guzara: Deflated Sharpe (kitni strategies try hui, uska hisaab), "
         f"walk-forward folds, aur sakht cost model. **{s['dsr_pass']} / 42** DSR test paas karti hain. "
         f"Sakht costs ke baad **{s['net_positive_r4']} / 42** net positive hain; costs se pehle (gross) {s['gross_positive']} / 42 positive thin.",
         f"- {s['wf_70pct']} / 42 strategies 70 % ya zyada walk-forward folds mein positive hain.",
         f"- Overfit-suspect (design mein theek, lockbox mein kharab): {s['overfit_suspect']}. Baaki zyada tar strategies design mein bhi kharab thin, "
         "isliye unhein 'overfit' nahi, seedha 'edge nahi hai' kehna sahi hai.",
         f"- Do nayi pre-registered strategies: **S43 = {E['results']['GP-S43']['verdict']}**, **S44 = {E['results']['GP-S44']['verdict']}**. "
         "Dono BTC buy-and-hold ke Sharpe ko nahi hara sakin aur DSR / PBO / walk-forward tests mein fail hui. Koi LAB-6 nahi bana (sirf PASS wali jaati).",
         "- Costs bahut bada farq dalte hain: neeche fee-drag table dekhein.\n",
         "## R6 method\n",
         f"- Data: stored trades of the 42 g1 strategies (`D:\\sindhu_g1_run\\trades`), window {I['window'][0]} .. {I['window'][1]}, lockbox from {I['lockbox_from']}.",
         "- Daily series: each trade's P&L on its exit day; strategy book = sum over coins / (1000 USD x coins traded).",
         "- R4 costs: each trade re-costed with `research/execution.cost_per_side` (liquidity + volatility buckets + square-root impact; floor 0.15 % per side); "
         "only extra cost above the engine's own cost is added, never less.",
         f"- DSR: trials = {I['n_trials']} (every config ever opened in `LOCKBOX_REGISTER.json`). Main column: V[SR] = 1/(T-1), the variance of the "
         f"Sharpe estimator under the null of no skill (SR0 = {num(I['sr0_per_obs_null'], 4)} per day, about {num(I['sr0_per_obs_null'] * 365 ** 0.5)} annualised). "
         f"Also computed: V[SR] = cross-sectional variance of the 42 per-day Sharpes ({num(I['var_sharpe_per_obs'], 4)}, SR0 = {num(I['sr0_per_obs'], 2)} per day): "
         "that bar is impossible to pass because the spread comes from cost drag, so it is shown only as 'DSR (x-sec)' in the JSON.",
         f"- PBO (CSCV, S = {I['library_pbo']['n_splits']}, {I['library_pbo']['n_combinations']:,} combinations) over the 42-strategy library: "
         f"**{num(I['library_pbo']['pbo'], 3)}**. Meaning: picking the best in-sample strategy almost always picks one that is also above the median "
         "out-of-sample. That is NOT good news here: the ranking is driven by cost drag (low-frequency strategies lose less), and even the best "
         "strategy loses money. PBO measures selection stability, not profitability.",
         "- Walk-forward: 6 consecutive ~2-month test folds (nothing is fitted; train = 0).\n",
         "## R6 per strategy (sorted by Sharpe after R4 costs)\n",
         "| strategy | TF | verdict | trades | Sharpe (R4) | max DD | DSR | WF folds + | gross | net (engine) | net (R4) | fee drag | overfit suspect |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(I["strategies"], key=lambda r: -r["sharpe_r4"]):
        L.append(f"| {r['name'][:48]} | {r['tf']} | {r['verdict']} | {r['trades']} | {num(r['sharpe_r4'])} | {pct(r['maxdd_r4'])} | {num(r['dsr'], 3)} | "
                 f"{pct(r['wf_share_positive'], 0)} | {pct(r['gross_total'])} | {pct(r['net_total_engine'])} | {pct(r['net_total_r4'])} | "
                 f"{pct(r['fee_drag_share'], 0) if r['fee_drag_share'] is not None else '-'} | {'yes' if r['overfit_suspect'] else ''} |")
    L += ["\nFee drag = (gross - net) / |gross|: the share of the gross result eaten by costs (above 100 % = costs turned a gain into a loss).\n",
          "## R7-R10: pre-registered S43 and S44\n",
          f"Pre-registration: `{E['prereg']}`, commit `{E['prereg_commit']}` (original text committed first in f570557; amendment A1 before any data run). "
          f"Code commit of the run: `{E['code_commit']}`. Window {E['window'][0]} .. {E['window'][1]}, daily data, R4 costs, account {E['account_usd']:,.0f} USD. "
          "One run each, enforced by the lockbox register.\n"]
    for sid, v in E["results"].items():
        m, b = v["metrics"], v["btc"]
        L += [f"### {sid} - {'S43 relative-strength rotation' if sid == 'GP-S43' else 'S44 dip-in-uptrend'}: **{v['verdict']}**\n",
              f"Net: CAGR {pct(m.get('cagr'))}, Sharpe {num(m.get('sharpe'))}, max DD {pct(m.get('maxdd'))}, trades {m['trades']}, average exposure "
              f"{pct(m['exposure_mean'], 0)}. Gross total {pct(m.get('gross_total'))} vs net total {pct(m.get('total'))} (costs took {pct(m.get('cost_drag'))} of capital growth). "
              f"BTC buy-and-hold: CAGR {pct(b.get('cagr'))}, Sharpe {num(b.get('sharpe'))}, max DD {pct(b.get('maxdd'))}.\n",
              "| # | criterion | result | pass |", "|---|---|---|---|"]
        for c in v["criteria"]:
            val = c["value"]
            if isinstance(val, dict):
                val = ", ".join(f"{k} {num(x, 3) if isinstance(x, float) else x}" for k, x in val.items())
            elif isinstance(val, float):
                val = num(val, 3)
            extra = f" (original rule: {num(c['original_rule_value'], 3)}, {'pass' if c['original_rule_pass'] else 'fail'})" if "original_rule_value" in c else ""
            L.append(f"| {c['id']} | {c['name']} | {val}{extra} | {'PASS' if c['pass'] else 'FAIL'} |")
        L.append("\nNeighbourhood (" + ", ".join(v["neighbourhood"][0]["config"].keys()) + "): "
                 + "; ".join(f"{tuple(n['config'].values())} Sharpe {num(n['sharpe'])} total {pct(n['total'], 0)}" for n in v["neighbourhood"]) + ".\n")
        if sid == "GP-S43":
            L.append("Survivorship risk: YES (multi-coin universe chosen in 2026; see `docs/SURVIVORSHIP.md`).\n")
    L += ["**Verdict in plain words:** both new strategies FAILED their pre-registered tests. S44 has a much smaller drawdown than BTC, but its return and "
          "Sharpe are lower and the deflated Sharpe is far below 0.95. S43 roughly matches BTC's drawdown with half its Sharpe. They are not re-tuned and not re-run. "
          "No LAB-6 wallet was created because nothing passed.\n",
          "## R11 fee drag for LAB wallets\n"]
    if lab_fee_rows:
        L += ["| wallet | fees paid (USD, paper) | open positions | closed trades | realised P&L |", "|---|---|---|---|---|"]
        L += [f"| {r['wallet_id']} | {r['fees']:.4f} | {r['open']} | {r['closed']} | {r['pnl']:.4f} |" for r in lab_fee_rows]
        L.append("\nLAB wallets started on 2026-11-19; fees so far are entry fees of the first positions. Gross vs net per closed trade will fill in as trades close.\n")
    else:
        L.append("LAB fee drag is served live by the app (Research > Fee drag) from lab_trades / lab_wallet_positions.\n")
    open("docs/RESEARCH_INTEGRITY_REPORT.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

    rep = E.get("survivorship") or SV.report()
    S = ["# Survivorship-bias check (Grand plan R5)\n",
         "Module `research/survivorship.py`. Report + flag only.\n",
         "## What the free data has",
         f"- Binance public archive daily klines on disk: {rep['coins_in_archive']} coins, including coins whose trading later stopped: "
         + ", ".join(rep["ended_before_2026_10"]) + ".",
         "- Known events handled:"] + [f"  - {k}: {v}" for k, v in rep["known_events"].items()] + [
         "- Gap rule: a gap of more than 5 days in a coin's daily bars = delisted at the gap start; later bars are ignored (re-used tickers).\n",
         "## What is missing (cannot be fixed with free data)"] + [f"- {x}" for x in rep["not_available_free"]] + [
         "\n## Rule",
         "Every multi-coin result carries `survivorship_risk = true` in the experiments ledger (all 42 g1 strategies and S43). Single-asset BTC / ETH "
         "results (S44, S-A-vt) do not. A multi-coin PASS would need a survivorship-free universe before it could be trusted.\n"]
    open("docs/SURVIVORSHIP.md", "w", encoding="utf-8").write("\n".join(S) + "\n")


if __name__ == "__main__":
    rows = json.loads(sys.argv[1]) if len(sys.argv) > 1 else None
    main(rows)
