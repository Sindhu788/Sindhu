"""Tests for backtest_engine.benchmarks_v3 (Master Plan V3, V1 Benchmarks)."""

import time

import numpy as np
import pandas as pd
import pytest

from backtest_engine import benchmarks_v3 as bm

C = bm.DEFAULT_FEE_PCT + bm.DEFAULT_SLIPPAGE_PCT


def _walk(n, seed, drift=0.0, vol=0.01, start=100.0):
    rng = np.random.default_rng(seed)
    rets = rng.normal(drift, vol, n)
    close = start * np.exp(np.cumsum(rets))
    idx = pd.date_range("2024-01-01", periods=n, freq="h")
    return pd.DataFrame({"open": close, "high": close, "low": close, "close": close}, index=idx)


def _trades_from(df, symbol, pairs):
    close = df["close"].to_numpy()
    return [{"symbol": symbol, "entry_i": int(e), "exit_i": int(x),
             "entry_price": float(close[e]), "exit_price": float(close[x])}
            for e, x in pairs]


def _random_strategy(ohlc, n_per_symbol, seed, hold_range=(3, 15)):
    """Random non-overlapping trades (a strategy with no edge)."""
    rng = np.random.default_rng(seed)
    trades = []
    for sym, df in ohlc.items():
        n = len(df)
        pairs = []
        slots = n // n_per_symbol
        for k in range(n_per_symbol):
            h = int(rng.integers(*hold_range))
            lo = k * slots
            e = int(rng.integers(lo, lo + slots - h - 1))
            pairs.append((e, e + h))
        trades += _trades_from(df, sym, pairs)
    return trades


def _perfect_foresight(ohlc, n_per_symbol, hold=5):
    """Best non-overlapping fixed-hold trades, picked with hindsight."""
    trades = []
    for sym, df in ohlc.items():
        close = df["close"].to_numpy()
        n = len(close)
        gains = close[hold:] / close[:-hold]
        order = np.argsort(-gains)
        used = np.zeros(n, dtype=bool)
        pairs = []
        for e in order:
            if used[e:e + hold + 1].any():
                continue
            used[e:e + hold + 1] = True
            pairs.append((int(e), int(e + hold)))
            if len(pairs) == n_per_symbol:
                break
        trades += _trades_from(df, sym, sorted(pairs))
    return trades


@pytest.fixture(scope="module")
def universe():
    return {"AAA": _walk(3000, 1), "BBB": _walk(3000, 2), "CCC": _walk(3000, 3)}


# ---------------------------------------------------------------- costs
@pytest.mark.parametrize("kwargs", [{"fee_pct": 0.0005}, {"slippage_pct": 0.0001},
                                    {"fee_pct": 0.0, "slippage_pct": 0.0}])
def test_costs_below_minimum_raise(kwargs, universe):
    closes = {s: d["close"] for s, d in universe.items()}
    trades = _trades_from(universe["AAA"], "AAA", [(0, 5)])
    with pytest.raises(ValueError):
        bm.validate_costs(**kwargs)
    with pytest.raises(ValueError):
        bm.buy_and_hold(closes, **kwargs)
    with pytest.raises(ValueError):
        bm.trade_stats(trades, **kwargs)
    with pytest.raises(ValueError):
        bm.random_entry_benchmark(trades, universe, n_runs=10, **kwargs)
    with pytest.raises(ValueError):
        bm.compare(trades, universe, **kwargs)


def test_higher_costs_allowed():
    assert bm.validate_costs(0.002, 0.001) == pytest.approx(0.003)


# ---------------------------------------------------------------- buy and hold
def test_buy_and_hold_hand_calculation():
    idx = pd.date_range("2024-01-01", periods=3, freq="D")
    closes = {"A": pd.Series([100.0, 50.0, 120.0], index=idx),
              "B": pd.Series([50.0, 50.0, 40.0], index=idx)}
    res = bm.buy_and_hold(closes)
    units_a = 0.5 / (100 * (1 + C))
    units_b = 0.5 / (50 * (1 + C))
    expected = [(units_a * pa + units_b * pb) * (1 - C) for pa, pb in
                [(100, 50), (50, 50), (120, 40)]]
    np.testing.assert_allclose(res["equity"].to_numpy(), expected)
    assert res["total_return"] == pytest.approx((0.5 * 1.2 + 0.5 * 0.8) * (1 - C) / (1 + C) - 1)
    assert res["max_drawdown"] == pytest.approx(1 - expected[1] / 1.0)


def test_buy_and_hold_period_slicing_and_rebalance_costs():
    idx = pd.date_range("2024-01-01", periods=120, freq="D")
    a = pd.Series(np.linspace(100, 200, 120), index=idx)
    b = pd.Series(np.linspace(100, 50, 120), index=idx)
    closes = {"A": a, "B": b}
    sliced = bm.buy_and_hold(closes, start="2024-02-01", end="2024-03-01")
    assert sliced["equity"].index[0] == pd.Timestamp("2024-02-01")
    assert sliced["equity"].index[-1] == pd.Timestamp("2024-03-01")
    hold = bm.buy_and_hold(closes)
    monthly = bm.buy_and_hold(closes, rebalance="M")
    assert monthly["n_rebalances"] == 3
    assert monthly["rebalance_cost"] > 0
    assert hold["n_rebalances"] == 0
    # Flat prices: rebalancing only costs money relative to holding.
    flat = {"A": pd.Series(100.0, index=idx), "B": pd.Series(100.0, index=idx)}
    assert bm.buy_and_hold(flat, rebalance="W")["total_return"] == pytest.approx(
        bm.buy_and_hold(flat)["total_return"])


# ---------------------------------------------------------------- trade stats
def test_trade_stats_hand_checked():
    trades = [
        {"symbol": "A", "entry_i": 0, "exit_i": 2, "entry_price": 100.0, "exit_price": 110.0},
        {"symbol": "A", "entry_i": 3, "exit_i": 4, "entry_price": 100.0, "exit_price": 95.0},
        {"symbol": "B", "entry_i": 0, "exit_i": 1, "entry_price": 10.0, "exit_price": 12.0},
    ]
    r = [110 * (1 - C) / (100 * (1 + C)) - 1, 95 * (1 - C) / (100 * (1 + C)) - 1,
         12 * (1 - C) / (10 * (1 + C)) - 1]
    s = bm.trade_stats(trades)
    assert s["n"] == 3
    assert s["total_return"] == pytest.approx(sum(r))
    assert s["compounded_return"] == pytest.approx(np.prod([1 + x for x in r]) - 1)
    assert s["profit_factor"] == pytest.approx((r[0] + r[2]) / -r[1])
    assert s["win_rate"] == pytest.approx(2 / 3)
    # DataFrame input gives the same answer.
    s_df = bm.trade_stats(pd.DataFrame(trades))
    assert s_df["profit_factor"] == pytest.approx(s["profit_factor"])


def test_trade_stats_edge_cases():
    win = [{"symbol": "A", "entry_i": 0, "exit_i": 1, "entry_price": 1.0, "exit_price": 2.0}]
    assert bm.trade_stats(win)["profit_factor"] == float("inf")
    # Flat price is a loss after costs.
    flat = [{"symbol": "A", "entry_i": 0, "exit_i": 1, "entry_price": 1.0, "exit_price": 1.0}]
    s = bm.trade_stats(flat)
    assert s["profit_factor"] == 0.0 and s["win_rate"] == 0.0
    assert bm.trade_stats([])["n"] == 0


# ---------------------------------------------------------------- random entry
def test_perfect_foresight_beats_95th_percentile(universe):
    trades = _perfect_foresight(universe, 40)
    res = bm.random_entry_benchmark(trades, universe, n_runs=1000, seed=7)
    assert res["percentile_pf"] > 95
    assert res["percentile_return"] > 95
    assert res["inside_central_90"] is False


def test_random_trades_land_inside_central_90(universe):
    inside = 0
    for seed in range(10):
        trades = _random_strategy(universe, 40, seed=100 + seed)
        res = bm.random_entry_benchmark(trades, universe, n_runs=500, seed=7)
        inside += res["inside_central_90"]
    assert inside >= 7


def test_random_runs_preserve_counts_and_holding_times(universe):
    trades = _random_strategy(universe, 30, seed=5)
    res = bm.random_entry_benchmark(trades, universe, n_runs=200, seed=3, return_runs=True)
    df = pd.DataFrame(trades)
    for sym, sub in df.groupby("symbol"):
        holds = sorted((sub["exit_i"] - sub["entry_i"]).tolist())
        runs = res["runs"][sym]
        entries, exits = runs["entries"], runs["exits"]
        assert entries.shape == (200, len(sub))
        n = len(universe[sym])
        for r in range(entries.shape[0]):
            assert sorted((exits[r] - entries[r]).tolist()) == holds
            order = np.argsort(entries[r])
            e, x = entries[r][order], exits[r][order]
            assert e.min() >= 0 and x.max() <= n - 1
            assert np.all(e[1:] > x[:-1])  # no overlap, no shared bar
        assert res["trades_per_symbol"][sym] == len(sub)


def test_random_entries_respect_period(universe):
    trades = _random_strategy({"AAA": universe["AAA"]}, 10, seed=1)
    df = universe["AAA"]
    start, end = df.index[1000], df.index[1999]
    res = bm.random_entry_benchmark(trades, universe, n_runs=100, seed=1,
                                    start=start, end=end, return_runs=True)
    runs = res["runs"]["AAA"]
    assert runs["entries"].min() >= 1000 and runs["exits"].max() <= 1999


def test_exit_rule_is_used_and_clipped(universe):
    trades = _random_strategy({"AAA": universe["AAA"]}, 20, seed=2)
    calls = []

    def rule(df, entry_i):
        calls.append(entry_i)
        return entry_i + 1000  # beyond the hold -> clipped to the time stop

    res = bm.random_entry_benchmark(trades, universe, n_runs=20, seed=2,
                                    exit_rule=rule, return_runs=True)
    assert len(calls) == 20 * 20
    base = bm.random_entry_benchmark(trades, universe, n_runs=20, seed=2, return_runs=True)
    np.testing.assert_array_equal(res["runs"]["AAA"]["exits"], base["runs"]["AAA"]["exits"])

    res_one = bm.random_entry_benchmark(trades, universe, n_runs=20, seed=2,
                                        exit_rule=lambda df, e: e + 1, return_runs=True)
    r = res_one["runs"]["AAA"]
    assert np.all(r["exits"] - r["entries"] == 1)


def test_determinism_same_seed(universe):
    trades = _random_strategy(universe, 20, seed=9)
    a = bm.random_entry_benchmark(trades, universe, n_runs=300, seed=11, return_runs=True)
    b = bm.random_entry_benchmark(trades, universe, n_runs=300, seed=11, return_runs=True)
    c = bm.random_entry_benchmark(trades, universe, n_runs=300, seed=12, return_runs=True)
    np.testing.assert_array_equal(a["return_values"], b["return_values"])
    assert a["percentile_pf"] == b["percentile_pf"]
    assert a["percentile_return"] == b["percentile_return"]
    assert not np.array_equal(a["return_values"], c["return_values"])


def test_trades_that_cannot_fit_raise():
    df = _walk(20, 0)
    trades = _trades_from(df, "X", [(0, 9), (10, 19)])
    with pytest.raises(ValueError):
        bm.random_entry_benchmark(trades, {"X": df}, n_runs=5,
                                  start=df.index[0], end=df.index[10])


def test_speed_1000_runs_300_trades(universe):
    trades = _random_strategy(universe, 100, seed=4)
    assert len(trades) == 300
    t0 = time.perf_counter()
    bm.random_entry_benchmark(trades, universe, n_runs=1000, seed=7)
    assert time.perf_counter() - t0 < 5.0


# ---------------------------------------------------------------- compare
def test_compare_insufficient_data(universe):
    trades = _random_strategy(universe, 30, seed=1)  # 90 trades
    res = bm.compare(trades, universe, n_runs=100)
    assert res["verdict"] == bm.VERDICT_INSUFFICIENT_DATA
    assert res["strategy"]["n"] == 90
    assert "total_return" in res["buy_and_hold"]


def test_compare_beats_both(universe):
    trades = _perfect_foresight(universe, 40)
    res = bm.compare(trades, universe, n_runs=500)
    assert res["strategy"]["n"] == 120
    assert res["verdict"] == bm.VERDICT_BEATS_BOTH
    assert res["beats_buy_and_hold"] and res["beats_random"]
    assert len(res["table"]) == 3


def test_compare_no_edge_vs_random():
    # Downtrend: B&H loses, short random trades lose less (beat B&H) but have
    # no edge versus random entries.
    ohlc = {"AAA": _walk(3000, 21, drift=-0.0003), "BBB": _walk(3000, 22, drift=-0.0003)}
    bh = bm.buy_and_hold({s: d["close"] for s, d in ohlc.items()})
    for seed in range(20):
        trades = _random_strategy(ohlc, 60, seed=200 + seed, hold_range=(1, 3))
        res = bm.compare(trades, ohlc, n_runs=300)
        if res["beats_buy_and_hold"] and not res["beats_random"]:
            assert res["verdict"] == bm.VERDICT_NO_EDGE_VS_RANDOM
            assert bh["total_return"] < 0
            return
    pytest.fail("no random strategy produced the NO EDGE VS RANDOM case")


def test_compare_fails_buy_and_hold():
    ohlc = {"AAA": _walk(3000, 31, drift=0.002), "BBB": _walk(3000, 32, drift=0.002)}
    trades = _random_strategy(ohlc, 60, seed=3, hold_range=(1, 3))
    res = bm.compare(trades, ohlc, n_runs=200)
    assert res["verdict"] == bm.VERDICT_FAILS_BUY_AND_HOLD
    assert res["beats_buy_and_hold"] is False
