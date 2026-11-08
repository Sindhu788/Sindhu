"""Z1: hard safety gates must equal (or be stricter than) the master plan's values. Loosening one fails this test."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from tools import gate_values


def test_every_gate_is_not_weaker_than_plan():
    weaker = [(n, c, r) for n, c, r, dr, _ in gate_values.collect() if not gate_values.ok(c, r, dr)]
    assert not weaker, f"gate(s) weaker than the plan: {weaker}"


def test_plan_values_exactly_pinned():
    vals = {n: c for n, c, *_ in gate_values.collect()}
    assert vals["daily loss limit %"] == 5.0
    assert vals["position cap % of equity"] == 15.0
    assert vals["min notional USD"] == 5.0
    assert vals["max open positions"] == 4
    assert vals["fee % per side"] == 0.1
    assert vals["slippage % per side (minimum)"] == 0.05
    assert vals["signal freshness minutes"] == 15
    assert vals["signal price drift %"] == 0.5
    assert vals["fresh-signal sweep seconds"] == 60
    assert vals["portfolio heat cap %"] == 4.0
    assert vals["cluster risk cap %"] == 2.0


def test_ok_direction_logic():
    assert gate_values.ok(4, 5, "max") and not gate_values.ok(6, 5, "max")
    assert gate_values.ok(5, 5, "min") and not gate_values.ok(4, 5, "min")
