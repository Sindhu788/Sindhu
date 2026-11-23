import random

from paper_trading import edge_report as e
from paper_trading.stats_util_v3 import fmt, wilson_interval


def _t(pnls):
    return [{"pnl": p, "exit_time": 1000 + i} for i, p in enumerate(pnls)]


def test_too_early():
    assert e.strategy_edge(_t([1, -1] * 5))["status"] == "TOO EARLY"


def test_no_edge_for_losing_or_noise():
    r = random.Random(3)
    s = e.strategy_edge(_t([r.gauss(-0.2, 1) for _ in range(200)]))
    assert s["status"] == "NO EDGE DEMONSTRATED"
    assert s["v1_percentile"] == "NOT VERIFIED"


def test_promising_but_never_demonstrated_by_default():
    r = random.Random(4)
    s = e.strategy_edge(_t([r.gauss(0.8, 1) for _ in range(300)]), "ROBUST")
    assert s["status"] == "PROMISING BUT FRAGILE"
    s2 = e.strategy_edge(_t([r.gauss(0.8, 1) for _ in range(300)]), "ROBUST", forward_test_met=True)
    assert s2["status"] == "DEMONSTRATED (forward test)"


def test_markdown_has_disclaimer_and_system():
    res = e.build({"a": _t([1, -1] * 20)})
    md = e.render_markdown(res, "now")
    assert e.DISCLAIMER in md and "__SYSTEM__" in md and "NOT VERIFIED" in md


def test_helpers_never_round_up():
    assert fmt(0.999) == "0.99"
    assert wilson_interval(0, 0) is None
    lo, hi = wilson_interval(5, 10)
    assert 0 < lo < 0.5 < hi < 1
