"""Grand Phase 1: the backtest_runs table (additive migration: CREATE TABLE IF NOT EXISTS, nothing else is touched) and the importer of the
frozen/result JSON files (docs/backtests/results/g1_*_lockbox.json). PAPER ONLY, research data: nothing here can open a trade.

One row per (strategy_id, config_hash, stage) where stage is 'design' or 'lockbox'; the import is idempotent (same key -> row replaced).
Rollback: `DROP TABLE backtest_runs` removes everything this module ever wrote."""
import glob
import json
import os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "docs", "backtests", "results")
_DDL = """CREATE TABLE IF NOT EXISTS backtest_runs (
    strategy_id TEXT, config_hash TEXT, stage TEXT, kind TEXT, period TEXT, data_version TEXT, trades INTEGER, win_pct REAL,
    profit_factor REAL, expectancy_r REAL, max_drawdown_r REAL, verdict TEXT, why TEXT, regime TEXT, payload TEXT, created_at TEXT,
    PRIMARY KEY (strategy_id, config_hash, stage))"""


def ensure():
    from data_engine import storage
    with storage.get_conn() as conn:
        conn.execute(_DDL)


def _rows(sql, params=()):
    from data_engine import storage
    with storage.get_conn() as conn:
        cur = conn.execute(sql, params)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
    return [dict(zip(cols, r)) for r in rows]


def _row(rec, stage, kind):
    part = rec.get(stage) or {}
    m = part.get("metrics") or {}
    return (rec["strategy_id"], rec["config_hash"], stage, kind, part.get("period"), rec.get("data_version"), m.get("trades"), m.get("win_pct"),
            m.get("profit_factor"), m.get("expectancy_r"), m.get("max_drawdown_r"), rec.get("verdict") if stage == "lockbox" else None,
            rec.get("why") if stage == "lockbox" else None, json.dumps((part.get("regime") or {}).get("label")), json.dumps(rec, separators=(",", ":")),
            datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"))


def import_files(directory=RES):
    """Load every g1 lockbox result file into the table. Returns the number of rows written."""
    from data_engine import storage
    ensure()
    n = 0
    for p in sorted(glob.glob(os.path.join(directory, "g1_*_lockbox.json"))):
        try:
            rec = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if not rec.get("strategy_id") or not rec.get("config_hash"):
            continue
        with storage.get_conn() as conn:
            for stage in ("design", "lockbox"):
                if not rec.get(stage):
                    continue
                conn.execute("DELETE FROM backtest_runs WHERE strategy_id = ? AND config_hash = ? AND stage = ?", (rec["strategy_id"], rec["config_hash"], stage))
                conn.execute("INSERT INTO backtest_runs (strategy_id, config_hash, stage, kind, period, data_version, trades, win_pct, profit_factor, expectancy_r, "
                             "max_drawdown_r, verdict, why, regime, payload, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", _row(rec, stage, "library"))
                n += 1
    return n


def latest():
    """{strategy_id: full result record} (lockbox rows only; the payload carries the design part too)."""
    ensure()
    out = {}
    for r in _rows("SELECT strategy_id, payload FROM backtest_runs WHERE stage = 'lockbox' ORDER BY created_at"):
        try:
            out[r["strategy_id"]] = json.loads(r["payload"])
        except Exception:
            continue
    return out
