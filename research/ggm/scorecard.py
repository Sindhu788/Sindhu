"""GGM R1 + R2 (REPORT ONLY): strategy scorecard before and after fees, and the fee-killer list.

Never changes a verdict, a frozen config, MAIN eligibility, the tracker or LAB membership. Reads only stored research outputs:
  * 42 library strategies: their stored trades (D:\\sindhu_g1_run\\trades, written by research/g1/run_lib.py), window 2025-11-01 .. 2026-11-04
  * S43 / S44: stored daily series docs/backtests/results/grand_GP-S4x_daily.csv.gz + grand_s43_s44.json (2019-08-01 ..)
  * S-A-vt: re-simulated with the frozen P13 code (research/p13/run13.run, unchanged) on the P13 full window, costs 0 and 0.15 %/side
Costs:
  before fees = no commission, no slippage, no spread
  after fees  = cost per side max(engine's own cost, 0.10 % fee + 0.05 % slippage)   (the GGM standard; never lower than the engine)
Trade-level columns (win %, avg RR, PF) use closed trades for the library; for the three daily-allocation strategies they use
holding days with exposure (labelled "day-based"). Windows differ between the two groups: compare within a group.
Usage (data venv, pyarrow): python -m research.ggm.scorecard   -> docs/research/SCORECARD.md, docs/research/scorecard.csv,
docs/backtests/results/ggm_scorecard.json"""
import csv
import glob
import gzip
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from research import overfit as O  # noqa: E402

TRADES = r"D:\sindhu_g1_run\trades"
RES = os.path.join(ROOT, "docs", "backtests", "results")
OUT_DIR = os.path.join(ROOT, "docs", "research")
LIB_START, LIB_END = "2025-11-01", "2026-11-04"
FLOOR_SIDE = 0.0015                 # 0.10 % fee + 0.05 % slippage per side
N_TRIALS_LIB = 70                   # same trial count as the grand integrity report (every config ever opened)
NOTE = ("Report only. This scorecard never changes MAIN eligibility, an official verdict, a frozen config or LAB membership. "
        "A strategy can reach MAIN only through a new pre-registered test.")


def _stats_trades(pnls):
    p = np.asarray(pnls, dtype=float)
    if not len(p):
        return {"trades": 0, "win_pct": None, "avg_rr": None, "pf": None}
    w, l = p[p > 0], p[p < 0]
    return {"trades": int(len(p)), "win_pct": round(100 * len(w) / len(p), 2),
            "avg_rr": round(float(w.mean() / abs(l.mean())), 3) if len(w) and len(l) else None,
            "pf": round(float(w.sum() / abs(l.sum())), 3) if len(l) and l.sum() != 0 else None}


def _stats_series(r, btc_total=None, n_trials=N_TRIALS_LIB):
    r = pd.Series(r).astype(float)
    eq = (1 + r).cumprod()
    total = float(eq.iloc[-1] - 1) if len(eq) else 0.0
    sd = r.std()
    sharpe = float(r.mean() / sd * np.sqrt(365)) if sd and sd > 0 else 0.0
    mdd = float((eq / eq.cummax() - 1).min()) if len(eq) else 0.0
    d = O.dsr_of_returns(r.to_numpy(), n_trials, 1.0 / max(len(r) - 1, 1))
    return {"total_pct": round(100 * total, 2), "sharpe": round(sharpe, 3), "max_dd_pct": round(100 * mdd, 2),
            "vs_btc_pct": None if btc_total is None else round(100 * (total - btc_total), 2), "dsr": round(float(d["dsr"]), 4)}


def _btc_total(start, end):
    b = pd.read_csv(os.path.join(RES, "grand_btc_bh_daily.csv.gz"), parse_dates=["date"]).set_index("date")["ret"]
    b = b.loc[start:end]
    return float((1 + b).prod() - 1) if len(b) else None


def library_rows():
    meta = {s["strategy_id"]: s for s in json.load(open(os.path.join(RES, "grand_integrity.json"), encoding="utf-8"))["strategies"]}
    lib_pbo = json.load(open(os.path.join(RES, "grand_integrity.json"), encoding="utf-8")).get("library_pbo")
    pbo_val = lib_pbo.get("pbo") if isinstance(lib_pbo, dict) else lib_pbo
    btc = _btc_total(LIB_START, LIB_END)
    idx = pd.date_range(LIB_START, LIB_END, freq="D")
    rows = []
    for sid, m in sorted(meta.items()):
        files = sorted(glob.glob(os.path.join(TRADES, sid, "*.json.gz")))
        pre, post = [], []
        s_pre, s_post = pd.Series(0.0, index=idx), pd.Series(0.0, index=idx)
        fees_total = 0.0
        for f in files:
            j = json.load(gzip.open(f, "rt", encoding="utf-8"))
            for t in j["trades"]:
                day = pd.Timestamp(t["exit_time"], unit="ms").normalize()
                if day not in s_pre.index:
                    continue
                comm = t.get("commission_cost") or 0.0
                c_all = comm + (t.get("slippage_cost") or 0.0) + (t.get("spread_cost") or 0.0)
                ep, xp = t.get("entry_price") or 0.0, t.get("exit_price") or 0.0
                n_in = comm / (0.001 * (1 + (xp / ep))) if ep else 0.0          # engine commission is 0.10 % per side
                notional = n_in * (1 + (xp / ep)) if ep else 0.0
                gross = float(t["pnl"]) + c_all
                cost = max(c_all, FLOOR_SIDE * notional)
                net = gross - cost
                pre.append(gross)
                post.append(net)
                fees_total += cost
                s_pre[day] += gross
                s_post[day] += net
        cap = 1000.0 * max(len(files), 1)
        b, a = _stats_series(s_pre / cap, btc), _stats_series(s_post / cap, btc)
        rows.append({"group": "library", "strategy_id": sid, "name": m["name"], "timeframe": m["tf"], "verdict": m["verdict"],
                     "window": f"{LIB_START}..{LIB_END}", "coins": len(files), "basis": "trades",
                     "before": {**_stats_trades(pre), **b}, "after": {**_stats_trades(post), **a},
                     "fees_pct_of_capital": round(100 * fees_total / cap, 2), "pbo": pbo_val, "pbo_scope": "library (42)"})
    return rows


def _daily_row(sid, name, ret, gross, verdict, btc_total, window, pbo=None, dsr=None, trades=None, exposure=None):
    def day_stats(r):
        r = pd.Series(r).astype(float)
        if exposure is not None:
            r = r[pd.Series(exposure, index=r.index).astype(float) > 0]
        return _stats_trades(r[r != 0].to_numpy())
    b, a = _stats_series(gross, btc_total), _stats_series(ret, btc_total)
    if dsr is not None:
        a["dsr"] = round(float(dsr), 4)
    bt, at = day_stats(gross), day_stats(ret)
    if trades is not None:
        bt["rebalances"] = at["rebalances"] = trades
    return {"group": "daily", "strategy_id": sid, "name": name, "timeframe": "1d", "verdict": verdict, "window": window, "coins": None,
            "basis": "day-based", "before": {**bt, **b}, "after": {**at, **a},
            "fees_pct_of_capital": round(100 * (float((1 + pd.Series(gross)).prod()) - float((1 + pd.Series(ret)).prod())), 2),
            "pbo": pbo, "pbo_scope": "own parameter neighbourhood" if pbo is not None else None}


def s43_s44_rows():
    meta = json.load(open(os.path.join(RES, "grand_s43_s44.json"), encoding="utf-8"))["results"]
    rows = []
    for sid in ("GP-S43", "GP-S44"):
        d = pd.read_csv(os.path.join(RES, f"grand_{sid}_daily.csv.gz"), parse_dates=["date"]).set_index("date")
        r = meta[sid]
        rows.append(_daily_row(sid, sid.replace("GP-", ""), d["ret"], d["gross_ret"], r["verdict"],
                               _btc_total(d.index[0], d.index[-1]), f"{d.index[0].date()}..{d.index[-1].date()}",
                               pbo=(r.get("pbo") or {}).get("pbo"), dsr=(r.get("dsr_amended") or {}).get("dsr"),
                               trades=(r.get("metrics") or {}).get("trades"), exposure=d.get("exposure")))
    return rows


def savt_row():
    try:
        from research.p13 import run13 as R
    except Exception as e:                              # data not on this machine -> say so, never guess
        return {"group": "daily", "strategy_id": "P12-SA-vt", "name": "S-A-vt", "error": f"not computed: {type(e).__name__}"}
    P = R.panel()
    win = R.FULL
    net = R.run(P, "SAVT", win, cost=FLOOR_SIDE)
    gross = R.run(P, "SAVT", win, cost=0.0)
    bt = R.btc_bh(P, win, cost=FLOOR_SIDE)
    btc_total = float((1 + bt["ret"]).prod() - 1)
    summ = json.load(open(os.path.join(RES, "p13_summary.json"), encoding="utf-8"))
    rebal = int((net["turnover"] > 0).sum())
    row = _daily_row("P12-SA-vt", "S-A-vt (forward test)", net["ret"], gross["ret"].reindex(net.index).fillna(0.0), summ.get("verdict"),
                     btc_total, f"{win[0]}..{win[1]}", trades=rebal, exposure=net["exposure"])
    row["note"] = "Forward-test strategy (paper tracker to 2027-02-15). P13 verdict ROBUST = lower drawdown than BTC, not higher return."
    return row


def fee_killers(rows):
    out = []
    for r in rows:
        if "before" not in r:
            continue
        b, a = r["before"]["total_pct"], r["after"]["total_pct"]
        if b > 0 and a < 0:
            out.append({"strategy_id": r["strategy_id"], "name": r["name"], "timeframe": r["timeframe"], "before_pct": b, "after_pct": a,
                        "fees_pct": r["fees_pct_of_capital"], "fees_x_gross": round(r["fees_pct_of_capital"] / b, 1) if b else None})
    by_tf = {}
    for r in rows:
        if "before" not in r or r["group"] != "library":          # windows differ: the timeframe table is library-only
            continue
        g = by_tf.setdefault(r["timeframe"], {"strategies": 0, "positive_before": 0, "positive_after": 0, "fee_killed": 0, "fees_pct_sum": 0.0})
        g["strategies"] += 1
        g["positive_before"] += r["before"]["total_pct"] > 0
        g["positive_after"] += r["after"]["total_pct"] > 0
        g["fee_killed"] += r["before"]["total_pct"] > 0 and r["after"]["total_pct"] < 0
        g["fees_pct_sum"] += r["fees_pct_of_capital"] or 0
    for g in by_tf.values():
        g["avg_fees_pct"] = round(g.pop("fees_pct_sum") / g["strategies"], 2)
    return sorted(out, key=lambda x: x["before_pct"] - x["after_pct"], reverse=True), by_tf


def _f(v, suf=""):
    return "--" if v is None else (f"{v:.2f}{suf}" if isinstance(v, float) else f"{v}{suf}")


def write(rows, killers, by_tf):
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = sorted([r for r in rows if "after" in r], key=lambda r: (r["group"] != "daily", -(r["after"]["sharpe"] or -99)))
    lib = sorted([r for r in rows if r["group"] == "library"], key=lambda r: -r["after"]["total_pct"])
    daily = sorted([r for r in rows if r["group"] == "daily"], key=lambda r: -r["after"]["total_pct"])
    passing = sum(1 for r in rows if str(r["verdict"]).upper() in ("PASS", "VALIDATED"))   # ROBUST (S-A-vt) still waits for its forward test
    out = {"generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), "note": NOTE, "fee_rule": "per side max(engine cost, 0.10 % + 0.05 %)",
           "passing": passing, "total": len(rows), "library": lib, "daily": daily, "fee_killers": killers, "by_timeframe": by_tf}
    json.dump(out, open(os.path.join(RES, "ggm_scorecard.json"), "w", encoding="utf-8"), indent=1, default=float)
    cols = ["group", "strategy_id", "name", "timeframe", "verdict", "window", "basis"]
    met = ["trades", "win_pct", "total_pct", "avg_rr", "pf", "max_dd_pct", "sharpe", "vs_btc_pct", "dsr"]
    with open(os.path.join(OUT_DIR, "scorecard.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols + [f"before_{m}" for m in met] + [f"after_{m}" for m in met] + ["fees_pct_of_capital", "pbo"])
        for r in daily + lib:
            w.writerow([r.get(c) for c in cols] + [r["before"].get(m) for m in met] + [r["after"].get(m) for m in met] + [r["fees_pct_of_capital"], r["pbo"]])
    L = [f"# Strategy scorecard (GGM R1 + R2) - generated {out['generated_utc']} UTC", "", f"> {NOTE}", "",
         f"**Strategies passing all tests: {passing} / {len(rows)}.** After fees = cost per side max(engine cost, 0.10 % fee + 0.05 % slippage).",
         "Two groups with different windows: compare inside a group only. Sorted best -> worst after fees.", "",
         "## Daily-allocation strategies (S-A-vt, S43, S44) - day-based win % / RR / PF", "",
         "| strategy | verdict | window | rebalances | win % (after) | total before | total after | avg RR | PF | max DD | Sharpe | vs BTC | DSR | PBO |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in daily:
        b, a = r["before"], r["after"]
        L.append(f"| {r['name']} | {r['verdict']} | {r['window']} | {_f(a.get('rebalances'))} | {_f(a['win_pct'])} | {_f(b['total_pct'], ' %')} | {_f(a['total_pct'], ' %')} | "
                 f"{_f(a['avg_rr'])} | {_f(a['pf'])} | {_f(a['max_dd_pct'], ' %')} | {_f(a['sharpe'])} | {_f(a['vs_btc_pct'], ' %')} | {_f(a['dsr'])} | {_f(r['pbo'])} |")
    L += ["", f"## 42 library strategies ({LIB_START} .. {LIB_END}, multi-coin, 1000 USD per coin) - trade-based", "",
          "| # | strategy | TF | verdict | trades | win % | total before | total after | avg RR | PF | max DD | Sharpe | vs BTC | DSR |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(lib, 1):
        b, a = r["before"], r["after"]
        L.append(f"| {i} | {r['name'][:48]} | {r['timeframe']} | {r['verdict']} | {a['trades']} | {_f(a['win_pct'])} | {_f(b['total_pct'], ' %')} | {_f(a['total_pct'], ' %')} | "
                 f"{_f(a['avg_rr'])} | {_f(a['pf'])} | {_f(a['max_dd_pct'], ' %')} | {_f(a['sharpe'])} | {_f(a['vs_btc_pct'], ' %')} | {_f(a['dsr'])} |")
    L += ["", f"Library PBO (CSCV, 42 strategies): {_f(lib[0]['pbo'] if lib else None)} - measures selection stability, not profit.", "",
          "## R2 fee-killers (positive before fees, negative after)", "",
          "| strategy | TF | before | after | fees (% of capital) | fees = x times the gross profit |", "|---|---|---|---|---|---|"]
    for k in killers:
        L.append(f"| {k['name'][:48]} | {k['timeframe']} | {_f(k['before_pct'], ' %')} | {_f(k['after_pct'], ' %')} | {_f(k['fees_pct'], ' %')} | {_f(k['fees_x_gross'], ' x')} |")
    L += ["", "### By timeframe (library only)", "", "| TF | strategies | positive before | positive after | fee-killed | avg fees (% of capital) |", "|---|---|---|---|---|---|"]
    for tf in sorted(by_tf, key=lambda x: ["1m", "5m", "15m", "1h", "4h", "1d"].index(x) if x in ["1m", "5m", "15m", "1h", "4h", "1d"] else 9):
        g = by_tf[tf]
        L.append(f"| {tf} | {g['strategies']} | {g['positive_before']} | {g['positive_after']} | {g['fee_killed']} | {_f(g['avg_fees_pct'], ' %')} |")
    L += ["", "## Plain words (Hinglish)", "",
          f"- Saari tests pass karne wali strategies: **{passing} / {len(rows)}**. Ye report kisi strategy ko MAIN mein nahi bhejti.",
          f"- Fees se pehle {sum(1 for r in lib if r['before']['total_pct'] > 0)} / {len(lib)} library strategies plus mein thin; fees ke baad {sum(1 for r in lib if r['after']['total_pct'] > 0)} / {len(lib)}.",
          "- Chhote timeframe (1m / 5m / 15m) par trades bahut zyada, isliye fees sab munafa kha jaati hain.",
          "- 'Pass' ka matlab: saare tests + forward test paas, yani MAIN ke qaabil. S-A-vt P13 research mein ROBUST hai aur backtest mein BTC se behtar dikhti hai, "
          "magar ye purana data hai; jab tak forward test (2027-02-15) poora na ho, isse pass nahi gina jata.",
          "- S43 aur S44 fees ke baad bhi plus hain magar BTC se bahut peeche aur DSR / PBO tests mein fail.", ""]
    open(os.path.join(OUT_DIR, "SCORECARD.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    return out


def main():
    rows = library_rows() + s43_s44_rows() + [savt_row()]
    killers, by_tf = fee_killers(rows)
    out = write(rows, killers, by_tf)
    print(f"rows {out['total']}, passing {out['passing']}, fee-killers {len(killers)}")


if __name__ == "__main__":
    main()
