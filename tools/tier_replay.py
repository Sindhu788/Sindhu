"""Master plan V4 V3-S1: 7-day replay on STORED market data -- full scan vs tiered scan (tier_gate / "armed" coins).

Reads Binance 1m candles from the local Parquet store (read-only, default D:/sindhu_data/candles/binance/<SYM>/1m/*.parquet), resamples
them in memory like the live path, and replays live scans on a fake clock every --every minutes over --days days. Both runs use the
production path (paper_trading.signal_generator.strategy_candidates with the candle memo ON); the only difference is
SINDHU_TIER_ARMING. A run is identical when every scan's candidate list (strategy, action, entry, stop, target) is the same.
Strategies: the enabled list archived on 8 Nov that has a higher-timeframe condition in every entry path (the only ones the gate can
touch; every other strategy is evaluated exactly as before by construction), or --ids.

Needs pyarrow: run with D:/sindhu_venv_bt/Scripts/python.exe tools/tier_replay.py [--days 7 --every 5 --coins BTCUSDT,ETHUSDT]
Writes docs/S1_TIERED_REPLAY.json (counts, timing, every difference)."""
import argparse
import glob
import json
import os
import sys
import time as _time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

RULE = {"1m": "1min", "3m": "3min", "5m": "5min", "15m": "15min", "30m": "30min", "1h": "1h", "2h": "2h", "4h": "4h", "1d": "1D"}


def _eligible_ids():
    from backtest_engine import strategy_library as lib
    src = sorted(glob.glob(os.path.join(ROOT, "archive", "*", "local_paper_strategy_config.json")))[-1]
    ids = [r["strategy_id"] for r in json.load(open(src, encoding="utf-8"))["rows"] if r["enabled"]]
    out = []
    for sid in ids:
        try:
            cfg = lib.load(sid)
        except Exception:
            continue
        tfs = dict(cfg.timeframes)
        roles = {r for r, t in tfs.items() if r != "entry" and t != tfs.get("entry")}
        tagged = lambda conds: any(getattr(c, "role", None) in roles for c in conds or [])
        if cfg.entry_rule_groups:
            paths = [g.get("conditions") or [] for g in cfg.entry_rule_groups]
        elif cfg.long_entry_conditions or cfg.short_entry_conditions:
            paths = [p for p in (cfg.long_entry_conditions, cfg.short_entry_conditions) if p]
        else:
            paths = [cfg.entry_conditions]
        if set(tfs.values()) <= set(RULE) and (tagged(cfg.confirmation_conditions) or (paths and all(tagged(p) for p in paths))):
            out.append(sid)
    return out, os.path.relpath(src, ROOT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--every", type=int, default=5, help="minutes between scans")
    ap.add_argument("--coins", default="BTCUSDT,ETHUSDT")
    ap.add_argument("--end", default="2026-10-31T23:00:00Z")
    ap.add_argument("--ids", default="")
    ap.add_argument("--store", default="D:/sindhu_data/candles/binance")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "S1_TIERED_REPLAY.json"))
    ap.add_argument("--merge", nargs="*", help="combine per-run JSON files into --out and exit")
    a = ap.parse_args()
    if a.merge:
        return merge(a.merge, a.out)
    os.environ["SINDHU_RESAMPLE_CACHE"] = "0"          # the fake feed below is the cache
    os.environ["SINDHU_TIERED_SCAN"] = "1"             # candle memo ON in both runs (production default)
    import pandas as pd
    from backtest_engine import strategy_library as lib
    import backtest_engine.mtf_context as mtf
    lib._LIBRARY_DIR = os.path.join(ROOT, "strategies", "library")
    from paper_trading import signal_generator, candle_memo, tier_gate

    ids, src = (a.ids.split(","), "--ids") if a.ids else _eligible_ids()
    strategies = []
    for sid in ids:
        cfg = lib.load(sid)
        meta = json.load(open(os.path.join(lib._LIBRARY_DIR, sid, "meta.json"), encoding="utf-8"))
        strategies.append({"strategy_id": sid, "strategy_name": meta.get("name", sid), "priority": 5,
                           "strategy_version": meta.get("current_version"), "config": cfg})

    end = pd.Timestamp(a.end)
    start = end - pd.Timedelta(days=a.days)
    hist_from = start - pd.Timedelta(days=22)
    frames = {}
    for coin in a.coins.split(","):
        parts = []
        for p in sorted(glob.glob(os.path.join(a.store, coin, "1m", "*.parquet"))):
            ym = os.path.basename(p)[:7]
            if hist_from.strftime("%Y-%m") <= ym <= end.strftime("%Y-%m"):
                parts.append(pd.read_parquet(p, columns=["open_time", "open", "high", "low", "close", "volume"]))
        df = pd.concat(parts).drop_duplicates("open_time").sort_values("open_time")
        df.index = pd.to_datetime(df.pop("open_time"), unit="ms", utc=True)
        df = df[(df.index >= hist_from) & (df.index <= end + pd.Timedelta(hours=2))].astype(float)
        frames[coin] = {"1m": df}
        for tf, rule in RULE.items():
            if tf != "1m":
                frames[coin][tf] = df.resample(rule, label="left", closed="left").agg(
                    {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()

    clock = {"ms": 0}
    _time.time = lambda: clock["ms"] / 1000.0

    def fake(exchange, symbol, tf, start_ms=None, end_ms=None):
        df = frames[symbol][tf]
        now = pd.Timestamp(clock["ms"], unit="ms", tz="UTC")
        lo = pd.Timestamp(start_ms, unit="ms", tz="UTC") if start_ms is not None else df.index[0]
        return df.loc[lo:now].copy()                    # includes the still-forming candle, like the live feed
    mtf.get_ohlcv = fake

    def run(tier_on):
        os.environ["SINDHU_TIER_ARMING"] = "1" if tier_on else "0"
        candle_memo.clear()
        tier_gate.clear()
        out, scan_s = [], []
        t = start
        while t <= end:
            clock["ms"] = int((t + pd.Timedelta(seconds=17)).timestamp() * 1000)
            row = []
            t0 = _time.perf_counter()
            for coin in frames:
                for c in signal_generator.strategy_candidates("binance", coin, strategies, [], {"lookback_days": 20}):
                    row.append((coin, c["strategy_id"], c["action"], round(c["entry_price"], 8), c.get("stop_loss"), c.get("take_profit")))
            scan_s.append(_time.perf_counter() - t0)
            out.append((t.isoformat(), sorted(row, key=str)))
            t += pd.Timedelta(minutes=a.every)
            if len(out) % 100 == 0:
                print(f"[{'tiered' if tier_on else 'full'}] {len(out)} scans, {sum(scan_s):.0f}s", flush=True)
        return out, scan_s, candle_memo.stats(), tier_gate.stats()

    w0 = _time.perf_counter()
    full, full_s, full_memo, _ = run(False)
    w1 = _time.perf_counter()
    tier, tier_s, tier_memo, gate = run(True)
    w2 = _time.perf_counter()
    diffs = [{"scan": f[0], "full": f[1], "tiered": g[1]} for f, g in zip(full, tier) if f[1] != g[1]]
    signals = sum(len(f[1]) for f in full)
    by_strat = {}
    for _, row in full:
        for r in row:
            by_strat[r[1]] = by_strat.get(r[1], 0) + 1
    res = {
        "window_utc": [start.isoformat(), end.isoformat()], "scan_every_min": a.every, "coins": list(frames),
        "strategies": [{"id": s["strategy_id"], "timeframes": dict(s["config"].timeframes)} for s in strategies],
        "strategy_source": src, "scans": len(full), "signals_full": signals,
        "signals_tiered": sum(len(g[1]) for g in tier), "signals_by_strategy_full": by_strat,
        "identical": not diffs, "differences": diffs[:50], "difference_count": len(diffs),
        "evaluations_full": full_memo["misses"], "evaluations_tiered": gate["evaluated"],
        "skipped_by_gate": gate["skipped"], "disarms_recorded": gate["disarmed"], "disarms_expired": gate["expired"],
        "memo_full": full_memo, "memo_tiered": tier_memo,
        "seconds_full": round(w1 - w0, 1), "seconds_tiered": round(w2 - w1, 1),
        "avg_scan_s_full": round(sum(full_s) / len(full_s), 3), "avg_scan_s_tiered": round(sum(tier_s) / len(tier_s), 3),
    }
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w", encoding="utf-8"), indent=1, default=str)
    print(json.dumps({k: v for k, v in res.items() if k not in ("differences", "strategies")}, indent=1, default=str))


def merge(paths, out):
    parts = [json.load(open(p, encoding="utf-8")) for p in paths]
    keys_sum = ("scans", "signals_full", "signals_tiered", "difference_count", "evaluations_full", "evaluations_tiered",
                "skipped_by_gate", "disarms_recorded", "disarms_expired", "seconds_full", "seconds_tiered")
    res = {k: round(sum(p[k] for p in parts), 1) for k in keys_sum}
    res["identical"] = all(p["identical"] for p in parts)
    res["runs"] = [{k: p[k] for k in ("coins", "strategies", "window_utc", "scan_every_min", "identical", "scans", "signals_full",
                                      "evaluations_full", "evaluations_tiered", "skipped_by_gate", "seconds_full", "seconds_tiered",
                                      "signals_by_strategy_full", "difference_count")} for p in parts]
    res["differences"] = [d for p in parts for d in p["differences"]][:50]
    json.dump(res, open(out, "w", encoding="utf-8"), indent=1, default=str)
    print(json.dumps({k: v for k, v in res.items() if k != "runs"}, indent=1, default=str))


if __name__ == "__main__":
    main()
