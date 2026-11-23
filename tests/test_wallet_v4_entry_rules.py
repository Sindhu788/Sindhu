"""Master plan V4 X2-X6 through wallet.offer/settle: stop-loss cooldown, news blackout, top-20 / pump coin filter, decay halve -> pause,
weekend / thin-volume size cut. All stricter only; MAIN_WALLET defaults unchanged."""
import json
import time
from datetime import datetime, timezone

import pytest

from paper_trading import entry_rules_v4 as er
from paper_trading import wallet


@pytest.fixture
def w(test_db, monkeypatch, tmp_path):
    wallet._reset_for_tests()
    from paper_trading import kill_switch, telegram_bot, shock_watch
    shock_watch._reset_for_tests()
    monkeypatch.setattr(kill_switch, "is_active", lambda: False)
    monkeypatch.setattr(telegram_bot, "validation_class", lambda sid: "ROBUST")
    monkeypatch.setenv("SINDHU_MACRO_EVENTS_FILE", str(tmp_path / "no_events.json"))
    wallet.ensure()
    yield wallet
    wallet._reset_for_tests()
    shock_watch._reset_for_tests()


_n = [0]


def pos(symbol="BTC/USDT", entry=100.0, stop=92.0, strategy="s1", tf="1h"):
    _n[0] += 1
    return {"id": f"v4x{_n[0]}", "symbol": symbol, "entry_price": entry, "stop_loss": stop, "take_profit": entry * 1.1, "direction": "long",
            "strategy_id": strategy, "strategy_name": strategy, "exchange": "okx", "timeframe": tf, "confidence": 60}


def decide(w, p, now=None, **sig):
    w.offer(p, {"entry_price": p["entry_price"]}, {})
    if sig:
        w._offers[-1]["sig"] = dict(w._offers[-1]["sig"], **sig)
    return w.settle(now=now)[0]


def test_main_wallet_defaults_unchanged():
    assert wallet.DEFAULTS == {
        "risk_per_trade_pct": 1.0, "max_open_positions": 4, "same_coin_cap": 5, "min_notional_usd": 5.0,
        "fee_pct": 0.10, "slippage_pct": 0.05, "daily_loss_limit_pct": 5.0, "duplicate_window_min": 60,
        "auto_pause_min_trades": 20, "auto_pause_pf_below": 0.9, "auto_pause_dd_contribution_pct": 3.0, "long_only": True,
        "max_position_pct": 15.0, "x01_expiry_s": 3600, "x01_max_drift_pct": 0.3,
        "shock_btc_move_pct": 4.0, "shock_breadth_share": 0.7, "shock_breadth_move_pct": 5.0, "shock_cooldown_min": 120.0,
        "dd_recover_margin_pct": 1.0}
    assert wallet.START_BALANCE == 100.0
    assert er.X5_FACTOR <= 1.0 and er.X6_FACTOR <= 1.0


# ---------------------------------------------------------------- X2
def test_cooldown_table():
    assert er.cooldown_s("1h") == 6 * 3600 and er.cooldown_s("1d") == 24 * 3600
    assert er.cooldown_s("15m") == 90 * 60 and er.cooldown_s("1m") == 3600 and er.cooldown_s("4h") == 24 * 3600
    assert er.cooldown_s("weird") == 6 * 3600


def _open_then_close(w, reason, tf="1h", symbol="BTC/USDT"):
    p = pos(symbol=symbol, tf=tf)
    assert decide(w, p)["decision"] == "opened"
    w.on_research_close(p, 93.0 if reason == "stop_loss" else 110.0, reason)


def test_stop_loss_starts_cooldown_for_that_coin_only(w):
    _open_then_close(w, "stop_loss")
    t = time.time()
    d = decide(w, pos(), now=t + 2 * 3600)                         # past the 60 min duplicate guard, inside the 6 h cooldown
    assert d["decision"] == "rejected" and d["reason"].startswith("x2_cooldown")
    assert decide(w, pos(symbol="ETH/USDT"), now=t + 2 * 3600)["decision"] == "opened"     # other coin unaffected
    assert decide(w, pos(), now=t + 6 * 3600 + 120)["decision"] == "opened"                 # after the cooldown


def test_daily_strategy_cooldown_is_24h(w):
    _open_then_close(w, "stop_loss", tf="1d")
    t = time.time()
    assert decide(w, pos(tf="1h"), now=t + 12 * 3600)["reason"].startswith("x2_cooldown")   # longer timeframe counts
    assert decide(w, pos(tf="1h"), now=t + 24 * 3600 + 120)["decision"] == "opened"


def test_take_profit_does_not_start_cooldown(w):
    _open_then_close(w, "take_profit")
    assert decide(w, pos(), now=time.time() + 2 * 3600)["decision"] == "opened"


# ---------------------------------------------------------------- X3
def test_news_blackout_blocks_wallet_entry(w, tmp_path, monkeypatch):
    now = time.time()
    f = tmp_path / "events.json"
    ev = datetime.fromtimestamp(now + 600, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    f.write_text(json.dumps({"source": "owner test", "last_updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                             "events": [{"name": "US CPI", "time_utc": ev}]}), encoding="utf-8")
    monkeypatch.setenv("SINDHU_MACRO_EVENTS_FILE", str(f))
    d = decide(w, pos(), now=now)
    assert d["decision"] == "rejected" and "x3_news_blackout" in d["reason"] and "US CPI" in d["reason"]
    assert decide(w, pos(symbol="ETH/USDT"), now=now + 4 * 3600)["decision"] == "opened"     # after the window


def test_no_events_file_means_no_blackout(w):
    assert decide(w, pos())["decision"] == "opened"


# ---------------------------------------------------------------- X4
def _tickers(extra=None):
    rows = {f"C{i:02d}/USDT": {"price": 1.0, "change_pct": 1.0, "volume": 1e9 - i * 1e7} for i in range(25)}
    rows["USDC/USDT"] = {"price": 1.0, "change_pct": 0.0, "volume": 5e10}          # stable coin: not ranked
    rows.update(extra or {})
    return rows


def test_coin_outside_top20_blocked_inside_allowed(w):
    er.remember_tickers(_tickers())
    assert decide(w, pos(symbol="C03/USDT"))["decision"] == "opened"
    assert decide(w, pos(symbol="C19/USDT"))["decision"] == "opened"                # rank 20 (stable coin skipped)
    d = decide(w, pos(symbol="C22/USDT"))
    assert d["decision"] == "rejected" and "top 20" in d["reason"]


def test_pump_on_thin_volume_blocked(w):
    er.remember_tickers(_tickers({"C05/USDT": {"price": 1.0, "change_pct": 55.0, "volume": 5e6}}))
    d = decide(w, pos(symbol="C05/USDT"))
    assert d["decision"] == "rejected" and "pump" in d["reason"]


def test_big_move_on_deep_volume_and_unknown_data_allowed(w):
    er.remember_tickers(_tickers({"C01/USDT": {"price": 1.0, "change_pct": 55.0, "volume": 9e8}}))
    assert decide(w, pos(symbol="C01/USDT"))["decision"] == "opened"
    er._reset_for_tests()
    assert decide(w, pos(symbol="NEWCOIN/USDT"))["decision"] == "opened"           # no ticker data -> allowed (fail-soft)


# ---------------------------------------------------------------- X5
WARN = {"status": "DECAY_WARNING", "n": 40, "recent_pf": 0.6, "long_pf": 1.5}


def test_decay_halves_then_pauses_and_never_unpauses(w):
    alerts = []
    al = lambda *a: alerts.append(a)
    assert w.note_decay("s1", WARN, alert=al) == "halve"
    assert decide(w, pos())["decision"] == "opened"
    assert abs(w.open_positions()[0]["risk_usd"] - 0.5) < 0.02
    assert w.note_decay("s1", WARN, alert=al) is None
    assert w.note_decay("s1", WARN, alert=al) == "pause"                          # 3 checks in a row
    assert "s1" in w.paused() and alerts and "paused" in alerts[-1][0]
    d = decide(w, pos(symbol="ETH/USDT"))
    assert d["decision"] == "rejected" and "paused" in d["reason"]
    w.note_decay("s1", {"status": "OK", "n": 41})                                 # warning cleared ...
    assert "s1" in w.paused()                                                     # ... but never un-paused automatically
    assert w.unpause("s1")


def test_decay_getting_worse_pauses_early(w):
    w.note_decay("s2", WARN, alert=lambda *a: None)
    assert w.note_decay("s2", dict(WARN, recent_pf=0.4), alert=lambda *a: None) == "pause"
    assert "s2" in w.paused()


def test_decay_cleared_restores_full_risk(w):
    w.note_decay("s3", WARN, alert=lambda *a: None)
    w.note_decay("s3", {"status": "OK", "n": 41})
    assert decide(w, pos(strategy="s3"))["decision"] == "opened"
    assert abs(w.open_positions()[0]["risk_usd"] - 1.0) < 0.02


def test_run_decay_checks_feeds_the_wallet(w, monkeypatch):
    from paper_trading import learning_v3, learning_wiring
    monkeypatch.setattr(learning_v3.DecayMonitor, "check", lambda self, rets: dict(WARN))
    learning_wiring._decay_monitors.clear()
    sent = []
    learning_wiring.run_decay_checks([{"strategy_id": "s9", "pnl_pct": 1.0}] * 3, alert=lambda *a: sent.append(a))
    assert wallet.decay_state()["s9"]["status"] == "DECAY_WARNING"
    assert any("halved" in str(a[1]) for a in sent)
    learning_wiring._decay_monitors.clear()


# ---------------------------------------------------------------- X6
def test_weekend_halves_size(w, monkeypatch):
    monkeypatch.setattr(er, "is_weekend", er._is_weekend_real)
    sat = datetime(2026, 11, 14, 12, 0, tzinfo=timezone.utc).timestamp()
    assert er.is_weekend(sat) and not er.is_weekend(sat - 2 * 86400)
    assert decide(w, pos(), now=sat)["decision"] == "opened"
    assert abs(w.open_positions()[0]["risk_usd"] - 0.5) < 0.02
    j = [r for r in w.journal(5) if r["event"] == "entry"][0]
    assert json.loads(j["gates"])["x6_size_factor"] == 0.5


def test_thin_minute_volume_halves_size_deep_does_not(w):
    assert decide(w, pos(), liq_1m_usd=1e12)["decision"] == "opened"
    assert abs(w.open_positions()[0]["risk_usd"] - 1.0) < 0.02
    assert decide(w, pos(symbol="ETH/USDT"), liq_1m_usd=3000.0)["decision"] == "opened"
    eth = [p for p in w.open_positions() if p["symbol"] == "ETH/USDT"][0]
    assert eth["risk_usd"] < 0.55


def test_x6_never_larger():
    for liq in (None, 0, 1.0, 4999, 5000, 1e12):
        f, _ = er.x6_factor(datetime(2026, 11, 10, tzinfo=timezone.utc).timestamp(), liq)
        assert f <= 1.0
