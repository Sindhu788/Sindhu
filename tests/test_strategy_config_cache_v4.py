"""Master plan V4 A6: get_paper_strategy_config() is served from the 10 s strategy-config cache (one query for many calls),
every writer clears it, and callers get copies (mutating a result never changes the cache)."""
from data_engine import db_backend, storage


def test_many_reads_one_query_and_writers_invalidate(test_db, monkeypatch):
    storage.save_paper_strategy_config("s1", True, 3, ["BTCUSDT"], [], "2026-11-09T00:00:00+00:00")
    n = {"q": 0}
    real = storage._list_paper_strategy_configs_db
    monkeypatch.setattr(storage, "_list_paper_strategy_configs_db", lambda: n.__setitem__("q", n["q"] + 1) or real())
    db_backend.thread_scope_begin()
    for _ in range(41):
        cfg = storage.get_paper_strategy_config("s1")
    stats, top = db_backend.thread_scope_end()
    assert cfg["enabled"] is True and cfg["priority"] == 3 and cfg["supported_coins"] == ["BTCUSDT"]
    assert n["q"] == 1
    cfg["supported_coins"].append("X")
    assert storage.get_paper_strategy_config("s1")["supported_coins"] == ["BTCUSDT"]
    storage.set_strategy_paused("s1", True, "test", "2026-11-09T00:00:01+00:00")
    storage.save_paper_strategy_config("s1", False, 3, [], [], "2026-11-09T00:00:02+00:00")
    assert storage.get_paper_strategy_config("s1")["enabled"] is False


def test_missing_row_is_disabled_and_matches_db_version(test_db):
    assert storage.get_paper_strategy_config("nope") == storage._get_paper_strategy_config_db("nope")
    storage.set_strategy_risk_overrides("s2", 0.5, 2, "2026-11-09T00:00:00+00:00")
    assert storage.get_paper_strategy_config("s2") == storage._get_paper_strategy_config_db("s2")


def test_is_strategy_paused_cached_and_invalidated_by_writers(test_db, monkeypatch):
    storage.set_strategy_paused("p1", True, "drawdown", "2026-11-09T00:00:00+00:00")
    n = {"q": 0}
    real = storage.get_conn

    def counting():
        n["q"] += 1
        return real()
    monkeypatch.setattr(storage, "get_conn", counting)
    for _ in range(30):
        assert storage.is_strategy_paused("p1")[0] is True
    assert storage.is_strategy_paused("other") == (False, None, None)
    assert n["q"] == 1
    monkeypatch.setattr(storage, "get_conn", real)
    storage.set_strategy_paused("p1", False, None, "2026-11-09T00:00:01+00:00")
    assert storage.is_strategy_paused("p1")[0] is False          # the writer cleared the cache: no stale "paused"
