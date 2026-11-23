"""NX runner logic on synthetic data (no real market data is read). Requires pandas/numpy."""
import numpy as np
import pandas as pd
import pytest

pytest.importorskip("pandas")
from research.nx import run_nx as R  # noqa: E402


def _panel(n=600, seed=1, drift=0.0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n, freq="D")
    cols = ["BTC", "ETH", "AAA", "BBB"]
    ret = rng.normal(drift, 0.03, (n, len(cols)))
    close = pd.DataFrame(100 * np.cumprod(1 + ret, axis=0), index=idx, columns=cols)
    opn = close.shift(1).fillna(close.iloc[0])
    P = {"open": opn, "close": close, "high": close * 1.01, "low": close * 0.99, "quote_volume": pd.DataFrame(5e7, index=idx, columns=cols)}
    return P


def test_donchian_enters_on_breakout_and_exits_at_midpoint():
    idx = pd.date_range("2020-01-01", periods=12, freq="D")
    C = pd.DataFrame({"X": [10, 10, 10, 10, 11, 12, 13, 12, 11.5, 9, 9, 9]}, index=idx, dtype=float)
    pos = R.donchian_pos(C, 3)["X"].to_list()
    assert pos[4] == 1.0 and pos[5] == 1.0 and pos[6] == 1.0      # breakout on day 4, held while above the midpoint
    assert pos[9] == 0.0                                           # 9 is below the midpoint (high 12.0..low 9 -> 10.5)
    assert pos[:4] == [0.0] * 4


def test_no_lookahead_donchian_prefix_invariance():
    P = _panel()
    full = R.donchian_pos(P["close"], 20)
    part = R.donchian_pos(P["close"].iloc[:300], 20)
    assert part.equals(full.iloc[:300])                            # the first 300 days do not change when later data is added


def test_p1_exposure_capped_and_zero_outside_universe():
    P = _panel()
    mask = R.eligible(P)
    T = R.p1_targets(P, mask)
    assert (T.sum(axis=1) <= 1.0 + 1e-9).all() and (T >= 0).all().all()
    none = R.p1_targets(P, mask & False)
    assert float(none.sum().sum()) == 0.0


def test_buffer_and_costs_reduce_return():
    P = _panel(drift=0.001)
    mask = R.eligible(P)
    T, reb, band = R.build(P, None, mask)["P1"]
    d1 = R.run(P, T, reb, band, ("2020-06-01", "2021-08-01"))
    d2 = R.run(P, T, reb, band, ("2020-06-01", "2021-08-01"), R.COST2)
    assert d2["ret"].add(1).prod() <= d1["ret"].add(1).prod()
    assert d1["exposure"].max() <= 1.0 + 1e-9


def test_trips_gross_return():
    idx = pd.date_range("2020-01-01", periods=10, freq="D")
    O = pd.DataFrame({"X": [1, 1, 1, 2, 2, 2, 2, 3, 3, 3]}, index=idx, dtype=float)
    T = pd.DataFrame({"X": [0, 0, 1, 1, 1, 0, 0, 0, 0, 0]}, index=idx, dtype=float)   # decide at close of day2..4
    g = R.trips(T, O, ("2020-01-01", "2020-01-10"))
    assert len(g) == 1 and abs(g[0] - (O["X"].iloc[6] / O["X"].iloc[3] - 1)) < 1e-12


def test_random_timing_is_deterministic():
    P = _panel(n=400)
    mask = R.eligible(P)
    T, reb, band = R.build(P, None, mask)["P3"]
    a = R.random_timing(P, T, reb, band, ("2020-06-01", "2021-01-31"), 0.0, 0.0, n=5)
    b = R.random_timing(P, T, reb, band, ("2020-06-01", "2021-01-31"), 0.0, 0.0, n=5)
    assert a == b


def test_prereg_hash_guard_matches_recorded():
    import os
    rec = open(R.SHAFILE, encoding="utf-8").read().split()[0]
    assert rec == R._norm_sha(R.PREREG)
    assert os.path.exists(R.PREREG)


def test_random_timing_parallel_equals_serial():
    from concurrent.futures import ProcessPoolExecutor
    P = _panel(n=400)
    mask = R.eligible(P)
    T, reb, band = R.build(P, None, mask)["P3"]
    serial = R.random_timing(P, T, reb, band, ("2020-06-01", "2021-01-31"), 0.0, 0.0, n=4)
    with ProcessPoolExecutor(max_workers=2) as ex:
        par = ex.submit(R.random_timing, P, T, reb, band, ("2020-06-01", "2021-01-31"), 0.0, 0.0, 4).result()
    assert par == serial

