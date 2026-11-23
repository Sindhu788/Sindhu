"""Master plan V3 S7: mark long-dead "running" batches/jobs in the LOCAL database as failed, after archiving the rows.

Only rows still 'running' whose updated_at is older than --older-than-days (default 2) are touched. Each row is first written to
archive/<UTC timestamp>/stuck_jobs.json, then: backtest_batches.status -> 'failed'; evolution_jobs.status -> 'failed' with an
error note. Nothing is deleted. Running it again finds nothing (idempotent). Never use it on the Cloud database.

Usage: python tools/clean_stuck_jobs.py [--db D:/sindhu/data/database/sindhu.db] [--dry-run]"""
import argparse
import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLES = {"backtest_batches": "batch_id", "evolution_jobs": "job_id"}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="D:/sindhu/data/database/sindhu.db")
    ap.add_argument("--older-than-days", type=float, default=2)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    now = datetime.now(timezone.utc)
    cutoff = (now - timedelta(days=a.older_than_days)).isoformat()
    con = sqlite3.connect(a.db, timeout=30)
    con.row_factory = sqlite3.Row
    found = {}
    for t, key in TABLES.items():
        rows = con.execute(f'SELECT * FROM "{t}" WHERE status = ? AND updated_at < ?', ("running", cutoff)).fetchall()
        found[t] = [dict(r) for r in rows]
    total = sum(len(v) for v in found.values())
    print({t: len(v) for t, v in found.items()}, "older than", cutoff)
    if not total or a.dry_run:
        return 0
    d = os.path.join(ROOT, "archive", now.strftime("%Y%m%dT%H%M%SZ"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "stuck_jobs.json"), "w", encoding="utf-8") as f:
        json.dump({"source": a.db, "archived_at": now.isoformat(), "rows": found}, f, indent=1, default=str)
    stamp = now.isoformat()
    with con:
        for r in found["backtest_batches"]:
            con.execute("UPDATE backtest_batches SET status='failed', updated_at=? WHERE batch_id=? AND status='running'", (stamp, r["batch_id"]))
        for r in found["evolution_jobs"]:
            con.execute("UPDATE evolution_jobs SET status='failed', error=?, updated_at=? WHERE job_id=? AND status='running'",
                        (f"abandoned: stuck 'running' since {r['updated_at']} (master plan V3 S7 cleanup)", stamp, r["job_id"]))
    print("archived to", d, "and marked", total, "rows failed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
