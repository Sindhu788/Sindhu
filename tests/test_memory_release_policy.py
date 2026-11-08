"""Master plan V3 S5: the per-coin memory release runs only after a coin that evaluated strategies, or when RSS is high."""
import re
import os

SRC = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "paper_trading", "engine.py"), encoding="utf-8").read()


def test_release_condition_and_threshold():
    assert re.search(r"if LIVE_CANDLES_ONLY and self\._scan_progress\[\"index\"\] > 1 and \(prev_coin_heavy or memory_guard\.rss_mb\(\) >= _RELEASE_RSS_MB\)", SRC)
    assert "prev_coin_heavy = True" in SRC and SRC.index("prev_coin_heavy = True") < SRC.index('with stages.stage("process_coin")')
    from paper_trading import engine, memory_guard
    assert engine._RELEASE_RSS_MB < memory_guard.SOFT_MB <= memory_guard.HARD_MB      # always releases before the soft limit
