"""SINDHU School: trade arithmetic (fees, net RR gate, stop-first, time exit) and signal generation sanity."""
import numpy as np
import pytest

from school import concepts as K, signals as S
from tests.test_school_concepts import build, flat, CFG, _walk

T = CFG["trade"]


def sig(idx, side, stop):
    return {"concept": "x", "ann_id": "x", "idx": idx, "side": side, "stop": stop}


def test_long_target_hit_arithmetic():
    c = build(flat(21) + [(100, 108, 100, 107), (107, 107, 106, 106.5)] + flat(5, 106))
    ev = S.evaluate(c, sig(20, "long", 97.0), T)
    sc = T["side_cost"]
    risk_net = 100 * (1 + sc) - 97 * (1 - sc)
    reward_net = 107.5 * (1 - sc) - 100 * (1 + sc)
    assert ev["take"] and ev["reason"] == "target" and ev["r"] == pytest.approx(reward_net / risk_net, abs=1e-3)
    assert ev["entry_idx"] == 21 and ev["exit_idx"] == 21


def test_stop_is_minus_one_r():
    c = build(flat(21) + [(100, 100.5, 96, 97), (97, 97, 96, 96)] + flat(5, 96))
    ev = S.evaluate(c, sig(20, "long", 97.0), T)
    assert ev["reason"] == "stop" and ev["r"] == pytest.approx(-1.0, abs=1e-3)


def test_stop_first_when_both_in_one_candle():
    c = build(flat(21) + [(100, 110, 96, 105)] + flat(5, 105))
    ev = S.evaluate(c, sig(20, "long", 97.0), T)
    assert ev["reason"] == "stop"


def test_short_symmetry():
    c = build(flat(21) + [(100, 100, 92, 93)] + flat(5, 93))
    ev = S.evaluate(c, sig(20, "short", 103.0), T)
    assert ev["take"] and ev["reason"] == "target" and ev["r"] > 2.0


def test_net_rr_gate_means_wait_but_force_still_scores():
    c = build(flat(21) + [(100, 103, 100, 102.9)] + flat(30, 103))
    ev = S.evaluate(c, sig(20, "long", 99.0), T)                 # 1 % stop: costs eat the RR -> WAIT
    assert ev["take"] is False and "net RR" in ev["why"]
    f = S.evaluate(c, sig(20, "long", 99.0), T, force=True)
    assert f["take"] and f["gated"] is True and f["r"] is not None


def test_wrong_side_stop_is_not_taken():
    c = build(flat(30))
    assert S.evaluate(c, sig(20, "long", 101.0), T)["take"] is False


def test_time_exit_at_close():
    rows = flat(21) + [(100, 100.4, 99.6, 100.0)] * 30
    ev = S.evaluate(build(rows), sig(20, "long", 97.0), T)
    assert ev["reason"] == "time" and ev["bars"] == T["max_hold"]


def test_signals_use_only_confirmed_info_and_next_bar_exists():
    c = _walk(600, 4)
    sigs = S.make_signals(c, CFG)
    assert sigs and all(s["idx"] + 1 < len(c["c"]) for s in sigs)
    assert {s["concept"] for s in sigs} <= set(S.CONCEPT_CLASSES)


def test_signals_prefix_stable():
    """A signal decided at candle k must be the same whether or not later candles exist."""
    full, k = _walk(700, 5), 420
    pre = {x: (full[x][:k] if hasattr(full[x], "__len__") else full[x]) for x in full}
    a = {(s["concept"], s["idx"], s["side"], round(s["stop"], 6)) for s in S.make_signals(full, CFG) if s["idx"] < k - 40}
    b = {(s["concept"], s["idx"], s["side"], round(s["stop"], 6)) for s in S.make_signals(pre, CFG) if s["idx"] < k - 40}
    assert a == b
