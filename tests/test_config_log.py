"""Master plan V3 X17: config change log and confirm."""
from data_engine import storage
from paper_trading import config_log as cl


def test_classify():
    assert cl.classify_change("rate_limit_per_hour", 10, 20) == "looser"
    assert cl.classify_change("rate_limit_per_hour", 10, 5) == "stricter"
    assert cl.classify_change("min_notional_usd", 5, 6) == "stricter"
    assert cl.classify_change("min_notional_usd", 6, 5) == "looser"
    assert cl.classify_change("auto_send_enabled", False, True) == "looser"
    assert cl.classify_change("whatever", 1, 2) == "neutral"
    assert cl.classify_change("rate_limit_per_hour", 10, 10) == "unchanged"
    assert cl.classify_change("rate_limit_per_hour", 10, "abc") == "looser"


def test_looser_needs_confirm_and_is_logged(test_db):
    box = {}
    r = cl.guarded_change("rate_limit_per_hour", 10, 20, lambda v: box.update(v=v))
    assert r["status"] == "needs_confirm" and "v" not in box
    assert storage.list_config_changes() == []
    r = cl.guarded_change("rate_limit_per_hour", 10, 20, lambda v: box.update(v=v), confirm=True, reason="test")
    assert r["status"] == "applied" and r["logged"] and box["v"] == 20
    row = storage.list_config_changes()[0]
    assert row["direction"] == "looser" and row["confirmed"] == 1 and row["new_value"] == "20"


def test_stricter_applies_without_confirm_and_is_logged(test_db):
    box = {}
    r = cl.guarded_change("rate_limit_per_hour", 10, 5, lambda v: box.update(v=v))
    assert r["status"] == "applied" and box["v"] == 5
    row = storage.list_config_changes()[0]
    assert row["direction"] == "stricter" and row["confirmed"] == 0


def test_hard_floor_rejected_even_with_confirm(test_db):
    box = {}
    for key, old, new in (("daily_loss_limit_pct", 5, 6), ("position_cap_pct", 15, 20), ("max_open_positions", 4, 5),
                          ("min_notional_usd", 5, 1), ("fee_pct_per_side", 0.1, 0.0), ("slippage_pct", 0.05, 0),
                          ("signal_freshness_minutes", 15, 30), ("kill_switch_enabled", True, False)):
        r = cl.guarded_change(key, old, new, lambda v: box.update(v=v), confirm=True)
        assert r["status"] == "rejected", key
    assert "v" not in box
    assert storage.list_config_changes(1)[0]["direction"] == "looser_rejected"


def test_loosening_within_floor_with_confirm(test_db):
    r = cl.guarded_change("daily_loss_limit_pct", 3, 4, lambda v: None, confirm=True)
    assert r["status"] == "applied"


def test_secrets_never_stored(test_db):
    cl.guarded_change("bot_token", "123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZ", "987654321:ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                      lambda v: None)
    cl.guarded_change("note", "postgres://u:pw@host/db", "ok", lambda v: None)
    dump = str(storage.list_config_changes())
    assert "ABCDEFGHIJ" not in dump and "pw@host" not in dump


def test_setter_failure_and_log_failure_are_soft(test_db, monkeypatch):
    def boom(v):
        raise RuntimeError("x")
    assert cl.guarded_change("note", 1, 2, boom)["status"] == "error"
    monkeypatch.setattr(storage, "record_config_change", lambda *a: 1 / 0)
    r = cl.guarded_change("note", 1, 2, lambda v: None)
    assert r["status"] == "applied" and r["logged"] is False


def test_table_in_both_schemas():
    from data_engine import db_backend
    assert "CREATE TABLE IF NOT EXISTS config_change_log (" in db_backend.POSTGRES_SCHEMA
    assert "config_change_log" in storage._SCHEMA
