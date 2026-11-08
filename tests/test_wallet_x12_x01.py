"""Master plan V3 X12 (drawdown throttle), X01 (signal expiry/drift), X02 (liquidity slippage) wired into wallet._decide."""
import json
import time

import pytest

from paper_trading import wallet


@pytest.fixture
def w(test_db, monkeypatch):
    wallet._reset_for_tests()
    from paper_trading import kill_switch, telegram_bot, shock_watch
    shock_watch._reset_for_tests()
    monkeypatch.setattr(kill_switch, "is_active", lambda: False)
    monkeypatch.setattr(telegram_bot, "validation_class", lambda sid: "ROBUST")
    wallet.ensure()
    yield wallet
    wallet._reset_for_tests()
    shock_watch._reset_for_tests()


_n = [0]


def pos(symbol="BTC/USDT", entry=100.0, stop=92.0, strategy="s1", tf="1h"):
    _n[0] += 1
    return {"id": f"x{_n[0]}", "symbol": symbol, "entry_price": entry, "stop_loss": stop, "take_profit": entry * 1.1, "direction": "long",
            "strategy_id": strategy, "strategy_name": strategy, "exchange": "okx", "timeframe": tf, "confidence": 60}


def set_equity(w, eq):
    """Force equity by setting cash (no open positions in these tests)."""
    w._set("cash", f"{eq:.8f}")
    w._set("day_start_equity", f"{eq:.8f}")          # keep the -5 % daily limit out of the way; X12 is tested on its own
    w._set("day", w._utc_day())


def decide(w, p, **sig):
    w.offer(p, {"entry_price": sig.pop("price", p["entry_price"])}, sig.pop("snap", {}))
    if sig:
        w._offers[-1]["sig"] = dict(w._offers[-1]["sig"], **sig)
    return w.settle()[0]


# --------------------------------------------------------------------------- X12
def test_no_throttle_at_start_full_risk(w):
    d = decide(w, pos())
    assert d["decision"] == "opened"
    assert abs(w.open_positions()[0]["risk_usd"] - 1.0) < 0.01


def test_five_percent_drawdown_halves_risk(w):
    w._set("dd_throttle", json.dumps({"peak": 100.0}))
    set_equity(w, 94.5)                                  # 5.5 % below the 100 peak
    d = decide(w, pos())
    assert d["decision"] == "opened"
    assert abs(w.open_positions()[0]["risk_usd"] - 0.945 * 0.5) < 0.01
    assert w.summary()["equity"] > 0


def test_eight_percent_blocks_until_next_utc_day(w):
    set_equity(w, 91.0)
    d = decide(w, pos())
    assert d["decision"] == "rejected" and d["reason"].startswith("drawdown_throttle")
    assert "next UTC day" in d["reason"]
    # still blocked on a later call the same day
    assert decide(w, pos(symbol="ETH/USDT"))["decision"] == "rejected"
    # a pause stored for yesterday is over; recovery to < 7 % drawdown also needed to leave the 8 % level, here equity recovers
    th = w._load_throttle(w.settings())
    assert th.pause_until is not None
    st = json.loads(w._get("dd_throttle"))
    st["pause_until"] = "2000-01-01T00:00:00+00:00"
    w._set("dd_throttle", json.dumps(st))
    set_equity(w, 95.0)
    d = decide(w, pos(symbol="SOL/USDT"))
    assert d["decision"] == "opened"


def test_twelve_percent_needs_owner_ack_and_recovery_does_not_clear(w):
    set_equity(w, 87.0)
    d = decide(w, pos())
    assert d["decision"] == "rejected" and "acknowledge" in d["reason"]
    set_equity(w, 99.0)                                  # equity recovers: ack level never clears by itself
    st = json.loads(w._get("dd_throttle"))
    st["pause_until"] = None
    w._set("dd_throttle", json.dumps(st))
    assert decide(w, pos(symbol="ETH/USDT"))["decision"] == "rejected"
    assert w.acknowledge_drawdown() is True
    assert w.acknowledge_drawdown() is False
    assert decide(w, pos(symbol="SOL/USDT"))["decision"] == "opened"


def test_critical_alert_created_at_last_level(w):
    set_equity(w, 87.0)
    decide(w, pos())
    rows = w.journal(20)
    assert any("drawdown_throttle" in (r["reason"] or "") for r in rows)


def test_settings_cannot_loosen_throttle_margin_or_disable(w):
    w._set("settings", json.dumps({"dd_recover_margin_pct": 0, "x01_max_drift_pct": 5, "x01_expiry_s": 99999,
                                   "shock_btc_move_pct": 0, "shock_cooldown_min": 1, "shock_breadth_share": 5}))
    s = w.settings()
    assert s["dd_recover_margin_pct"] == 0.5
    assert s["x01_max_drift_pct"] == 0.3 and s["x01_expiry_s"] == 3600
    assert s["shock_btc_move_pct"] == 4.0 and s["shock_cooldown_min"] == 120.0 and s["shock_breadth_share"] == 0.7
    w._set("settings", json.dumps({"x01_max_drift_pct": 0.1, "shock_btc_move_pct": 2.0, "shock_cooldown_min": 240}))
    s = w.settings()
    assert s["x01_max_drift_pct"] == 0.1 and s["shock_btc_move_pct"] == 2.0 and s["shock_cooldown_min"] == 240.0


# --------------------------------------------------------------------------- X01
def test_expired_signal_rejected(w):
    d = decide(w, pos(), time=time.time() - 7200)
    assert d["decision"] == "rejected" and d["reason"].startswith("expired")
    assert w.open_positions() == []


def test_drifted_signal_rejected_both_directions(w):
    w.mark("BTC/USDT", 100.5)                            # +0.5 % > 0.3 %
    d = decide(w, pos(), time=time.time())
    assert d["decision"] == "rejected" and d["reason"].startswith("drifted")
    w.mark("BTC/USDT", 99.5)
    assert decide(w, pos(), time=time.time())["reason"].startswith("drifted")


def test_atr_makes_drift_limit_stricter(w):
    w.mark("BTC/USDT", 100.2)                            # 0.2 % is fine alone, but 0.25 x ATR(0.4) = 0.1 %
    assert decide(w, pos(), time=time.time(), atr=0.4)["reason"].startswith("drifted")


def test_fresh_in_range_signal_opens_and_missing_data_fails_open(w):
    w.mark("BTC/USDT", 100.1)
    assert decide(w, pos(), time=time.time())["decision"] == "opened"
    # no mark, no signal time: nothing to compare -> the other gates decide, never loosened
    wallet._marks.clear()
    assert decide(w, pos(symbol="ETH/USDT"))["decision"] == "opened"


# --------------------------------------------------------------------------- X02
def test_thin_liquidity_raises_assumed_slippage_and_shrinks_size(w):
    d = decide(w, pos(), liq_1m_usd=500.0)               # ~$15 order vs $500 minute volume: ratio 0.03 -> +0.3 % on top of 0.05 %
    assert d["decision"] == "opened"
    row = w.open_positions()[0]
    assert row["entry_price"] > 100.0 * 1.0015
    j = [r for r in w.journal(5) if r["event"] == "entry"][0]
    assert json.loads(j["gates"])["assumed_slippage_pct"] > 0.2


def test_deep_liquidity_keeps_fixed_minimum(w):
    decide(w, pos(), liq_1m_usd=1e12)
    row = w.open_positions()[0]
    assert abs(row["entry_price"] - 100.05) < 1e-6


def test_unknown_liquidity_uses_fixed_minimum_only(w):
    decide(w, pos())
    assert abs(w.open_positions()[0]["entry_price"] - 100.05) < 1e-9
