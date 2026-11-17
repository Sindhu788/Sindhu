"""GRAND2 S2: one policy. Only a strategy with a Phase 1 lockbox PASS may be in a MAIN-allowed validation class; today none is, so MAIN has
no eligible strategy and stays in cash by design. FAILED / INCONCLUSIVE / NOT RUN can never be eligible."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _rows(test_db):
    from sindhu_web.api import results_v4
    return results_v4.build()


def test_no_failed_or_inconclusive_strategy_is_main_eligible(test_db):
    d = _rows(test_db)
    for r in d["strategies"]:
        verdict = (r.get("backtest") or {}).get("verdict") or "NOT RUN"
        if verdict != "PASS":
            assert not r["wallet_eligible"], (r["short"], verdict)
            assert r["status"] != "active", (r["short"], verdict)


def test_main_has_no_eligible_strategy_and_says_why(test_db):
    d = _rows(test_db)
    assert d["main_cash"]["eligible_strategies"] == 0
    assert d["main_cash"]["why"], "the Results page must explain why MAIN is in cash"
    assert not any(r["status"] == "active" for r in d["strategies"])


def test_every_non_active_strategy_has_a_reason(test_db):
    for r in _rows(test_db)["strategies"]:
        if r["status"] != "active":
            assert r["reasons"], r["short"]


def test_short_names_unique_and_stable(test_db):
    names = [r["short"] for r in _rows(test_db)["strategies"]]
    assert len(names) == len(set(names)) and all(n.startswith("ST") for n in names)
    saved = json.load(open(os.path.join(ROOT, "paper_trading", "strategy_short_names.json")))
    assert saved["ST-PB4H"] == "ST1" and saved["ST-BR4H"] == "ST2"


def test_st23_ichimoku_is_failed_not_fragile():
    cl = json.load(open(os.path.join(ROOT, "paper_trading", "validation_classes.json")))["classes"]
    assert cl["d781b37694ef"]["class"] == "FAILED" and cl["d781b37694ef"]["previous_class"] == "FRAGILE"
