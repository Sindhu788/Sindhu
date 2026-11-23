"""Grand plan R2: overfitting detectors. Research only, no trading use.

- Probabilistic Sharpe Ratio (PSR) and Deflated Sharpe Ratio (DSR): Bailey & Lopez de Prado (2014), "The Deflated Sharpe Ratio:
  Correcting for Selection Bias, Backtest Overfitting and Non-Normality", Journal of Portfolio Management 40(5).
  Sharpe ratios here are NOT annualised (per observation), kurtosis is the raw (non-excess) kurtosis, exactly as in the paper.
- Probability of Backtest Overfitting (PBO) via Combinatorially Symmetric Cross-Validation (CSCV): Bailey, Borwein, Lopez de Prado & Zhu
  (2015), "The Probability of Backtest Overfitting", Journal of Computational Finance 20(4).
Only the standard library + numpy (no scipy on the server image)."""
import itertools
import math
from statistics import NormalDist

import numpy as np

EULER_GAMMA = 0.5772156649015329
_N = NormalDist()


def moments(returns):
    """(sharpe per observation, n, skew, raw kurtosis) of a 1-d series. Population moments, as in the paper."""
    r = np.asarray(returns, dtype=float)
    r = r[np.isfinite(r)]
    n = len(r)
    if n < 3:
        return 0.0, n, 0.0, 3.0
    mu, sd = r.mean(), r.std()
    if sd <= 0:
        return 0.0, n, 0.0, 3.0
    z = (r - mu) / sd
    return float(mu / sd), n, float((z ** 3).mean()), float((z ** 4).mean())


def psr(sr, sr_benchmark, n, skew=0.0, kurt=3.0):
    """P(true SR > sr_benchmark) given an observed per-observation SR over n observations (paper eq. 2)."""
    if n < 2:
        return float("nan")
    den = 1.0 - skew * sr + (kurt - 1.0) / 4.0 * sr * sr
    if den <= 0:
        return float("nan")
    return _N.cdf((sr - sr_benchmark) * math.sqrt(n - 1) / math.sqrt(den))


def expected_max_sharpe(n_trials, var_sharpe):
    """E[max SR] of n_trials independent trials with zero true skill and cross-trial variance var_sharpe (per-observation units)."""
    if n_trials < 2 or var_sharpe <= 0:
        return 0.0
    a = _N.inv_cdf(1.0 - 1.0 / n_trials)
    b = _N.inv_cdf(1.0 - 1.0 / (n_trials * math.e))
    return math.sqrt(var_sharpe) * ((1.0 - EULER_GAMMA) * a + EULER_GAMMA * b)


def dsr(sr, n, skew, kurt, n_trials, var_sharpe):
    """Deflated Sharpe Ratio = PSR against the expected maximum Sharpe of n_trials unskilled trials."""
    return psr(sr, expected_max_sharpe(n_trials, var_sharpe), n, skew, kurt)


def dsr_of_returns(returns, n_trials, var_sharpe):
    sr, n, sk, ku = moments(returns)
    return {"sharpe_per_obs": sr, "n": n, "skew": sk, "kurt": ku, "n_trials": n_trials, "var_sharpe": var_sharpe,
            "sr0": expected_max_sharpe(n_trials, var_sharpe), "psr0": psr(sr, 0.0, n, sk, ku), "dsr": dsr(sr, n, sk, ku, n_trials, var_sharpe)}


def _sharpe_cols(m):
    sd = m.std(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        s = np.where(sd > 0, m.mean(axis=0) / sd, 0.0)
    return s


def pbo_cscv(matrix, n_splits=16, metric=None, max_combinations=None, seed=7):
    """PBO by CSCV. matrix: T x N performance matrix (rows = time, columns = trials/strategies). n_splits S (even): the rows are cut into
    S equal blocks; every choice of S/2 blocks is an in-sample set, its complement out-of-sample. The best in-sample trial's relative OOS rank
    w in (0,1) gives logit = ln(w / (1 - w)); PBO = share of logits <= 0. Returns dict with pbo, logits, n_combinations.
    max_combinations: optional random subset of the C(S, S/2) combinations (deterministic seed) to bound run time."""
    m = np.asarray(matrix, dtype=float)
    if m.ndim != 2 or m.shape[1] < 2:
        raise ValueError("need a T x N matrix with N >= 2")
    if n_splits % 2 or n_splits < 2:
        raise ValueError("n_splits must be even and >= 2")
    T, N = m.shape
    S = n_splits
    if T < S:
        raise ValueError("fewer rows than splits")
    metric = metric or _sharpe_cols
    m = np.nan_to_num(m)
    blocks = np.array_split(np.arange(T - T % S), S)
    combos = list(itertools.combinations(range(S), S // 2))
    if max_combinations and len(combos) > max_combinations:
        rng = np.random.default_rng(seed)
        combos = [combos[i] for i in sorted(rng.choice(len(combos), max_combinations, replace=False))]
    logits = []
    for c in combos:
        is_idx = np.concatenate([blocks[i] for i in c])
        oos_idx = np.concatenate([blocks[i] for i in range(S) if i not in c])
        is_perf = metric(m[is_idx])
        oos_perf = metric(m[oos_idx])
        best = int(np.argmax(is_perf))
        rank = float((oos_perf < oos_perf[best]).sum() + 0.5 * ((oos_perf == oos_perf[best]).sum() - 1) + 1)   # 1..N, ties averaged
        w = rank / (N + 1.0)
        logits.append(math.log(w / (1.0 - w)))
    logits = np.array(logits)
    return {"pbo": float((logits <= 0).mean()), "logits": logits.tolist(), "n_combinations": len(combos), "n_splits": S, "T": T, "N": N}
