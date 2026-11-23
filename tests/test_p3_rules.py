"""Prompt 3 Part A: entry, stop, target and skip rules of ST-PB4H / ST-BR4H (docs/STRATEGY_PREREG_ST_PB4H_ST_BR4H.md)."""
import numpy as np
import pytest

from research.p3 import rules as R


def test_levels_net_rr_is_two():
    stop, target = R.levels(100.0, 97.0, 2.0)            # ref low 97 - 0.25*2 = 96.5 -> distance 3.5 (1.75 ATR)
    assert stop == pytest.approx(96.5)
    assert target == pytest.approx(100 + 2 * 3.5 + 3 * 0.003 * 100)
    assert R.net_rr(100.0, stop, target) == pytest.approx(2.0)


def test_levels_minimum_stop_one_atr():
    stop, _ = R.levels(100.0, 99.9, 2.0)                 # 99.9 - 0.5 = 99.4 is closer than 1 ATR -> entry - 1 ATR
    assert stop == pytest.approx(98.0)


def test_levels_skip_when_wider_than_2_5_atr():
    assert R.levels(100.0, 94.0, 2.0) is None            # distance 6.5 > 5.0


def test_grids_have_four_points_each():
    assert len(R.PB_GRID) == 4 and len(R.BR_GRID) == 4


def _flat(n, px=100.0):
    o = np.full(n, px)
    return o.copy(), o + 1.0, o - 1.0, o.copy(), np.full(n, 1000.0)


def test_br_signal_breakout_then_retest():
    o, h, l, c, v = _flat(60)
    b = 40
    c[b], h[b], v[b] = 104.0, 104.5, 3000.0               # closes above the 20-bar high (101) with 3x volume
    o[b + 1], h[b + 1], l[b + 1], c[b + 1] = 104.0, 105.0, 103.0, 104.5     # no retest yet (low far above the level)
    o[b + 2], h[b + 2], l[b + 2], c[b + 2] = 104.0, 104.0, 101.2, 102.5     # retest: low within 0.3 ATR of 101, close above
    sig = R.br_signals(o, h, l, c, v, lookback=20, window=6)
    assert [s[0] for s in sig][:1] == [b + 2]
    assert sig[0][1] == pytest.approx(101.2)


def test_br_no_signal_without_volume():
    o, h, l, c, v = _flat(60)
    c[40], h[40] = 104.0, 104.5                           # breakout but normal volume
    l[42], c[42] = 101.2, 102.5
    assert R.br_signals(o, h, l, c, v) == []


def test_br_no_signal_when_retest_too_late():
    o, h, l, c, v = _flat(70)
    b = 40
    c[b], h[b], v[b] = 104.0, 104.5, 3000.0
    for k in range(b + 1, b + 8):
        o[k], h[k], l[k], c[k] = 104.0, 105.0, 103.5, 104.5
    l[b + 8], c[b + 8] = 101.2, 102.5                     # after the 6-bar window
    assert all(s[0] != b + 8 for s in R.br_signals(o, h, l, c, v, lookback=20, window=6))


def test_pb_signal_needs_close_above_previous_high():
    rng = np.random.default_rng(1)
    n = 200
    c = 100 + np.cumsum(rng.normal(0.05, 0.6, n))
    o = np.roll(c, 1); o[0] = c[0]
    h, l = np.maximum(o, c) + 0.3, np.minimum(o, c) - 0.3
    sig = R.pb_signals(o, h, l, c, 40, 55, 0.5)
    e20, a, r = R.ema(c, 20), R.atr(h, l, c), R.rsi(c)
    assert sig, "synthetic series should give at least one pullback signal"
    for t, ref_low, _ in sig:
        s = t - 1
        assert c[t] > h[s] and 40 <= r[s] <= 55 and abs(c[s] - e20[s]) <= 0.5 * a[s]
        assert ref_low == pytest.approx(l[t - 5:t + 1].min())


def test_execute_entry_next_open_stop_first_and_cooldown():
    n = 60
    o, h, l, c, _ = _flat(n)
    t_ms = np.arange(n) * 14_400_000
    o[11] = 100.5                                          # fill price = next open
    l[12] = 90.0                                           # stop hit on bar 12 (target also inside the bar: stop wins)
    h[12] = 130.0
    sig = [(10, 99.0, 2.0), (12, 99.0, 2.0), (13, 99.0, 2.0), (14, 99.0, 2.0)]
    tr = R.execute(o, h, l, c, t_ms, sig)
    assert tr[0]["entry_i"] == 11 and tr[0]["entry_price"] == 100.5 and tr[0]["reason"] == "stop"
    assert tr[0]["exit_price"] == pytest.approx(tr[0]["stop"]) and tr[0]["net"] < 0
    assert [t["signal_i"] for t in tr[1:2]] == [14]        # signals with entry bar 13/14 are inside the 2-bar cooldown


def test_execute_target_time_stop_and_gate():
    n = 80
    o, h, l, c, _ = _flat(n)
    t_ms = np.arange(n) * 14_400_000
    h[15] = 120.0
    tr = R.execute(o, h, l, c, t_ms, [(10, 99.0, 2.0)])
    assert tr[0]["reason"] == "target" and tr[0]["r"] == pytest.approx(2.0, abs=0.05)
    h[15] = 101.0
    tr = R.execute(o, h, l, c, t_ms, [(10, 99.0, 2.0)])
    assert tr[0]["reason"] == "time" and tr[0]["exit_i"] - tr[0]["entry_i"] == R.TIME_STOP_BARS - 1
    assert R.execute(o, h, l, c, t_ms, [(10, 99.0, 2.0)], allowed=lambda i: False) == []
    assert R.execute(o, h, l, c, t_ms, [(10, 90.0, 2.0)]) == []          # stop wider than 2.5 ATR -> skipped


def test_position_fraction_is_one_percent_risk_capped():
    n = 40
    o, h, l, c, _ = _flat(n)
    tr = R.execute(o, h, l, c, np.arange(n) * 14_400_000, [(10, 99.0, 2.0)])
    stop_frac = (tr[0]["entry_price"] - tr[0]["stop"]) / tr[0]["entry_price"]
    assert tr[0]["fraction"] == pytest.approx(min(0.01 / stop_frac, 0.25))
