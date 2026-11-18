"""Builds docs/P12_RESULTS.md + PNG charts from docs/backtests/results/p12_lockbox.json (read-only on results)."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from research.p12 import run as R

RES = "docs/backtests/results"; IMG = "docs/design/p12"
f = lambda x, p=1: "n/a" if x is None else f"{x*100:.{p}f}%"


def main():
    os.makedirs(IMG, exist_ok=True)
    lb = json.load(open(f"{RES}/p12_lockbox.json")); des = json.load(open(f"{RES}/p12_design.json"))
    btc = lb["baselines"]["BTC_buy_hold"]; ew = lb["baselines"]["EW_top20_monthly"]
    rows, verd = [], {}
    for vid, row in lb["results"].items():
        v, why = R.verdict(row, btc); verd[vid] = (v, why); m = row["main"]
        rows.append(f"| {vid} | **{v}** | {f(m['cagr'])} | {f(m['maxdd'])} | {m['sharpe']:.2f} | {m['sortino']:.2f} | {m['calmar']:.2f} | {f(m['exposure'],0)} | {m['turnover_per_year']:.1f} | {f(m['cost_drag_per_year'],2)} | {f(m['worst_month'])} | {f(row['cost_sens']['bnb'])} / {f(row['cost_sens']['x2'])} | {'; '.join(why) or '-'} |")
    out = ["# P12 results (paper only, lockbox 2020-01-01 .. 2023-10-31, baseline cost 0.15% per side)", "",
           "Pre-registration sha256 is in `docs/P12_STATE.md`; frozen configs in `docs/backtests/frozen/p12_frozen.json`. Verdicts follow `docs/P12_PREREG.md` only.", "",
           "## Verdict table (lockbox)", "| id | verdict | CAGR | max DD | Sharpe | Sortino | Calmar | exposure | turnover/yr | cost drag/yr | worst month | CAGR cheap/2x cost | reasons |", "|" + "---|" * 13]
    out += rows
    for k, b in [("BTC buy-and-hold", btc), ("EW top-20 monthly", ew)]:
        out.append(f"| {k} | baseline | {f(b['cagr'])} | {f(b['maxdd'])} | {b['sharpe']:.2f} | {b['sortino']:.2f} | {b['calmar']:.2f} | {f(b['exposure'],0)} | {b['turnover_per_year']:.1f} | {f(b['cost_drag_per_year'],2)} | {f(b['worst_month'])} | - | - |")
    out.append("| Cash | baseline | 0.0% | 0.0% | 0.00 | - | - | 0% | 0 | 0 | 0 | - | - |")
    out += ["", "## Per-year net returns and regimes (annualised return in the regime)", "| id | " + " | ".join(str(y) for y in range(2020, 2024)) + " | bull | bear | sideways | Sharpe diff vs BTC 95% CI | CAGR 95% CI |", "|" + "---|" * 10]
    for vid, row in list(lb["results"].items()) + [("BTC buy-and-hold", {"main": btc}), ("EW top-20", {"main": ew})]:
        m = row["main"]; py = m["per_year"]; rg = m["regime"]
        ci = m.get("ci_sharpe_diff"); cc = m.get("ci_cagr")
        out.append(f"| {vid} | " + " | ".join(f(py.get(str(y), py.get(y))) for y in range(2020, 2024)) + f" | {f(rg['bull']['ann_return'])} | {f(rg['bear']['ann_return'])} | {f(rg['sideways']['ann_return'])} | [{ci[0]:.2f}, {ci[1]:.2f}] | [{f(cc[0])}, {f(cc[1])}] |")
    out += ["", "## Design-period grid (2023-11..2026-10, Sharpe; pick by plateau)", "| variant | Sharpe by grid value | plateau score | pick |", "|---|---|---|---|"]
    for vid, v in des["variants"].items():
        out.append(f"| {vid} | " + ", ".join(f"{k}: {x:.2f}" for k, x in v["sharpe"].items()) + " | " + ", ".join(f"{k}: {x:.2f}" for k, x in v["plateau_score"].items()) + f" | {v['pick']} |")
    out += ["", "## Multiple-testing register", "23 strategy configs designed (S-A 6, S-B 4, S-C 6, S-D 6, S-E 1) + 3 baselines; 9 lockbox openings, each once. With 9 openings and no correction, about 0.45 false PASS is expected at a 5% level by chance alone. Any PASS must be read with that in mind.", ""]
    # charts
    plt.figure(figsize=(9, 4.5))
    for vid in lb["results"]:
        if vid in ("P12-SA", "P12-SB", "P12-SC", "P12-SD", "P12-SE"):
            r = pd.read_parquet(f"{RES}/p12_ret_{vid}.parquet")["ret"]; plt.plot((1 + r).cumprod(), label=vid, lw=1)
    for k in ("BTC_buy_hold", "EW_top20_monthly"):
        r = pd.read_parquet(f"{RES}/p12_ret_{k}.parquet")["ret"]; plt.plot((1 + r).cumprod(), label=k, lw=2, ls="--")
    plt.yscale("log"); plt.legend(fontsize=7); plt.title("Lockbox equity (log), net of costs"); plt.tight_layout(); plt.savefig(f"{IMG}/equity.png", dpi=110); plt.close()
    plt.figure(figsize=(9, 4.5))
    for vid in ("P12-SA", "P12-SB", "P12-SC", "P12-SE"):
        if vid in lb["results"]:
            r = pd.read_parquet(f"{RES}/p12_ret_{vid}.parquet")["ret"]; e = (1 + r).cumprod(); plt.plot(e / e.cummax() - 1, label=vid, lw=1)
    r = pd.read_parquet(f"{RES}/p12_ret_BTC_buy_hold.parquet")["ret"]; e = (1 + r).cumprod(); plt.plot(e / e.cummax() - 1, label="BTC buy-hold", lw=2, ls="--")
    plt.legend(fontsize=7); plt.title("Lockbox drawdown"); plt.tight_layout(); plt.savefig(f"{IMG}/drawdown.png", dpi=110); plt.close()
    out += ["![equity](design/p12/equity.png)", "![drawdown](design/p12/drawdown.png)", ""]
    # mission
    best = max(lb["results"].items(), key=lambda kv: kv[1]["main"]["cagr"])
    bc = best[1]["main"]["cagr"]; bd = (1 + max(bc, 0)) ** (1 / 365) - 1
    out += ["## Mission reality check (HYPOTHETICAL arithmetic, not a forecast; paper only)",
            f"Best lockbox CAGR among tested strategies: {best[0]} {f(bc)} per year (BTC buy-and-hold {f(btc['cagr'])}), i.e. about {f(bd, 3)} per day compounded.", "",
            "| account | $ per day at best CAGR | $ per day needed for $3 | daily % needed for $3 | gap |", "|---|---|---|---|---|"]
    for cap in (100, 1000, 10000):
        out.append(f"| ${cap:,} | ${cap*bd:.2f} | $3.00 | {3/cap*100:.2f}% | {('about %.1fx too low' % (3/(cap*bd)) if 3/(cap*bd) > 1.05 else 'target reached on paper (hypothetical)') if bd > 0 else 'strategy lost money'} |")
    out += ["", "Capital size matters: $3/day is 3% per day on $100 (impossible to sustain), 0.3% on $1,000, 0.03% on $10,000 (about 11% per year). A paper edge must first survive forward testing before any real-money thought.", "",
            "## What this does not prove", "- Survivorship: the candidate list was written with hindsight (direction: flatters results); delisted pairs only if the archive had them (see `P12_DATA_REPORT.md`).",
            "- Only 2020-2023 (one bear, one bull, one chop) plus 2023-2026 design data; few independent regimes.", "- Paper fills at next open with fixed costs, no liquidity or market impact, no taxes.",
            "- S-D carry ignores margin/liquidation and basis P&L; it is a LAB concept (MAIN is long-only spot).", "- Block-bootstrap CIs assume stationary dependence inside 20-day blocks."]
    out += ["", "## Interpretation (read with the caveats above)",
            "- Primary directional strategies: S-A FAIL (drawdown -49.7% vs the -46% limit, a narrow miss), S-B FAIL, S-C FAIL, S-E FAIL. The only directional PASS is the descriptive variant S-A-vt (vol-targeted), chosen by the pre-registered table, not after looking; per the pre-registration it is a variant, not the primary verdict, and with 9 openings it may be luck. Its CAGR is below BTC buy-and-hold (49.6% vs 50.4%) but with about half the drawdown (-35.8% vs -76.6%) and a roughly flat 2022 bear (-1.8% vs BTC -64.2%).",
            "- S-D carry shows PASS, but the Sharpe of 9.6 is an artefact of a model with NO margin, liquidation, exchange-risk or basis P&L; real carry is lower and riskier. CAGR 8.1% on total capital. LAB concept only (MAIN is long-only spot).",
            "- Cross-sectional momentum (S-B) and Donchian (S-C) lost to BTC after costs; S-C without the BTC filter earned more but with a -75.8% drawdown.",
            "- The trend filter (BTC > SMA200) is what protects in 2022; a filter that is right in one bear market is one observation, not proof.", ""]
    open("docs/P12_RESULTS.md", "w", encoding="utf-8").write("\n".join(out))
    json.dump({k: v[0] for k, v in verd.items()}, open(f"{RES}/p12_verdicts.json", "w"), indent=1)
    print({k: v[0] for k, v in verd.items()})


if __name__ == "__main__":
    main()
