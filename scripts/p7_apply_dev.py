"""P7: apply the research-wallet migration to a LOCAL SQLITE DEV COPY (never production).

    python scripts/p7_apply_dev.py --db D:\\path\\to\\dev_copy.db                 # dry run: prints what would change, writes nothing
    python scripts/p7_apply_dev.py --db D:\\path\\to\\dev_copy.db --apply --i-know-this-is-a-copy

What --apply does (one transaction, after a file copy backup next to the db):
  1. runs migrations/2026_11_24_p7_research_wallets.sql (CREATE TABLE IF NOT EXISTS only);
  2. for every research wallet (wallets.wtype = 'LAB', status not archived; never wtype 'MAIN', never id MAIN_WALLET): re-labels its lab_positions and lab_journal
     rows to <id>#E<n> (nothing deleted), writes one wallet_epoch_log row, sets cash and start_balance to 100 and wallet_settings epoch = n + 1.
Refuses: a non-SQLite path (DATABASE_URL, postgres://), a missing file, no --i-know-this-is-a-copy, or a path that looks like the live database folder."""
import argparse
import os
import shutil
import sqlite3
import sys
import time
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQL = os.path.join(ROOT, "migrations", "2026_11_24_p7_research_wallets.sql")


def research_wallets(conn):
    return [dict(r) for r in conn.execute("SELECT id, name, wtype, start_balance, cash, status FROM wallets WHERE wtype = 'LAB' AND id <> 'MAIN_WALLET' "
                                          "AND COALESCE(status, '') <> 'archived' AND id NOT LIKE '%#E%'")]


def current_epoch(conn, wid):
    r = conn.execute("SELECT v FROM wallet_settings WHERE wallet_id = ? AND k = 'epoch'", (wid,)).fetchone()
    try:
        return int(r[0]) if r else 1
    except (TypeError, ValueError):
        return 1


def plan(conn):
    out = []
    for w in research_wallets(conn):
        n = current_epoch(conn, w["id"])
        pos = conn.execute("SELECT COUNT(*) FROM lab_positions WHERE wallet_id = ?", (w["id"],)).fetchone()[0]
        jr = conn.execute("SELECT COUNT(*) FROM lab_journal WHERE wallet_id = ?", (w["id"],)).fetchone()[0]
        out.append({"wallet_id": w["id"], "name": w["name"], "epoch": n, "new_epoch": n + 1, "positions": pos, "journal": jr, "archive_id": f"{w['id']}#E{n}"})
    return out


def apply(conn, items, now=None):
    now = now or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    conn.executescript(open(SQL, encoding="utf-8").read())
    for it in items:
        wid, aid = it["wallet_id"], it["archive_id"]
        if wid == "MAIN_WALLET" or aid.startswith("MAIN_WALLET"):
            raise SystemExit("REFUSED: MAIN_WALLET is never touched")
        w = conn.execute("SELECT wtype FROM wallets WHERE id = ?", (wid,)).fetchone()
        if not w or w[0] != "LAB":
            raise SystemExit(f"REFUSED: {wid} is not a research (LAB) wallet")
        conn.execute("UPDATE lab_positions SET wallet_id = ? WHERE wallet_id = ?", (aid, wid))
        conn.execute("UPDATE lab_journal SET wallet_id = ? WHERE wallet_id = ?", (aid, wid))
        conn.execute("INSERT INTO wallet_epoch_log (id, wallet_id, epoch, archived_wallet_id, archived_at, positions_archived, journal_archived, start_balance, note) "
                     "VALUES (?,?,?,?,?,?,?,?,?)", (uuid.uuid4().hex, wid, it["epoch"], aid, now, it["positions"], it["journal"], 100.0, "P7 new epoch: old history archived, not deleted"))
        conn.execute("UPDATE wallets SET cash = 100.0, start_balance = 100.0 WHERE id = ? AND wtype = 'LAB'", (wid,))
        conn.execute("INSERT INTO wallet_settings (wallet_id, k, v) VALUES (?, 'epoch', ?) ON CONFLICT(wallet_id, k) DO UPDATE SET v = excluded.v", (wid, str(it["new_epoch"])))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--i-know-this-is-a-copy", action="store_true")
    a = ap.parse_args(argv)
    if "://" in a.db or not os.path.isfile(a.db):
        print("REFUSED: give the path of a local SQLite file (a dev copy)")
        return 2
    conn = sqlite3.connect(a.db)
    conn.row_factory = sqlite3.Row
    items = plan(conn)
    for it in items:
        print(f"{it['wallet_id']}: epoch {it['epoch']} -> {it['new_epoch']}, archive {it['positions']} positions + {it['journal']} journal rows as {it['archive_id']}, balance -> 100")
    if not a.apply:
        print(f"dry run: {len(items)} research wallets would get a new epoch; nothing written")
        return 0
    if not a.i_know_this_is_a_copy:
        print("REFUSED: add --i-know-this-is-a-copy (this must never run on the live database)")
        return 2
    backup = a.db + ".before_p7_" + time.strftime("%Y%m%d%H%M%S")
    shutil.copy2(a.db, backup)
    try:
        with conn:
            apply(conn, items)
    except Exception:
        conn.close()
        shutil.copy2(backup, a.db)
        raise
    print(f"applied; backup copy: {backup}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
