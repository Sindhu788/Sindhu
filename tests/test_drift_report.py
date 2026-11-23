from paper_trading import drift_report as d


def _tr(n_win, n_loss, slip=None):
    t = [{"pnl": 1.0, "pnl_pct": 2.0} for _ in range(n_win)] + [{"pnl": -1.0, "pnl_pct": -1.0} for _ in range(n_loss)]
    if slip is not None:
        for x in t:
            x["slippage_pct"] = slip
    return t


def test_no_drift():
    exp = {"win_rate": 0.5, "n_trades": 200, "trades_per_week": 7, "slippage_pct": 0.05}
    r = d.compare_strategy(exp, _tr(15, 15, slip=0.05), period_days=30)
    assert r["flags"] == []


def test_all_drifts_flagged_with_causes():
    exp = {"win_rate": 0.7, "n_trades": 200, "trades_per_week": 70, "slippage_pct": 0.05}
    r = d.compare_strategy(exp, _tr(10, 20, slip=0.2), period_days=7, cause_signals={"data_degradation": "gaps"})
    text = " ".join(r["flags"])
    assert "win rate" in text and "frequency" in text and "slippage" in text
    assert any("data degradation" in c and "signal present" in c for c in r["causes"])
    assert any("NOT VERIFIED" in c for c in r["causes"])
    assert "flagged" in d.scorecard_section({"s": r})


def test_missing_expectations_not_verified_and_few_trades():
    r = d.compare_strategy({}, _tr(2, 1), period_days=7)
    md = d.render_markdown({"s": r}, "now")
    assert "NOT VERIFIED" in md and "TOO EARLY" in md
