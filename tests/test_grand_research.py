"""Grand plan R1-R4: ledger, DSR / PBO, purged CV, execution model."""
import math

import numpy as np
import pytest

from research import cv, execution as X, ledger as L, overfit as O


# ------------------------------------------------------------------ R2 DSR: published worked example (Bailey & Lopez de Prado 2014, sec. 6)
def test_dsr_matches_paper_example():
    # 100 trials, best annualised SR 2.5 over 5 years of daily data (T=1250), skew -3, kurtosis 10, V[SR] = 0.5 annualised
    v = 0.5 / 250
    sr0 = O.expected_max_sharpe(100, v)
    assert sr0 == pytest.approx(0.1132, abs=5e-4)
    d = O.dsr(2.5 / math.sqrt(250), 1250, -3.0, 10.0, 100, v)
    assert d == pytest.approx(0.9004, abs=2e-3)


def test_psr_basics():
    assert O.psr(0.0, 0.0, 100) == pytest.approx(0.5)
    assert O.psr(0.2, 0.0, 1000) > 0.99
    assert math.isnan(O.psr(0.1, 0.0, 1))
    # more trials -> higher bar -> lower DSR
    assert O.dsr(0.1, 1000, 0, 3, 10, 0.001) > O.dsr(0.1, 1000, 0, 3, 1000, 0.001)


def test_moments_normal():
    r = np.random.default_rng(1).normal(0.001, 0.01, 200_000)
    sr, n, sk, ku = O.moments(r)
    assert n == 200_000 and sr == pytest.approx(0.1, abs=0.01) and abs(sk) < 0.05 and ku == pytest.approx(3.0, abs=0.05)


# ------------------------------------------------------------------ R2 PBO: reference properties of CSCV (Bailey et al. 2015)
def test_pbo_noise_is_about_half():
    # one noise matrix gives a noisy PBO (the combinations share rows); the AVERAGE over independent matrices is ~0.5
    vals = []
    for s in range(12):
        out = O.pbo_cscv(np.random.default_rng(s).normal(0, 0.01, (1000, 50)), n_splits=10)
        vals.append(out["pbo"])
    assert out["n_combinations"] == math.comb(10, 5)
    assert 0.4 <= float(np.mean(vals)) <= 0.6


def test_pbo_real_skill_is_low():
    rng = np.random.default_rng(4)
    m = rng.normal(0, 0.01, (1000, 30))
    m[:, 7] += 0.004                       # one trial with a large genuine edge in every block
    assert O.pbo_cscv(m, n_splits=10)["pbo"] < 0.05


def test_pbo_hand_example():
    # 4 rows, 2 trials, S=2: IS = row block 0 or block 1. Trial 0 is best IS in block 0 but worst OOS -> logit < 0; and vice versa.
    m = np.array([[0.02, 0.0], [0.03, 0.01], [-0.01, 0.01], [-0.02, 0.02]])
    out = O.pbo_cscv(m, n_splits=2, metric=lambda x: x.mean(axis=0))
    assert out["n_combinations"] == 2 and out["pbo"] == 1.0


def test_pbo_bad_input():
    with pytest.raises(ValueError):
        O.pbo_cscv(np.zeros((10, 1)))
    with pytest.raises(ValueError):
        O.pbo_cscv(np.zeros((10, 3)), n_splits=3)


# ------------------------------------------------------------------ R3
def test_walk_forward_no_overlap_no_lookahead():
    sp = cv.walk_forward_splits(100, 30, 10)
    assert len(sp) == 7
    for tr, te in sp:
        assert tr.max() < te.min() and len(set(tr) & set(te)) == 0
    an = cv.walk_forward_splits(100, 30, 10, anchored=True)
    assert all(tr[0] == 0 for tr, _ in an)


def test_purged_kfold_purges_and_embargoes():
    n = 100
    t0 = np.arange(n)
    t1 = t0 + 5                                   # each label spans 6 periods
    for tr, te in cv.purged_kfold(t0, t1, k=5, embargo_pct=0.05):
        ts, tend = t0[te[0]], t1[te].max()
        for i in tr:
            assert not (t0[i] <= tend and t1[i] >= ts), "overlapping label left in train"
            assert not (te[-1] < i <= te[-1] + 5), "embargo violated"


def test_evaluate_folds():
    r = np.r_[np.full(50, 0.01), np.full(50, -0.01)]
    out = cv.evaluate_folds(r, cv.walk_forward_splits(100, 20, 20))
    assert out["n_folds"] == 4 and 0 < out["share_positive"] < 1


# ------------------------------------------------------------------ R4 the model can only make costs worse
@pytest.mark.parametrize("notional,adv,vol,tier", [(10, 1e12, 0.0, "bnb_discount"), (1e3, 1e9, 0.01, "vip2"), (1e6, 1e6, 0.2, "retail"),
                                                   (0, 0, 0, "unknown"), (5e4, 3e7, 0.05, "vip1")])
def test_costs_never_below_floor(notional, adv, vol, tier):
    assert X.cost_per_side(notional, adv, vol, tier) >= X.FLOOR - 1e-12
    assert X.fee(tier) >= X.FEE_FLOOR and X.slippage(notional, adv, vol) >= X.SLIP_FLOOR


def test_costs_rise_with_illiquidity_size_and_vol():
    assert X.cost_per_side(1e4, 1e6, 0.03) > X.cost_per_side(1e4, 1e9, 0.03)
    assert X.cost_per_side(1e6, 1e8, 0.03) > X.cost_per_side(1e3, 1e8, 0.03)
    assert X.cost_per_side(1e4, 1e8, 0.10) > X.cost_per_side(1e4, 1e8, 0.01)


def test_partial_fill_and_delay():
    import pandas as pd
    assert X.fill(1000, 10_000, 0.05) == (500.0, 0.5)
    assert X.fill(100, 10_000)[1] == 1.0
    t = pd.DataFrame({"A": [1.0, 0.0, 1.0]})
    assert list(X.delay_targets(t, 1)["A"]) == [0.0, 1.0, 0.0]


# ------------------------------------------------------------------ R1
def test_ledger_roundtrip(test_db):
    L._ready[0] = None
    rid = L.record(kind="unit", strategy_id="S1", name="t", config={"a": 1}, data_window=["2020-01-01", "2021-01-01"],
                   data_source="test", cost_model=X.describe(), metrics={"sharpe": 1.2, "nan": float("nan")}, seed=5, verdict="FAIL",
                   survivorship_risk=True, commit="abc")
    got = L.get(rid)
    assert got["config"] == {"a": 1} and got["config_hash"] == L.config_hash({"a": 1}) and got["seed"] == 5 and got["survivorship_risk"]
    assert got["code_commit"] == "abc" and got["verdict"] == "FAIL"
    lst = L.list_experiments(kind="unit")
    assert lst["total"] == 1 and "config" not in lst["items"][0]
    with pytest.raises(ValueError):
        L.record(kind="u", strategy_id="x", name="x", config={}, data_window=[], data_source="", cost_model={}, metrics={}, verdict="MAYBE")
    with pytest.raises(KeyError):
        L.get("EXP-nope")
