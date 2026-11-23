"""X11 champion vs challenger (paper/research only).

Data structure + comparison report. NOTHING here promotes anything: the best
outcome is `CHALLENGER_AHEAD_AWAITING_OWNER`, which only produces a request
for the owner. Promotion logic touching the MAIN_WALLET is future work and
must never be automatic (hard rule 2.1.8).
"""
import json
import os
import random

from paper_trading.stats_util_v3 import fmt

MIN_TRADES_EACH = 100  # plan X11: at least 100 closed trades each


def new_pair(champion_id, challenger_id, change_description, created_iso):
    return {
        "champion_id": champion_id,
        "challenger_id": challenger_id,
        "change": change_description,
        "created": created_iso,
        "book": "research",
        "owner_approved": False,  # only the owner flips this, outside this module
    }


def _returns(trades):
    return [float(t["pnl_pct"]) for t in trades if t.get("pnl_pct") is not None]


def compare(champion_trades, challenger_trades, challenger_validation_class=None,
            min_trades=MIN_TRADES_EACH, iters=2000):
    """Compare mean per-trade return (pnl_pct) with a bootstrap CI of the difference.

    Verdicts: INSUFFICIENT_DATA, NO_CLEAR_DIFFERENCE, CHAMPION_AHEAD,
    CHALLENGER_AHEAD_AWAITING_OWNER. Never promotes. Deterministic.
    """
    a, b = _returns(champion_trades), _returns(challenger_trades)
    res = {
        "n_champion": len(a), "n_challenger": len(b), "min_trades": min_trades,
        "mean_champion": sum(a) / len(a) if a else None,
        "mean_challenger": sum(b) / len(b) if b else None,
        "diff": None, "diff_ci95": None, "verdict": None,
        "promotion_allowed_automatically": False, "notes": [],
    }
    if len(a) < min_trades or len(b) < min_trades:
        res["verdict"] = "INSUFFICIENT_DATA"
        res["notes"].append(f"Needs >= {min_trades} closed trades each; have {len(a)} and {len(b)}.")
        return res
    rng = random.Random(777)
    diffs = []
    for _ in range(iters):
        ma = sum(a[rng.randrange(len(a))] for _ in range(len(a))) / len(a)
        mb = sum(b[rng.randrange(len(b))] for _ in range(len(b))) / len(b)
        diffs.append(mb - ma)
    diffs.sort()
    lo, hi = diffs[int(0.025 * (iters - 1))], diffs[int(0.975 * (iters - 1))]
    res["diff"] = res["mean_challenger"] - res["mean_champion"]
    res["diff_ci95"] = (lo, hi)
    if lo > 0:
        res["verdict"] = "CHALLENGER_AHEAD_AWAITING_OWNER"
        if challenger_validation_class != "ROBUST":
            res["notes"].append(
                "Challenger is not ROBUST by the validator (class: "
                f"{challenger_validation_class or 'NOT VERIFIED'}); it cannot enter the "
                "MAIN_WALLET regardless of this result.")
        res["notes"].append("Owner approval is required; nothing is promoted automatically.")
    elif hi < 0:
        res["verdict"] = "CHAMPION_AHEAD"
    else:
        res["verdict"] = "NO_CLEAR_DIFFERENCE"
        res["notes"].append("Confidence interval of the difference includes zero.")
    return res


def render_markdown(pair, result):
    ci = result["diff_ci95"]
    lines = [
        f"# Champion vs challenger: {pair['champion_id']} vs {pair['challenger_id']}",
        "",
        "Paper/research books only. These numbers do not predict future results.",
        "",
        f"- Change under test: {pair.get('change') or 'NOT VERIFIED'}",
        f"- Closed trades: champion {result['n_champion']}, challenger {result['n_challenger']} (need {result['min_trades']} each)",
        f"- Mean return per trade (percent): champion {fmt(result['mean_champion'], 4)}, challenger {fmt(result['mean_challenger'], 4)}",
        f"- Difference (challenger minus champion): {fmt(result['diff'], 4)}",
        "- 95% CI of difference: " + (f"[{fmt(ci[0], 4)}, {fmt(ci[1], 4)}]" if ci else "n/a (not enough data)"),
        f"- Verdict: **{result['verdict']}**",
        f"- Owner approved: {pair.get('owner_approved', False)}",
    ]
    lines += [f"- Note: {n}" for n in result["notes"]]
    return "\n".join(lines) + "\n"


def load_pairs(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_pairs(path, pairs):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(pairs, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def build_report_from_db(pair, limit=5000, challenger_validation_class=None):
    """Read-only DB helper: closed paper positions for both ids, then compare."""
    from data_engine import storage
    a = storage.list_closed_paper_positions(limit=limit, strategy_id=pair["champion_id"])
    b = storage.list_closed_paper_positions(limit=limit, strategy_id=pair["challenger_id"])
    return compare(a, b, challenger_validation_class)
