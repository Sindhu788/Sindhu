"""Master plan V3: run ST1-ST10 on the DEVELOPMENT window (2025-11-01 .. 2026-07-08), analyse, and write the result files.

  D:/sindhu_venv_bt/Scripts/python.exe -m research.run_st run        # background jobs (resumable; finished jobs are skipped)
  D:/sindhu_venv_bt/Scripts/python.exe -m research.run_st analyze    # verdicts -> docs/strategies_v3/STxx_RESULT.md + summary
Every combination is registered in docs/TEST_REGISTER.json BEFORE its job runs. Data comes from the stored dataset through
research.universe_v3.load (lockbox guard). Nothing here touches the live system or the MAIN_WALLET."""
import importlib
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.environ.get("SINDHU_ST_JOBS", "D:/sindhu_runtime/st_v3_jobs")
SPECS = ["ST01", "ST02", "ST03", "ST04", "ST05", "ST06", "ST07", "ST08", "ST09", "ST10"]
KNOWN_TF = ("1m", "5m", "15m", "1h", "4h", "1d")
COST = {"1d": 1, "4h": 2, "1h": 3, "15m": 4, "5m": 5, "1m": 6}
SPEC_HASH = "238a87c"          # the prereg commit (docs/MASTER_PLAN_V3_STATE.md, ST0)


def module(spec_id):
    return importlib.import_module(f"research.strategies_v3.{spec_id.lower()}")


def timeframes(mod):
    return sorted({v for v in mod.TIMEFRAMES.values() if v in KNOWN_TF}, key=lambda t: COST[t])


def ranking():
    return [tuple(x) for x in json.load(open(os.path.join(ROOT, "docs", "strategies_v3", "UNIVERSE_RANKING.json"), encoding="utf-8"))]


def symbols_for(spec_id):
    from research import universe_v3 as u
    syms = list(u.universe(spec_id, ranking()))
    if spec_id in ("ST02", "ST09") and "BTCUSDT" not in syms:
        syms.append("BTCUSDT")                      # reference series (ST02 regime flag, ST09 ratio); ST09 never trades BTC
    return syms


def load_frames(spec_id):
    from research import universe_v3 as u
    mod = module(spec_id)
    return {s: {tf: u.load(s, tf) for tf in timeframes(mod)} for s in symbols_for(spec_id)}


def _plain(v):
    try:
        import numpy as np
        import pandas as pd
        if isinstance(v, pd.Timestamp):
            return int(v.timestamp() * 1000)
        if isinstance(v, np.generic):
            return v.item()
    except Exception:
        pass
    return v


def job_fn(job):
    """Runs in a worker process: one strategy x one grid combination over its whole universe."""
    sys.path.insert(0, ROOT)
    spec_id = job["strategy_id"]
    params = {k: v for k, v in job["params"].items() if k != "_k"}
    frames = load_frames(spec_id)
    t0 = time.time()
    trades = module(spec_id).simulate(frames, dict(params))
    return {"trades": [{k: _plain(v) for k, v in t.items()} for t in trades], "n": len(trades), "seconds": round(time.time() - t0, 1)}


def jobs():
    from research.job_queue import Job
    out = []
    for sid in SPECS:
        mod = module(sid)
        for k, params in enumerate(mod.GRID):
            out.append(Job(strategy_id=sid, spec_hash=SPEC_HASH, params=dict(params, _k=k), coin="universe", window="dev",
                           cost=COST[timeframes(mod)[0]] * 10 + k))
    return out


def register_all():
    from data_platform import test_register as reg
    n = 0
    for sid in SPECS:
        mod = module(sid)
        for k, params in enumerate(mod.GRID):
            n += reg.add(f"v3:{sid}:{k}", sid, params, ",".join(symbols_for(sid))[:120], "dev 2025-11-01..2026-07-08",
                         f"research.run_st prereg {SPEC_HASH}")
    return n


def _on_battery():
    try:
        import psutil
        b = psutil.sensors_battery()
        return bool(b is not None and not b.power_plugged)
    except Exception:
        return False


def run():
    from research.job_queue import JobQueue, order_by_cost
    print("registered", register_all(), "new tests", flush=True)
    q = JobQueue(OUT_DIR, workers=2, low_priority=True, on_battery=_on_battery, log_every_s=300)
    js = order_by_cost(jobs(), None)
    print(f"{len(js)} jobs -> {OUT_DIR}", flush=True)
    print(json.dumps(q.run(js, job_fn), default=str)[:2000], flush=True)


if __name__ == "__main__":
    sys.path.insert(0, ROOT)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run":
        run()
    elif cmd == "analyze":
        from research import st_report
        st_report.analyze_all(sys.modules[__name__])
    elif cmd == "register":
        print("registered", register_all())
    else:
        print("usage: run | register | analyze")
