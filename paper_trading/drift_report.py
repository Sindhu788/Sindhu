"""X16 backtest-vs-live drift report (read-only, paper only).

Missing inputs are reported as NOT VERIFIED, never guessed.
"""
from paper_trading.stats_util_v3 import wilson_interval, fmt

FREQ_TOL = 0.5       # trade frequency off by more than 50 percent
SLIP_MULT = 2.0      # slippage more than twice the assumption

CAUSE_HINTS = {
    "closed_candle_diff": "closed-candle differences (S4)",
    "data_degradation": "data degradation (D2)",
    "rejected_candidates": "rejected candidates (wallet full / cluster cap)",
    "execution_timing": "execution timing",
}


def live_stats(trades, period_days):
    n = len(trades)
    wins = [t for t in trades if (t.get("pnl") or 0) > 0]
    losses = [t for t in trades if (t.get("pnl") or 0) < 0]

    def avg(xs, k):
        vals = [x[k] for x in xs if x.get(k) is not None]
        return sum(vals) / len(vals) if vals else None

    return {
        "n": n, "wins": len(wins),
        "win_rate": len(wins) / n if n else None,
        "avg_win": avg(wins, "pnl_pct"), "avg_loss": avg(losses, "pnl_pct"),
        "trades_per_week": (n / period_days * 7.0) if period_days and period_days > 0 else None,
        "avg_slippage_pct": avg(trades, "slippage_pct"),
        "avg_fees_pct": avg(trades, "fees_pct"),
    }


def compare_strategy(expect, trades, period_days, cause_signals=None):
    """expect keys (any may be missing): win_rate, n_trades (backtest sample size),
    avg_win, avg_loss, trades_per_week, slippage_pct, fees_pct."""
    live = live_stats(trades, period_days)
    flags, rows = [], []
    bt_wr, bt_n = expect.get("win_rate"), expect.get("n_trades")
    ci = wilson_interval(round(bt_wr * bt_n), bt_n) if bt_wr is not None and bt_n else None
    rows.append(("win_rate", bt_wr, live["win_rate"]))
    if live["win_rate"] is not None:
        if ci is None:
            rows.append(("win_rate_check", "NOT VERIFIED (backtest sample size missing)", None))
        elif not (ci[0] <= live["win_rate"] <= ci[1]):
            flags.append(f"win rate {fmt(live['win_rate'], 3)} outside backtest 95% interval "
                         f"[{fmt(ci[0], 3)}, {fmt(ci[1], 3)}]")
    for k in ("avg_win", "avg_loss"):
        rows.append((k, expect.get(k), live[k]))
    bt_f, lv_f = expect.get("trades_per_week"), live["trades_per_week"]
    rows.append(("trades_per_week", bt_f, lv_f))
    if bt_f and lv_f is not None and abs(lv_f - bt_f) / bt_f > FREQ_TOL:
        flags.append(f"trade frequency {fmt(lv_f)}/wk vs backtest {fmt(bt_f)}/wk (off by more than 50%)")
    bt_s, lv_s = expect.get("slippage_pct"), live["avg_slippage_pct"]
    rows.append(("avg_slippage_pct", bt_s, lv_s))
    if bt_s and lv_s is not None and lv_s > SLIP_MULT * bt_s:
        flags.append(f"slippage {fmt(lv_s, 4)}% more than 2x assumption {fmt(bt_s, 4)}%")
    rows.append(("avg_fees_pct", expect.get("fees_pct"), live["avg_fees_pct"]))
    causes = []
    if flags:
        for key, label in CAUSE_HINTS.items():
            v = (cause_signals or {}).get(key)
            if v is None:
                causes.append(f"{label}: NOT VERIFIED (no signal supplied)")
            elif v:
                causes.append(f"{label}: signal present ({v})")
            else:
                causes.append(f"{label}: checked, nothing found")
    return {"live": live, "rows": rows, "flags": flags, "causes": causes,
            "enough_data": live["n"] >= 30}


def _v(x):
    if isinstance(x, (int, float)):
        return fmt(x, 4)
    return x if x else "NOT VERIFIED"


def render_markdown(results, generated_iso):
    L = ["# Backtest vs live drift report", "",
         "Paper trading and backtests only; these numbers do not predict future results.",
         f"Generated: {generated_iso}", ""]
    for sid, r in sorted(results.items()):
        L.append(f"## {sid}")
        L.append(f"- Live closed trades: {r['live']['n']}" +
                 ("" if r["enough_data"] else " (fewer than 30: TOO EARLY to trust drift flags)"))
        for name, bt, lv in r["rows"]:
            L.append(f"- {name}: backtest {_v(bt)}, live {fmt(lv, 4) if lv is not None else 'n/a'}")
        L += [f"- DRIFT: {f}" for f in r["flags"]] or ["- No drift above tolerance detected"]
        L += [f"- Cause check, {c}" for c in r["causes"]]
        L.append("")
    return "\n".join(L)


def scorecard_section(results):
    flagged = sorted(s for s, r in results.items() if r["flags"])
    return (f"Drift: {len(flagged)} of {len(results)} strategies flagged"
            + (": " + ", ".join(flagged) if flagged else "") + ".")


def run_from_db(expectations, period_days, limit=5000):
    """expectations: {strategy_id: expect dict}. Read-only."""
    from data_engine import storage
    return {sid: compare_strategy(
        exp, storage.list_closed_paper_positions(limit=limit, strategy_id=sid), period_days)
        for sid, exp in expectations.items()}
