from datetime import datetime, timedelta, timezone

import pytest

from research import forward_discipline as fd

T0 = datetime(2026, 11, 6, 12, tzinfo=timezone.utc)
CFG = {"rr": 2.0, "tf": "15m"}


def _reg(now=T0):
    return fd.preregister("abc", CFG, "continuation edge after sweep", now=now)


def test_constants_from_plan():
    assert fd.MIN_FORWARD_TRADES == 100 and fd.PREFERRED_FORWARD_TRADES == 200
    assert fd.FIRST_VERDICT_DATE.isoformat() == "2027-01-05"
    assert fd.MIN_FORWARD_DAYS == 60


def test_preregister_requires_hypothesis_and_clock_not_before_start():
    with pytest.raises(ValueError):
        fd.preregister("abc", CFG, "  ")
    early = fd.preregister("abc", CFG, "h", now=datetime(2026, 10, 1, tzinfo=timezone.utc))
    assert early.clock_start == fd.FORWARD_TEST_START


def test_hash_ignores_key_order():
    assert fd.config_hash({"a": 1, "b": 2}) == fd.config_hash({"b": 2, "a": 1})
    assert fd.config_hash({"a": 1}) != fd.config_hash({"a": 2})


def test_rule_change_restarts_clock_and_needs_reason():
    p = _reg()
    later = T0 + timedelta(days=10)
    assert fd.restart_clock(p, CFG, "", later) is p          # unchanged -> no restart
    with pytest.raises(ValueError):
        fd.restart_clock(p, {"rr": 3.0}, " ", later)
    p2 = fd.restart_clock(p, {"rr": 3.0}, "tuned rr", later)
    assert p2.clock_start == later and len(p2.history) == 1 and p2.history[0][1] == p.config_hash
    assert not fd.is_unchanged(p2, CFG)


def test_no_peeking_filter():
    p = _reg(T0 + timedelta(days=5))
    tr = [{"strategy_id": "abc", "opened_at": T0, "pnl_pct": 1.0},                      # before clock: excluded
          {"strategy_id": "abc", "opened_at": T0 + timedelta(days=6), "pnl_pct": -1.0},
          {"strategy_id": "abc", "opened_at": T0 + timedelta(days=7), "pnl_pct": None},  # still open: excluded
          {"strategy_id": "other", "opened_at": T0 + timedelta(days=7), "pnl_pct": 2.0},
          {"strategy_id": "abc"}]                                                         # malformed: ignored
    assert len(fd.forward_trades(p, tr)) == 1


def test_too_early_by_trades_date_and_days():
    p = _reg()
    g = fd.verdict_gate(p, 150, datetime(2026, 12, 1, tzinfo=timezone.utc))
    assert g["status"] == fd.TOO_EARLY and g["trades_needed"] == 0
    g = fd.verdict_gate(p, 99, datetime(2027, 2, 1, tzinfo=timezone.utc))
    assert g["status"] == fd.TOO_EARLY and g["trades_needed"] == 1
    assert fd.verdict_gate(p, 100, datetime(2027, 1, 6, tzinfo=timezone.utc))["status"] == fd.EVALUABLE
    assert fd.verdict_gate(p, 100, datetime(2027, 1, 4, 23, tzinfo=timezone.utc))["status"] == fd.TOO_EARLY


def test_restart_after_nov6_blocks_verdict_even_late_with_many_trades():
    p = fd.restart_clock(_reg(), {"rr": 3.0}, "change", datetime(2027, 1, 1, tzinfo=timezone.utc))
    g = fd.verdict_gate(p, 500, datetime(2027, 1, 10, tzinfo=timezone.utc))
    assert g["status"] == fd.TOO_EARLY       # only 9 forward days since the restart


def test_guard_verdict_replaces_label():
    p = _reg()
    assert fd.guard_verdict(p, 10, "NO EDGE DEMONSTRATED", datetime(2027, 3, 1, tzinfo=timezone.utc)) == "TOO EARLY"
    assert fd.guard_verdict(p, 120, "PROMISING BUT FRAGILE", datetime(2027, 3, 1, tzinfo=timezone.utc)) == "PROMISING BUT FRAGILE"


def test_promotion_proposal_needs_unchanged_config():
    p = _reg()
    now = datetime(2027, 3, 1, tzinfo=timezone.utc)
    ok, why = fd.promotion_proposal_allowed(p, CFG, 150, now)
    assert ok and why == []
    ok, why = fd.promotion_proposal_allowed(p, {"rr": 9}, 150, now)
    assert not ok and any("restart_clock" in w for w in why)
    ok, _ = fd.promotion_proposal_allowed(p, CFG, 5, now)
    assert not ok


def test_wilson_and_profit_factor():
    assert fd.wilson_interval(0, 0) is None
    lo, hi = fd.wilson_interval(50, 100)
    assert 0.40 < lo < 0.5 < hi < 0.60
    assert fd.profit_factor([1, 1, -1]) == 2.0
    assert fd.profit_factor([1, 2]) is None


def test_bootstrap_deterministic_and_brackets():
    rets = [1.0, -1.0, 2.0, -0.5, 1.5, -1.0, 0.5, -0.5] * 10
    a = fd.bootstrap_pf_interval(rets)
    assert a == fd.bootstrap_pf_interval(rets)
    assert a[0] <= fd.profit_factor(rets) <= a[1]
    assert fd.bootstrap_pf_interval([1.0]) is None


def test_edge_row_too_early():
    p = _reg()
    tr = [{"strategy_id": "abc", "opened_at": T0 + timedelta(days=i), "pnl_pct": (1.0 if i % 3 else -1.0)} for i in range(1, 31)]
    row = fd.edge_row(p, tr, datetime(2026, 12, 6, tzinfo=timezone.utc))
    assert row["forward_trades"] == 30 and row["status"] == "TOO EARLY" and row["trades_needed"] == 70
    assert row["win_rate_ci95"] is not None
