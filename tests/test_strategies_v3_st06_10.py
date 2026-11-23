"""Synthetic, deterministic tests for research/strategies_v3 ST06-ST10."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from research.strategies_v3 import st06, st07, st08, st09, st10
from research.strategies_v3._ind2 import run_exit

TFMIN = {"1m": 1, "15m": 15, "1h": 60, "1d": 1440}


# ------------------------------------------------------------------ helpers
def ohlc_from_close(index, close, wick=0.001, vol=100.0, seed=0):
    rng = np.random.default_rng(seed)
    close = np.asarray(close, float)
    op = np.concatenate([[close[0]], close[:-1]])
    hi = np.maximum(op, close) * (1 + wick * rng.random(len(close)))
    lo = np.minimum(op, close) * (1 - wick * rng.random(len(close)))
    v = vol * (0.5 + rng.random(len(close)))
    return pd.DataFrame({"open": op, "high": hi, "low": lo, "close": close, "volume": v}, index=index)


def rw(n, drift, sigma, seed, start=100.0):
    rng = np.random.default_rng(seed)
    return start * np.exp(np.cumsum(drift + sigma * rng.standard_normal(n)))


def idx(start, n, freq):
    return pd.date_range(start, periods=n, freq=freq, tz="UTC")


def flat_bars(index, price=100.0, half=0.05, vol=100.0):
    n = len(index)
    return pd.DataFrame({"open": np.full(n, price), "high": np.full(n, price + half),
                         "low": np.full(n, price - half), "close": np.full(n, price),
                         "volume": np.full(n, vol)}, index=index)


def perturb(frames, cutoff, seed=99):
    """Scale every bar that is not closed at ``cutoff`` (future data) randomly."""
    rng = np.random.default_rng(seed)
    out = {}
    for sym, sf in frames.items():
        out[sym] = {}
        for tf, df in sf.items():
            df = df.copy()
            fut = (df.index + pd.Timedelta(minutes=TFMIN[tf])) > cutoff
            k = int(fut.sum())
            if k:
                f = 1 + 0.2 * (rng.random(k) - 0.5)
                for col in ("open", "high", "low", "close"):
                    df.loc[fut, col] = df.loc[fut, col].to_numpy() * f
                df.loc[fut, "high"] = df.loc[fut, ["open", "high", "close"]].max(axis=1) * 1.01
                df.loc[fut, "low"] = df.loc[fut, ["open", "low", "close"]].min(axis=1) * 0.99
                df.loc[fut, "volume"] = df.loc[fut, "volume"].to_numpy() * (1 + rng.random(k) * 3)
            out[sym][tf] = df
    return out


def closed_before(trades, cutoff, tf):
    d = pd.Timedelta(minutes=TFMIN[tf])
    return [t for t in trades if t["exit_time"] + d <= cutoff]


def assert_no_lookahead(mod, frames, params, cutoff, tf):
    base = mod.simulate(frames, params)
    pert = mod.simulate(perturb(frames, cutoff), params)
    a, b = closed_before(base, cutoff, tf), closed_before(pert, cutoff, tf)
    assert len(a) > 0, "fixture must produce trades before the cutoff"
    assert a == b


def assert_next_open(trades, frames, tf):
    assert trades
    for t in trades:
        df = frames[t["symbol"]][tf]
        assert df.index[t["entry_i"]] == t["entry_time"]
        assert t["entry_price"] == pytest.approx(df["open"].iloc[t["entry_i"]])
        assert df.index[t["exit_i"]] == t["exit_time"]
        assert t["exit_i"] >= t["entry_i"]
        for key in ("symbol", "entry_time", "exit_time", "entry_price", "exit_price",
                    "entry_i", "exit_i", "stop_price", "reason_exit"):
            assert key in t


# ------------------------------------------------------------------ fixtures
@pytest.fixture(scope="module")
def daily_frames():
    n = 700
    ix = idx("2024-01-01", n, "D")
    btc = rw(n, 0.0015, 0.02, 1, 30000)
    eth = rw(n, 0.0012, 0.03, 2, 2000)
    sol = rw(n, 0.0025, 0.04, 3, 50)
    ada = rw(n, 0.0005, 0.04, 4, 1)
    return {"BTC/USDT": {"1d": ohlc_from_close(ix, btc, 0.01, seed=1)},
            "ETH/USDT": {"1d": ohlc_from_close(ix, eth, 0.01, seed=2)},
            "SOL/USDT": {"1d": ohlc_from_close(ix, sol, 0.01, seed=3)},
            "ADA/USDT": {"1d": ohlc_from_close(ix, ada, 0.01, seed=4)}}


@pytest.fixture(scope="module")
def m15_frames():
    n = 96 * 40
    ix = idx("2025-01-01", n, "15min")
    out = {}
    for s, sym in enumerate(("BTC/USDT", "ETH/USDT", "SOL/USDT")):
        c = rw(n, 0.0001, 0.004, 10 + s)
        df = ohlc_from_close(ix, c, 0.003, seed=20 + s)
        df["volume"] = 100 * np.exp(np.random.default_rng(30 + s).standard_normal(n))
        out[sym] = {"15m": df}
    return out


@pytest.fixture(scope="module")
def m1_frames():
    n = 60 * 24 * 12
    ix = idx("2025-03-01", n, "1min")
    out = {}
    for s, sym in enumerate(("BTC/USDT", "ETH/USDT")):
        c = rw(n, 0.00003, 0.0012, 40 + s)
        out[sym] = {"1m": ohlc_from_close(ix, c, 0.0006, seed=50 + s)}
    return out


# ------------------------------------------------------------------ contract
@pytest.mark.parametrize("mod,size,sid", [(st06, 3, "ST06"), (st07, 6, "ST07"), (st08, 4, "ST08"),
                                          (st09, 4, "ST09"), (st10, 3, "ST10")])
def test_grid_sizes_and_contract(mod, size, sid):
    assert mod.SPEC_ID == sid
    assert len(mod.GRID) == size
    assert len({tuple(sorted(g.items())) for g in mod.GRID}) == size
    assert isinstance(mod.TIMEFRAMES, dict) and mod.TIMEFRAMES
    assert isinstance(mod.UNIVERSE_RULE, str) and mod.UNIVERSE_RULE
    assert callable(mod.simulate)


def test_grid_values_exact():
    assert [g["v_target"] for g in st06.GRID] == [0.30, 0.40, 0.50]
    assert {(g["rsi_band"], g["target_r"]) for g in st07.GRID} == {
        (b, r) for b in ((35.0, 50.0), (30.0, 45.0)) for r in (1.5, 2.0, 3.0)}
    assert {(g["target_r"], g["sessions"]) for g in st08.GRID} == {
        (r, s) for r in (1.5, 2.0) for s in (("asia", "london", "new_york"), ("london", "new_york"))}
    assert {(g["breakout_window"], g["exit_window"]) for g in st09.GRID} == {(20, 10), (20, 20), (40, 10), (40, 20)}
    assert [g["k"] for g in st10.GRID] == [1.5, 2.0, 2.5]


# ------------------------------------------------------------------ exit helper
def test_run_exit_stop_before_target_same_bar():
    o = np.array([100.0, 100.0]); h = np.array([100.5, 103.0]); l = np.array([99.5, 97.0]); c = o.copy()
    assert run_exit(o, h, l, c, 0, 98.0, 102.0, None) == (1, 98.0, "stop")


def test_run_exit_gap_below_stop_fills_at_open():
    o = np.array([100.0, 95.0]); h = np.array([100.5, 96.0]); l = np.array([99.5, 94.0]); c = o.copy()
    assert run_exit(o, h, l, c, 0, 98.0, 102.0, None) == (1, 95.0, "stop")


def test_run_exit_target_and_time():
    o = np.array([100.0, 100.0, 100.0, 100.0]); h = np.array([100.5, 102.5, 100.5, 100.5])
    l = np.array([99.5, 99.5, 99.5, 99.5]); c = o.copy()
    assert run_exit(o, h, l, c, 0, 98.0, 102.0, None) == (1, 102.0, "target")
    assert run_exit(o, h, l, c, 0, 98.0, 110.0, 3) == (3, 100.0, "time")
    assert run_exit(o, h, l, c, 0, 98.0, 110.0, None) == (3, 100.0, "end_of_data")


# ------------------------------------------------------------------ ST06
def test_st06_weights_and_rebalance(daily_frames):
    for p in st06.GRID:
        tr = st06.simulate(daily_frames, p)
        assert tr
        assert_next_open(tr, daily_frames, "1d")
        by_entry = {}
        for t in tr:
            assert 0.0 <= t["weight"] <= 1.0
            assert t["symbol"] in ("BTC/USDT", "ETH/USDT")
            assert t["entry_time"].weekday() == 6 and t["entry_time"].hour == 0
            if t["reason_exit"] == "rebalance":
                assert t["exit_time"] - t["entry_time"] == pd.Timedelta(days=7)
            by_entry[t["entry_time"]] = by_entry.get(t["entry_time"], 0.0) + t["weight"]
        assert all(s <= 1.0 + 1e-12 for s in by_entry.values())


def test_st06_zero_when_btc_below_sma200(daily_frames):
    b = daily_frames["BTC/USDT"]["1d"]
    w = st06.target_weights(b, daily_frames["ETH/USDT"]["1d"], 0.4)
    reg = st06.regime_flag(b).reindex(w.index)
    assert (w.loc[~reg, ["f", "w_btc", "w_eth"]] == 0).all().all()
    assert ((w["f"] >= 0) & (w["f"] <= 1)).all()
    # pure downtrend: BTC never above SMA(200) -> no allocation at all
    n = 500
    ix = idx("2024-01-01", n, "D")
    down = {"BTC/USDT": {"1d": ohlc_from_close(ix, rw(n, -0.003, 0.01, 5, 30000), 0.01)},
            "ETH/USDT": {"1d": ohlc_from_close(ix, rw(n, 0.003, 0.01, 6, 2000), 0.01)}}
    assert st06.simulate(down, {"v_target": 0.5}) == []


def test_st06_no_lookahead(daily_frames):
    cutoff = daily_frames["BTC/USDT"]["1d"].index[520]
    assert_no_lookahead(st06, daily_frames, {"v_target": 0.4}, cutoff, "1d")


# ------------------------------------------------------------------ ST07 (controlled)
def _st07_frames(trigger_at, arm_15m_open, bias_false_from=None):
    """Flat 1m/15m market; one RSI-qualifying 15m candle; one 1m trigger candle."""
    start = pd.Timestamp("2025-05-01", tz="UTC")
    m1 = flat_bars(idx(start, 60 * 24 * 3, "1min"))
    k = m1.index.get_loc(trigger_at)
    m1.iloc[k, :4] = [100.0, 100.25, 99.98, 100.2]          # close > prev high, > EMA9
    m1.iloc[k + 1, :4] = [100.2, 100.25, 100.15, 100.2]     # entry candle
    m15 = flat_bars(idx(start, 4 * 24 * 3, "15min"), half=0.1)
    h1 = flat_bars(idx(start, 24 * 3, "1h"))
    return {"X/USDT": {"1m": m1, "15m": m15, "1h": h1}}, arm_15m_open, bias_false_from


@pytest.fixture
def st07_patch(monkeypatch):
    state = {}

    def fake_rsi(s, n=14):
        out = pd.Series(70.0, index=s.index)
        if state.get("arm") is not None and state["arm"] in out.index:
            out.loc[state["arm"]] = 40.0
        return out

    def fake_bias(h1):
        b = np.ones(len(h1), dtype=bool)
        if state.get("bias_false_from") is not None:
            b[h1.index >= state["bias_false_from"]] = False
        if state.get("bias_all_false"):
            b[:] = False
        return b

    monkeypatch.setattr(st07, "rsi_wilder", fake_rsi)
    monkeypatch.setattr(st07, "_bias_1h", fake_bias)
    return state


T0 = pd.Timestamp("2025-05-02 10:00", tz="UTC")  # 15m arming candle opens; armed from 10:15


def _run_st07(state, trigger_at, bias_false_from=None, bias_all_false=False):
    frames, arm, bff = _st07_frames(trigger_at, T0, bias_false_from)
    state.update(arm=arm, bias_false_from=bff, bias_all_false=bias_all_false)
    return frames, st07.simulate(frames, {"rsi_band": (35.0, 50.0), "target_r": 2.0})


def test_st07_entry_while_armed_next_open_and_time_stop(st07_patch):
    trig = T0 + pd.Timedelta(minutes=40)
    frames, tr = _run_st07(st07_patch, trig)
    assert len(tr) == 1
    t = tr[0]
    assert t["entry_time"] == trig + pd.Timedelta(minutes=1)
    assert_next_open(tr, frames, "1m")
    assert t["stop_price"] < t["entry_price"]
    assert t["reason_exit"] == "time"
    assert t["exit_time"] == t["entry_time"] + pd.Timedelta(hours=4)


def test_st07_first_armed_minute_is_eligible(st07_patch):
    trig = T0 + pd.Timedelta(minutes=15)  # first 1m candle opening after the 15m close
    _, tr = _run_st07(st07_patch, trig)
    assert len(tr) == 1


def test_st07_no_entry_before_armed(st07_patch):
    _, tr = _run_st07(st07_patch, T0 + pd.Timedelta(minutes=14))  # closes when 15m candle closes
    assert tr == []


def test_st07_armed_expires_after_8_candles(st07_patch):
    _, tr = _run_st07(st07_patch, T0 + pd.Timedelta(minutes=15 + 8 * 15 - 1))
    assert len(tr) == 1
    _, tr = _run_st07(st07_patch, T0 + pd.Timedelta(minutes=15 + 8 * 15))
    assert tr == []


def test_st07_arms_only_with_bias(st07_patch):
    _, tr = _run_st07(st07_patch, T0 + pd.Timedelta(minutes=40), bias_all_false=True)
    assert tr == []


def test_st07_bias_flip_disarms(st07_patch):
    # 1h candle opening 09:00 is the last closed one at 10:15 (closed at 10:00); a false bias on
    # the 10:00 candle becomes known at 11:00 -> trigger at 11:10 must not enter.
    _, tr = _run_st07(st07_patch, pd.Timestamp("2025-05-02 11:10", tz="UTC"),
                      bias_false_from=pd.Timestamp("2025-05-02 10:00", tz="UTC"))
    assert tr == []
    _, tr = _run_st07(st07_patch, pd.Timestamp("2025-05-02 10:50", tz="UTC"),
                      bias_false_from=pd.Timestamp("2025-05-02 10:00", tz="UTC"))
    assert len(tr) == 1


def test_st07_random_no_lookahead_and_next_open(m1_frames):
    params = {"rsi_band": (35.0, 50.0), "target_r": 1.5}
    tr = st07.simulate(m1_frames, params)
    assert_next_open(tr, m1_frames, "1m")
    cutoff = m1_frames["BTC/USDT"]["1m"].index[60 * 24 * 8]
    assert_no_lookahead(st07, m1_frames, params, cutoff, "1m")


# ------------------------------------------------------------------ ST08
def _st08_frame(breakout_open, vol=500.0, flat_after=False):
    ix = idx("2025-06-02", 96 * 2, "15min")
    df = flat_bars(ix, 100.0, 0.1)
    rng = pd.date_range("2025-06-02 07:00", periods=4, freq="15min", tz="UTC")
    df.loc[rng[0], ["high", "low"]] = [101.0, 99.0]
    df.loc[pd.Timestamp("2025-06-02 08:00", tz="UTC"), "high"] = 103.0  # 5th candle: not in range
    k = df.index.get_loc(breakout_open)
    df.iloc[k, :5] = [100.0, 101.6, 99.9, 101.5, vol]
    if flat_after:
        df.iloc[k + 1:, :4] = [101.5, 101.55, 101.45, 101.5]
    return {"BTC/USDT": {"15m": df}}


LN = {"target_r": 1.5, "sessions": ("london", "new_york")}


def test_st08_range_and_entry_window():
    ok = pd.Timestamp("2025-06-02 10:45", tz="UTC")     # closes 11:00 = range end + 3 h
    fr = _st08_frame(ok)
    tr = st08.simulate(fr, LN)
    assert len(tr) == 1 and tr[0]["session"] == "london"
    assert tr[0]["entry_time"] == ok + pd.Timedelta(minutes=15)
    assert_next_open(tr, fr, "15m")
    assert tr[0]["stop_price"] >= 99.0  # range low (first four candles), capped by 1.5 ATR
    late = pd.Timestamp("2025-06-02 11:00", tz="UTC")
    assert st08.simulate(_st08_frame(late), LN) == []
    early = pd.Timestamp("2025-06-02 07:45", tz="UTC")  # still inside the range candles
    assert st08.simulate(_st08_frame(early), LN) == []


def test_st08_range_uses_first_four_candles_only():
    # breakout close 101.5 is above the 4-candle high 101.0 but below the 5th candle's 103.0
    tr = st08.simulate(_st08_frame(pd.Timestamp("2025-06-02 09:00", tz="UTC")), LN)
    assert len(tr) == 1


def test_st08_volume_filter():
    assert st08.simulate(_st08_frame(pd.Timestamp("2025-06-02 09:00", tz="UTC"), vol=120.0), LN) == []


def test_st08_time_exit_session_end_plus_2h():
    fr = _st08_frame(pd.Timestamp("2025-06-02 09:00", tz="UTC"), flat_after=True)
    tr = st08.simulate(fr, LN)
    assert len(tr) == 1
    assert tr[0]["reason_exit"] == "time"
    assert tr[0]["exit_time"] == pd.Timestamp("2025-06-02 18:00", tz="UTC")


def test_st08_session_set():
    fr = _st08_frame(pd.Timestamp("2025-06-02 09:00", tz="UTC"))
    df = fr["BTC/USDT"]["15m"]
    df.iloc[96 + 6, :5] = [100.0, 101.0, 99.9, 100.9, 500.0]  # day-2 Asia breakout at 01:30
    all3 = st08.simulate(fr, {"target_r": 1.5, "sessions": ("asia", "london", "new_york")})
    assert "asia" in {t["session"] for t in all3}
    assert "asia" not in {t["session"] for t in st08.simulate(fr, LN)}


def test_st08_no_lookahead(m15_frames):
    params = {"target_r": 2.0, "sessions": ("asia", "london", "new_york")}
    tr = st08.simulate(m15_frames, params)
    assert_next_open(tr, m15_frames, "15m")
    cutoff = m15_frames["BTC/USDT"]["15m"].index[96 * 25 + 7]
    assert_no_lookahead(st08, m15_frames, params, cutoff, "15m")


# ------------------------------------------------------------------ ST09
def _st09_frames(bump=False, btc_down=False, crash=False):
    n = 320
    ix = idx("2024-01-01", n, "D")
    t = np.arange(n)
    btc = 100 * (0.999 ** t if btc_down else 1.001 ** t)
    ratio = np.ones(n)
    if bump:
        ratio[230] = 1.05      # earlier ratio high (its own trade exits on the 0.98 dip)
        ratio[231:245] = 0.98
    ratio[260:] = 1.04
    btc = btc.copy()
    if not crash:
        btc[280:] *= 1.25  # BTC jumps, coin unchanged -> ratio falls below its low
    coin = btc * ratio
    if not crash:
        coin[280:] = coin[280:] / 1.25
    else:
        coin[275:] *= 0.7
    def fr(c):
        op = np.concatenate([[c[0]], c[:-1]])
        return pd.DataFrame({"open": op, "high": np.maximum(op, c) * 1.001,
                             "low": np.minimum(op, c) * 0.999, "close": c, "volume": 1e6}, index=ix)
    return {"BTC/USDT": {"1d": fr(btc)}, "ALT/USDT": {"1d": fr(coin)}}


def test_st09_ratio_breakout_and_ratio_exit():
    fr = _st09_frames()
    tr = st09.simulate(fr, {"breakout_window": 20, "exit_window": 10})
    assert len(tr) >= 1  # later float-rounding ratio wiggles may add trades after day 300
    assert all(t["entry_i"] > 281 for t in tr[1:])
    t = tr[0]
    assert t["symbol"] == "ALT/USDT"
    assert t["entry_i"] == 261
    assert_next_open(tr, fr, "1d")
    assert t["reason_exit"] == "ratio_exit" and t["exit_i"] == 281
    assert t["stop_price"] < t["entry_price"]


def test_st09_breakout_window_matters():
    fr = _st09_frames(bump=True)
    e20 = {t["entry_i"] for t in st09.simulate(fr, {"breakout_window": 20, "exit_window": 10})}
    e40 = {t["entry_i"] for t in st09.simulate(fr, {"breakout_window": 40, "exit_window": 10})}
    assert 261 in e20          # 1.04 > 20-day high 1.00
    assert 261 not in e40      # 1.04 < 40-day high 1.05 (day 230)


def test_st09_requires_btc_regime_and_btc_frame():
    fr = _st09_frames(btc_down=True)
    assert st09.simulate(fr, {"breakout_window": 20, "exit_window": 10}) == []
    fr = _st09_frames()
    assert st09.simulate({"ALT/USDT": fr["ALT/USDT"]}, {"breakout_window": 20, "exit_window": 10}) == []


def test_st09_trailing_stop():
    fr = _st09_frames(crash=True)
    tr = st09.simulate(fr, {"breakout_window": 20, "exit_window": 10})
    assert tr[0]["reason_exit"] == "trail_stop" and tr[0]["exit_i"] == 275
    o = fr["ALT/USDT"]["1d"]["open"].iloc[275]
    assert tr[0]["exit_price"] <= o


def test_st09_no_lookahead(daily_frames):
    params = {"breakout_window": 20, "exit_window": 10}
    tr = st09.simulate(daily_frames, params)
    assert_next_open(tr, daily_frames, "1d")
    cutoff = daily_frames["BTC/USDT"]["1d"].index[600]
    assert_no_lookahead(st09, daily_frames, params, cutoff, "1d")


# ------------------------------------------------------------------ ST10
def _st10_frames(h1_up=True, reach_vwap=True):
    ix = idx("2025-07-01", 96 * 3, "15min")
    n = len(ix)
    c = 100 + 0.1 * np.where(np.arange(n) % 2 == 0, 1, -1)
    df = pd.DataFrame({"open": np.concatenate([[c[0]], c[:-1]]), "close": c, "volume": 100.0}, index=ix)
    df["high"] = df[["open", "close"]].max(axis=1) + 0.02
    df["low"] = df[["open", "close"]].min(axis=1) - 0.02
    df.iloc[200, df.columns.get_loc("low")] = 98.0           # earlier deep wick: drop below is not a new 24h low
    df.iloc[230, :] = [100.0, 99.0, 100.0, 100.02, 98.9]      # open, close, volume, high, low
    df.iloc[231, :] = [99.0, 99.1, 100.0, 99.2, 98.9]         # entry candle, stays below VWAP
    if reach_vwap:
        df.iloc[232, :] = [99.1, 100.0, 100.0, 100.5, 99.0]
    else:
        df.iloc[232, :] = [99.1, 99.1, 100.0, 99.3, 99.0]
    if not reach_vwap:
        df.iloc[233:, :] = [99.1, 99.1, 100.0, 99.2, 99.0]
    df = df[["open", "high", "low", "close", "volume"]]
    hix = idx("2025-06-25", 24 * 9, "1h")
    hc = 50 * (1.002 ** np.arange(len(hix)) if h1_up else 0.998 ** np.arange(len(hix)))
    h1 = ohlc_from_close(hix, hc, 0.0005)
    return {"ETH/USDT": {"15m": df, "1h": h1}}


def test_st10_entry_below_band_and_exit_at_vwap():
    fr = _st10_frames()
    for k in (1.5, 2.0, 2.5):
        tr = st10.simulate(fr, {"k": k})
        assert len(tr) == 1
        t = tr[0]
        assert t["entry_i"] == 231
        assert_next_open(tr, fr, "15m")
        s = st10.signals(fr["ETH/USDT"]["15m"], fr["ETH/USDT"]["1h"], k)
        sig_close = fr["ETH/USDT"]["15m"]["close"].iloc[230]
        assert sig_close < s["vwap"].iloc[230] - k * s["sigma"].iloc[230]
        assert t["reason_exit"] == "vwap" and t["exit_i"] == 232
        assert t["exit_price"] == pytest.approx(s["vwap"].iloc[231])
        assert t["stop_price"] == pytest.approx(t["entry_price"] - 1.5 * s["atr"].iloc[230])


def test_st10_time_exit_after_12_candles():
    tr = st10.simulate(_st10_frames(reach_vwap=False), {"k": 2.0})
    assert tr[0]["reason_exit"] == "time" and tr[0]["exit_i"] == 231 + 12


def test_st10_requires_1h_trend():
    assert st10.simulate(_st10_frames(h1_up=False), {"k": 2.0}) == []


def test_st10_new_24h_low_blocks():
    fr = _st10_frames()
    fr["ETH/USDT"]["15m"].iloc[200, 2] = 99.95  # remove the earlier wick -> drop is a new 24h low
    assert st10.simulate(fr, {"k": 2.0}) == []


def test_st10_no_lookahead(m15_frames):
    params = {"k": 1.5}
    tr = st10.simulate(m15_frames, params)
    assert_next_open(tr, m15_frames, "15m")
    cutoff = m15_frames["BTC/USDT"]["15m"].index[96 * 25 + 7]
    assert_no_lookahead(st10, m15_frames, params, cutoff, "15m")
