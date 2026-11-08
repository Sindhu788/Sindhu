"""Master plan V3 L1, L2, X10: learning that does not fool itself. Pure functions; no AI, no database, no network.

L1 mistake tags: a closed trade gets deterministic tags from its journal row and the price path after entry. Most losses are
NORMAL_LOSS - the module never invents a reason to explain randomness (say so wherever tags are shown).
L2 sample-size gate: a lesson can only become a SUGGESTION with >= 30 trades behind it AND an effect outside the 95 % bootstrap interval of
the baseline. It never changes the MAIN_WALLET by itself: apply needs the owner's approval (approved_by) and is logged by the caller (X17).
X10 decay: rolling 30-trade profit factor / expectancy vs the long-run values, plus a one-sided CUSUM on trade returns.
DECAY_WARNING after two consecutive weak checks or a CUSUM alarm. The existing auto-pause rules stay separate and unchanged."""
import math
import random

TAGS = ("STOP_TOO_TIGHT", "ENTRY_EARLY", "EXIT_LATE", "REGIME_MISMATCH", "SLIPPAGE_HIGH", "DATA_STALE_OR_DEGRADED", "SHOCK_EVENT",
        "NORMAL_LOSS")
PLAIN = {"STOP_TOO_TIGHT": "Stop was hit, then price reached the original target soon after",
         "ENTRY_EARLY": "Price moved strongly against the trade right after entry",
         "EXIT_LATE": "The trade was well in profit earlier, then closed worse",
         "REGIME_MISMATCH": "Taken in a market state the strategy does not claim to handle",
         "SLIPPAGE_HIGH": "Real slippage was more than twice the assumption",
         "DATA_STALE_OR_DEGRADED": "Market data quality was not OK when the trade was taken",
         "SHOCK_EVENT": "The trade overlapped a market shock or an event window",
         "NORMAL_LOSS": "A normal loss within expected variance - no other cause found"}


def mistake_tags(trade, path_highs, path_lows, after_exit_highs=(), *, n_after=12, early_bars=3, early_adverse_r=0.8,
                 late_favourable_r=1.0, allowed_regimes=None, assumed_slippage_pct=0.05):
    """trade: {entry, exit, stop, target, pnl, regime, slippage_pct, data_status, shock, exit_reason}; path_* are the bar highs/lows from
    entry to exit; after_exit_highs the highs after the exit. Returns the list of tags ([] for a winning trade)."""
    if trade.get("pnl", 0) >= 0:
        return []
    tags = []
    entry, stop, target = trade["entry"], trade.get("stop"), trade.get("target")
    risk = (entry - stop) if stop else None
    if trade.get("exit_reason") == "stop" and target and any(h >= target for h in list(after_exit_highs)[:n_after]):
        tags.append("STOP_TOO_TIGHT")
    if risk and risk > 0:
        early_low = min(path_lows[:early_bars]) if len(path_lows) else entry
        early_high = max(path_highs[:early_bars]) if len(path_highs) else entry
        if (entry - early_low) >= early_adverse_r * risk and early_high <= entry:
            tags.append("ENTRY_EARLY")
        if len(path_highs) and (max(path_highs) - entry) >= late_favourable_r * risk:
            tags.append("EXIT_LATE")
    if allowed_regimes is not None and trade.get("regime") not in allowed_regimes:
        tags.append("REGIME_MISMATCH")
    if trade.get("slippage_pct") is not None and trade["slippage_pct"] > 2 * assumed_slippage_pct:
        tags.append("SLIPPAGE_HIGH")
    if trade.get("data_status") not in (None, "OK"):
        tags.append("DATA_STALE_OR_DEGRADED")
    if trade.get("shock"):
        tags.append("SHOCK_EVENT")
    return tags or ["NORMAL_LOSS"]


def loss_share_by_tag(tag_lists):
    losses = [t for t in tag_lists if t]
    out = {k: 0 for k in TAGS}
    for tl in losses:
        for t in tl:
            out[t] += 1
    n = len(losses)
    return {k: (v / n if n else 0.0) for k, v in out.items()}, n


# ---------------------------------------------------------------- L2
MIN_TRADES = 30


def bootstrap_ci(values, n_boot=2000, alpha=0.05, seed=11):
    if not values:
        return (None, None)
    rnd = random.Random(seed)
    k = len(values)
    means = sorted(sum(rnd.choice(values) for _ in range(k)) / k for _ in range(n_boot))
    return means[int(alpha / 2 * n_boot)], means[int((1 - alpha / 2) * n_boot) - 1]


def lesson_gate(condition_returns, baseline_returns):
    """Returns {"status": "INSUFFICIENT_EVIDENCE" | "NO_EFFECT" | "SUGGESTION", "n", "effect", "baseline_ci"}."""
    n = len(condition_returns)
    if n < MIN_TRADES:
        return {"status": "INSUFFICIENT_EVIDENCE", "n": n, "effect": None, "baseline_ci": None}
    lo, hi = bootstrap_ci(baseline_returns)
    eff = sum(condition_returns) / n
    status = "SUGGESTION" if (lo is not None and (eff < lo or eff > hi)) else "NO_EFFECT"
    return {"status": status, "n": n, "effect": eff, "baseline_ci": (lo, hi)}


def apply_lesson(gate_result, approved_by=None):
    """A lesson changes nothing without the owner: returns (applied, reason)."""
    if gate_result.get("status") != "SUGGESTION":
        return False, "not a suggestion"
    if not approved_by:
        return False, "needs owner approval"
    return True, f"approved by {approved_by}"


# ---------------------------------------------------------------- X10
def profit_factor(returns):
    g = sum(r for r in returns if r > 0)
    l = -sum(r for r in returns if r < 0)
    return (g / l) if l > 0 else (math.inf if g > 0 else 0.0)


def cusum_alarm(returns, target_mean, k=0.5, h=4.0):
    """One-sided lower CUSUM in units of the long-run standard deviation: alarm when returns keep falling below target_mean."""
    if len(returns) < 2:
        return False
    m = sum(returns) / len(returns)
    sd = math.sqrt(sum((r - m) ** 2 for r in returns) / (len(returns) - 1)) or 1e-12
    s = 0.0
    for r in returns:
        s = min(0.0, s + (r - target_mean) / sd + k)
        if s < -h:
            return True
    return False


class DecayMonitor:
    def __init__(self, window=30, fraction=0.5):
        self.window, self.fraction, self.weak_streak = window, fraction, 0

    def check(self, returns):
        """returns: all closed-trade net returns of one strategy, oldest first. -> {"status": "OK"|"DECAY_WARNING"|"TOO_FEW", ...}"""
        if len(returns) < self.window:
            return {"status": "TOO_FEW", "n": len(returns)}
        long_pf, long_exp = profit_factor(returns), sum(returns) / len(returns)
        recent = returns[-self.window:]
        r_pf, r_exp = profit_factor(recent), sum(recent) / len(recent)
        weak = (math.isfinite(long_pf) and r_pf < self.fraction * long_pf) or (long_exp > 0 and r_exp < self.fraction * long_exp)
        self.weak_streak = self.weak_streak + 1 if weak else 0
        alarm = cusum_alarm(returns, long_exp)
        status = "DECAY_WARNING" if (self.weak_streak >= 2 or alarm) else "OK"
        return {"status": status, "n": len(returns), "long_pf": long_pf, "recent_pf": r_pf, "long_exp": long_exp, "recent_exp": r_exp,
                "cusum_alarm": alarm, "weak_streak": self.weak_streak}
