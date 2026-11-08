import hashlib
import json
import sqlite3

from tools import prune_proposal as pp


def _lib(*items):
    return {i: {"name": f"S{i}", "archived_in_library": arch, "backtest_trades": bt, "tags": []} for i, arch, bt in items}


def _cls(**kw):
    return {k: {"class": v} for k, v in kw.items()}


def _act(p):
    return {r["id"]: r["action"] for r in p["rows"]}


def test_without_stats_everything_live_is_not_verified():
    p = pp.build_proposal(_lib(("a", False, 10)), _cls(a="FRAGILE"), None)
    r = p["rows"][0]
    assert r["live_trades"] is None and r["in_wallet"] is None and r["in_research_book"] is None and r["graveyard"] is None
    assert any("NOT VERIFIED" in n for n in p["notes"])
    assert "NOT VERIFIED" in pp.render_md(p)


def test_failed_and_unvalidated_and_insufficient_are_retired_robust_kept():
    lib = _lib(("r", False, 5), ("f", False, 5), ("n", False, 5), ("i", False, 5), ("x", True, 5))
    p = pp.build_proposal(lib, _cls(r="ROBUST", f="FAILED", i="INSUFFICIENT_DATA"), None)
    a = _act(p)
    assert a["r"] == "KEEP" and a["f"].startswith("RETIRE") and a["n"].startswith("RETIRE") and a["i"].startswith("RETIRE")
    assert a["x"] == "ALREADY_ARCHIVED"


def test_same_bet_merge_keeps_better_ranked_only():
    lib = _lib(("a", False, 10), ("b", False, 99))
    stats = {"live_trades": {"a": 50, "b": 5}, "corr": {"pairs": [("a", "b", 0.9)]}}
    p = pp.build_proposal(lib, _cls(a="FRAGILE", b="FRAGILE"), stats)
    assert _act(p) == {"a": "KEEP", "b": "MERGE"}
    assert p["shortlist"] == ["a"]


def test_shortlist_capped_at_six():
    ids = [f"s{i}" for i in range(9)]
    p = pp.build_proposal(_lib(*[(i, False, 1) for i in ids]), _cls(**{i: "FRAGILE" for i in ids}), None)
    assert len(p["shortlist"]) == pp.MAX_SHORTLIST == 6


def test_no_robust_or_fragile_gives_empty_shortlist_note():
    p = pp.build_proposal(_lib(("f", False, 1)), _cls(f="FAILED"), None)
    assert p["shortlist"] == [] and any("EMPTY" in n for n in p["notes"])


def test_membership_and_graveyard_from_stats():
    stats = {"live_trades": {"a": 3}, "enabled": {"a": {"enabled": True, "paused": False}}, "wallet_ids": ["a"], "graveyard": {"a": "repeated_drawdown_pause"},
             "corr": {"pairs": []}}
    r = pp.build_proposal(_lib(("a", False, 1)), _cls(a="FAILED"), stats)["rows"][0]
    assert r["in_wallet"] is True and r["in_research_book"] is True and r["live_trades"] == 3 and "graveyard" in r["reason"]


def test_load_db_stats_is_read_only(tmp_path):
    db = tmp_path / "t.db"
    c = sqlite3.connect(db)
    c.execute("CREATE TABLE paper_positions (id TEXT, status TEXT, strategy_id TEXT, strategy_name TEXT, exit_time INTEGER, pnl_pct REAL)")
    c.execute("INSERT INTO paper_positions VALUES ('1','closed','a','A',1,1.0)")
    c.execute("CREATE TABLE strategy_graveyard (strategy_id TEXT, reason_category TEXT)")
    c.commit()
    c.close()
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    st = pp.load_db_stats(str(db), 10)
    assert st["live_trades"] == {"a": 1} and st["graveyard"] == {}
    assert st["enabled"] is None and st["wallet_ids"] is None          # tables missing -> NOT VERIFIED, no crash
    assert hashlib.sha256(db.read_bytes()).hexdigest() == before


def test_missing_db_is_not_verified_not_crash(tmp_path):
    st = pp.load_db_stats(str(tmp_path / "nope.db"), 5)
    assert st["live_trades"] is None and st["errors"]


def test_cli_writes_new_file_only_and_refuses_overwrite(tmp_path):
    lib = tmp_path / "lib" / "a"
    lib.mkdir(parents=True)
    (lib / "meta.json").write_text(json.dumps({"id": "a", "name": "A", "archived": False, "backtest_snapshot": {"total_trades": 3}}))
    cf = tmp_path / "c.json"
    cf.write_text(json.dumps({"classes": {"a": {"class": "FAILED"}}}))
    out = tmp_path / "out.md"
    args = ["--library", str(tmp_path / "lib"), "--classes", str(cf), "--out", str(out)]
    assert pp.main(args) == 0 and "RETIRE" in out.read_text(encoding="utf-8")
    assert pp.main(args) == 2
    assert json.loads((lib / "meta.json").read_text())["archived"] is False        # library untouched
