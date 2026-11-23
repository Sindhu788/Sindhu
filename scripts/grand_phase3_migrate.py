"""Grand Phase 3 migration helper (additive and reversible).

  python scripts/grand_phase3_migrate.py backup  <dir>   # JSON export of the tables that matter (read only)
  python scripts/grand_phase3_migrate.py migrate         # creates the NEW tables only, then proves MAIN_WALLET totals are identical before / after
  python scripts/grand_phase3_migrate.py rollback        # drops ONLY the new tables and the saved gate overlay; proves MAIN_WALLET totals are unchanged

Uses the same database as the app (SINDHU_DATA_DIR for SQLite, DATABASE_URL for Postgres). Nothing is ever deleted from wallet_state, wallet_positions,
wallet_journal or config_change_log by this script except the single key '<MAIN>:limits_overlay' on rollback."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
BACKUP_TABLES = ("wallet_state", "wallet_positions", "wallet_journal", "config_change_log")


def backup(dest):
    from data_engine import storage
    from paper_trading import wallet
    wallet.ensure()
    os.makedirs(dest, exist_ok=True)
    out = {}
    for t in BACKUP_TABLES:
        try:
            with storage.get_conn() as conn:
                cur = conn.execute(f"SELECT * FROM {t}")
                cols = [d[0] for d in cur.description]
                rows = [dict(zip(cols, r)) for r in cur.fetchall()]
        except Exception:                       # table not created yet (fresh database): nothing to back up
            rows = []
        with open(os.path.join(dest, t + ".json"), "w", encoding="utf-8") as f:
            json.dump(rows, f, default=str)
        out[t] = len(rows)
    print("backup rows:", out)
    return out


def snapshot():
    from paper_trading import multi_wallet
    return multi_wallet.main_snapshot()


def migrate():
    from paper_trading import multi_wallet
    before = snapshot()
    multi_wallet.ensure()
    after = snapshot()
    ok = before == after
    print("MAIN before:", json.dumps(before, sort_keys=True))
    print("MAIN after: ", json.dumps(after, sort_keys=True))
    print("IDENTICAL" if ok else "MISMATCH")
    return ok


def rollback():
    from data_engine import storage
    from paper_trading import multi_wallet, wallet
    before = snapshot()
    with storage.get_conn() as conn:
        for t in multi_wallet.NEW_TABLES:
            conn.execute(f"DROP TABLE IF EXISTS {t}")
        conn.execute("DELETE FROM wallet_state WHERE k = ?", (f"{wallet.WALLET_ID}:limits_overlay",))
    multi_wallet._ready[0] = None
    after = snapshot()
    ok = before == after
    print("rolled back; MAIN totals", "UNCHANGED" if ok else "CHANGED")
    return ok


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "backup":
        backup(sys.argv[2])
    elif cmd == "migrate":
        sys.exit(0 if migrate() else 1)
    elif cmd == "rollback":
        sys.exit(0 if rollback() else 1)
    else:
        print(__doc__)
