"""Master plan V3 S9: does a shorter history window change any signal?

For every strategy id given (default: the enabled list archived on 8 Nov), evaluate the live path at many points in time on the same
deterministic synthetic candles (tests/test_tiered_scan_equivalence.py generator) twice: with the normal 20-day window for every
role, and with a SHORT window for the fast roles (1m/5m/15m) while slower roles keep 20 days. A strategy is "safe to shorten" only if
every evaluation gives the identical candidate. Prints a table and writes docs/S9_LOOKBACK_EQUIVALENCE.json.

Usage: python tools/lookback_equivalence.py [--short-days 7] [--points 40]"""
import argparse
import glob
import json
import os
import sys
import time as _time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short-days", type=float, default=7)
    ap.add_argument("--points", type=int, default=40)
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "S9_LOOKBACK_EQUIVALENCE.json"))
    a = ap.parse_args()
    import pandas as pd
    import test_tiered_scan_equivalence as T
    from backtest_engine import strategy_library as lib
    import backtest_engine.mtf_context as mtf
    from backtest_engine.configured_strategy import ConfiguredStrategy
    from backtest_engine.mtf_context import MultiTimeframeContext
    from paper_trading.market_data_guard import closed_recent_frame
    lib._LIBRARY_DIR = os.path.join(ROOT, "strategies", "library")
    src = sorted(glob.glob(os.path.join(ROOT, "archive", "*", "local_paper_strategy_config.json")))[-1]
    ids = [r["strategy_id"] for r in json.load(open(src, encoding="utf-8"))["rows"] if r["enabled"]]
    clock = {"ms": 0}
    _time.time = lambda: clock["ms"] / 1000.0
    FAST = {"1m", "5m", "15m"}

    def fake(exchange, symbol, tf, start_ms=None, end_ms=None):
        df = T._frame(tf)
        now = pd.Timestamp(clock["ms"], unit="ms", tz="UTC")
        out = df[df.index <= now]
        if start_ms is not None:
            out = out[out.index >= pd.Timestamp(start_ms, unit="ms", tz="UTC")]
        return out.copy()
    mtf.get_ohlcv = fake

    def evaluate(cfg, short):
        day = 86_400_000
        frames = {}
        for role, tf in cfg.timeframes.items():
            days = a.short_days if (short and tf in FAST) else 20
            start = ((clock["ms"] - int(days * day)) // day) * day
            frames[role] = fake("x", "SYN", tf, start)
        ctx = MultiTimeframeContext.__new__(MultiTimeframeContext)
        ctx.exchange, ctx.symbol, ctx.roles, ctx.frames, ctx.merged = "x", "SYN", dict(cfg.timeframes), frames, None
        for role, tf in ctx.roles.items():
            ctx.frames[role], _ = closed_recent_frame(ctx.frames[role], tf)
        strat = ConfiguredStrategy(cfg)
        merged = strat.prepare(strat.prepare_context(ctx))
        if merged.empty:
            return None
        sig = strat.on_bar(merged, len(merged) - 1, position=None)
        return None if sig is None or sig.action not in ("buy", "sell") else (sig.action, sig.stop_loss, sig.take_profit)

    rows = []
    start = T.T0 + pd.Timedelta(days=T.DAYS - 1)
    for sid in ids:
        try:
            cfg = lib.load(sid)
        except Exception as e:
            rows.append({"id": sid, "status": f"load error {type(e).__name__}"})
            continue
        tfs = set(cfg.timeframes.values())
        if not tfs <= set(T.RULE):
            rows.append({"id": sid, "status": "timeframe not in synthetic set", "timeframes": dict(cfg.timeframes)})
            continue
        if not tfs & FAST:
            rows.append({"id": sid, "status": "no fast role (nothing to shorten)", "timeframes": dict(cfg.timeframes)})
            continue
        same = diff = signals = errors = 0
        t0 = _time.perf_counter()
        for k in range(a.points):
            clock["ms"] = int((start + pd.Timedelta(minutes=11 * k + 7)).timestamp() * 1000)
            try:
                full, short = evaluate(cfg, False), evaluate(cfg, True)
            except Exception:
                errors += 1
                continue
            signals += full is not None
            if full == short:
                same += 1
            else:
                diff += 1
        rows.append({"id": sid, "timeframes": dict(cfg.timeframes), "same": same, "diff": diff, "signals_full": signals, "errors": errors,
                     "status": "SAFE" if diff == 0 and errors == 0 and same > 0 else ("DIFFERS" if diff else "INCONCLUSIVE"),
                     "seconds": round(_time.perf_counter() - t0, 1)})
        print(rows[-1], flush=True)
    summary = {}
    for r in rows:
        summary[r["status"]] = summary.get(r["status"], 0) + 1
    json.dump({"short_days": a.short_days, "points": a.points, "summary": summary, "rows": rows}, open(a.out, "w", encoding="utf-8"), indent=1)
    print("SUMMARY", summary)


if __name__ == "__main__":
    main()
