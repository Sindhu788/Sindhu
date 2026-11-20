"""Grand plan R8/R9: S43 / S44 rule mechanics on SYNTHETIC data (no real data, so the one pre-registered run stays untouched)."""
import numpy as np
import pandas as pd
import pytest

pytest.importorskip("pandas")
from research import execution as X  # noqa: E402
from research.grand import s43_s44 as G  # noqa: E402


def _panel(n=500, coins=("BTC", "ETH", "AAA", "BBB", "CCC"), seed=0, drift=None):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n, freq="D")
    close = {}
    for k, c in enumerate(coins):
        mu = (drift or {}).get(c, 0.001 * (k + 1))
        close[c] = 100 * np.exp(np.cumsum(rng.normal(mu, 0.02, n)))
    close = pd.DataFrame(close, index=idx)
    op = close.shift(1).fillna(close.iloc[0])
    qv = pd.DataFrame(1e9, index=idx, columns=close.columns)
    return {"open": op, "high": close * 1.01, "low": close * 0.99, "close": close, "quote_volume": qv}


def test_s43_no_lookahead_and_monthly_and_filter():
    P = _panel()
    T, reb = G.s43_targets(P, lookback=60, top_n=2)
    assert (T.sum(axis=1) <= 1 + 1e-9).all() and (T >= 0).all().all()
    # changing the future must not change past targets
    P2 = {k: v.copy() for k, v in P.items()}
    P2["close"].iloc[400:] *= 0.3
    T2, _ = G.s43_targets(P2, lookback=60, top_n=2)
    pd.testing.assert_frame_equal(T.iloc[:400], T2.iloc[:400])
    # at most 2 coins held at any time; picks only change at month ends unless the filter flips
    assert (T.gt(0).sum(axis=1) <= 2).all()
    # BTC below its 200-day average -> all cash
    P3 = _panel(drift={"BTC": -0.004})
    T3, _ = G.s43_targets(P3, lookback=60, top_n=2)
    b = P3["close"]["BTC"]
    off = b < b.rolling(200).mean()
    assert (T3[off].sum(axis=1) == 0).all()


def test_s44_entry_exit_rules():
    P = _panel(n=400, drift={"BTC": 0.002, "ETH": 0.002})
    T, reb = G.s44_targets(P)
    assert set(T.columns) == {"BTC", "ETH"} and (T <= 0.5 + 1e-12).all().all()
    c = P["close"]["BTC"]
    held = (T["BTC"] > 0).astype(int)
    runs = held.groupby((held != held.shift()).cumsum()).sum()
    assert runs.max() <= 10                                  # time stop
    first = T.index[(T["BTC"] > 0) & (T["BTC"].shift(1).fillna(0) == 0)]
    for d in first:
        assert c.loc[d] > c.rolling(200).mean().loc[d]         # only in the uptrend
        assert G._rsi(c, 2).loc[d] < 10


def test_simulate_costs_floor_trades_and_gross():
    P = _panel(n=300)
    idx = P["open"].index
    T = pd.DataFrame(0.0, index=idx, columns=["BTC"])
    T.iloc[100:200] = 1.0
    reb = T["BTC"].diff().abs() > 0
    df = G.simulate(P, T, reb, str(idx[50].date()), str(idx[280].date()))
    assert df.attrs["trades"] == 1
    paid = df["cost"][df["cost"] > 0]
    assert len(paid) == 2 and (paid >= X.FLOOR - 1e-12).all()
    assert (1 + df["gross_ret"]).prod() > (1 + df["ret"]).prod()


def test_frozen_matches_prereg():
    assert G.FROZEN["GP-S43"]["lookback"] == 90 and G.FROZEN["GP-S43"]["top_n"] == 3
    assert G.FROZEN["GP-S44"]["rsi_entry"] == 10 and G.FROZEN["GP-S44"]["max_hold"] == 10
    assert len(G.GRID["GP-S43"]) == 9 and len(G.GRID["GP-S44"]) == 9
    assert {"lookback": 90, "top_n": 3} in G.GRID["GP-S43"] and {"rsi_entry": 10, "sma_trend": 200} in G.GRID["GP-S44"]
    assert G.N_TRIALS == 44 and G.WIN == ("2019-08-01", "2026-10-31")
