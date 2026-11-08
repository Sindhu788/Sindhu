"""Small honest-statistics helpers shared by the V3 report modules (pure, no I/O)."""
import math
import random


def wilson_interval(wins, n, z=1.96):
    """95% Wilson score interval for a win rate. Returns (low, high) or None if n == 0."""
    if n <= 0:
        return None
    p = wins / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def profit_factor(pnls):
    gains = sum(p for p in pnls if p > 0)
    losses = -sum(p for p in pnls if p < 0)
    if losses == 0:
        return None if gains == 0 else float("inf")
    return gains / losses


def bootstrap_ci(values, stat, iters=1000, seed=12345, alpha=0.05):
    """Deterministic percentile bootstrap CI of stat(values). None if undefined."""
    n = len(values)
    if n < 2:
        return None
    rng = random.Random(seed)
    out = []
    for _ in range(iters):
        s = stat([values[rng.randrange(n)] for _ in range(n)])
        if s is not None and not (isinstance(s, float) and math.isnan(s)):
            out.append(s)
    if len(out) < iters // 2:
        return None
    out.sort()
    lo = out[int(alpha / 2 * (len(out) - 1))]
    hi = out[int((1 - alpha / 2) * (len(out) - 1))]
    return (lo, hi)


def max_drawdown_pct(pnls, start_equity=1000.0):
    """Max peak-to-trough drawdown (percent of peak) of cumulative pnl from a notional start."""
    eq = peak = start_equity
    worst = 0.0
    for p in pnls:
        eq += p
        peak = max(peak, eq)
        if peak > 0:
            worst = max(worst, (peak - eq) / peak * 100.0)
    return worst


def fmt(x, nd=2):
    """Format by truncating toward zero (never rounds up); 'n/a' for None."""
    if x is None:
        return "n/a"
    if x == float("inf"):
        return "inf"
    f = 10 ** nd
    return f"{math.trunc(x * f) / f:.{nd}f}"
