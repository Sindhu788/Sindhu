"""Master plan V3 S2: per-scan counters and the rolling p50/p95 summary of the last 20 scans (in memory, never raises)."""
from paper_trading import stage_timer


def test_counters_accumulate_on_the_timer():
    t = stage_timer.StageTimer()
    stage_timer.count(t, "strategy_evaluations", 62)
    stage_timer.count(t, "strategy_evaluations", 62)
    stage_timer.count(t, "coins_evaluated")
    assert t.counters == {"strategy_evaluations": 124, "coins_evaluated": 1}


def test_rolling_keeps_the_last_20_and_reports_p50_p95():
    h = stage_timer.ScanHistory(20)
    assert h.rolling() == {"scans": 0}
    for i in range(1, 26):                                   # 25 scans: the first 5 fall out
        h.add(i * 10, {"classify": float(i), "evaluate_strategies": 2.0 * i}, {"strategy_evaluations": 100 * i})
    r = h.rolling()
    assert r["scans"] == 20
    assert r["total_s"]["p50"] in (150.0, 160.0) and r["total_s"]["p95"] == 240.0
    assert r["stages_s"]["classify"]["p95"] == 24.0 and r["stages_s"]["evaluate_strategies"]["p50"] in (30.0, 32.0)
    assert r["counts"]["strategy_evaluations"]["p50"] in (1500, 1600)


def test_rolling_handles_stages_missing_in_some_scans():
    h = stage_timer.ScanHistory(5)
    h.add(10, {"a": 1.0})
    h.add(12, {"b": 2.0}, {"x": 3})
    r = h.rolling()
    assert r["stages_s"]["a"]["p95"] == 1.0 and r["stages_s"]["b"]["p50"] in (0.0, 2.0) and r["counts"]["x"]["p95"] == 3


def test_health_details_carries_the_rolling_summary(test_db):
    from paper_trading import self_check
    assert "scans" in self_check.details()["scan_stages_rolling"]
