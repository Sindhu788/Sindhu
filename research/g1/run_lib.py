"""Grand prompt Phase 1: run every library strategy (the 42 of the validation protocol) over the FULL stored year with the unchanged engine
and cost model of data_platform.protocol_run (nothing is tuned). Trades go to OUR OWN folder (the parallel job's folders stay read-only).
The design / lockbox split is applied afterwards by entry time (valid: no parameter is trained). Resumable per (strategy, coin).
Usage: python -m research.g1.run_lib --workers 3 [--strategies id1,id2] [--coins N]"""
import argparse
import datetime as dt
import gzip
import json
import multiprocessing as mp
import os
import shutil
import sys
import time

RUN = r"D:\sindhu_g1_run"
os.environ["SINDHU_BACKTEST_SOURCE"] = "dataplatform"
os.environ["SINDHU_DATA_ROOT"] = os.path.join(RUN, "dataroot")        # OWN COPY of the candles (the parallel job's folder is never written)
os.environ["SINDHU_FINAL_EXAM"] = "I_ACCEPT_ONE_LOOK"                  # audited access log lives in OUR manifest copy
os.environ["SINDHU_DATA_DIR"] = os.path.join(RUN, "data")
os.environ["SINDHU_STRATEGY_LIBRARY_DIR"] = os.path.join(RUN, "library")
END_MS = 1793836800000          # 2026-11-05T00:00Z (exclusive), end of the stored data
START_MS = 1761955200000        # 2025-11-01T00:00Z


def _init_worker():
    import ctypes
    try:
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
    except Exception:
        pass


def run_one(args):
    sid, symbol, rank, start_ms, end_ms, out_dir = args
    path = os.path.join(out_dir, "trades", sid, f"{symbol}.json.gz")
    if os.path.exists(path):
        return {"sid": sid, "symbol": symbol, "skipped": True}
    t0 = time.time()
    from backtest_engine import strategy_library
    from backtest_engine.configured_strategy import ConfiguredStrategy
    from backtest_engine.engine import run_backtest
    from backtest_engine.mtf_context import MultiTimeframeContext
    from data_platform import backtest_source, cost_model
    backtest_source.set_final_exam(True, "grand-phase1")
    try:
        cfg = strategy_library.load(sid)
        ctx = MultiTimeframeContext("binance", symbol, cfg.timeframes, start_ms, end_ms)
        if ctx.is_empty():
            return {"sid": sid, "symbol": symbol, "error": "no data", "seconds": round(time.time() - t0, 1)}
        m1 = backtest_source.loader().load(symbol, "1m", start=start_ms, end=min(end_ms, start_ms + 30 * 86_400_000))
        rng = cost_model.median_range_pct_1m(m1["high"].to_numpy(), m1["low"].to_numpy()) if len(m1) else 0.1
        costs = cost_model.settings_for(rank, rng)
        settings = {"initial_balance": 1000.0, "position_size_pct": 10.0, "risk_pct": cfg.risk_pct or 1.0, **costs}
        strat = ConfiguredStrategy(cfg)
        merged = strat.prepare_context(ctx)
        trades, equity, final = run_backtest(merged, strat, settings)
    except Exception as e:
        return {"sid": sid, "symbol": symbol, "error": f"{type(e).__name__}: {str(e)[:160]}", "seconds": round(time.time() - t0, 1)}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    keep = ["side", "entry_time", "exit_time", "entry_price", "exit_price", "pnl", "gross_pnl", "commission_cost", "slippage_cost", "spread_cost",
            "risk_amount", "exit_reason", "is_partial"]
    slim = [{k: t.get(k) for k in keep} for t in trades]
    tmp = path + ".tmp"
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump({"strategy_id": sid, "symbol": symbol, "rank": rank, "costs": costs, "start_ms": start_ms, "end_ms": end_ms, "trades": slim}, f)
    os.replace(tmp, path)
    return {"sid": sid, "symbol": symbol, "trades": len(slim), "seconds": round(time.time() - t0, 1)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--strategies", default="")
    ap.add_argument("--coins", type=int, default=60)
    ap.add_argument("--cap-min", type=float, default=110.0)
    a = ap.parse_args(argv)
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    os.makedirs(os.path.join(RUN, "data"), exist_ok=True)
    if not os.path.isdir(os.environ["SINDHU_STRATEGY_LIBRARY_DIR"]):
        shutil.copytree(r"D:\sindhu_runtime\strategy_library", os.environ["SINDHU_STRATEGY_LIBRARY_DIR"])
    from data_platform import store, universe
    root = store.root()
    uni = universe.load_latest(root)["symbols"][: a.coins]
    ids = [s["id"] for s in json.load(open(r"D:\sindhu_data\experiments\strategies_42.json", encoding="utf-8"))]
    if a.strategies:
        ids = [i for i in ids if i in set(a.strategies.split(","))]
    jobs = [(sid, s, r + 1, START_MS, END_MS, RUN) for r, s in enumerate(uni) for sid in ids]       # coin-major: a partial run covers the most liquid coins for EVERY strategy
    log = os.path.join(RUN, "progress.json")
    done, t0, errs = 0, time.time(), 0
    print(f"{len(jobs)} runs ({len(ids)} strategies x {len(uni)} coins), window 2025-11-01..2026-11-05 UTC", flush=True)
    with mp.Pool(a.workers, initializer=_init_worker) as pool:
        for res in pool.imap_unordered(run_one, jobs):
            done += 1
            if "error" in res:
                errs += 1
                print("ERROR", res, flush=True)
            if done % 10 == 0:
                json.dump({"done": done, "total": len(jobs), "errors": errs, "elapsed_min": round((time.time() - t0) / 60, 1), "last": res}, open(log, "w"))
            if (time.time() - t0) / 60 > a.cap_min:
                print("TIME CAP reached, PARTIAL", flush=True)
                pool.terminate()
                break
    json.dump({"done": done, "total": len(jobs), "errors": errs, "elapsed_min": round((time.time() - t0) / 60, 1), "finished": done == len(jobs)}, open(log, "w"))
    print("finished", done, "of", len(jobs), "in", round((time.time() - t0) / 60, 1), "min; errors", errs)


if __name__ == "__main__":
    mp.freeze_support()
    main()
