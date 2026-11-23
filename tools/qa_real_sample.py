"""Master plan V4 V3-UI: build an ISOLATED QA data folder with a small READ-ONLY sample of real rows from the laptop's SQLite database.

    D:/sindhu_venv_stable/Scripts/python.exe tools/qa_real_sample.py [--src D:/sindhu/data/database/sindhu.db] [--dest D:/sindhu_runtime/qa_v4_real]

- The source is opened with the sqlite3 URI `file:...?mode=ro` (read-only); nothing is ever written to it and the big file is never copied.
- Copied: the last N rows of the tables the Home / Mission / Trades / Edge / System pages read (closed + open paper positions, wallet
  tables, strategy groups/config/state, alerts, decision log, telegram log). Column lists are intersected with the QA schema.
- A fresh QA login is created; its username + password are written ONLY to <dest>/qa_credentials.json (never printed).
Run the QA server on it with tools/qa_real_server.cmd-style env (SINDHU_DATA_DIR=<dest>, SINDHU_SAFE_START=1: engine and schedulers off)."""
import argparse
import json
import os
import secrets
import sqlite3
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMITS = {  # table -> (order column, max rows); None = whole table (small)
    "paper_positions": ("entry_time", 600), "paper_account_state": (None, None), "paper_strategy_config": (None, None),
    "paper_strategy_groups": (None, None), "paper_strategy_performance": (None, None), "paper_alerts": ("rowid", 300),
    "paper_decision_log": ("rowid", 500), "telegram_message_log": (None, None), "wallet_state": (None, None),
    "wallet_positions": ("rowid", 300), "wallet_journal": ("rowid", 500), "paper_scan_log": ("started_at", 300),
}


def _init_dest(dest):
    """Create the QA schema in a child process so SINDHU_DATA_DIR is set before data_engine is imported."""
    code = ("from data_engine import storage; storage.init_db(); from paper_trading import wallet; wallet.ensure(); "
            "from paper_trading import scan_telemetry as st; import data_engine.storage as s\n"
            "with s.get_conn() as c:\n"
            "    c.execute('''CREATE TABLE IF NOT EXISTS paper_scan_log (id TEXT PRIMARY KEY, started_at TEXT NOT NULL, completed_at TEXT NOT NULL,"
            " kind TEXT NOT NULL, outcome TEXT NOT NULL, reason TEXT NOT NULL, coins_scanned INTEGER NOT NULL, candidates INTEGER NOT NULL,"
            " rejected INTEGER NOT NULL, accepted INTEGER NOT NULL, no_trade INTEGER NOT NULL, errors INTEGER NOT NULL, market_json TEXT NOT NULL)''')\n"
            "print(s.DB_PATH)")
    env = dict(os.environ, SINDHU_DATA_DIR=dest, SINDHU_SAFE_START="1")
    for k in list(env):
        if any(m in k.upper() for m in ("TOKEN", "SECRET", "PASSWORD", "DATABASE_URL", "CHAT_ID")):
            del env[k]
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        raise SystemExit("schema init failed: " + out.stderr[-400:])
    return out.stdout.strip().splitlines()[-1]


def _cols(conn, table):
    return [r[1] for r in conn.execute(f"PRAGMA table_info([{table}])")]


def copy_sample(src_path, dst_path):
    src = sqlite3.connect(f"file:{src_path.replace(os.sep, '/')}?mode=ro", uri=True, timeout=10)
    dst = sqlite3.connect(dst_path, timeout=10)
    have = {r[0] for r in src.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    report = {}
    for table, (order, limit) in LIMITS.items():
        if table not in have:
            report[table] = "not in source"
            continue
        dcols = _cols(dst, table)
        if not dcols:
            report[table] = "not in QA schema"
            continue
        cols = [c for c in _cols(src, table) if c in dcols]
        sel = ", ".join(f"[{c}]" for c in cols)
        sql = f"SELECT {sel} FROM [{table}]"
        if table == "paper_positions":         # every open row + the newest closed ones
            rows = src.execute(sql + " WHERE status = 'open'").fetchall()
            rows += src.execute(sql + f" WHERE status != 'open' ORDER BY [{order}] DESC LIMIT ?", (limit,)).fetchall()
        elif limit:
            rows = src.execute(sql + f" ORDER BY [{order}] DESC LIMIT ?", (limit,)).fetchall()
        else:
            rows = src.execute(sql).fetchall()
        dst.execute(f"DELETE FROM [{table}]")
        dst.executemany(f"INSERT OR REPLACE INTO [{table}] ({sel}) VALUES ({', '.join('?' * len(cols))})", rows)
        report[table] = len(rows)
    dst.commit()
    src.close()
    dst.close()
    return report


def make_login(dest):
    user, pw = "qa_real", secrets.token_urlsafe(18)
    code = "import sys; from sindhu_web import auth; auth.set_credentials(sys.argv[1], sys.stdin.read())"
    env = dict(os.environ, SINDHU_DATA_DIR=dest)
    for k in list(env):
        if any(m in k.upper() for m in ("TOKEN", "SECRET", "PASSWORD", "DATABASE_URL", "CHAT_ID")):
            del env[k]
    out = subprocess.run([sys.executable, "-c", code, user], cwd=ROOT, env=env, input=pw, capture_output=True, text=True, timeout=120)
    if out.returncode != 0:
        raise SystemExit("login setup failed (details hidden)")
    with open(os.path.join(dest, "qa_credentials.json"), "w", encoding="utf-8") as f:
        json.dump({"username": user, "password": pw}, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="D:/sindhu/data/database/sindhu.db")
    ap.add_argument("--dest", default="D:/sindhu_runtime/qa_v4_real")
    a = ap.parse_args()
    if os.path.abspath(a.dest).lower().startswith(os.path.abspath(os.path.dirname(os.path.dirname(a.src))).lower()):
        raise SystemExit("refusing: the QA folder must not be inside the real data folder")
    os.makedirs(a.dest, exist_ok=True)
    db = _init_dest(a.dest)
    print("QA database:", db)
    print("copied rows:", json.dumps(copy_sample(a.src, db)))
    make_login(a.dest)
    print("QA login written to", os.path.join(a.dest, "qa_credentials.json"), "(not printed)")


if __name__ == "__main__":
    main()
