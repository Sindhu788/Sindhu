"""Tests for paper_trading/risk_v3.py (MASTER PLAN V3 PART R). Synthetic data only."""

import math
import random
from datetime import date, datetime, timedelta, timezone

import pytest

from paper_trading import risk_v3 as rv

UTC = timezone.utc
T0 = datetime(2026, 11, 8, 10, 0, tzinfo=UTC)


# ---------------------------------------------------------------- helpers
def _closes_from_returns(rets, start=100.0, d0=date(2026, 1, 1)):
    out, px = {d0: start}, start
    for i, r in enumerate(rets, start=1):
        px *= 1 + r
        out[d0 + timedelta(days=i)] = px
    return out


def _rets(seed, n=40, scale=0.03):
    rng = random.Random(seed)
    return [rng.gauss(0, scale) for _ in range(n)]


def _universe():
    a = _rets(1)
    rng = random.Random(99)
    b = [x + rng.gauss(0, 0.003) for x in a]  # strongly correlated with A
    c = _rets(2)                               # independent
    return {"AAA": _closes_from_returns(a), "BBB": _closes_from_returns(b), "CCC": _closes_from_returns(c)}


# ---------------------------------------------------------------- R1
def test_r1_correlated_pair_triggers_cluster_cap():
    corr = rv.daily_returns_corr(_universe(), days=30)
    assert corr["AAA"]["BBB"] > 0.9
    assert abs(corr["AAA"]["CCC"]) < 0.7
    cl = rv.clusters(corr, 0.7)
    assert cl == [{"AAA", "BBB"}, {"CCC"}]
    assert rv.cluster_of("BBB", cl) == {"AAA", "BBB"}
    open_pos = [{"symbol": "AAA", "risk_pct": 1.0}, {"symbol": "CCC", "risk_pct": 1.0}]
    assert rv.cluster_cap_ok(open_pos, "BBB", 1.0, cl) == (True, "")        # exactly 2 %
    assert rv.cluster_cap_ok(open_pos, "BBB", 1.01, cl) == (False, "cluster_cap")


def test_r1_uncorrelated_does_not_trigger():
    cl = rv.clusters(rv.daily_returns_corr(_universe(), days=30))
    open_pos = [{"symbol": "AAA", "risk_pct": 1.0}, {"symbol": "BBB", "risk_pct": 1.0}]
    assert rv.cluster_cap_ok(open_pos, "CCC", 1.0, cl) == (True, "")


def test_r1_cap_cannot_be_loosened_and_unknown_risk_is_conservative():
    cl = [{"AAA", "BBB"}]
    pos = [{"symbol": "AAA", "risk_pct": 1.0}]
    assert rv.cluster_cap_ok(pos, "BBB", 1.5, cl, cap_pct=5.0) == (False, "cluster_cap")
    assert rv.cluster_cap_ok([{"symbol": "AAA"}], "BBB", 1.5, cl) == (False, "cluster_cap")


def test_r1_missing_day_and_short_history_do_not_crash():
    uni = _universe()
    missing = sorted(uni["BBB"])[15]
    del uni["BBB"][missing]
    uni["NEW"] = {date(2026, 2, 8): 1.0, date(2026, 2, 9): 1.1}   # too little data
    uni["BAD"] = {}
    corr = rv.daily_returns_corr(uni, days=30)
    assert corr["AAA"]["BBB"] > 0.8         # still stable
    assert corr["NEW"]["AAA"] is None and corr["NEW"]["NEW"] is None
    cl = rv.clusters(corr)
    assert {"NEW"} in cl and {"BAD"} in cl and {"AAA", "BBB"} in cl
    assert rv.cluster_of("UNKNOWN", cl) == {"UNKNOWN"}


def test_r1_list_input_and_determinism():
    a = [100 * (1 + 0.01 * i) + (i % 3) for i in range(40)]
    data = {"X": a, "Y": [v * 2 for v in a], "Z": list(range(40, 0, -1))}
    c1 = rv.clusters(rv.daily_returns_corr(data))
    c2 = rv.clusters(rv.daily_returns_corr(dict(reversed(list(data.items())))))
    assert c1 == c2
    assert {"X", "Y"} in c1


# ---------------------------------------------------------------- R2
def test_r2_atr_stop_distance():
    assert rv.atr_stop_distance(1.25) == 2.5
    assert rv.atr_stop_distance(1.0, 3) == 3.0
    with pytest.raises(ValueError):
        rv.atr_stop_distance(0)


def test_r2_sizing_to_the_cent_uncapped():
    r = rv.size_from_risk(1234.56, 37.5, 30.0)
    assert r["rejected_reason"] is None and r["size_capped"] is False
    assert r["qty"] == pytest.approx(1.64608)
    assert r["notional"] == 61.72
    assert r["risk_amount"] == 12.34
    assert r["risk_pct"] <= 1.0


def test_r2_cap_binds_sets_size_capped():
    r = rv.size_from_risk(1234.56, 37.5, 36.0)
    assert r["size_capped"] is True
    assert r["qty"] == pytest.approx(4.93824)
    assert r["notional"] == 185.18
    assert r["notional"] <= 1234.56 * 0.15
    assert r["risk_amount"] == 7.40
    r2 = rv.size_from_risk(100, 50, 48)
    assert r2["size_capped"] and r2["notional"] == 15.0 and r2["risk_amount"] == 0.6


def test_r2_never_above_one_percent_or_fifteen_percent():
    r = rv.size_from_risk(1000, 100, 90, risk_pct=5.0, cap_pct=50.0)
    assert r["risk_amount"] == 10.0 and r["notional"] == 100.0
    rng = random.Random(7)
    for _ in range(500):
        eq = rng.uniform(10, 1e6)
        entry = rng.uniform(0.001, 1e5)
        stop = entry * rng.uniform(0.5, 0.999)
        res = rv.size_from_risk(eq, entry, stop, risk_pct=rng.uniform(0, 3), cap_pct=rng.uniform(1, 40))
        assert res["risk_amount"] <= eq * 0.01 + 1e-9
        assert res["notional"] <= eq * 0.15 + 1e-9
        assert res["qty"] * (entry - stop) <= eq * 0.01 * (1 + 1e-9)


def test_r2_rejections():
    assert rv.size_from_risk(0, 10, 9)["rejected_reason"] == "no_equity"
    assert rv.size_from_risk(100, 10, 10)["rejected_reason"] == "invalid_stop"
    assert rv.size_from_risk(100, 10, 11)["rejected_reason"] == "invalid_stop"
    assert rv.size_from_risk(100, 0, -1)["rejected_reason"] == "invalid_price"
    small = rv.size_from_risk(20, 100, 50)   # risk $0.20 / $50 -> $0.40 notional
    assert small["rejected_reason"] == "below_min_notional" and small["qty"] == 0.0
    assert rv.size_from_risk(1000, 100, 90, min_notional=1.0)["rejected_reason"] is None


def test_r2_vol_regime_factor_and_reduced_risk():
    calm = [1.0 + 0.01 * (i % 5) for i in range(1, 91)]
    assert rv.vol_regime_factor(calm) == 1.0
    spike = calm[:-1] + [3.0]
    assert rv.vol_regime_factor(spike) == 0.75
    assert rv.vol_regime_factor(spike, factor=1.5) == 1.0     # cannot increase risk
    assert rv.vol_regime_factor([1, 2, 3]) == 1.0             # too little data
    base = rv.size_from_risk(10000, 100, 90)
    reduced = rv.size_from_risk(10000, 100, 90, risk_factor=rv.vol_regime_factor(spike))
    assert base["risk_amount"] == 100.0 and reduced["risk_amount"] == 75.0


# ---------------------------------------------------------------- R3
def test_r3_heat_and_cap():
    pos = [{"entry": 100, "stop": 90, "qty": 1}, {"entry": 50, "stop": 45, "qty": 2}]   # $20 risk
    assert rv.portfolio_heat_pct(pos, 1000) == pytest.approx(2.0)
    assert rv.heat_ok(pos, 20, 1000) == (True, "")             # exactly 4 %
    assert rv.heat_ok(pos, 20.01, 1000) == (False, "heat_cap")
    assert rv.heat_ok(pos, 25, 1000, max_pct=10) == (False, "heat_cap")  # ceiling 4 %
    assert rv.heat_ok([], 1, 0) == (False, "heat_cap")


def test_r3_breakeven_stop_and_missing_stop():
    assert rv.portfolio_heat_pct([{"entry": 100, "stop": 101, "qty": 1}], 1000) == 0.0
    assert rv.portfolio_heat_pct([{"entry": 100, "stop": None, "qty": 1}], 1000) == pytest.approx(10.0)


# ---------------------------------------------------------------- X12
def test_x12_levels_alerts_and_recovery():
    th = rv.DrawdownThrottle()
    s = th.update(1000, T0)
    assert s["factor"] == 1.0 and s["entries_allowed"] and s["level"] == 0
    s = th.update(950, T0 + timedelta(minutes=1))           # 5 %
    assert s["level"] == 1 and s["factor"] == 0.5 and s["alert"] == "WARN" and s["entries_allowed"]
    s = th.update(955, T0 + timedelta(minutes=2))            # 4.5 %: inside margin, stays
    assert s["level"] == 1 and s["alert"] is None
    s = th.update(965, T0 + timedelta(minutes=3))            # 3.5 % < 5-1
    assert s["level"] == 0 and s["factor"] == 1.0


def test_x12_next_utc_day_pause():
    th = rv.DrawdownThrottle()
    th.update(1000, T0)
    s = th.update(915, T0 + timedelta(hours=1))              # 8.5 %
    assert s["level"] == 2 and not s["entries_allowed"] and s["factor"] == 0.0
    assert s["pause_until"] == datetime(2026, 11, 9, tzinfo=UTC)
    s = th.update(990, T0 + timedelta(hours=2))              # recovered, but day pause remains
    assert not s["entries_allowed"]
    s = th.update(990, datetime(2026, 11, 9, 0, 1, tzinfo=UTC))
    assert s["entries_allowed"] and s["level"] == 0 and s["factor"] == 1.0


def test_x12_owner_ack_required_at_12():
    th = rv.DrawdownThrottle()
    th.update(1000, T0)
    s = th.update(870, T0 + timedelta(hours=1))              # 13 %
    assert s["level"] == 3 and s["needs_ack"] and s["alert"] == "CRITICAL"
    assert not s["entries_allowed"] and "acknowledge" in s["message"]
    s = th.update(1000, datetime(2026, 11, 12, tzinfo=UTC))  # full recovery days later
    assert s["needs_ack"] and not s["entries_allowed"]      # never auto-clears
    assert th.acknowledge() is True
    assert th.acknowledge() is False
    s = th.update(1000, datetime(2026, 11, 12, 0, 5, tzinfo=UTC))
    assert s["entries_allowed"] and s["level"] == 0


def test_x12_ack_while_still_deep_keeps_half_risk():
    th = rv.DrawdownThrottle()
    th.update(1000, T0)
    th.update(870, T0)
    th.acknowledge()
    s = th.update(870, datetime(2026, 11, 9, 1, tzinfo=UTC))
    assert s["entries_allowed"] and s["factor"] == 0.5 and not s["needs_ack"]
    th.update(900, datetime(2026, 11, 9, 2, tzinfo=UTC))     # 10 % < 12-1 -> ack re-armed
    s = th.update(870, datetime(2026, 11, 9, 3, tzinfo=UTC))
    assert s["needs_ack"]


def test_x12_invalid_levels():
    with pytest.raises(ValueError):
        rv.DrawdownThrottle(levels=[(8, 0.5), (5, 0.5)])
    with pytest.raises(ValueError):
        rv.DrawdownThrottle(levels=[(5, 1.5)])


# ---------------------------------------------------------------- X02 / X09
def test_x02_minimum_and_calibration_point():
    assert rv.slippage_pct(10, 1e9) == pytest.approx(0.05, abs=1e-6)
    assert rv.slippage_pct(0, 0) == 0.05
    assert rv.slippage_pct(1000, 100000) == pytest.approx(0.15)   # 1 % of volume -> +0.1 %
    assert rv.slippage_pct(100, 1e6, base_pct=0.01, k=1) >= 0.05  # cannot go below / loosen
    assert rv.slippage_pct(1000, None) > 5                        # unknown liquidity is harsh


def test_x02_monotonic_in_size_and_volume():
    sizes = [10, 100, 1000, 10000, 100000]
    s = [rv.slippage_pct(x, 50000) for x in sizes]
    assert s == sorted(s) and s[-1] > s[0]
    vols = [1e3, 1e4, 1e5, 1e6]
    v = [rv.slippage_pct(5000, x) for x in vols]
    assert v == sorted(v, reverse=True) and v[0] > v[-1]
    assert all(x >= 0.05 for x in s + v)


def test_x02_scaling_table_profit_factor_falls():
    rets = [1.0, -0.5, 0.8, -0.4, 1.2, -0.6] * 5
    rows = rv.scaling_table(rets, 200000)
    assert [r["size"] for r in rows] == [100, 1000, 10000, 100000]
    pfs = [r["profit_factor"] for r in rows]
    assert pfs[0] == pytest.approx(3.0 / 1.5, rel=0.05) and pfs[0] < 2.0
    assert all(a >= b for a, b in zip(pfs, pfs[1:]))
    assert rows[-1]["expectancy_pct"] < 0


def test_x09_capacity_shrinks_with_lower_volume():
    rets = [1.0, -0.5, 0.8, -0.4, 1.2, -0.6] * 5   # expectancy 0.25 %
    big = rv.capacity(rets, 1e7)
    mid = rv.capacity(rets, 2e5)
    small = rv.capacity(rets, 2e4)
    assert big == 100000 and mid == 1000 and small == 100
    assert rv.capacity(rets, 100) is None
    assert rv.capacity([], 1e7) is None
    assert rv.capacity([-1.0, -0.5], 1e9) is None


# ---------------------------------------------------------------- X01
def test_x01_pass_and_each_rejection():
    assert rv.check_signal(100, T0, T0 + timedelta(minutes=10), 100.2) == (True, "")
    assert rv.check_signal(100, T0, T0 + timedelta(seconds=3601), 100) == (False, "expired")
    assert rv.check_signal(100, T0, T0 - timedelta(minutes=5), 100) == (False, "expired")
    assert rv.check_signal(100, T0, T0, 100.31) == (False, "drifted")
    assert rv.check_signal(100, T0, T0, 99.69) == (False, "drifted")
    # ATR tighter: 0.25 * 0.8 / 100 = 0.2 %
    assert rv.check_signal(100, T0, T0, 100.25, atr=0.8) == (False, "drifted")
    assert rv.check_signal(100, T0, T0, 100.19, atr=0.8) == (True, "")
    # looser limit cannot be passed in
    assert rv.check_signal(100, T0, T0, 101, max_drift_pct=5) == (False, "drifted")
    assert rv.check_signal(100, T0, T0 + timedelta(minutes=20), 100, expiry_s=900) == (False, "expired")
    assert rv.check_signal(100, T0.timestamp(), T0.timestamp() + 60, 100) == (True, "")


# ---------------------------------------------------------------- X05
def test_x05_btc_shock_and_cooldown():
    sb = rv.ShockBreaker()
    assert sb.update(T0, 1.0, [0.5] * 20)["paused"] is False
    s = sb.update(T0, -4.5, [])
    assert s["paused"] and s["alert"] == "WARN" and s["reason"].startswith("shock_pause")
    assert s["until"] == T0 + timedelta(minutes=120)
    assert sb.update(T0 + timedelta(minutes=119), 0.1, [])["paused"]
    assert sb.update(T0 + timedelta(minutes=120), 0.1, [])["paused"] is False


def test_x05_breadth_shock_and_extension():
    sb = rv.ShockBreaker()
    assert sb.update(T0, 0.5, [6.0] * 13 + [1.0] * 7)["paused"] is False     # 65 %
    s = sb.update(T0, 0.5, [-6.0] * 14 + [1.0] * 6)                          # 70 % down
    assert s["paused"] and "breadth" in s["reason"]
    s = sb.update(T0 + timedelta(minutes=60), 5.0, [])                       # new shock extends
    assert s["until"] == T0 + timedelta(minutes=180) and s["alert"] is None
    assert sb.update(T0 + timedelta(minutes=10), 0.0, [6.0, -6.0] * 10)["paused"]  # mixed: not a new shock


def test_x05_threshold_validation():
    assert rv.ShockBreaker.validate_thresholds() == []
    for kwargs in ({"btc_move_pct": 25}, {"btc_move_pct": 0}, {"breadth_share": 1.5},
                   {"breadth_move_pct": 0}, {"cooldown_min": 0}):
        assert rv.ShockBreaker.validate_thresholds(**{**dict(btc_move_pct=4.0, breadth_share=0.7,
                                                            breadth_move_pct=5.0, cooldown_min=120), **kwargs})
        with pytest.raises(ValueError):
            rv.ShockBreaker(**kwargs)


# ---------------------------------------------------------------- X07
def test_x07_pause_and_delayed_resume():
    g = rv.DepegGuard()
    assert g.update(T0, 0.999)["paused"] is False
    s = g.update(T0, 0.993)
    assert s["paused"] and s["alert"] == "CRITICAL" and "depeg" in s["reason"]
    assert g.update(T0 + timedelta(minutes=1), 0.997)["paused"]          # 0.3 % > 0.25 %
    assert g.update(T0 + timedelta(minutes=2), 0.998)["paused"]          # calm starts
    assert g.update(T0 + timedelta(minutes=10), 1.001)["paused"]
    assert g.update(T0 + timedelta(minutes=12), 0.9965)["paused"]        # calm broken
    assert g.update(T0 + timedelta(minutes=13), 1.0)["paused"]           # calm restarts
    assert g.update(T0 + timedelta(minutes=27), 1.0)["paused"]
    s = g.update(T0 + timedelta(minutes=28), 1.0)
    assert s["paused"] is False and s["reason"] == ""
    assert g.update(T0 + timedelta(minutes=29), None)["paused"] is False  # missing price: no change


# ---------------------------------------------------------------- X06
def test_x06_event_window():
    ev = [{"name": "US CPI", "time_utc": T0}, {"name": "FOMC", "time_utc": "2026-11-20T19:00:00Z"}]
    assert rv.in_event_window(T0 - timedelta(minutes=30), ev) == (True, "US CPI")
    assert rv.in_event_window(T0 + timedelta(minutes=120), ev) == (True, "US CPI")
    assert rv.in_event_window(T0 - timedelta(minutes=31), ev) == (False, "")
    assert rv.in_event_window(T0 + timedelta(minutes=121), ev) == (False, "")
    assert rv.in_event_window(datetime(2026, 11, 20, 19, 30, tzinfo=UTC), ev) == (True, "FOMC")


def test_x06_empty_stale_or_bad_list_never_blocks():
    assert rv.in_event_window(T0, []) == (False, "")
    assert rv.in_event_window(T0, None) == (False, "")
    stale = [{"name": "old", "time_utc": datetime(2024, 1, 1, tzinfo=UTC)}]
    assert rv.in_event_window(T0, stale) == (False, "")
    assert rv.in_event_window(T0, [{"name": "bad", "time_utc": "not a date"}, {}]) == (False, "")


# ---------------------------------------------------------------- X08
def test_x08_strategy_corr_and_na():
    base = _rets(5, n=30, scale=0.01)
    rng = random.Random(3)
    d0 = date(2026, 6, 1)
    data = {
        "s_a": {d0 + timedelta(days=i): r for i, r in enumerate(base)},
        "s_b": {d0 + timedelta(days=i): r + rng.gauss(0, 0.001) for i, r in enumerate(base)},
        "s_c": {d0 + timedelta(days=i): r for i, r in enumerate(_rets(8, n=30, scale=0.01))},
        "s_new": {d0 + timedelta(days=i): 0.01 * (-1) ** i for i in range(10)},
    }
    m = rv.strategy_corr(data, min_overlap_days=20)
    assert m["s_new"]["s_a"] == "n/a" and m["s_a"]["s_new"] == "n/a" and m["s_new"]["s_new"] == "n/a"
    assert m["s_a"]["s_b"] > 0.9
    pairs = rv.same_bet_pairs(m, 0.7)
    assert pairs[0][:2] == ("s_a", "s_b") and len(pairs) == 1
    # shared cap via R1 helpers: 'n/a' never links
    cl = rv.clusters(m, 0.7)
    assert {"s_a", "s_b"} in cl and {"s_new"} in cl


def test_x08_flat_series_is_na():
    d0 = date(2026, 6, 1)
    data = {"flat": {d0 + timedelta(days=i): 0.0 for i in range(25)},
            "other": {d0 + timedelta(days=i): 0.01 * i for i in range(25)}}
    assert rv.strategy_corr(data)["flat"]["other"] == "n/a"
