"""Lab bina fee (P7 B): sizing math, caps, 30-trade limit, daily stop, short PnL sign, tiers, no import path to MAIN_WALLET code."""
import ast
import datetime as dt

import pytest

from paper_trading import lab_nofee as L

NOW = dt.datetime(2026, 11, 24, 12, 0)
CFG = L.LabConfig()


def off(i, sid="S1", sym="BTC", side="long", entry=100.0, stop=98.0):
    return {"id": i, "strategy_id": sid, "symbol": sym, "side": side, "entry": entry, "stop": stop}


def test_sizing_risk_is_one_dollar_by_own_stop():
    q, n, r, bad = L.size_trade(100.0, 98.0, CFG)           # distance 2 -> qty 0.5, notional 50
    assert bad is None and q == pytest.approx(0.5) and n == pytest.approx(50.0) and r == pytest.approx(1.0)
    q, n, r, _ = L.size_trade(100.0, 102.0, CFG)            # short side: stop above entry, same size
    assert q == pytest.approx(0.5)


def test_notional_cap_reduces_risk_not_the_stop():
    q, n, r, bad = L.size_trade(100.0, 99.0, CFG)           # distance 1 -> qty 1 -> notional 100 (exactly the cap)
    assert n == pytest.approx(100.0) and r == pytest.approx(1.0)
    q, n, r, bad = L.size_trade(100.0, 99.4, CFG)           # 0.6 % distance -> qty 1.67 -> capped to notional 100
    assert n == pytest.approx(100.0) and r < 1.0 and bad is None


def test_stop_too_tight_is_skipped_and_logged():
    b = L.LabBook()
    out = b.offer(off(1, entry=100.0, stop=99.7), NOW)       # 0.3 % < 0.5 %
    assert set(out.values()) == {"STOP_TOO_TIGHT"} and not b.combined.open
    assert any(j["code"] == "STOP_TOO_TIGHT" and "stop too tight" in j["reason"] for j in b.journal)
    assert b.combined.balance == 100.0


def test_short_pnl_sign_and_fee_shadow():
    assert L.pnl("short", 0.5, 100, 96) == pytest.approx(2.0)
    assert L.pnl("short", 0.5, 100, 104) == pytest.approx(-2.0)
    assert L.pnl("long", 0.5, 100, 104) == pytest.approx(2.0)
    b = L.LabBook()
    b.offer(off(1, side="short", entry=100.0, stop=102.0), NOW)
    t = b.close(1, 96.0, NOW)
    c = [x for x in t if x["book"] == "COMBINED"][0]
    assert c["pnl"] == pytest.approx(0.5 * 4)               # qty 0.5 x 4 move = 2.0
    assert c["pnl_fee"] == pytest.approx(2.0 - 0.0015 * 0.5 * (100 + 96))
    assert b.combined.balance == pytest.approx(102.0) and b.combined.balance_fee < b.combined.balance


def test_combined_exposure_cap_500_and_notional_100():
    b = L.LabBook()
    res = [b.offer(off(i, sid=f"S{i}", sym=f"C{i}", entry=100.0, stop=99.0), NOW)["COMBINED"] for i in range(7)]   # each notional 100
    assert res[:5] == ["opened"] * 5 and res[5] == "EXPOSURE_CAP" == res[6]
    assert b.combined.open_notional() == pytest.approx(500.0)


def test_thirty_concurrent_trades_limit():
    cfg = L.LabConfig(combined_exposure_cap=5000.0, max_concurrent=30, start_balance=1000.0)
    b = L.LabBook(cfg)
    res = [b.offer(off(i, sid=f"S{i}", sym=f"C{i}", entry=100.0, stop=98.0), NOW)["COMBINED"] for i in range(32)]   # notional 50 each
    assert res.count("opened") == 30 and res[30] == "MAX_CONCURRENT"


def test_daily_loss_stop_10_dollars_combined_only():
    b = L.LabBook()
    for i in range(5):
        b.offer(off(i, sid=f"S{i}", sym=f"C{i}", entry=100.0, stop=99.0), NOW)
    for i in list(b.combined.open):
        b.close(i, 99.0, NOW)                                # each loses $1 -> total -$5
    for i in range(10, 15):
        b.offer(off(i, sid=f"T{i}", sym=f"C{i}", entry=100.0, stop=99.0), NOW)
    for i in list(b.combined.open):
        b.close(i, 99.0, NOW)                                # total -$10 -> stop reached
    out = b.offer(off(101, sid="Y", entry=100.0, stop=99.0), NOW)
    assert out["COMBINED"] == "DAILY_LOSS_STOP" and out["Y"] == "opened"       # strategy book unaffected
    nxt = NOW + dt.timedelta(days=1)
    assert b.offer(off(102, sid="Z", entry=100.0, stop=99.0), nxt)["COMBINED"] == "opened"   # new day, stop resets


def test_strategy_book_never_exceeds_its_own_balance():
    b = L.LabBook()
    assert b.offer(off(1, entry=100.0, stop=99.0), NOW)["S1"] == "opened"          # notional 100 = the whole $100
    assert b.offer(off(2, sym="ETH", entry=100.0, stop=98.0), NOW)["S1"] == "WALLET_EXPOSURE_CAP"


def test_config_validation_lab_only_and_bounds():
    cfg, errs = L.validate_config({"risk_per_trade": 2, "max_concurrent": 10})
    assert not errs and cfg.risk_per_trade == 2.0 and cfg.max_concurrent == 10
    cfg, errs = L.validate_config({"risk_per_trade": 999, "bogus": 1, "best_win_rate": 0.3, "worst_win_rate": 0.5})
    assert len(errs) >= 3 and cfg.risk_per_trade == 1.0


def trades(n, wins, days_ago=1):
    return [{"closed": NOW - dt.timedelta(days=days_ago), "pnl": 1.0 if i < wins else -1.0} for i in range(n)]


def test_tiers_few_data_threshold_and_hysteresis():
    assert L.classify(trades(19, 19), NOW, CFG)["tier"] == L.TIER_FEW
    assert L.classify(trades(20, 13), NOW, CFG)["tier"] == L.TIER_BEST        # 65 %
    assert L.classify(trades(20, 7), NOW, CFG)["tier"] == L.TIER_WORST        # 35 %
    assert L.classify(trades(20, 10), NOW, CFG)["tier"] == L.TIER_AVG         # 50 %
    t53 = trades(100, 53)       # below best (55 %) but inside the 3 % band: stays Best if it was Best, else Average
    assert L.classify(t53, NOW, CFG, prev=L.TIER_BEST)["tier"] == L.TIER_BEST
    assert L.classify(t53, NOW, CFG, prev=L.TIER_AVG)["tier"] == L.TIER_AVG
    assert L.classify(trades(100, 42), NOW, CFG, prev=L.TIER_WORST)["tier"] == L.TIER_WORST      # inside the +3 % band
    assert L.classify(trades(100, 45), NOW, CFG, prev=L.TIER_WORST)["tier"] == L.TIER_AVG
    old = trades(30, 30, days_ago=45)                                            # outside the 30 day window
    assert L.classify(old, NOW, CFG)["tier"] == L.TIER_FEW


def test_difference_report_makes_no_claim_without_trades():
    b = L.LabBook()
    for k in range(25):
        b.offer(off(k, sid="S1", sym=f"C{k}", entry=100.0, stop=99.0), NOW - dt.timedelta(days=1))
        b.close(k, 101.0 if k % 2 == 0 else 99.0, NOW - dt.timedelta(hours=5))
    rep = L.tier_difference_report(L.tiers(b, NOW), b)
    assert rep["claim_allowed"] is False


def test_telegram_text_has_label_footer_and_no_instruction():
    s = L.telegram_signal(off(1), "Best")
    assert L.LABEL in s and L.FOOTER in s and "buy now" not in s.lower()
    d = L.telegram_daily(L.LabBook().summary(), {}, "2026-11-24")
    assert L.FOOTER in d and len(d.splitlines()) >= 4


def test_no_import_path_from_lab_to_main_wallet_code():
    src = open(L.__file__, encoding="utf-8").read()
    mods = set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Import):
            mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            mods.add((n.module or "").split(".")[0])
    assert mods <= {"datetime", "dataclasses"}, mods


def test_summary_has_label_and_both_numbers():
    b = L.LabBook()
    b.offer(off(1), NOW)
    b.close(1, 104.0, NOW)
    s = b.summary()
    assert s["label"] == L.LABEL and s["combined"]["pnl"] > s["combined"]["pnl_with_fee"] > 0
