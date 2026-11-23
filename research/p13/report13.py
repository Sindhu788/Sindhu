"""Builds docs/P13_RESULTS.md, docs/S_A_VT_SPEC.md, charts and docs/backtests/results/p13_summary.json from stored P13 results (read-only)."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from research.p13 import run13 as R

RES, IMG = R.RES, "docs/design/p13"
f = lambda x, d=1: "n/a" if x is None else f"{x*100:.{d}f}%"


def main():
    os.makedirs(IMG, exist_ok=True)
    lb = json.load(open(f"{RES}/p13_lockbox.json")); o = json.load(open(f"{RES}/p13_results.json")); ver, crit = R.verdict()
    b = lb["btc"]; v = lb["results"]["P13-SAVT-2018"]; sa = lb["results"]["P13-SA-2018"]
    L = [f"# P13 results: S-A-vt deep validation (paper only). Verdict by the frozen rules: **{ver}**", "",
         f"Pre-registration sha256 `{lb['prereg_sha256']}` (docs/P13_PREREG.md, written before any 2017-2019 data was downloaded). Frozen config `P12-SA-vt` hash `f32140099158c1b3`, unchanged. Costs 0.10% + 0.05% per side unless stated.", "",
         "## ROBUST checklist", "| criterion | result | numbers |", "|---|---|---|"]
    L += [f"| {c['name']} | {'PASS' if c['pass'] else 'FAIL'} | {c['detail']} |" for c in crit]
    L += ["", f"## D1 unseen lockbox 2018-03-06 .. 2019-12-31 (opened once per config; BTC check {'OK' if lb['btc_check_ok'] else 'MISMATCH'}: independent {lb['btc_independent_total']*100:.2f}% vs engine {lb['btc_engine_total']*100:.2f}% total)",
          "| | CAGR | max DD | Sharpe | Sortino | exposure | turnover/yr | cost drag/yr | CAGR at 2x cost | CAGR with 1-day delay | 2018 | 2019 |", "|" + "---|" * 12,
          f"| S-A-vt | {f(v['cagr'])} | {f(v['maxdd'])} | {v['sharpe']:.2f} | {v['sortino']:.2f} | {f(v['exposure'],0)} | {v['turnover_per_year']:.1f} | {f(v['cost_drag_per_year'],2)} | {f(v['x2_cagr'])} | {f(v['delay_cagr'])} | {f(v['per_year']['2018'])} | {f(v['per_year']['2019'])} |",
          f"| S-A | {f(sa['cagr'])} | {f(sa['maxdd'])} | {sa['sharpe']:.2f} | {sa['sortino']:.2f} | {f(sa['exposure'],0)} | {sa['turnover_per_year']:.1f} | {f(sa['cost_drag_per_year'],2)} | {f(sa['x2_cagr'])} | {f(sa['delay_cagr'])} | {f(sa['per_year']['2018'])} | {f(sa['per_year']['2019'])} |",
          f"| BTC buy-and-hold | {f(b['cagr'])} | {f(b['maxdd'])} | {b['sharpe']:.2f} | {b['sortino']:.2f} | 100% | 0.3 | - | - | - | {f(b['per_year']['2018'])} | {f(b['per_year']['2019'])} |",
          "| Cash | 0.0% | 0.0% | 0.00 | - | 0% | 0 | 0 | - | - | 0.0% | 0.0% |", "",
          f"Note: S-A-vt was in the market only {f(v['exposure'],0)} of the time in this window, so most of the benefit is simply avoiding the 2018 fall; the window is short (665 days) and starts on 2018-03-06 because SMA200 needs 200 days of data (BTC spot starts 2017-08-17).", "",
          "## Full sample 2018-03-06 .. 2026-10-31 (includes the lockbox, measurement only)", "| strategy | CAGR | max DD | Sharpe |", "|---|---|---|---|"]
    names = {"SAVT": "S-A-vt (frozen)", "SA": "S-A plain trend", "VTONLY": "vol-target only (control)", "SMA200": "200d SMA only (control)", "CROSS": "50/200 cross (control)", "U-BTC": "universe BTC-only", "U-ETH": "universe ETH-only", "U-TOP5": "universe top-5 as-of (survivorship flag)", "BTC": "BTC buy-and-hold"}
    L += [f"| {names[k]} | {f(o['full'][k]['cagr'])} | {f(o['full'][k]['maxdd'])} | {o['full'][k]['sharpe']:.2f} |" for k in names]
    L += ["", "## D2 rolling windows (monthly starts 2020-2026; overlapping, not independent; slices of one continuous run)", "| window | n | share with lower DD than BTC | median excess Sharpe | median CAGR diff vs BTC | worst CAGR diff | median DD ratio | median Calmar: S-A-vt / vol-only / SMA200 / cross / S-A |", "|---|---|---|---|---|---|---|---|"]
    for k, r in o["rolling"].items():
        c = r["median_calmar"]
        L.append(f"| {k} months | {r['windows']} | {f(r['share_lower_dd'],0)} | {r['median_excess_sharpe']:.2f} | {f(r['median_cagr_diff'])} | {f(r['worst_cagr_diff'],0)} | {r['median_dd_ratio']:.2f} | {c['SAVT']:.2f} / {c['VTONLY']:.2f} / {c['SMA200']:.2f} / {c['CROSS']:.2f} / {c['SA']:.2f} |")
    L += ["", "In a typical 12-month window S-A-vt earns LESS than BTC (median diff above) but with a much smaller drawdown: it is risk reduction, not a return booster. The worst CAGR difference is huge because annualising a short BTC rally exaggerates it.", "",
          "## D3 parameter grid (full sample; frozen cell = lookback 60 / vol target 40%). Cells: CAGR / max DD / Sharpe", "| lookback \\ vol target | 20% | 30% | 40% | 50% | 60% |", "|---|---|---|---|---|---|"]
    for lbk in [40, 50, 60, 80, 100, 150]:
        L.append(f"| {lbk} | " + " | ".join(f"{f(o['grid'][f'{lbk}|{t}']['cagr'],0)} / {f(o['grid'][f'{lbk}|{t}']['maxdd'],0)} / {o['grid'][f'{lbk}|{t}']['sharpe']:.2f}" for t in [0.2, 0.3, 0.4, 0.5, 0.6]) + " |")
    L += ["", "## D4 cost, delay and band (S-A-vt)", "| case | window | CAGR | max DD | Sharpe | turnover/yr | cost drag/yr |", "|---|---|---|---|---|---|---|"]
    for tag in ("full", "lock"):
        for k, x in o["sens"][tag].items():
            L.append(f"| {k} | {tag} | {f(x['cagr'])} | {f(x['maxdd'])} | {x['sharpe']:.2f} | {x.get('turnover_yr', 0):.1f} | {f(x.get('cost_drag_yr'),2) if 'cost_drag_yr' in x else '-'} |")
    mc, wf = o["montecarlo"], o["walkforward"]
    L += ["", f"## D7 Monte Carlo (paired block bootstrap, 3-year paths, {mc['paths']} paths)", f"P(S-A-vt max DD worse than BTC in the same path) = {f(mc['p_dd_worse_than_btc'])}; P(3y CAGR < BTC CAGR - 10pp) = {f(mc['p_cagr_below_btc_minus_10pp'])}; P(negative 3y return) = {f(mc['p_negative_3y'])}.", "",
          f"## D8 walk-forward (train 24m / test 6m, {len(wf['windows'])} windows; stability only)", f"The frozen cell was the best train cell in {f(wf['frozen_picked_share'],0)} of windows (so re-tuning by train Sharpe would pick different cells every time). Mean test Sharpe of the train-picked cell {wf['mean_test_sharpe_pick']:.2f} vs frozen cell {wf['mean_test_sharpe_frozen']:.2f}: picking by recent Sharpe did not help, which supports not tuning.", "",
          "## Multiple-testing register", "46 configs evaluated in P13 (D1 2 openings, D3 30 cells, D4 7 incl. baseline band, D5 3, D6 4) plus D8 9 cells per train window, on top of 9 P12 openings. The ROBUST rule rests on the frozen cell and four named neighbours only. If the first P12 pass was luck, the new unseen lockbox plus 5 independent criteria is the check; it passed, but one lockbox of 665 days with 14% exposure is thin evidence.", ""]
    ls = lambda n: pd.read_parquet(f"{RES}/p13_ret_full_{n}.parquet")["ret"]
    plt.figure(figsize=(9, 4.5))
    for n, lab in (("SAVT", "S-A-vt"), ("SA", "S-A"), ("VTONLY", "vol-only"), ("SMA200", "SMA200"), ("BTC", "BTC buy-hold")):
        plt.plot((1 + ls(n)).cumprod(), label=lab, lw=2 if n in ("SAVT", "BTC") else 1)
    plt.yscale("log"); plt.legend(fontsize=7); plt.title("Full sample equity (log), net of costs"); plt.tight_layout(); plt.savefig(f"{IMG}/equity_full.png", dpi=110); plt.close()
    plt.figure(figsize=(9, 4.5))
    for n, lab in (("SAVT", "S-A-vt"), ("BTC", "BTC buy-hold")):
        e = (1 + ls(n)).cumprod(); plt.plot(e / e.cummax() - 1, label=lab)
    plt.legend(); plt.title("Full sample drawdown"); plt.tight_layout(); plt.savefig(f"{IMG}/drawdown_full.png", dpi=110); plt.close()
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
    for a, key, ttl in zip(ax, ("cagr", "maxdd", "sharpe"), ("CAGR", "Max DD", "Sharpe")):
        M = np.array([[o["grid"][f"{lbk}|{t}"][key] for t in [0.2, 0.3, 0.4, 0.5, 0.6]] for lbk in [40, 50, 60, 80, 100, 150]])
        im = a.imshow(M, cmap="viridis", aspect="auto"); a.set_xticks(range(5)); a.set_xticklabels(["20", "30", "40", "50", "60"]); a.set_yticks(range(6)); a.set_yticklabels([40, 50, 60, 80, 100, 150]); a.set_title(ttl); a.set_xlabel("vol target %"); plt.colorbar(im, ax=a)
    ax[0].set_ylabel("lookback"); plt.tight_layout(); plt.savefig(f"{IMG}/grid_heatmaps.png", dpi=110); plt.close()
    plt.figure(figsize=(9, 3.5)); r12 = o["rolling"]["12"]["series"]; plt.bar(range(len(r12)), [np.clip(x["cagr_diff"], -1, 1) for x in r12]); plt.title("12m rolling: S-A-vt CAGR minus BTC CAGR (clipped +-100pp)"); plt.tight_layout(); plt.savefig(f"{IMG}/rolling12.png", dpi=110); plt.close()
    L += ["![equity](design/p13/equity_full.png)", "![drawdown](design/p13/drawdown_full.png)", "![grid](design/p13/grid_heatmaps.png)", "![rolling](design/p13/rolling12.png)", ""]
    # mission
    cg = {"full-sample CAGR": o["full"]["SAVT"]["cagr"], "2018 lockbox CAGR (conservative)": v["cagr"]}
    L += ["## Mission reality check (HYPOTHETICAL arithmetic, before tax, assumes the edge persists, paper only)", "| account | " + " | ".join(f"$/day at {k} {f(x)}" for k, x in cg.items()) + " |", "|---|---|---|"]
    for cap in (100, 1000, 2500, 10000):
        L.append(f"| ${cap:,} | " + " | ".join(f"${cap*((1+x)**(1/365)-1):.2f}" for x in cg.values()) + " |")
    need = {k: 3 / ((1 + x) ** (1 / 365) - 1) for k, x in cg.items()}
    L += ["", "Capital needed for $3 per day on average: " + "; ".join(f"${vv:,.0f} at {k}" for k, vv in need.items()) + ". $3/day is 3% per day on $100: not possible. A paper edge must survive forward testing before any real money is considered.", "",
          "## What this does and does not prove", "- It supports (not proves) that a BTC+ETH trend filter with volatility targeting cut drawdowns in the 2018 and 2022 bear markets at the cost of lower return than BTC in bull years.",
          "- Only two coins, both survivors (BTC, ETH are the assets that did not die); top-5 universe uses a hindsight-chosen list.", "- Only about nine years and a handful of regimes; windows overlap; trend following can fail in long sideways chop and sudden gaps.",
          "- Paper fills at the next open with fixed costs; no liquidity impact, exchange outage, funding or tax. Fee tiers and rules can change.", "- Regime dependence: the 2018 result is mostly 'was in cash' (14% exposure)."]
    open("docs/P13_RESULTS.md", "w", encoding="utf-8").write("\n".join(L))
    pot = {"verdict": ver, "criteria": crit, "note": f"Naye 2018 data par S-A-vt: CAGR {f(v['cagr'])}, max DD {f(v['maxdd'])} (BTC: {f(b['cagr'])}, {f(b['maxdd'])}). Ye risk kam karti hai, BTC se zyada return nahi deti. 90 din ka forward test 2027-02-15 tak.",
           "mission_text": "$3 roz ke liye lagbhag $%s chahiye (full-sample 37%% saalana par) ya $%s (conservative 14%% par). $100 par ye mumkin nahi. Paper edge ko pehle forward test se guzarna hoga." % (f"{need['full-sample CAGR']:,.0f}", f"{need['2018 lockbox CAGR (conservative)']:,.0f}")}
    json.dump(pot, open(f"{RES}/p13_summary.json", "w"), indent=1)
    print(ver)


if __name__ == "__main__":
    main()
