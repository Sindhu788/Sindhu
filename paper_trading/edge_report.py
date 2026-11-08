"""X20 honest edge report (read-only, paper only). Never rounds up; unmeasured = NOT VERIFIED."""
from paper_trading.stats_util_v3 import (wilson_interval, profit_factor, bootstrap_ci,
                                         max_drawdown_pct, fmt)

DISCLAIMER = "These numbers are from paper trading and backtests. They do not predict future results."
NV = "NOT VERIFIED"
MIN_TRADES = 30


def classify(n, pf_ci, validation_class, forward_test_met=False):
    """DEMONSTRATED only when the caller states the V4 forward-test rules are met
    (not implemented here: default False) AND the validator says ROBUST AND the
    profit-factor CI lower bound is above 1."""
    if n < MIN_TRADES:
        return "TOO EARLY"
    if pf_ci and pf_ci[0] > 1:
        if forward_test_met and validation_class == "ROBUST":
            return "DEMONSTRATED (forward test)"
        return "PROMISING BUT FRAGILE"
    return "NO EDGE DEMONSTRATED"


def strategy_edge(trades, validation_class=None, extras=None, forward_test_met=False):
    """extras: optional externally measured items (v1_percentile, buy_hold, n_tests_register,
    walk_forward, lockbox, capacity, cost_sensitivity). Missing => NOT VERIFIED."""
    extras = extras or {}
    pnls = [float(t.get("pnl") or 0) for t in trades]
    n = len(pnls)
    wins = sum(1 for p in pnls if p > 0)
    times = [t.get("exit_time") or t.get("entry_time") for t in trades
             if (t.get("exit_time") or t.get("entry_time"))]
    pf_ci = bootstrap_ci(pnls, profit_factor)
    out = {
        "n": n, "period_ms": (min(times), max(times)) if times else None,
        "win_rate": wins / n if n else None,
        "win_rate_ci": wilson_interval(wins, n),
        "profit_factor": profit_factor(pnls) if n else None,
        "profit_factor_ci": pf_ci,
        "max_drawdown_pct": max_drawdown_pct(pnls) if n else None,
        "worst_loss": min(pnls) if pnls else None,
        "validation_class": validation_class or NV,
    }
    for k in ("v1_percentile", "buy_hold", "n_tests_register", "walk_forward", "lockbox",
              "capacity", "cost_sensitivity"):
        out[k] = extras.get(k, NV)
    out["status"] = classify(n, pf_ci, validation_class, forward_test_met)
    return out


def build(trades_by_strategy, validation=None, extras=None):
    validation, extras = validation or {}, extras or {}
    res = {sid: strategy_edge(tr, validation.get(sid), extras.get(sid))
           for sid, tr in trades_by_strategy.items()}
    allt = [t for tr in trades_by_strategy.values() for t in tr]
    res["__SYSTEM__"] = strategy_edge(allt, None)
    return res


def render_markdown(results, generated_iso, loss_tags=None):
    L = ["# Honest edge report", "", f"> {DISCLAIMER}", "", f"Generated: {generated_iso}", ""]
    for sid, r in sorted(results.items()):
        pc, wc = r["profit_factor_ci"], r["win_rate_ci"]
        L += [f"## {sid}", f"**Status: {r['status']}**",
              f"- Trades: {r['n']}; period (ms epoch): {r['period_ms'] or NV}",
              f"- Win rate: {fmt(r['win_rate'], 3)}, 95% CI " + (f"[{fmt(wc[0], 3)}, {fmt(wc[1], 3)}]" if wc else "n/a"),
              f"- Profit factor: {fmt(r['profit_factor'])}, 95% CI " + (f"[{fmt(pc[0])}, {fmt(pc[1])}]" if pc else "n/a"),
              f"- Max drawdown percent: {fmt(r['max_drawdown_pct'])}; worst single loss: {fmt(r['worst_loss'])}",
              f"- Validation class: {r['validation_class']}"]
        for k, label in (("v1_percentile", "Versus random entries (V1) percentile"),
                         ("buy_hold", "Versus buy-and-hold"), ("n_tests_register", "Tests in register (V3)"),
                         ("walk_forward", "Walk-forward in-sample vs out-of-sample (V2)"),
                         ("lockbox", "Lockbox (X13)"), ("capacity", "Capacity (X09)"),
                         ("cost_sensitivity", "Cost sensitivity")):
            L.append(f"- {label}: {r[k]}")
        L.append("")
    if loss_tags is None:
        try:
            from paper_trading import learning_wiring
            loss_tags = learning_wiring.tag_loss_share()
        except Exception:
            loss_tags = None
    L += _tag_section(loss_tags)
    return "\n".join(L)


def _tag_section(tags):
    """L1: loss share by mistake tag. Most losses are NORMAL_LOSS (random variance); no reason is invented."""
    if not tags or not tags.get("n_losses"):
        return ["## Loss share by mistake tag", f"- {NV} (no tagged losing trades yet)", ""]
    out = ["## Loss share by mistake tag",
           "Most losses are NORMAL_LOSS: ordinary variance with no other cause found. Tags are never invented to explain randomness.",
           f"- Tagged losing trades: {tags['n_losses']}"]
    for k, v in sorted(tags["share"].items(), key=lambda kv: -kv[1]):
        out.append(f"- {k}: {v * 100:.1f}%")
    return out + [""]


def build_from_db(validation=None, extras=None, limit=20000):
    from data_engine import storage
    by = {}
    for t in storage.list_closed_paper_positions(limit=limit):
        by.setdefault(t.get("strategy_id") or "__lessons__", []).append(t)
    return build(by, validation, extras)
