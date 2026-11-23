"""Tests for research/strategies_v3 ST01-ST05 on synthetic deterministic data."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from research.strategies_v3 import _ind, st01, st02, st03, st04, st05

MODULES = [st01, st02, st03, st04, st05]
GRID_SIZES = {st01: 6, st02: 6, st03: 3, st04: 2, st05: 4}


# --------------------------------------------------------------------------- data helpers
def gbm_1h(n, seed, start="2023-01-01", drift=0.0, vol=0.01, p0=100.0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range(start, periods=n, freq="1h", tz="UTC")
    r = rng.normal(drift, vol, n)
    c = p0 * np.exp(np.cumsum(r))
    o = np.empty(n)
    o[0] = p0
    o[1:] = c[:-1]
    span = np.abs(rng.normal(0, vol / 2, n)) * c
    h = np.maximum(o, c) + span
    l = np.minimum(o, c) - span
    v = rng.lognormal(5, 0.6, n)
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": v}, index=idx)


def resample(df, rule):
    rule = rule.replace("d", "D")
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    return df.resample(rule, label="left", closed="left").agg(agg).dropna()


def frames_from_1h(sym_dfs, tfs):
    return {s: {tf: (d if tf == "1h" else resample(d, tf)) for tf in tfs} for s, d in sym_dfs.items()}


def bars(closes, spread=1.0, opens=None, lows=None, highs=None, freq="1D", start="2024-01-01", vol=None):
    c = np.asarray(closes, dtype=float)
    o = np.empty_like(c)
    o[0] = c[0]
    o[1:] = c[:-1]
    if opens is not None:
        for k, v in opens.items():
            o[k] = v
    h = np.maximum(o, c) + spread
    l = np.minimum(o, c) - spread
    if lows is not None:
        for k, v in lows.items():
            l[k] = v
    if highs is not None:
        for k, v in highs.items():
            h[k] = v
    idx = pd.date_range(start, periods=len(c), freq=freq, tz="UTC")
    v = np.full(len(c), 100.0) if vol is None else np.asarray(vol, dtype=float)
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": v}, index=idx)


# --------------------------------------------------------------------------- random scenarios
def scen_st01():
    dfs = {"BTC/USDT": gbm_1h(24 * 700, 1, drift=0.0002, vol=0.008),
           "ETH/USDT": gbm_1h(24 * 700, 2, drift=0.0001, vol=0.009)}
    return frames_from_1h(dfs, ["1d"]), {"L": 150, "buffer": 0.0}


def scen_st02():
    dfs = {"BTC/USDT": gbm_1h(24 * 500, 10, drift=0.0002, vol=0.006)}
    for k in range(7):
        dfs[f"C{k}/USDT"] = gbm_1h(24 * 500, 20 + k, drift=0.0001, vol=0.01)
    return frames_from_1h(dfs, ["1d"]), {"lookback": 30, "K": 4}


def scen_st03():
    dfs = {f"C{k}/USDT": gbm_1h(3000, 30 + k, drift=0.0003, vol=0.008) for k in range(2)}
    return frames_from_1h(dfs, ["1h", "4h"]), {"T": 15}


def scen_st04():
    dfs = {f"C{k}/USDT": gbm_1h(4 * 3000, 40 + k, drift=0.0, vol=0.005) for k in range(2)}
    return frames_from_1h(dfs, ["4h"]), {"P": 20}


def scen_st05():
    dfs = {f"C{k}/USDT": gbm_1h(4 * 2500, 50 + k, drift=0.0002, vol=0.006) for k in range(2)}
    return frames_from_1h(dfs, ["4h", "1d"]), {"period": 10, "multiplier": 2}


SCENARIOS = {st01: scen_st01, st02: scen_st02, st03: scen_st03, st04: scen_st04, st05: scen_st05}


def entry_tf(mod):
    return mod.TIMEFRAMES["entry"]


# --------------------------------------------------------------------------- contract
@pytest.mark.parametrize("mod", MODULES, ids=lambda m: m.SPEC_ID)
def test_contract_and_grid(mod):
    assert mod.SPEC_ID == "ST0" + mod.__name__[-1]
    assert len(mod.GRID) == GRID_SIZES[mod]
    assert len({tuple(sorted(g.items())) for g in mod.GRID}) == len(mod.GRID)
    assert isinstance(mod.TIMEFRAMES, dict) and "entry" in mod.TIMEFRAMES
    assert isinstance(mod.UNIVERSE_RULE, str) and mod.UNIVERSE_RULE


def test_grid_values_exact():
    assert {(g["L"], g["buffer"]) for g in st01.GRID} == {(L, b) for L in (150, 200, 250) for b in (0.0, 0.02)}
    assert {(g["lookback"], g["K"]) for g in st02.GRID} == {(lb, k) for lb in (30, 60, 90) for k in (4, 5)}
    assert [g["T"] for g in st03.GRID] == [5, 10, 15]
    assert [g["P"] for g in st04.GRID] == [10, 20]
    assert {(g["period"], g["multiplier"]) for g in st05.GRID} == {(p, m) for p in (10, 14) for m in (2, 3)}


@pytest.mark.parametrize("mod", MODULES, ids=lambda m: m.SPEC_ID)
def test_generic_trade_properties(mod):
    frames, params = SCENARIOS[mod]()
    trades = mod.simulate(frames, params)
    assert len(trades) > 0
    keys = {"symbol", "entry_time", "exit_time", "entry_price", "exit_price", "entry_i", "exit_i",
            "stop_price", "reason_exit"}
    by_sym = {}
    for t in trades:
        assert keys <= set(t)
        df = frames[t["symbol"]][entry_tf(mod)]
        # entry at the open of entry_i (the bar after the signal bar)
        assert t["entry_i"] >= 1
        assert t["entry_time"] == df.index[t["entry_i"]]
        assert t["entry_price"] == pytest.approx(df["open"].iloc[t["entry_i"]])
        assert t["exit_time"] == df.index[t["exit_i"]]
        assert t["exit_i"] >= t["entry_i"]
        # long-only: sizing stop below entry
        assert t["stop_price"] < t["entry_price"]
        if t["reason_exit"] == "stop":
            assert df["low"].iloc[t["exit_i"]] - 1e-9 <= t["exit_price"] <= df["open"].iloc[t["exit_i"]] + 1e-9
        elif t["reason_exit"] == "end_of_data":
            assert t["exit_i"] == len(df) - 1
            assert t["exit_price"] == pytest.approx(df["close"].iloc[-1])
        else:
            assert t["exit_i"] > t["entry_i"]
            assert t["exit_price"] == pytest.approx(df["open"].iloc[t["exit_i"]])
        by_sym.setdefault(t["symbol"], []).append(t)
    for ts in by_sym.values():
        ts.sort(key=lambda t: t["entry_i"])
        for a, b in zip(ts, ts[1:]):
            assert b["entry_i"] > a["exit_i"], "overlapping trades on one symbol"


@pytest.mark.parametrize("mod", MODULES, ids=lambda m: m.SPEC_ID)
def test_no_lookahead(mod):
    frames, params = SCENARIOS[mod]()
    base = mod.simulate(frames, params)
    e_idx = frames[next(iter(frames))][entry_tf(mod)].index
    T = e_idx[int(len(e_idx) * 0.6)]
    rng = np.random.default_rng(99)
    pert = {}
    for sym, tfs in frames.items():
        pert[sym] = {}
        for tf, df in tfs.items():
            d = df.copy()
            if tf == entry_tf(mod):
                mask = d.index >= T
            else:
                mask = (d.index + _ind.tf_delta(tf)) > T  # every bar not yet closed at T
            f = rng.uniform(0.5, 1.5, mask.sum())
            for col in ("open", "high", "low", "close"):
                d.loc[mask, col] = d.loc[mask, col] * f
            d.loc[mask, "high"] = d.loc[mask, ["open", "high", "low", "close"]].max(axis=1)
            d.loc[mask, "low"] = d.loc[mask, ["open", "high", "low", "close"]].min(axis=1)
            d.loc[mask, "volume"] = d.loc[mask, "volume"] * rng.uniform(0.1, 10, mask.sum())
            pert[sym][tf] = d
    new = mod.simulate(pert, params)

    def entries(ts):
        return sorted((t["symbol"], t["entry_time"], t["entry_price"], t["stop_price"])
                      for t in ts if t["entry_time"] < T)

    def closed(ts):
        return sorted((t["symbol"], t["entry_time"], t["exit_time"], t["exit_price"], t["reason_exit"])
                      for t in ts if t["exit_time"] < T)

    assert entries(base), "scenario should have entries before T"
    assert entries(base) == entries(new)
    assert closed(base) == closed(new)


# --------------------------------------------------------------------------- ST01
def st01_series():
    closes = [100.0] * 20 + [101, 104, 106, 108, 110, 104, 104, 104]
    return closes


def test_st01_buffer_and_sma_hand_checked():
    df = bars(st01_series(), spread=5.0)
    fr = {"BTC/USDT": {"1d": df}}
    # buffer 2%: bar 20 SMA3=100.33 -> needs >102.34 (101 no); bar 21 SMA3=101.67 -> needs >103.7 (104 yes)
    t = st01.simulate(fr, {"L": 3, "buffer": 0.02})
    assert len(t) == 1
    assert t[0]["entry_i"] == 22 and t[0]["entry_price"] == 104.0
    # bar 25: close 104 < SMA3 (108+110+104)/3 * 0.98 = 105.19 -> exit at bar 26 open
    assert t[0]["exit_i"] == 26 and t[0]["exit_price"] == 104.0 and t[0]["reason_exit"] == "ma_exit"
    a = _ind.atr(df, 14)
    assert t[0]["stop_price"] == pytest.approx(104.0 - 3 * a[21])
    # buffer 0: bar 20 close 101 > 100.33 -> entry bar 21 open (101); bar 25 104 < 107.33 -> exit bar 26
    t0 = st01.simulate(fr, {"L": 3, "buffer": 0.0})
    assert len(t0) == 1
    assert (t0[0]["entry_i"], t0[0]["entry_price"], t0[0]["exit_i"]) == (21, 101.0, 26)
    # bar 27: close 104 == SMA3 104 -> strict ">" -> no re-entry


def test_st01_trailing_stop_intrabar_and_gap():
    closes = st01_series()
    df = bars(closes, spread=5.0, lows={23: 50.0})
    a = _ind.atr(df, 14)
    t = st01.simulate({"ETH/USDT": {"1d": df}}, {"L": 3, "buffer": 0.02})[0]
    # highest close since entry before bar 23 = max(104 entry, 106) ; ATR of bar 22
    assert t["exit_i"] == 23 and t["reason_exit"] == "stop"
    assert t["exit_price"] == pytest.approx(106.0 - 3 * a[22])
    df2 = bars(closes, spread=5.0, opens={23: 60.0}, lows={23: 55.0})
    t2 = st01.simulate({"ETH/USDT": {"1d": df2}}, {"L": 3, "buffer": 0.02})[0]
    assert t2["exit_i"] == 23 and t2["exit_price"] == 60.0 and t2["reason_exit"] == "stop"


def test_st01_regime_flag():
    c = list(np.linspace(100, 300, 210)) + [100.0]
    df = bars(c)
    f = st01.btc_above_200d(df)
    assert not f.iloc[:199].any()  # SMA(200) undefined
    assert f.iloc[199] and f.iloc[209]
    assert not f.iloc[210]


# --------------------------------------------------------------------------- ST02
def st02_frames(crash_day=None, c_jump_day=None, n=300):
    t = np.arange(n)
    rates = {"A/USDT": 1.004, "B/USDT": 1.003, "C/USDT": 1.001, "D/USDT": 1.0005, "E/USDT": 0.999}
    out = {}
    btc = 100 * 1.002 ** t
    if crash_day is not None:
        btc = btc.copy()
        btc[crash_day:] = 50.0
    out["BTC/USDT"] = {"1d": bars(btc, spread=0.1, start="2023-01-01")}
    for s, r in rates.items():
        c = 100 * r ** t
        if s == "C/USDT" and c_jump_day is not None:
            c = c.copy()
            c[c_jump_day:] = c[c_jump_day - 1] * 1.01 ** (t[c_jump_day:] - c_jump_day + 1)
        out[s] = {"1d": bars(c, spread=0.1, start="2023-01-01")}
    return out


def test_st02_top_k_selection_and_sunday_fill():
    fr = st02_frames()
    trades = st02.simulate(fr, {"lookback": 30, "K": 2})
    idx = fr["BTC/USDT"]["1d"].index
    # first Saturday with SMA(200) defined (bar >= 199)
    first_sat = next(i for i in range(199, len(idx)) if idx[i].day_of_week == 5)
    assert {t["symbol"] for t in trades} == {"A/USDT", "B/USDT"}
    for t in trades:
        assert t["entry_time"] == idx[first_sat + 1] and t["entry_time"].day_of_week == 6
        assert t["reason_exit"] == "end_of_data"
        d = fr[t["symbol"]]["1d"]
        a = _ind.atr(d, 14)
        assert t["stop_price"] == pytest.approx(t["entry_price"] - 2 * a[first_sat])


def test_st02_rebalance_and_regime_off():
    fr = st02_frames(c_jump_day=230)
    trades = st02.simulate(fr, {"lookback": 30, "K": 2})
    b = [t for t in trades if t["symbol"] == "B/USDT"]
    c = [t for t in trades if t["symbol"] == "C/USDT"]
    assert len(b) == 1 and b[0]["reason_exit"] == "rebalance" and b[0]["exit_time"].day_of_week == 6
    assert len(c) == 1 and c[0]["entry_time"] == b[0]["exit_time"]
    sat = b[0]["exit_time"] - pd.Timedelta(days=1)
    cl = {s: fr[s]["1d"]["close"] for s in ("B/USDT", "C/USDT")}
    lb = pd.Timedelta(days=30)
    ret = {s: cl[s][sat] / cl[s][sat - lb] - 1 for s in cl}
    assert ret["C/USDT"] > ret["B/USDT"]
    prev_sat = sat - pd.Timedelta(days=7)
    ret_prev = {s: cl[s][prev_sat] / cl[s][prev_sat - lb] - 1 for s in cl}
    assert ret_prev["C/USDT"] <= ret_prev["B/USDT"]

    fr2 = st02_frames(crash_day=250)
    tr2 = st02.simulate(fr2, {"lookback": 30, "K": 2})
    idx = fr2["BTC/USDT"]["1d"].index
    sat_after = next(i for i in range(250, len(idx)) if idx[i].day_of_week == 5)
    assert len(tr2) == 2
    for t in tr2:
        assert t["reason_exit"] == "regime_off" and t["exit_time"] == idx[sat_after + 1]


# --------------------------------------------------------------------------- ST03
def st03_frames(extra=None):
    rise = [100 + 0.1 * k for k in range(480)]
    closes = rise + [rise[-1] - 1.0] + [rise[-1] - 1.0] * 60
    df = bars(closes, spread=0.05, freq="1h", start="2024-01-01", **(extra or {}))
    return {"X/USDT": {"1h": df, "4h": resample(df, "4h")}}, df


def test_st03_time_exit():
    fr, df = st03_frames()
    trades = st03.simulate(fr, {"T": 15})
    t = trades[0]
    assert t["entry_i"] == 481 and t["entry_price"] == pytest.approx(df["close"].iloc[480])
    assert t["reason_exit"] == "time"
    assert t["exit_i"] == 481 + 24 and t["exit_time"] - t["entry_time"] == pd.Timedelta(hours=24)
    # RSI(2) stays below T on the flat tail -> next signal at bar 505 close, entry 506
    assert trades[1]["entry_i"] == 506
    # T=5: RSI after the drop is ~9.1 -> no entry
    assert st03.simulate(fr, {"T": 5}) == []


def test_st03_stop_exact_and_gap():
    fr, df = st03_frames(extra={"lows": {483: 50.0}})
    a = _ind.atr(df, 14)
    t = st03.simulate(fr, {"T": 15})[0]
    assert t["reason_exit"] == "stop" and t["exit_i"] == 483
    assert t["exit_price"] == pytest.approx(t["entry_price"] - 2 * a[480]) == pytest.approx(t["stop_price"])
    fr2, _ = st03_frames(extra={"opens": {483: 100.0}, "lows": {483: 99.0}})
    t2 = st03.simulate(fr2, {"T": 15})[0]
    assert t2["reason_exit"] == "stop" and t2["exit_price"] == 100.0


def test_st03_trend_filter_uses_closed_4h_bar():
    idx1 = pd.date_range("2024-01-01", periods=8, freq="1h", tz="UTC")
    idx4 = pd.date_range("2024-01-01", periods=2, freq="4h", tz="UTC")
    al = _ind.align_htf(np.array([1.0, 2.0]), idx4, "4h", idx1, "1h")
    # 1h bars 00..02 close before the first 4h bar closes (04:00); bar 03 closes at 04:00
    assert np.isnan(al[:3]).all() and al[3] == 1.0 and (al[4:7] == 1.0).all() and al[7] == 2.0


# --------------------------------------------------------------------------- ST04
def test_st04_squeeze_excludes_signal_bar():
    rng = np.random.default_rng(5)
    bw = rng.uniform(0.05, 0.2, 200)
    bw[150] = 0.01  # bar before signal bar 151 is the tightest
    f = st04.squeeze_flags(bw, 10)
    assert f[151]
    for v in (0.0, 10.0):  # the signal bar's own bandwidth never matters
        bw2 = bw.copy()
        bw2[151] = v
        assert st04.squeeze_flags(bw2, 10)[151] == f[151]
    bw3 = bw.copy()
    bw3[150] = 10.0
    assert not st04.squeeze_flags(bw3, 10)[151]
    # window = previous 120 bars: bar 151 uses bw[31..150]
    bw4 = bw.copy()
    bw4[30] = -1.0
    assert st04.squeeze_flags(bw4, 10)[151] == f[151]


def test_st04_volume_average_excludes_signal_bar():
    v = np.full(30, 100.0)
    v[25] = 150.0  # exactly 1.5 x the previous 20-bar mean; including bar 25 would fail
    f = st04.volume_flags(v)
    assert f[25] and not f[24]
    assert not f[:20].any()  # fewer than 20 previous bars


def test_st04_initial_stop_rule():
    assert st04.initial_stop(100, 97, 2) == 97  # middle band closer than 2 ATR, >= 1 ATR
    assert st04.initial_stop(100, 99.5, 2) == 98  # middle band closer than 1 ATR -> 1 ATR
    assert st04.initial_stop(100, 90, 2) == 96  # 2 ATR closer than the middle band
    assert st04.initial_stop(100, 101, 2) == 98  # middle band above entry -> 1 ATR


def test_st04_breakout_trade():
    closes = [100.0 if k % 2 == 0 else 110.0 for k in range(100)]
    closes += [100.0 + (0.1 if k % 2 else -0.1) for k in range(40)]
    closes += [106.0] + [106.5] * 10
    vol = np.full(len(closes), 100.0)
    vol[140] = 1000.0
    df = bars(closes, spread=0.05, freq="4h", vol=vol)
    trades = st04.simulate({"X/USDT": {"4h": df}}, {"P": 10})
    assert len(trades) == 1
    t = trades[0]
    assert t["entry_i"] == 141 and t["entry_price"] == 106.0
    mid, up, _, bw = _ind.bollinger(df["close"], 20, 2)
    a = _ind.atr(df, 14)
    assert df["close"].iloc[140] > up[140]
    assert t["stop_price"] == pytest.approx(st04.initial_stop(106.0, mid[140], a[140]))
    # no signal without the volume spike
    df2 = df.copy()
    df2["volume"] = 100.0
    assert st04.simulate({"X/USDT": {"4h": df2}}, {"P": 10}) == []


# --------------------------------------------------------------------------- ST05
def test_st05_supertrend_flip_hand_checked():
    closes = [10.0] * 5 + [13.0, 9.0]
    df = bars(closes, spread=1.0, freq="4h")
    df.loc[df.index[5], ["high", "low"]] = [13.5, 12.5]
    df.loc[df.index[6], ["open", "high", "low"]] = [9.0, 9.5, 8.5]
    df.loc[df.index[:5], ["high", "low"]] = [11.0, 9.0]
    line, d = _ind.supertrend(df, 2, 1.0)
    assert list(d[1:5]) == [-1, -1, -1, -1]
    assert d[5] == 1 and line[5] == pytest.approx(10.25)
    assert d[6] == -1
    up, down = st05.flips(d)
    assert up[5] and not up[4] and down[6]


def test_st05_trades_follow_flips():
    frames, params = scen_st05()
    trades = st05.simulate(frames, params)
    assert trades
    for t in trades:
        df = frames[t["symbol"]]["4h"]
        _, d = _ind.supertrend(df, params["period"], params["multiplier"])
        s = t["entry_i"] - 1
        assert d[s] == 1 and d[s - 1] == -1
        if t["reason_exit"] == "supertrend_flip":
            e = t["exit_i"] - 1
            assert d[e] == -1 and d[e - 1] == 1
            assert (d[t["entry_i"]:e] == 1).all()
        # daily filter at the signal bar: last closed daily close > EMA50
        dd = frames[t["symbol"]]["1d"]
        sig_close_time = df.index[s] + pd.Timedelta(hours=4)
        closed = dd[dd.index + pd.Timedelta(days=1) <= sig_close_time]
        e50 = _ind.ema(dd["close"], 50)
        assert closed["close"].iloc[-1] > e50.loc[closed.index[-1]]
        a = _ind.atr(df, 14)
        line, _ = _ind.supertrend(df, params["period"], params["multiplier"])
        dist = max(2 * a[s], t["entry_price"] - line[s])
        assert t["stop_price"] == pytest.approx(t["entry_price"] - dist)
