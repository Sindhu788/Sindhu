"""Master plan V3 X09: capacity check per strategy (reporting only, no effect on live behaviour).

What this measures: for each ST1-ST10 job record in <jobs>/STxx/*.json (status DONE, trades with entry/exit price), the net per-trade
return is  (exit/entry - 1) x 100  minus an ASSUMED round-trip base cost of 0.30 % (0.1 % fee + 0.05 % slippage per side). The records
hold no costs and no volume. Liquidity comes from the daily candle files (D:/sindhu_data/daily/<SYMBOL>_1d.parquet): average 1-minute
dollar volume = median over the last 90 daily bars of quote_volume / 1440. A strategy's liquidity is the MEDIAN over its trades' symbols.
Then risk_v3.capacity() applies the X02 slippage model at each order size and reports the largest size whose expectancy stays > 0.
It is NOT a re-run of the backtests at different sizes (backtests have no market-impact model); it re-prices the recorded trades.

Run with the research venv (pyarrow):  D:/sindhu_venv_bt/Scripts/python.exe tools/capacity_check.py [--jobs DIR] [--daily DIR] [--out FILE.json]
"""
import argparse
import glob
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paper_trading import risk_v3  # noqa: E402

BASE_ROUND_TRIP_COST_PCT = 0.30
SIZES = (10, 50, 100, 500, 1000, 5000, 10000, 50000, 100000, 500000, 1000000)


def load_trades(jobs_dir):
    """{strategy_id: [(symbol, return_pct_before_costs)]} from DONE job records."""
    out = {}
    for f in sorted(glob.glob(os.path.join(jobs_dir, "*", "*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if d.get("status") != "DONE" or not d.get("result"):
            continue
        for t in d["result"].get("trades") or []:
            try:
                e, x = float(t["entry_price"]), float(t["exit_price"])
                if e > 0:
                    out.setdefault(d["strategy_id"], []).append((str(t.get("symbol")), (x / e - 1.0) * 100.0))
            except Exception:
                continue
    return out


def avg_1m_dollar_volume(daily_dir, symbol, bars=90):
    try:
        import pandas as pd
        df = pd.read_parquet(os.path.join(daily_dir, f"{symbol}_1d.parquet"), columns=["quote_volume"])
        v = float(df["quote_volume"].tail(bars).median()) / 1440.0
        return v if v > 0 else None
    except Exception:
        return None


def run(jobs_dir, daily_dir):
    trades = load_trades(jobs_dir)
    vol_cache, rows = {}, []
    for sid in sorted(trades):
        tr = trades[sid]
        rets = [r - BASE_ROUND_TRIP_COST_PCT for _s, r in tr]
        vols = []
        for s in {s for s, _r in tr}:
            if s not in vol_cache:
                vol_cache[s] = avg_1m_dollar_volume(daily_dir, s)
            if vol_cache[s]:
                vols.append(vol_cache[s])
        vol = statistics.median(vols) if vols else None
        base_exp = sum(rets) / len(rets)
        cap = risk_v3.capacity(rets, vol, SIZES) if vol else None
        rows.append({"strategy": sid, "trades": len(rets), "symbols": len({s for s, _r in tr}), "expectancy_pct_after_base_costs": round(base_exp, 4),
                     "median_1m_dollar_volume": round(vol, 2) if vol else None,
                     "capacity_usd": cap,
                     "note": ("no trades" if not rets else "volume unknown" if not vol else
                              "no edge even at the smallest size" if cap is None else
                              f"edge survives up to this size; largest tested size is {max(SIZES):,}" if cap >= max(SIZES) else "")})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", default="D:/sindhu_runtime/st_v3_jobs")
    ap.add_argument("--daily", default="D:/sindhu_data/daily")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    rows = run(a.jobs, a.daily)
    print(f"{'strategy':9}{'trades':>8}{'exp% net':>10}{'1m $vol':>14}{'capacity $':>13}  note")
    for r in rows:
        print(f"{r['strategy']:9}{r['trades']:>8}{r['expectancy_pct_after_base_costs']:>10}{r['median_1m_dollar_volume'] or '-':>14}"
              f"{r['capacity_usd'] if r['capacity_usd'] is not None else '-':>13}  {r['note']}")
    if a.out:
        json.dump(rows, open(a.out, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
