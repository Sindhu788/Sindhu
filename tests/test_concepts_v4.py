"""Master plan V4 M2: each chart-concept detector on synthetic candles, closed-candle only (no lookahead), shadow-only runner."""
import numpy as np
import pandas as pd

from research.concepts_v4 import detectors as D


def bars(closes, wick=0.5):
    c = np.asarray(closes, dtype=float)
    o = np.concatenate([[c[0]], c[:-1]])
    h, l = np.maximum(o, c) + wick, np.minimum(o, c) - wick
    return o, h, l, c, np.ones(len(c))


def zigzag(points, step=10):
    out = []
    for a, b in zip(points[:-1], points[1:]):
        out += list(np.linspace(a, b, step, endpoint=False))
    return out + [points[-1]]


def test_swings_confirmed_k_bars_later():
    o, h, l, c, v = bars(zigzag([100, 110, 100, 110]))
    sh, sl, shi, sli = D.swings(h, l, 3)
    i = int(np.where(~np.isnan(sh))[0][0])
    assert shi[i] == i - 3 and sh[i] == h[i - 3]


def test_bos_and_choch():
    o, h, l, c, v = bars(zigzag([100, 90, 95, 85, 100, 95, 110]))        # down, then break up (CHoCH), higher high (BOS)
    st = D.structure(h, l, c)
    assert st["choch_up"].any() and st["bos_up"].any()
    assert np.where(st["choch_up"])[0][0] < np.where(st["bos_up"])[0][0]
    assert st["trend"][-1] == 1


def test_sr_bounce_needs_two_touches():
    o, h, l, c, v = bars(zigzag([110, 100, 110, 100.2, 110, 100.5, 108]), wick=0.3)
    assert D.sr_bounce(h, l, c, tol=1.0).any()
    o, h, l, c, v = bars(zigzag([110, 100, 120, 130]), wick=0.3)
    assert not D.sr_bounce(h, l, c, tol=1.0).any()


def test_liquidity_sweep():
    o, h, l, c, v = bars(zigzag([110, 100, 110]) + [105, 101])
    l = l.copy(); l[-1] = 98.0; c = c.copy(); c[-1] = 101.0                  # wick below the 100 swing low, close back above
    assert D.liquidity_sweep(h, l, c)[-1]


def test_order_block_retest():
    o, h, l, c, v = bars(zigzag([100, 105, 98, 112, 99, 108]))
    assert D.order_block_retest(o, h, l, c).any()


def test_fvg_retest():
    c = [100] * 10 + [101, 106, 106.5, 105, 104.5, 106]          # one gap (101.2 .. 105.8), retested at bar 13
    o, h, l, c, v = bars(c, wick=0.2)
    out = D.fvg_retest(h, l, c)
    assert out.any() and np.where(out)[0][0] > 11


def test_breakout_retest():
    c = list(100 + np.sin(np.arange(30)) * 0.5) + [103, 103.5, 100.9, 102]
    o, h, l, c, v = bars(c, wick=0.2)
    assert D.breakout_retest(h, l, c).any()


def test_double_bottom_and_top():
    o, h, l, c, v = bars(zigzag([110, 100, 106, 100.2, 108]), wick=0.3)
    assert D.double_bottom(h, l, c).any()
    o, h, l, c, v = bars(zigzag([100, 110, 104, 109.8, 102]), wick=0.3)
    assert D.double_top(h, l, c).any()


def test_range_breakout():
    c = list(100 + np.sin(np.arange(40)) * 0.8) + [103]
    o, h, l, c, v = bars(c, wick=0.3)
    assert D.range_breakout(h, l, c)[-1]


def test_triangle_breakout():
    o, h, l, c, v = bars(zigzag([100, 110, 102, 108, 104, 107, 112]), wick=0.2)
    assert D.triangle_breakout(h, l, c).any()


def test_volume_confirmation():
    v = np.ones(30); v[25] = 3.0
    ok = D.volume_confirm(v)
    assert ok[25] and ok[24] and not ok[5]                                # >= average of the previous 20 bars (needs 20 bars)


def test_no_detector_looks_ahead():
    rng = np.random.default_rng(3)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 600)))
    o, h, l, c, v = bars(c)
    a = D.detect_all(o, h, l, c, v)
    c2, h2, l2, v2 = c.copy(), h.copy(), l.copy(), v.copy()
    c2[400:] *= 1.5; h2[400:] *= 1.5; l2[400:] *= 0.7; v2[400:] *= 9
    b = D.detect_all(o, h2, l2, c2, v2)
    for k in a:
        assert np.array_equal(a[k][:400], b[k][:400]), k


def test_runner_trades_long_only_with_stop_and_next_open_fill():
    from research.concepts_v4 import run_m2 as M
    idx15 = pd.date_range("2026-01-01", periods=4 * 24 * 40, freq="15min", tz="UTC")
    rng = np.random.default_rng(1)
    c = 100 * np.exp(np.cumsum(0.0002 + rng.normal(0, 0.002, len(idx15))))
    f15 = pd.DataFrame({"open": np.concatenate([[c[0]], c[:-1]]), "close": c}, index=idx15)
    f15["high"], f15["low"], f15["volume"] = np.maximum(f15.open, f15.close) * 1.001, np.minimum(f15.open, f15.close) * 0.999, 1.0
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    f1h, f4h = f15.resample("1h").agg(agg), f15.resample("4h").agg(agg)
    tr = M.simulate_concept("BRK_RETEST", f1h, f4h, f15, 0.0005)
    for t in tr:
        assert t["entry_price"] == f15.open.iloc[t["entry_i"] + 1] and t["exit_i"] > t["entry_i"]
        assert t["reason"] in ("stop", "target", "time", "end")
    assert all(a["exit_i"] <= b["entry_i"] for a, b in zip(tr, tr[1:]))   # one position per coin
