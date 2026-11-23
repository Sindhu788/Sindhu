"""Master plan V3 S2: profile ONE live-candle scan on the laptop, the way Cloud scans (SINDHU_LIVE_CANDLES=1), in an ISOLATED temp
data folder. Never touches D:/sindhu/data. Telegram is dry-run and public signals are blocked; positions it may open live only in the
temp database and are thrown away. Writes the top functions by cumulative time and the stage line to a markdown file.

Usage (stable venv): python tools/profile_scan.py --coins 3 --out docs/PROFILE_LOCAL.md
Needs internet (public exchange candles, no API key)."""
import argparse
import cProfile
import io
import os
import pstats
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _copy_strategy_configs(src, storage):
    """Copy the enabled-strategy rows from the real database (read-only URI) into the temp database. Returns the row count."""
    import sqlite3
    if not os.path.exists(src):
        return 0
    with sqlite3.connect(f"file:{src}?mode=ro", uri=True) as s:
        cur = s.execute("SELECT * FROM paper_strategy_config")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
    with storage.get_conn() as conn:
        conn.executemany(f"INSERT OR REPLACE INTO paper_strategy_config ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", rows)
    return len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", type=int, default=3)
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "PROFILE_LOCAL.md"))
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--from-db", default=r"D:\sindhu\data\database\sindhu.db",
                    help="real local database, opened READ-ONLY: only the paper_strategy_config rows are copied into the temp database")
    ap.add_argument("--library", default=r"D:\sindhu_runtime\strategy_library", help="strategy library, COPIED into the temp folder")
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="sindhu_profile_")
    data, lib_copy = os.path.join(tmp, "data"), os.path.join(tmp, "library")
    os.makedirs(data)
    if os.path.isdir(a.library):
        shutil.copytree(a.library, lib_copy)
    os.environ.update({"SINDHU_DATA_DIR": data, "SINDHU_STRATEGY_LIBRARY_DIR": lib_copy, "SINDHU_LIVE_CANDLES": "1", "SINDHU_TELEGRAM_DRY_RUN": "1",
                       "SINDHU_PUBLIC_SIGNAL_OWNER": "disabled", "SINDHU_VERBOSE_SCAN": "1"})
    for k in ("SINDHU_SAFE_START", "DATABASE_URL", "TEST_DATABASE_URL", "SINDHU_PUBLIC_SIGNALS"):
        os.environ.pop(k, None)
    sys.path.insert(0, ROOT)
    lines = []
    try:
        from data_engine import storage
        storage.init_db()
        n_cfg = _copy_strategy_configs(a.from_db, storage)
        print(f"copied {n_cfg} paper_strategy_config rows (source opened read-only)", flush=True)
        from paper_trading import config as pt_config, engine as eng_mod
        cfg = pt_config.load()
        cfg["coin_filter_top_n"] = a.coins
        pt_config.save(cfg) if hasattr(pt_config, "save") else None
        e = eng_mod.engine
        e._log = lambda msg: (lines.append(str(msg)), print(msg, flush=True))
        prof = cProfile.Profile()
        t0 = time.time()
        prof.enable()
        try:
            e._tick()
        finally:
            prof.disable()
        took = time.time() - t0
        s = io.StringIO()
        pstats.Stats(prof, stream=s).sort_stats("cumulative").print_stats(a.top)
        stage_lines = [ln for ln in lines if ln.startswith(("[scan-stages]", "[scan-db]", "[paper-trading] scan finished"))]
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(f"# Local scan profile (master plan V3 S2)\n\nOne live-candle scan of {a.coins} coins in an isolated temp folder, "
                    f"{took:.0f} s wall time, measured {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} with cProfile "
                    "(cProfile itself slows Python code by roughly 1.5-2x; use the ranking, not the absolute seconds).\n\n")
            f.write("## Stage lines\n\n```\n" + "\n".join(stage_lines) + "\n```\n\n")
            f.write(f"## Top {a.top} functions by cumulative time\n\n```\n" + s.getvalue().strip() + "\n```\n")
        print(f"written {a.out} ({took:.0f} s)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
