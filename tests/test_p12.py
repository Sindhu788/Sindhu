import numpy as np, pandas as pd, pytest
from research.p12 import engine as E, strategies as S


def mk(n=500, seed=1, coins=("BTC", "ETH", "AAA", "BBB", "CCC", "DDD")):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n)
    cl = {c: 100 * np.exp(np.cumsum(rng.normal(0.001, 0.03, n))) for c in coins}
    P = {"close": pd.DataFrame(cl, index=idx)}
    P["open"] = P["close"].shift(1).fillna(P["close"].iloc[0])
    P["high"] = P["close"] * 1.01; P["low"] = P["close"] * 0.99
    P["quote_volume"] = pd.DataFrame({c: rng.uniform(1e6, 1e7, n) * (i + 1) for i, c in enumerate(coins)}, index=idx)
    return P


def test_cost_arithmetic_and_next_open():
    idx = pd.date_range("2020-01-01", periods=6)
    op = pd.DataFrame({"BTC": [100, 100, 110, 110, 110, 110.0]}, index=idx)
    T = pd.DataFrame({"BTC": [1.0, 1, 1, 1, 1, 1]}, index=idx)
    reb = pd.Series([True, False, False, False, False, False], index=idx)
    r = E.simulate(op, T, reb, idx[0], idx[5], cost_side=0.0015)
    # decided at close of day0 -> fills at open day1 (100) -> earns open2/open1 = +10% less one entry cost
    assert r["ret"].iloc[0] == 0.0 and r["cost"].iloc[0] == 0
    assert r["ret"].iloc[1] == pytest.approx((1 - 0.0015) * 1.10 - 1)
    assert r["turnover"].sum() == pytest.approx(1.0)


def test_rebalance_cost_on_turnover():
    idx = pd.date_range("2020-01-01", periods=5)
    op = pd.DataFrame({"A": [100.0] * 5, "B": [100.0] * 5}, index=idx)
    T = pd.DataFrame({"A": [1.0, 0, 0, 0, 0], "B": [0.0, 1, 1, 1, 1]}, index=idx)
    reb = pd.Series([True, True, False, False, False], index=idx)
    r = E.simulate(op, T, reb, idx[0], idx[4], cost_side=0.001)
    assert r["turnover"].sum() == pytest.approx(3.0)   # in 1, then out 1 + in 1
    assert r["equity"].iloc[-1] == pytest.approx((1 - 0.001) * (1 - 0.002))


@pytest.mark.parametrize("fn", [lambda P: S.s_a(P, 60), lambda P: S.s_b(P, 3), lambda P: S.s_c(P, 35)])
def test_no_lookahead_truncation_invariance(fn):
    P = mk(); cut = 380
    T_full, _ = fn(P)
    Pt = {k: v.iloc[:cut + 1] for k, v in P.items()}
    T_cut, _ = fn(Pt)
    a = T_full.iloc[: cut + 1].fillna(0).to_numpy(); b = T_cut.fillna(0).to_numpy()
    assert np.allclose(a, b)


def test_lookahead_trap_detects_cheating():
    """a signal using tomorrow's return would differ between full and truncated data -> the invariance check must catch it"""
    P = mk(); c = P["close"]["BTC"]
    cheat = (c.shift(-1) > c).astype(float)
    assert not np.allclose(cheat.iloc[:381].fillna(0).to_numpy(), (c.iloc[:381].shift(-1) > c.iloc[:381]).astype(float).to_numpy())


def test_btc_filter_cash_in_crash():
    P = mk(400)
    P["close"]["BTC"] = np.r_[np.linspace(100, 200, 250), np.linspace(200, 50, 150)]
    T, _ = S.s_b(P, 3)
    assert T.iloc[-1].sum() == 0.0 and T.iloc[-50:].sum().sum() == 0.0


def test_universe_asof_requires_history():
    P = mk(300)
    P["quote_volume"].iloc[:150, P["quote_volume"].columns.get_loc("DDD")] = np.nan   # listed on day 150
    m = S.universe_mask(P, top=3, win=90)
    assert not m["DDD"].iloc[:150 + 89].any()
    assert m["BTC"].iloc[:150].all()


def test_funding_accrual_and_cost():
    idx = pd.date_range("2020-01-01", periods=40)
    F = pd.DataFrame({"BTC": 0.0003, "ETH": 0.0003}, index=idx)
    P = {"close": pd.DataFrame({"BTC": 1.0, "ETH": 1.0}, index=idx)}
    r = S.carry(P, F, thr=0.0)
    steady = r["ret"].iloc[-1]
    assert steady == pytest.approx(0.5 * 0.0003, rel=1e-9)     # 2 slots x 1/2 x 0.5 x 0.0003
    assert r["cost"].sum() == pytest.approx(0.0015)               # entry of full capital once


def test_bootstrap_deterministic_and_zero_for_identical():
    x = np.random.default_rng(0).normal(0.001, 0.02, 400)
    lo, hi = E.block_bootstrap(x, x, E.sharpe_diff)
    assert lo == 0 and hi == 0
    assert E.block_bootstrap(x, x * 0.5, E.sharpe_diff) == E.block_bootstrap(x, x * 0.5, E.sharpe_diff)


def test_metrics_maxdd():
    r = pd.Series([0.1, -0.5, 0.0] * 20, index=pd.date_range("2020-01-01", periods=60))
    assert E.metrics(r)["maxdd"] < -0.5
