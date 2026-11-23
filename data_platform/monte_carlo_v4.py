"""Master plan V4 D3: Monte Carlo over the ORDER of a strategy's own trades (no new trades are invented).

Input: per-trade contributions to equity (pnl / equity at entry, costs included). Each of `n` reshuffles compounds the contributions
in a random order from 1.0. Reported: the 95 % worst drawdown (95th percentile of the per-shuffle maximum drawdown), the median
drawdown and the risk of ruin (share of shuffles whose drawdown from the running peak reaches `ruin_dd`, default 50 %, the same bar as
backtest_engine/monte_carlo.py). Limitation: overlapping trades are treated as sequential, which overstates path risk a little."""
import numpy as np

DEFAULT_N = 10_000
DEFAULT_SEED = 20261108
RUIN_DD = 0.50


def reshuffle(contributions, n=DEFAULT_N, seed=DEFAULT_SEED, ruin_dd=RUIN_DD, chunk=1000):
    c = np.asarray(contributions, dtype=float)
    if c.size < 10:
        return {"available": False, "reason": f"only {c.size} trades (need >= 10)", "n": int(n)}
    rng = np.random.default_rng(seed)
    max_dd = np.empty(n)
    final = np.empty(n)
    done = 0
    while done < n:
        k = min(chunk, n - done)
        order = np.argsort(rng.random((k, c.size)), axis=1)
        eq = np.cumprod(1.0 + c[order], axis=1)
        peak = np.maximum.accumulate(np.concatenate([np.ones((k, 1)), eq], axis=1), axis=1)[:, 1:]
        max_dd[done:done + k] = np.max(1.0 - eq / peak, axis=1)
        final[done:done + k] = eq[:, -1]
        done += k
    max_dd = np.clip(max_dd, 0.0, 1.0)
    return {"available": True, "n": int(n), "seed": int(seed), "trades": int(c.size),
            "worst_drawdown_95_pct": round(float(np.percentile(max_dd, 95)) * 100, 2),
            "median_drawdown_pct": round(float(np.median(max_dd)) * 100, 2),
            "risk_of_ruin_pct": round(float(np.mean(max_dd >= ruin_dd)) * 100, 2),
            "ruin_definition": f"drawdown from the running peak >= {int(ruin_dd * 100)} % at any point",
            "final_equity_p5": round(float(np.percentile(final, 5)), 4), "final_equity_median": round(float(np.median(final)), 4)}
