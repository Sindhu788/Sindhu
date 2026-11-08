"""Master plan V3 X14: strategy decisions carry commit, spec hash, settings hash and candle ids; explain_decision prints them."""
import importlib.util
import os


def test_decision_rows_store_the_repro_block_and_explain_reads_it(test_db, monkeypatch):
    from paper_trading.engine import PaperTradingEngine
    from data_engine import storage
    e = PaperTradingEngine()
    e._current_scan = None
    cand = {"strategy_id": "s1", "strategy_name": "S1", "direction": "bullish", "timeframe": "1h", "spec_hash": "abc123def456",
            "candles": {"entry": 1783468800000}, "strategy_version": 3}
    e._log_decision("binance", "BTCUSDT", cand, "rejected", "test", {"market_state": "trending_up"})
    e._log_decision("binance", "BTCUSDT", {}, "no_trade", "nothing", {"market_state": "ranging"})
    e._flush_decisions()
    with storage.get_conn() as conn:
        ids = [r[0] for r in conn.execute("SELECT id FROM paper_decision_log ORDER BY id").fetchall()]
    spec = importlib.util.spec_from_file_location("explain", os.path.join(os.path.dirname(os.path.dirname(__file__)), "tools", "explain_decision.py"))
    ex = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ex)
    out = ex.explain(ids[0])
    assert "abc123def456" in out and "settings hash" in out and "2026-07-08 00:00 UTC" in out and "re-loadable" in out
    assert "NOT STORED" in ex.explain(ids[1])                     # no_trade rows stay small
    assert "not found" in ex.explain(10 ** 9)
