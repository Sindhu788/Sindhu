"""Master plan V3 S6: fewer database round trips per scan, same data.
- list_paper_strategy_configs() is cached for 10 s and every writer of paper_strategy_config clears the cache at once.
- update_position_excursion() skips the UPDATE when the tick lies inside the range already written for that position."""
from data_engine import storage


def _count_db_reads(monkeypatch):
    calls = {"n": 0}
    real = storage._list_paper_strategy_configs_db

    def counting():
        calls["n"] += 1
        return real()
    monkeypatch.setattr(storage, "_list_paper_strategy_configs_db", counting)
    return calls


def test_config_list_is_cached_and_every_writer_invalidates(test_db, monkeypatch):
    storage._psc_invalidate()
    calls = _count_db_reads(monkeypatch)
    now = "2026-11-08T00:00:00+00:00"
    storage.save_paper_strategy_config("s1", True, 5, [], [], now)
    assert storage.list_paper_strategy_configs()["s1"]["enabled"] is True
    storage.list_paper_strategy_configs()
    assert calls["n"] == 1                                         # second read served from the cache
    storage.set_strategy_paused("s1", True, "test", now)
    storage.save_paper_strategy_config("s1", False, 5, [], [], now)
    assert storage.list_paper_strategy_configs()["s1"]["enabled"] is False and calls["n"] == 2
    storage.set_strategy_risk_overrides("s1", 0.5, None, now)
    assert storage.list_paper_strategy_configs()["s1"]["risk_pct_override"] == 0.5
    storage.delete_paper_strategy_config("s1")
    assert "s1" not in storage.list_paper_strategy_configs()


def test_cache_returns_copies(test_db):
    storage._psc_invalidate()
    storage.save_paper_strategy_config("s2", True, 5, ["BTC/USDT"], [], "2026-11-08T00:00:00+00:00")
    a = storage.list_paper_strategy_configs()
    a["s2"]["supported_coins"].append("X")
    assert storage.list_paper_strategy_configs()["s2"]["supported_coins"] == ["BTC/USDT"]


def test_excursion_skips_writes_inside_the_known_range(monkeypatch):
    storage._excursion_seen.clear()
    writes = []
    monkeypatch.setattr(storage, "_update_position_excursion_db", lambda pid, lo, hi: writes.append((pid, lo, hi)))
    storage.update_position_excursion(7, 100.0, 105.0)        # first tick: written
    storage.update_position_excursion(7, 101.0, 104.0)        # inside: skipped
    storage.update_position_excursion(7, 99.0, 104.0)         # new low: written
    storage.update_position_excursion(7, 100.0, 106.0)        # new high: written
    storage.update_position_excursion(8, 50.0, 51.0)          # other position: written
    assert writes == [(7, 100.0, 105.0), (7, 99.0, 104.0), (7, 100.0, 106.0), (8, 50.0, 51.0)]
