"""GGM W4 (custom LAB exit profiles act on live paper positions) and W5 (simulated shorts, flag OFF by default). LAB only; MAIN untouched."""
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import lab_exits as X, multi_wallet as MW
from tests.test_mobile_p3 import _fingerprint

UTC = timezone.utc


@pytest.fixture
def env(test_db, monkeypatch):
    from paper_trading import grand_risk, lab_buckets as LB, wallet
    grand_risk._ready[0] = LB._ready[0] = MW._ready[0] = None
    wallet.ensure()
    MW.ensure()
    LB.ensure()
    monkeypatch.setenv("SINDHU_FLAG_W4_LAB_EXIT_PROFILE", "on")
    monkeypatch.setenv("SINDHU_FLAG_K3_LAB_BREAKERS", "off")
    return test_db


def _sid():
    return sorted(MW.known_strategy_ids())[0]


def _pos(pid, side="long", entry=100.0, stop=95.0, target=115.0, sym="BTC/USDT"):
    return {"id": pid, "strategy_id": _sid(), "symbol": sym, "direction": side, "entry_price": entry, "stop_loss": stop, "take_profit": target,
            "timeframe": "4h", "exchange": "binance"}


def _wallet(profile):
    return MW.create_wallet("ex-" + profile[:20], 1000, [_sid()], profile)


def test_breakeven_moves_stop_then_closes_at_entry(env):
    w = _wallet("breakeven_at_1R")
    before = _fingerprint()
    MW.on_offer(_pos("R1"))
    p = MW.open_positions(w["id"])[0]
    R = p["risk_usd"] / p["qty"]
    acts = X.apply({"BTC/USDT": p["entry_price"] + 1.05 * R})
    assert ("breakeven", p["id"], p["entry_price"]) in acts
    assert MW.open_positions(w["id"])[0]["stop_loss"] == pytest.approx(p["entry_price"])
    acts = X.apply({"BTC/USDT": p["entry_price"] - 0.01})
    assert acts and acts[0][0] == "stop" and MW.open_positions(w["id"]) == []
    closed = MW.closed_positions(w["id"])[0]
    assert closed["close_reason"] == "exit_profile:moved_stop" and closed["pnl"] < 0          # exit at entry still pays fees + slippage
    assert MW.reconcile(w["id"])["ok"]
    MW.on_research_close(_pos("R1"), 120.0, "take_profit")                                 # the mirror later finds nothing open
    assert len(MW.closed_positions(w["id"])) == 1
    assert {k: v for k, v in _fingerprint().items() if k != "wallets"} == {k: v for k, v in before.items() if k != "wallets"}


def test_profile_none_and_flag_off_change_nothing(env, monkeypatch):
    w = MW.create_wallet("plain", 1000, [_sid()], "none")
    MW.on_offer(_pos("R2"))
    p = MW.open_positions(w["id"])[0]
    assert X.apply({"BTC/USDT": p["entry_price"] * 2}) == []
    w2 = _wallet("breakeven_at_1R")
    MW.on_offer(_pos("R3", sym="ETH/USDT"))
    monkeypatch.setenv("SINDHU_FLAG_W4_LAB_EXIT_PROFILE", "off")
    assert X.apply({"ETH/USDT": 1000.0}) == []
    assert MW.open_positions(w2["id"])[0]["stop_loss"] == 95.0


def test_partial_and_time_stop(env):
    w = _wallet("partial_50_at_1R")
    MW.on_offer(_pos("R4"))
    p = MW.open_positions(w["id"])[0]
    R = p["risk_usd"] / p["qty"]
    X.apply({"BTC/USDT": p["entry_price"] + 1.2 * R})
    rest = MW.open_positions(w["id"])[0]
    assert rest["qty"] == pytest.approx(p["qty"] / 2) and len(MW.closed_positions(w["id"])) == 1
    assert X.apply({"BTC/USDT": p["entry_price"] + 1.3 * R}) == []                         # partial only once
    assert MW.reconcile(w["id"])["ok"]
    t = _wallet("time_stop_6_bars")
    MW.on_offer(_pos("R5", sym="SOL/USDT"))
    q = MW.open_positions(t["id"])[0]
    later = datetime.now(UTC) + timedelta(hours=25)                                          # 6 x 4h bars passed, no progress
    acts = X.apply({"SOL/USDT": q["entry_price"]}, now=later)
    assert acts and acts[0][0] == "time_stop" and MW.open_positions(t["id"]) == []


def test_cooldown_skips_same_coin_after_a_loss(env):
    w = _wallet("cooldown_6_bars")
    MW.on_offer(_pos("R6"))
    p = MW.open_positions(w["id"])[0]
    X._close(p, p["entry_price"] * 0.97, "test loss")
    MW.on_offer(_pos("R7"))
    assert MW.open_positions(w["id"]) == []
    from paper_trading import lab_web
    assert "cooldown" in {i["code"] for i in lab_web.why_not(w["id"])["items"]}


def test_shorts_off_by_default_then_simulated_with_borrow_cost(env, monkeypatch):
    w = MW.create_wallet("short-lab", 1000, [_sid()], "none")
    MW.set_allow_shorts(w["id"], True)
    MW.on_offer(_pos("S1", side="short", entry=100.0, stop=105.0, target=85.0))
    assert MW.open_positions(w["id"]) == []                                                # global flag OFF by default
    monkeypatch.setenv("SINDHU_FLAG_W5_LAB_SHORTS", "on")
    MW.on_offer(_pos("S2", side="short", entry=100.0, stop=105.0, target=85.0))
    p = MW.open_positions(w["id"])[0]
    assert p["side"] == "short" and p["entry_price"] < 100.0
    assert MW.equity(w["id"]) < 1000.0                                                     # fee + slippage already paid
    MW.on_research_close(_pos("S2", side="short"), 90.0, "take_profit")
    c = MW.closed_positions(w["id"])[0]
    assert c["pnl"] > 0 and MW.reconcile(w["id"])["ok"]
    MW.set_allow_shorts(w["id"], False)
    MW.on_offer(_pos("S3", side="short", entry=100.0, stop=105.0, target=85.0))
    assert MW.open_positions(w["id"]) == []
    with pytest.raises(PermissionError):
        MW.set_allow_shorts("MAIN_WALLET", True)


def test_short_borrow_cost_grows_with_days(env, monkeypatch):
    monkeypatch.setenv("SINDHU_FLAG_W5_LAB_SHORTS", "on")
    w = MW.create_wallet("short-days", 1000, [_sid()], "none")
    MW.set_allow_shorts(w["id"], True)
    MW.on_offer(_pos("S4", side="short", entry=100.0, stop=105.0, target=85.0))
    p = dict(MW.open_positions(w["id"])[0])
    lim = MW.lab_limits(w["id"])
    p["opened_at"] = (datetime.now(UTC) - timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S")
    _, _, fee10, pnl10 = MW.close_numbers(p, 100.0, lim)
    p["opened_at"] = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")
    _, _, fee0, pnl0 = MW.close_numbers(p, 100.0, lim)
    assert fee10 - fee0 == pytest.approx(p["notional"] * MW.SHORT_BORROW_PCT_PER_DAY / 100 * 10, rel=1e-3) and pnl10 < pnl0
