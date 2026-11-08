"""Master plan V3 V2: walk-forward evaluation with windows fixed BEFORE any result (docs/strategies_v3/DECISIONS.md #11).

Development window 2025-11-01 .. 2026-07-08 UTC (docs/LOCKBOX.md). Scheme: train 4 calendar months, test the next 2, roll forward 2.
A test window shorter than 30 days is dropped (the last one would be 1-8 July). With this data that gives two test windows
(Mar-Apr and May-Jun 2026): four months of out-of-sample trades per strategy.
Purging: the test window starts `purge_ms` (= the strategy's maximum holding time) after the train window ends, so a trade cannot
straddle both. Grid choice uses train results only (highest profit factor among settings with at least `min_train_trades`; ties ->
earlier grid order); the chosen setting is then scored on the test window. Overfitting flag: out-of-sample PF < 1 while in-sample
PF >= 1.3, or out-of-sample PF < 0.6 x in-sample PF. Such a strategy is not promoted.

`evaluate(params, start_ms, end_ms)` is supplied by the caller (it runs the strategy on that window, costs included) and returns
{"pf": float, "n": int, "net_return": float, "trades": list}."""
import math
from datetime import datetime, timezone

DEV_START_MS = 1761955200000      # 2025-11-01
DEV_END_MS = 1783468800000        # 2026-07-08 (lockbox start)


def _dt(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc)


def _ms(d):
    return int(d.timestamp() * 1000)


def _add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    return d.replace(year=d.year + y, month=m + 1, day=1)


def windows(dev_start_ms=DEV_START_MS, dev_end_ms=DEV_END_MS, train_months=4, test_months=2, step_months=2, min_test_days=30,
            purge_ms=0):
    out = []
    t0 = _dt(dev_start_ms).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    while True:
        tr_end = _add_months(t0, train_months)
        te_start_ms = _ms(tr_end) + int(purge_ms)
        te_end_ms = min(_ms(_add_months(tr_end, test_months)), dev_end_ms)
        if te_start_ms >= dev_end_ms or (te_end_ms - te_start_ms) < min_test_days * 86_400_000:
            break
        out.append({"train": (_ms(t0), _ms(tr_end)), "test": (te_start_ms, te_end_ms)})
        t0 = _add_months(t0, step_months)
    return out


def _pf_value(pf):
    return pf if isinstance(pf, (int, float)) and not math.isnan(pf) else 0.0


def run(grid, evaluate, purge_ms=0, min_train_trades=10, **wkw):
    """Returns {"windows": [...], "oos_trades": [...], "is_pf_mean", "oos_pf", "oos_n", "overfit", "verdict_line"}."""
    rows, oos_trades = [], []
    for w in windows(purge_ms=purge_ms, **wkw):
        scored = []
        for k, params in enumerate(grid):
            r = evaluate(params, *w["train"])
            scored.append((k, params, r))
        eligible = [s for s in scored if s[2].get("n", 0) >= min_train_trades] or scored
        best = max(eligible, key=lambda s: (_pf_value(s[2].get("pf")), -s[0]))
        test = evaluate(best[1], *w["test"])
        oos_trades += list(test.get("trades") or [])
        rows.append({"train": w["train"], "test": w["test"], "chosen": best[1], "is_pf": best[2].get("pf"), "is_n": best[2].get("n"),
                     "oos_pf": test.get("pf"), "oos_n": test.get("n"), "oos_net_return": test.get("net_return")})
    is_vals = [_pf_value(r["is_pf"]) for r in rows if r["is_pf"] is not None]
    is_pf = sum(is_vals) / len(is_vals) if is_vals else None
    gains = sum(t["net"] for t in oos_trades if t.get("net", 0) > 0)
    losses = -sum(t["net"] for t in oos_trades if t.get("net", 0) < 0)
    oos_pf = (gains / losses) if losses > 0 else (math.inf if gains > 0 else None)
    overfit = bool(is_pf is not None and oos_pf is not None and
                   ((oos_pf < 1 and is_pf >= 1.3) or (math.isfinite(oos_pf) and oos_pf < 0.6 * is_pf)))
    line = (f"walk-forward: {len(rows)} windows, OOS trades {len(oos_trades)}, IS PF {is_pf if is_pf is None else round(is_pf, 2)}, "
            f"OOS PF {oos_pf if oos_pf is None or not math.isfinite(oos_pf) else round(oos_pf, 2)}"
            + (" - OVERFIT (not promoted)" if overfit else ""))
    return {"windows": rows, "oos_trades": oos_trades, "is_pf_mean": is_pf, "oos_pf": oos_pf, "oos_n": len(oos_trades),
            "overfit": overfit, "verdict_line": line}
