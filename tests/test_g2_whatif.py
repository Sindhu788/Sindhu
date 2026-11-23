"""Grand Phase 2: what-if engine arithmetic, worst-case ordering, no look-ahead, determinism."""
import copy
import math

import pytest

from research.g2 import whatif as W

SC = W.SIDE_COST


def leg(entry, px):
    return px * (1 - SC) / (entry * (1 + SC)) - 1


def trade(path, entry=100.0, stop=95.0, target=110.0, atr=2.0, tid="t1", sym="AAA", entry_ms=0):
    return {"id": tid, "sym": sym, "strategy": "X", "entry_ms": entry_ms, "entry_price": entry, "stop": stop, "target": target, "atr": atr, "path": path}


def r_of(net, entry=100.0, stop=95.0):
    return net / ((entry - stop) / entry + W.RT_COST)


def test_baseline_target_and_stop_arithmetic():
    t = trade([[100, 104, 99, 103], [103, 111, 102, 110]])
    res = W.simulate_trade(t, {})
    assert res["reason"] == "target" and res["net"] == pytest.approx(leg(100, 110)) and res["r"] == pytest.approx(r_of(leg(100, 110)))
    t = trade([[100, 101, 94, 96]])
    res = W.simulate_trade(t, {})
    assert res["reason"] == "stop" and res["net"] == pytest.approx(leg(100, 95))


def test_stop_wins_inside_the_same_candle():
    t = trade([[100, 111, 94, 100]])                 # touches both the stop (94) and the target (111)
    assert W.simulate_trade(t, {})["reason"] == "stop"
    assert W.simulate_trade(t, {"partial_tp": {"at_r": 1.0, "fraction": 0.5}})["reason"] == "stop"


def test_partial_take_profit_includes_fees_on_both_legs():
    t = trade([[100, 103, 99, 102], [102, 106, 101, 105], [105, 111, 104, 110]])
    res = W.simulate_trade(t, {"partial_tp": {"at_r": 1.0, "fraction": 0.5}})
    exp = 0.5 * leg(100, 105) + 0.5 * leg(100, 110)
    assert res["reason"] == "target" and res["partial"] is True and res["net"] == pytest.approx(exp)
    assert res["net"] < 0.5 * (105 / 100 - 1) + 0.5 * (110 / 100 - 1)          # fees make it strictly smaller than the gross


def test_partial_then_breakeven_stop_on_the_rest():
    t = trade([[100, 103, 99, 102], [102, 106, 101, 105], [105, 106, 99.5, 100]])
    res = W.simulate_trade(t, {"partial_tp": {"at_r": 1.0, "fraction": 0.5}})
    assert res["reason"] == "breakeven" and res["net"] == pytest.approx(0.5 * leg(100, 105) + 0.5 * leg(100, 100))
    assert res["net"] > 0                                                      # half locked in beats a full stop-out


def test_same_candle_retrace_to_breakeven_is_assumed_stopped():
    t = trade([[100, 106, 99.5, 104], [104, 111, 103, 110]])
    res = W.simulate_trade(t, {"breakeven": {"at_r": 1.0}, "strict_ordering": True})
    assert res["reason"] == "breakeven" and res["exit_idx"] == 0 and res["net"] == pytest.approx(leg(100, 100))
    assert W.simulate_trade(t, {})["reason"] == "target"                       # without the rule the trade is a winner (rule can hurt)
    assert W.simulate_trade(t, {"breakeven": {"at_r": 1.0}})["reason"] == "target"      # default: a moved stop acts from the next candle


def test_breakeven_moves_only_from_the_next_candle():
    t = trade([[100, 106, 101, 105], [105, 106, 99, 100]])
    res = W.simulate_trade(t, {"breakeven": {"at_r": 1.0}})
    assert res["reason"] == "breakeven" and res["exit_idx"] == 1 and res["net"] == pytest.approx(leg(100, 100))


def test_trailing_stop_after_one_r():
    t = trade([[100, 101, 99, 100.5], [100.5, 106, 100, 105.5], [105, 106, 101, 102]])
    res = W.simulate_trade(t, {"trail_atr": {"after_r": 1.0, "mult": 2.0}})
    assert res["reason"] == "trail" and res["exit_idx"] == 2 and res["net"] == pytest.approx(leg(100, 101.5))


def test_no_progress_time_stop():
    t = trade([[100, 101, 99.5, 100.2]] * 5)
    res = W.simulate_trade(t, {"time_stop": {"bars": 3, "min_progress_r": 0.5}})
    assert res["reason"] == "time_noprogress" and res["exit_idx"] == 2 and res["net"] == pytest.approx(leg(100, 100.2))
    assert W.simulate_trade(t, {})["reason"] == "end"


def test_cooldown_after_stop_blocks_reentry():
    stopped = trade([[100, 101, 94, 95]], tid="a", entry_ms=0)
    nxt = trade([[100, 104, 99, 103], [103, 111, 102, 110]], tid="b", entry_ms=2 * W.BAR_MS)
    assert len(W.replay([stopped, nxt], {})) == 2
    assert [x["id"] for x in W.replay([stopped, nxt], {"cooldown": {"bars": 6}})] == ["a"]
    assert len(W.replay([stopped, nxt], {"cooldown": {"bars": 1}})) == 2


def test_min_rr_and_min_target_filters():
    ok = trade([[100, 101, 99, 100]], target=110.0)            # 2 x distance + costs -> net RR ~ 1.9: below 2.0
    assert W.net_rr(100, 95, 110) < 2.0
    assert W.replay([ok], {"min_rr": 2.0}) == []
    t2 = trade([[100, 101, 99, 100]], target=110.9)
    assert W.net_rr(100, 95, 110.9) >= 2.0 and len(W.replay([t2], {"min_rr": 2.0})) == 1
    small = trade([[100, 101, 99, 100]], stop=99.5, target=100.9, atr=0.2)
    assert W.replay([small], {"min_target": True}) == []        # target 0.9 % < the 1 % floor
    assert len(W.replay([trade([[100, 101, 99, 100]], stop=97, target=103, atr=1.0)], {"min_target": True})) == 1


def test_no_lookahead_later_candles_do_not_change_an_earlier_exit():
    a = trade([[100, 104, 99, 103], [103, 111, 102, 110], [110, 90, 80, 85]])
    b = copy.deepcopy(a)
    b["path"][2] = [1, 2, 0.5, 1]
    for rules in ({}, {"partial_tp": {"at_r": 1.0, "fraction": 0.5}}, {"trail_atr": {"after_r": 1.0, "mult": 2.0}}, {"breakeven": {"at_r": 1.0}}):
        assert W.simulate_trade(a, rules) == W.simulate_trade(b, rules)


def test_deterministic_and_unknown_rule_rejected():
    ts = [trade([[100, 104, 99, 103], [103, 111, 102, 110]], tid=f"t{i}", entry_ms=i * 40 * W.BAR_MS) for i in range(5)]
    r = {"breakeven": {"at_r": 1.0}, "cooldown": {"bars": 3}}
    assert W.replay(ts, r) == W.replay(ts, r) and W.compare(ts, r) == W.compare(ts, r)
    with pytest.raises(ValueError):
        W.norm_rules({"magic": 1})


def test_compare_counts_saved_and_cut():
    a = trade([[100, 106, 101, 105], [105, 106, 94, 95]], tid="a", entry_ms=0)       # reaches 1R then reverses to the stop: breakeven saves it
    b = trade([[100, 106, 99.5, 104], [104, 111, 103, 110]], tid="b", entry_ms=100 * W.BAR_MS)   # strict ordering: same-candle retrace cuts a winner
    c = W.compare([a, b], {"breakeven": {"at_r": 1.0}, "strict_ordering": True})
    assert c["stopped_trades_saved"] == 1 and c["winners_or_timeouts_cut"] == 1 and c["original_stopped"] == 1


def test_metrics_empty_and_drawdown():
    assert W.metrics([])["trades"] == 0
    m = W.metrics([{"r": 1.0, "exit_ms": 1, "reason": "target"}, {"r": -1.0, "exit_ms": 2, "reason": "stop"}, {"r": -1.0, "exit_ms": 3, "reason": "stop"}])
    assert m["max_drawdown_r"] == 2.0 and m["profit_factor"] == 0.5 and m["stopped"] == 2 and math.isclose(m["expectancy_r"], -1 / 3, abs_tol=1e-3)
