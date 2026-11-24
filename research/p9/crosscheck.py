"""P9 second-engine cross-check (pre-registration section 6). A CHECK, not a trial: no new strategy is evaluated.

Runs in the isolated environment D:\\sindhu_venv_x (pandas, pyarrow, vectorbt, quantstats, backtrader, matplotlib):
    D:\\sindhu_venv_x\\Scripts\\python.exe research/p9/crosscheck.py

Takes the 3 best and 3 worst of the 14 new candidates by main-window net total (from docs/research/P9_RESULTS_main.json), rebuilds their target weights with
the same code as the runner, and compares our engine (research.p12.engine.simulate, band 0 so that both engines trade the same orders) with vectorbt
(Portfolio.from_orders, target-percent orders at the next open, fee 0.15 % per side). One rule (A2) is also run in backtrader. QuantStats tear sheets are
written for the 6 series. Flags (pre-registered): total return differing by more than 1 percentage point, or trade count differing by more than 2 %.
Writes docs/research/CROSSCHECK_P9.md and docs/research/p9/crosscheck.json. If a tool cannot run, the line says UNVERIFIED with the reason."""
import json
import os
import sys
import traceback

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from research.nx import run_nx as NX         # noqa: E402
from research.p9 import run_p9 as R9         # noqa: E402
from research.p12 import engine as E         # noqa: E402

DOCS = os.path.join(ROOT, "docs", "research")
OUT = os.path.join(DOCS, "p9")
FEE = 0.0015


def exec_weights(T, reb, opens, win):
    """Orders for vectorbt: decision at the close of day i-1 is executed at the open of day i (as the engine does); NaN = no order."""
    idx = opens.index
    s = idx.searchsorted(pd.Timestamp(win[0]))
    e = idx.searchsorted(pd.Timestamp(win[1]), side="right") - 1
    Tn = T.reindex(idx).fillna(0.0)
    Rn = reb.reindex(idx).fillna(False)
    w = Tn.shift(1).where(Rn.shift(1).fillna(False).astype(bool))
    return w.iloc[s:e], opens[T.columns].iloc[s:e + 1], s, e


def engine_numbers(P, T, reb, win):
    df = E.simulate(P["open"], T, reb, win[0], win[1], FEE, band=0.0)
    gross_trips = NX.trips(T, P["open"], win)
    return {"total": float(df["equity"].iloc[-1] - 1), "trades": len(gross_trips), "ret": df["ret"]}


def vbt_numbers(P, T, reb, win):
    import vectorbt as vbt
    w, o, s, e = exec_weights(T, reb, P["open"], win)
    w = w.reindex(o.index)                              # last open has no order
    pf = vbt.Portfolio.from_orders(close=o, price=o, size=w, size_type="targetpercent", fees=FEE, init_cash=1.0,
                                   cash_sharing=True, group_by=True, freq="D")
    val = pf.value()
    ret = val.pct_change().dropna()
    return {"total": float(val.iloc[-1] / val.iloc[0] - 1), "trades": int(pf.trades.count()), "ret": ret}


def backtrader_a2(P, win):
    import backtrader as bt
    o = P["open"]["BTC"]
    c = P["close"]["BTC"]
    df = pd.DataFrame({"open": o, "high": np.maximum(o, c), "low": np.minimum(o, c), "close": c, "volume": 1.0}).loc[:win[1]]
    start = df.index.searchsorted(pd.Timestamp(win[0]))

    class A2(bt.Strategy):
        def __init__(self):
            self.sma = bt.indicators.SMA(self.data.close, period=200)
            self.n_open = 0

        def next(self):
            if len(self.data) <= start:
                return
            up = self.data.close[0] > self.sma[0]
            if up and not self.position:
                self.order_target_percent(target=0.9985)
                self.n_open += 1
            elif not up and self.position:
                self.close()

    cerebro = bt.Cerebro()
    cerebro.adddata(bt.feeds.PandasData(dataname=df))
    cerebro.addstrategy(A2)
    cerebro.broker.setcash(1e9)
    cerebro.broker.setcommission(commission=FEE)
    cerebro.broker.set_checksubmit(False)
    res = cerebro.run()
    strat = res[0]
    return {"final_value": cerebro.broker.getvalue(), "trades": strat.n_open}


def main():
    main_res = json.load(open(os.path.join(DOCS, "P9_RESULTS_main.json")))
    names = sorted((n for n in R9.NEW if n in main_res["variants"]), key=lambda n: main_res["variants"][n]["stats"]["total"])
    pick = names[:3] + names[-3:]
    P, F = NX.load(r"D:/sindhu_p12_data", NX.MAIN_COINS)
    mask = NX.eligible(P)
    new, _ = R9.build_new(P, F, mask)
    rows, notes = [], []
    os.makedirs(os.path.join(OUT, "quantstats"), exist_ok=True)
    for n in pick:
        T, reb, _ = new[n]
        row = {"candidate": n, "set": "worst" if n in names[:3] else "best"}
        try:
            eng = engine_numbers(P, T, reb, R9.MAIN_WIN)
            row["engine_total"], row["engine_trades"] = eng["total"], eng["trades"]
        except Exception as ex:
            row["engine_error"] = f"{type(ex).__name__}: {ex}"
            rows.append(row)
            continue
        try:
            vb = vbt_numbers(P, T, reb, R9.MAIN_WIN)
            row["vectorbt_total"], row["vectorbt_trades"] = vb["total"], vb["trades"]
            row["diff_pp"] = (vb["total"] - eng["total"]) * 100
            row["trade_diff_pct"] = abs(vb["trades"] - eng["trades"]) / max(eng["trades"], 1) * 100
            row["flag_total"] = abs(row["diff_pp"]) > 1.0
            row["flag_trades"] = row["trade_diff_pct"] > 2.0
        except Exception as ex:
            row["vectorbt_error"] = f"UNVERIFIED: {type(ex).__name__}: {str(ex)[:160]}"
            notes.append(traceback.format_exc()[-600:])
        try:
            import quantstats as qs
            r = eng["ret"].copy()
            r.index = pd.to_datetime(r.index)
            row["qs_sharpe"] = float(qs.stats.sharpe(r, periods=365))
            row["qs_max_drawdown"] = float(qs.stats.max_drawdown(r))
            bench = E.simulate(P["open"], pd.DataFrame({"BTC": 1.0}, index=P["open"].index), pd.Series(True, index=P["open"].index) & (P["open"].index == P["open"].index[0]),
                               R9.MAIN_WIN[0], R9.MAIN_WIN[1], FEE)["ret"]
            qs.reports.html(r, benchmark=bench, output=os.path.join(OUT, "quantstats", f"{n}.html"), title=f"P9 {n} (paper research)", periods_per_year=365)
            row["qs_html"] = f"docs/research/p9/quantstats/{n}.html"
        except Exception as ex:
            row["qs_error"] = f"UNVERIFIED: {type(ex).__name__}: {str(ex)[:160]}"
        rows.append(row)
        print("checked", n, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items() if k.startswith(("engine_t", "vectorbt_t", "diff", "trade_diff"))}, flush=True)
    bt_row = {"candidate": "A2", "tool": "backtrader"}
    try:
        b = backtrader_a2(P, R9.MAIN_WIN)
        T, reb, _ = new["A2"]
        eng = engine_numbers(P, T, reb, R9.MAIN_WIN)
        bt_row.update({"backtrader_total": b["final_value"] / 1e9 - 1, "backtrader_trades": b["trades"], "engine_total": eng["total"], "engine_trades": eng["trades"],
                       "diff_pp": (b["final_value"] / 1e9 - 1 - eng["total"]) * 100})
        bt_row["flag_total"] = abs(bt_row["diff_pp"]) > 1.0
        bt_row["flag_trades"] = abs(b["trades"] - eng["trades"]) / max(eng["trades"], 1) * 100 > 2.0
    except Exception as ex:
        bt_row["error"] = f"UNVERIFIED: {type(ex).__name__}: {str(ex)[:160]}"
    json.dump({"rows": rows, "backtrader": bt_row, "notes": notes}, open(os.path.join(OUT, "crosscheck.json"), "w"), indent=1, default=str)
    f = lambda x: "n/a" if x is None else f"{x * 100:.2f} %"
    L = ["# P9 second-engine cross-check (a check, not a trial)", "",
         "Our engine (band 0, same orders) vs vectorbt `from_orders` (target-percent orders at the next open, 0.15 % per side). Flags: total return differs by more than 1 percentage point, or trade count by more than 2 %.", "",
         "| candidate | set | engine total | vectorbt total | diff (pp) | engine trades | vectorbt trades | trade diff % | flags |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "vectorbt_total" in r:
            fl = ", ".join(k for k in ("flag_total", "flag_trades") if r.get(k)) or "none"
            L.append(f"| {r['candidate']} | {r['set']} | {f(r['engine_total'])} | {f(r['vectorbt_total'])} | {r['diff_pp']:.2f} | {r['engine_trades']} | {r['vectorbt_trades']} | {r['trade_diff_pct']:.1f} | {fl} |")
        else:
            L.append(f"| {r['candidate']} | {r['set']} | {f(r.get('engine_total'))} | {r.get('vectorbt_error') or r.get('engine_error')} | | | | | |")
    L += ["", "## backtrader (rule A2, BTC close above its 200-day SMA, next-open fills)"]
    L.append("- " + (bt_row.get("error") or f"engine total {f(bt_row['engine_total'])}, backtrader total {f(bt_row['backtrader_total'])}, diff {bt_row['diff_pp']:.2f} pp; entries engine {bt_row['engine_trades']} vs backtrader {bt_row['backtrader_trades']}; flags: "
                                         + (", ".join(k for k in ('flag_total', 'flag_trades') if bt_row.get(k)) or "none")))
    L += ["", "## QuantStats", ""] + [f"- {r['candidate']}: " + (f"Sharpe {r['qs_sharpe']:.2f}, max drawdown {r['qs_max_drawdown'] * 100:.1f} %, tear sheet `{r['qs_html']}`" if "qs_html" in r else r.get("qs_error", "not run")) for r in rows]
    L += ["", "Causes of any flag are written in `docs/research/P9_RESULTS.md` (section Cross-check) after reading this table. Freqtrade / Lean / Qlib: comparison notes only, not run."]
    open(os.path.join(DOCS, "CROSSCHECK_P9.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("crosscheck written")


if __name__ == "__main__":
    main()
