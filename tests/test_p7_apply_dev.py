"""P7 dev-copy migration: epoch reset keeps trade counts, MAIN_WALLET untouched, dry-run writes nothing, refusals."""
import hashlib
import os
import sqlite3
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import p7_apply_dev as P  # noqa: E402

from paper_trading import multi_wallet as MW  # noqa: E402


def make_db(path):
    c = sqlite3.connect(path)
    for ddl in MW._DDL:
        c.execute(ddl)
    c.execute("CREATE TABLE wallet_state (k TEXT PRIMARY KEY, v TEXT)")
    c.execute("INSERT INTO wallets VALUES ('MAIN_WALLET','Main','MAIN',100,87.5,'active','none','2026-01-01',NULL,NULL,'main')")
    c.execute("INSERT INTO wallets VALUES ('LAB1','Lab one','LAB',100,140,'active','none','2026-02-01',NULL,NULL,'lab')")
    c.execute("INSERT INTO wallets VALUES ('LAB2','Lab two','LAB',100,60,'active','none','2026-02-02',NULL,NULL,'lab')")
    c.execute("INSERT INTO wallets VALUES ('LABOLD','Lab old','LAB',100,100,'archived','none','2026-02-02',NULL,NULL,'lab')")
    for i in range(5):
        c.execute("INSERT INTO lab_positions (id, wallet_id, status, pnl) VALUES (?,?,?,?)", (f"p1_{i}", "LAB1", "closed", 1.0))
    for i in range(3):
        c.execute("INSERT INTO lab_positions (id, wallet_id, status, pnl) VALUES (?,?,?,?)", (f"p2_{i}", "LAB2", "closed", -1.0))
    c.execute("INSERT INTO lab_positions (id, wallet_id, status, pnl) VALUES ('pm','MAIN_WALLET','closed',2.0)")
    c.execute("INSERT INTO lab_journal (id, wallet_id, event) VALUES ('j1','LAB1','x')")
    c.execute("INSERT INTO wallet_settings VALUES ('LAB1','epoch','2')")
    c.commit()
    c.close()


def main_hash(path):
    c = sqlite3.connect(path)
    rows = [tuple(r) for r in c.execute("SELECT * FROM wallets WHERE id='MAIN_WALLET'")]
    rows += [tuple(r) for r in c.execute("SELECT * FROM lab_positions WHERE wallet_id='MAIN_WALLET'")]
    c.close()
    return hashlib.sha256(repr(rows).encode()).hexdigest()


@pytest.fixture
def db(tmp_path):
    p = str(tmp_path / "dev_copy.db")
    make_db(p)
    return p


def count(path, sql, *a):
    c = sqlite3.connect(path)
    try:
        return c.execute(sql, a).fetchone()[0]
    finally:
        c.close()


def test_dry_run_writes_nothing(db, capsys):
    before = open(db, "rb").read()
    assert P.main(["--db", db]) == 0
    assert open(db, "rb").read() == before
    assert "dry run: 2 research wallets" in capsys.readouterr().out


def test_apply_needs_copy_flag(db):
    assert P.main(["--db", db, "--apply"]) == 2


def test_refuses_non_file_and_urls(tmp_path):
    assert P.main(["--db", "postgres://x/y"]) == 2
    assert P.main(["--db", str(tmp_path / "missing.db")]) == 2


def test_epoch_reset_keeps_trade_counts_and_main_untouched(db):
    h = main_hash(db)
    total_before = count(db, "SELECT COUNT(*) FROM lab_positions")
    assert P.main(["--db", db, "--apply", "--i-know-this-is-a-copy"]) == 0
    assert main_hash(db) == h                                                   # MAIN_WALLET rows byte-identical
    assert count(db, "SELECT COUNT(*) FROM lab_positions") == total_before     # nothing deleted
    assert count(db, "SELECT COUNT(*) FROM lab_positions WHERE wallet_id='LAB1#E2'") == 5
    assert count(db, "SELECT COUNT(*) FROM lab_positions WHERE wallet_id='LAB2#E1'") == 3
    assert count(db, "SELECT COUNT(*) FROM lab_positions WHERE wallet_id='LAB1'") == 0
    assert count(db, "SELECT COUNT(*) FROM lab_journal WHERE wallet_id='LAB1#E2'") == 1
    assert count(db, "SELECT cash FROM wallets WHERE id='LAB1'") == 100.0
    assert count(db, "SELECT cash FROM wallets WHERE id='LAB2'") == 100.0
    assert count(db, "SELECT cash FROM wallets WHERE id='MAIN_WALLET'") == 87.5
    assert count(db, "SELECT v FROM wallet_settings WHERE wallet_id='LAB1' AND k='epoch'") == "3"
    assert count(db, "SELECT v FROM wallet_settings WHERE wallet_id='LAB2' AND k='epoch'") == "2"
    assert count(db, "SELECT COUNT(*) FROM wallet_epoch_log") == 2
    assert count(db, "SELECT SUM(positions_archived) FROM wallet_epoch_log") == 8
    assert count(db, "SELECT cash FROM wallets WHERE id='LABOLD'") == 100.0     # archived wallet skipped
    assert [f for f in os.listdir(os.path.dirname(db)) if ".before_p7_" in f]    # backup exists


def test_second_apply_archives_only_new_data(db):
    P.main(["--db", db, "--apply", "--i-know-this-is-a-copy"])
    c = sqlite3.connect(db)
    c.execute("INSERT INTO lab_positions (id, wallet_id, status, pnl) VALUES ('new1','LAB1','closed',1.0)")
    c.commit()
    c.close()
    P.main(["--db", db, "--apply", "--i-know-this-is-a-copy"])
    assert count(db, "SELECT COUNT(*) FROM lab_positions WHERE wallet_id='LAB1#E3'") == 1
    assert count(db, "SELECT COUNT(*) FROM lab_positions WHERE wallet_id='LAB1#E2'") == 5


def test_never_selects_main(db):
    c = sqlite3.connect(db)
    c.row_factory = sqlite3.Row
    ids = [w["id"] for w in P.research_wallets(c)]
    c.close()
    assert "MAIN_WALLET" not in ids and sorted(ids) == ["LAB1", "LAB2"]
