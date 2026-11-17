"""Prompt 1 (16 Nov 2026) loss-stopping gates for MAIN_WALLET: F1 class shadow, F2 regime, F3 net RR / min target, F4 coin allowlist,
F5 timeframes, F6 wallet-level pause, F7 idle state, F8 epoch restart. Test-only module name prefix test_p1_ keeps the gates ON (conftest)."""
import json
import uuid

import pytest

from paper_trading import config_v4, p1_gates as g, wallet


@pytest.fixture
def w(test_db, monkeypatch):
    wallet._reset_for_tests()
    config_v4._reset_for_tests()
    from paper_trading import kill_switch, telegram_bot
    monkeypatch.setattr(kill_switch, "is_active", lambda: False)
    classes = {"rob": "ROBUST", "fra": "FRAGILE", "ins": "INSUFFICIENT_DATA"}
    monkeypatch.setattr(telegram_bot, "validation_class", lambda sid: classes.get(sid, "FAILED"))
    monkeypatch.setattr(g, "btc_state", lambda ex, now=None: "ranging")
    monkeypatch.setattr(g, "btc_vs_ma", lambda ex, now=None: (110.0, 100.0))
    monkeypatch.setattr(g, "atr_pct", lambda pos, now=None: 2.0)
    wallet.ensure()
    yield wallet
    wallet._reset_for_tests()
    config_v4._reset_for_tests()


_n = [0]


def pos(symbol="BTC/USDT", entry=100.0, stop=95.0, target=112.0, strategy="fra", tf="4h", state="ranging", direction="long"):
    _n[0] += 1
    return {"id": f"p{_n[0]}", "symbol": symbol, "entry_price": entry, "stop_loss": stop, "take_profit": target, "direction": direction,
            "strategy_id": strategy, "strategy_name": strategy, "exchange": "okx", "timeframe": tf, "market_state": state, "confidence": 60}


def decide(w, p):
    w.offer(p)
    return w.settle()[0]


def journal_rows(w, event):
    return [r for r in w._rows("SELECT * FROM wallet_journal WHERE wallet_id = ? AND event = ?", (w.WALLET_ID, event))]


# ------------------------------------------------------------------ config (stricter only)
def test_config_defaults_and_stricter_only(tmp_path, monkeypatch):
    d = config_v4.defaults()
    assert d["main_wallet_allowed_timeframes"] == ["4h", "1d"] and d["main_wallet_allowed_validation_classes"] == ["ROBUST", "FRAGILE"]
    assert d["p1_min_target_pct"] == 1.0 and d["p1_min_net_rr"] == 2.0 and d["p1_wallet_pause_min_trades"] == 20 and d["p1_wallet_pause_pf_below"] == 0.9
    v, problems = config_v4.validate({"main_wallet_allowed_timeframes": ["4h", "1d", "15m"], "p1_min_net_rr": 1.5, "p1_min_target_pct": 0.5,
                                      "p1_wallet_pause_min_trades": 40, "p1_wallet_pause_pf_below": 0.5, "main_wallet_coin_allowlist": ["DOGE/USDT"]})
    assert v["main_wallet_allowed_timeframes"] == ["4h", "1d"] and v["p1_min_net_rr"] == 2.0 and v["p1_min_target_pct"] == 1.0
    assert v["p1_wallet_pause_min_trades"] == 20 and v["p1_wallet_pause_pf_below"] == 0.9 and v["main_wallet_coin_allowlist"] == d["main_wallet_coin_allowlist"]
    assert len(problems) == 6
    v, problems = config_v4.validate({"main_wallet_allowed_timeframes": ["1d"], "p1_min_net_rr": 3.0, "p1_wallet_pause_min_trades": 10,
                                      "main_wallet_allowed_validation_classes": []})
    assert v["main_wallet_allowed_timeframes"] == ["1d"] and v["p1_min_net_rr"] == 3.0 and v["p1_wallet_pause_min_trades"] == 10
    assert v["main_wallet_allowed_validation_classes"] == [] and problems == []


def test_config_file_override_applies(tmp_path, monkeypatch):
    f = tmp_path / "c.json"
    f.write_text(json.dumps({"main_wallet_allowed_timeframes": ["1d"]}))
    monkeypatch.setenv("SINDHU_CONFIG_V4", str(f))
    config_v4._reset_for_tests()
    assert g.check_timeframe("4h")[0] is False and g.check_timeframe("1d")[0] is True
    config_v4._reset_for_tests()


# ------------------------------------------------------------------ F1 / F5 / F4 shadow
@pytest.mark.parametrize("sid,cls", [("failed_one", "FAILED"), ("ins", "INSUFFICIENT_DATA"), ("unlisted", "FAILED")])
def test_f1_non_allowed_class_goes_to_shadow(w, sid, cls):
    d = decide(w, pos(strategy=sid))
    assert d["decision"] == "shadow" and d["code"] == "SHADOW_VALIDATION_CLASS"
    assert w.open_positions() == [] and w.cash() == 100.0
    row = journal_rows(w, "shadow")[-1]
    assert row["reason"].startswith("SHADOW_VALIDATION_CLASS") and json.loads(row["gates"])["p1_code"] == "SHADOW_VALIDATION_CLASS"


def test_f1_allowed_classes_pass_the_class_gate(w):
    for sid in ("rob", "fra"):
        assert g.check_validation_class({"rob": "ROBUST", "fra": "FRAGILE"}[sid])[0] is True
    d = decide(w, pos(strategy="rob"))
    assert d["decision"] == "opened"


@pytest.mark.parametrize("tf", ["1m", "5m", "15m", "1h"])
def test_f5_short_timeframes_are_shadow_only(w, tf):
    d = decide(w, pos(tf=tf))
    assert d["decision"] == "shadow" and d["code"] == "SHADOW_TIMEFRAME" and w.open_positions() == []


@pytest.mark.parametrize("tf", ["4h", "1d"])
def test_f5_4h_and_1d_pass(w, tf):
    assert decide(w, pos(tf=tf))["decision"] == "opened"


@pytest.mark.parametrize("sym,ok", [("BTC/USDT", True), ("ETHUSDT", True), ("avax-usdt", True), ("DOGE/USDT", False), ("PEPE/USDT", False),
                                    ("HYPE/USDT", False), ("NFT/USDT", False)])
def test_f4_coin_allowlist(sym, ok):
    assert g.check_coin(sym)[0] is ok


def test_f4_off_list_coin_is_shadow_in_the_wallet(w):
    d = decide(w, pos(symbol="PEPE/USDT"))
    assert d["decision"] == "shadow" and d["code"] == "SHADOW_COIN" and w.open_positions() == []


# ------------------------------------------------------------------ F2 regime
@pytest.mark.parametrize("state,code", [("trending_down", "REGIME_DOWN"), ("volatile", "REGIME_VOLATILE")])
def test_f2_coin_state_blocks_long(w, state, code):
    d = decide(w, pos(state=state))
    assert d["decision"] == "rejected" and d["reason"].startswith(code) and w.open_positions() == []
    assert json.loads(journal_rows(w, "reject")[-1]["gates"])["coin_state"] == state


@pytest.mark.parametrize("state,code", [("trending_down", "REGIME_DOWN"), ("volatile", "REGIME_VOLATILE")])
def test_f2_btc_state_blocks_long(w, monkeypatch, state, code):
    monkeypatch.setattr(g, "btc_state", lambda ex, now=None: state)
    d = decide(w, pos())
    assert d["decision"] == "rejected" and d["reason"].startswith(code) and "BTC" in d["reason"]


def test_f2_btc_below_200d_blocks_long(w, monkeypatch):
    monkeypatch.setattr(g, "btc_vs_ma", lambda ex, now=None: (99.0, 100.0))
    d = decide(w, pos())
    assert d["decision"] == "rejected" and d["reason"].startswith("BTC_BELOW_200D")
    assert w.cash() == 100.0                       # wallet stays in cash


def test_f2_btc_exactly_at_the_average_is_allowed(w, monkeypatch):
    monkeypatch.setattr(g, "btc_vs_ma", lambda ex, now=None: (100.0, 100.0))
    assert decide(w, pos())["decision"] == "opened"


def test_f2_missing_btc_average_fails_closed(w, monkeypatch):
    monkeypatch.setattr(g, "btc_vs_ma", lambda ex, now=None: None)
    d = decide(w, pos())
    assert d["decision"] == "rejected" and d["reason"].startswith("REGIME_DATA_MISSING")


def test_f2_ranging_and_trending_up_pass(w):
    for st in ("ranging", "trending_up", "breakout"):
        assert g.check_regime("okx", "BTC/USDT", st, 1.0)[0] is True


def test_btc_ma_uses_closed_daily_candles_only(monkeypatch):
    import pandas as pd
    g._cache.clear()
    now = 1_800_000_000.0
    day = 86_400
    start = (int(now) // day) * day - 210 * day
    idx = pd.to_datetime([(start + i * day) * 1000 for i in range(211)], unit="ms", utc=True)   # last candle = today (unfinished)
    df = pd.DataFrame({"close": [100.0] * 210 + [1.0]}, index=idx)
    monkeypatch.setattr("data_engine.resample.get_ohlcv", lambda *a, **k: df)
    last, ma = g.btc_vs_ma("okx", now)
    assert last == 100.0 and ma == 100.0           # the unfinished 1.0 candle is dropped
    g._cache.clear()


# ------------------------------------------------------------------ F3 net RR / minimum target
def rr(entry=100.0, stop=95.0, target=112.0, atr=2.0):
    return g.check_rr({"entry_price": entry, "stop_loss": stop, "take_profit": target}, 0.10, 0.05, atr)


def test_f3_cost_is_30_bps_round_trip():
    ok, code, reason, inp = rr()
    assert ok and inp["round_trip_cost_pct"] == 0.3 and inp["net_rr"] == pytest.approx((12 - 0.3) / (5 + 0.3), abs=1e-3)


def test_f3_target_below_the_cost_floor_is_rejected():
    # floor = max(1.0 %, 4 x 0.30 % = 1.2 %, 1.5 x ATR): the 1.2 % cost floor is the binding one here
    for tgt in (100.99, 101.19, 101.1):
        ok, code, reason, inp = rr(target=tgt, stop=99.0, atr=0.1)
        assert (ok, code) == (False, "REJECT_MIN_TARGET") and inp["min_target_pct"] == 1.2 and reason.startswith("REJECT_MIN_TARGET")


def test_f3_target_rule_and_rr_rule_are_separate():
    ok, code, _, inp = rr(target=101.25, stop=99.5, atr=0.1)       # target 1.25 % passes the floor, net RR (1.25-.3)/(.5+.3)=1.19 does not
    assert (ok, code) == (False, "REJECT_RR_NET") and inp["min_target_pct"] == 1.2 and inp["net_rr"] == pytest.approx(1.1875)


def test_f3_atr_floor_dominates_when_volatile():
    ok, code, _, inp = rr(target=104.0, stop=99.0, atr=3.0)        # 1.5 x 3 % = 4.5 % floor
    assert (ok, code) == (False, "REJECT_MIN_TARGET") and inp["min_target_pct"] == 4.5
    assert rr(target=104.51, stop=99.0, atr=3.0)[0] is True


def test_f3_net_rr_boundary_two():
    assert rr(target=104.95, stop=98.0, atr=1.0)[0] is True        # (4.95-.3)/(2+.3) = 2.02
    ok, code, _, inp = rr(target=104.85, stop=98.0, atr=1.0)       # 1.98
    assert (ok, code) == (False, "REJECT_RR_NET") and inp["net_rr"] == pytest.approx(1.978, abs=1e-3)


def test_f3_unknown_atr_or_missing_levels_fail_closed():
    assert rr(atr=None)[1] == "REJECT_MIN_TARGET"
    assert g.check_rr({"entry_price": 100, "stop_loss": None, "take_profit": 110}, 0.1, 0.05, 2.0)[1] == "REJECT_MIN_TARGET"


def test_f3_levels_are_never_stretched(w):
    p = pos(entry=100.0, stop=98.0, target=102.0)                    # tiny target: rejected as it is
    d = decide(w, p)
    assert d["decision"] == "rejected" and d["reason"].startswith("REJECT_MIN_TARGET")
    assert p["take_profit"] == 102.0 and w.open_positions() == []


def test_f3_config_override_is_stricter_only(monkeypatch):
    monkeypatch.setattr(config_v4, "get", lambda k: {"p1_min_target_pct": 1.0, "p1_min_target_cost_mult": 4.0, "p1_min_target_atr_mult": 1.5,
                                                   "p1_min_net_rr": 3.0}[k])
    assert rr(target=112.0, stop=95.0)[1] == "REJECT_RR_NET"        # net RR 2.2 < 3.0


def test_rejection_stats_count_each_code(w, monkeypatch):
    decide(w, pos(strategy="nope"))
    decide(w, pos(state="trending_down"))
    decide(w, pos(entry=100.0, stop=98.0, target=102.0))
    st = w.gate_stats()
    assert st["shadow"] == {"SHADOW_VALIDATION_CLASS": 1} and st["rejected"] == {"REGIME_DOWN": 1, "REJECT_MIN_TARGET": 1} and st["entries"] == 0


# ------------------------------------------------------------------ a signal that passes everything
def test_everything_passes_opens_and_journals_inputs(w):
    d = decide(w, pos())
    assert d["decision"] == "opened" and len(w.open_positions()) == 1
    gates = json.loads(journal_rows(w, "entry")[-1]["gates"])
    assert gates["p1"] == "passed" and gates["net_rr"] > 2.0 and gates["round_trip_cost_pct"] == 0.3


def test_old_rules_still_apply_after_p1(w):
    p = pos(strategy="fra", symbol="BTC/USDT")
    p["direction"] = "short"
    assert decide(w, p)["decision"] == "rejected"                   # long-only (pre-existing gate)


# ------------------------------------------------------------------ F6 wallet-level pause
def put_closed(w, pnl, strategy, minute, wallet_id=None):
    with w.storage.get_conn() as conn:
        conn.execute("INSERT INTO wallet_positions (id, wallet_id, research_position_id, strategy_id, strategy_name, validation_class, exchange, "
                     "symbol, timeframe, side, entry_price, qty, notional, fee_entry, stop_loss, take_profit, risk_usd, opened_at, status, "
                     "exit_price, fee_exit, pnl, closed_at, close_reason) VALUES (?, ?, ?, ?, ?, 'FAILED', 'okx', 'BTC/USDT', '15m', 'long', 100, 0.1, "
                     "10, 0.01, 95, 105, 1, ?, 'closed', 100, 0.01, ?, ?, 'stop_loss')",
                     (uuid.uuid4().hex, wallet_id or w.WALLET_ID, "r" + uuid.uuid4().hex[:6], strategy, strategy,
                      f"2026-11-10T00:{minute % 60:02d}:00+00:00", pnl, f"2026-11-{10 + minute // 60:02d}T{(minute // 60) % 24:02d}:{minute % 60:02d}:30+00:00"))


def real_case_pnls():
    """The data of 15 Nov 2026: 62 closed trades, 13 wins, profit factor 0.14, spread over 16 strategies (at most 10 each)."""
    wins = [0.108] * 13                                              # 1.40 gained
    losses = [-0.2020] * 49                                          # 9.90 lost  -> PF 0.1414
    seq, wi, li = [], 0, 0
    for i in range(62):                                              # one win about every 4.8 trades
        if i % 5 == 4 and wi < 13:
            seq.append(wins[wi]); wi += 1
        elif li < 49:
            seq.append(losses[li]); li += 1
        else:
            seq.append(wins[wi]); wi += 1
    return seq


def test_f6_real_failing_case_is_caught_at_trade_20(w):
    pnls = real_case_pnls()
    assert len(pnls) == 62 and sum(1 for p in pnls if p > 0) == 13
    pf_all = sum(p for p in pnls if p > 0) / -sum(p for p in pnls if p <= 0)
    assert 0.13 < pf_all < 0.15
    paused_at = None
    for i, p in enumerate(pnls, start=1):
        put_closed(w, p, f"s{i % 16}", i)                            # 16 strategies: never 20 trades per strategy (the old A12 rule never fired)
        if w._review_wallet():
            paused_at = i
            break
    assert paused_at == 20
    assert max(len(w.closed_positions(f"s{k}")) for k in range(16)) < 20       # why the per-strategy rule stayed silent
    assert w.wallet_pause_state()["trades"] == 20 and w.wallet_pause_state()["pf"] < 0.9
    assert journal_rows(w, "pause")[-1]["reason"].startswith("WALLET_PAUSED")


def test_f6_not_before_20_trades_and_not_when_pf_ok(w):
    for i in range(19):
        put_closed(w, -0.2, "a", i)
    assert w._review_wallet() is None and w.wallet_pause_state() is None        # 19 trades: too early
    w2 = w
    put_closed(w2, 5.0, "a", 30)                                                  # 20th trade, a big win: PF = 5.0/3.8 = 1.3
    assert w._review_wallet() is None and w.wallet_pause_state() is None


def test_f6_pf_exactly_0_9_does_not_pause(w):
    for i in range(10):
        put_closed(w, 0.9 / 10, "a", i)                                           # 0.9 gained over 10 wins
    for i in range(10):
        put_closed(w, -0.1, "a", 20 + i)                                          # 1.0 lost over 10 losses -> PF 0.9
    assert w._review_wallet() is None


def test_f6_paused_wallet_blocks_entries_until_the_owner_acknowledges(w):
    for i in range(20):
        put_closed(w, -0.2 if i % 4 else 0.05, f"s{i % 16}", i)
    assert w._review_wallet()
    d = decide(w, pos())
    assert d["decision"] == "rejected" and d["reason"].startswith("WALLET_PAUSED") and w.open_positions() == []
    assert w.idle_state()["state"] == "PAUSED"
    assert w.resume_wallet("owner read the report") is True and w.wallet_pause_state() is None
    assert decide(w, pos())["decision"] == "opened"
    assert w._review_wallet() is None                                              # window restarted: the old 20 trades do not count again
    assert w.resume_wallet() is False                                              # nothing to resume


def test_f6_pause_sends_an_alert_and_is_idempotent(w, monkeypatch):
    sent = []
    from paper_trading import alert_hooks
    monkeypatch.setattr(alert_hooks, "fire", lambda title, body="", level=None: sent.append((title, level)) or True)
    for i in range(20):
        put_closed(w, -0.2, f"s{i % 16}", i)
    assert w._review_wallet() and w._review_wallet() is None
    assert sent == [("MAIN_WALLET paused", "CRITICAL")]


def test_f6_on_research_close_triggers_the_review(w, monkeypatch):
    for i in range(19):
        put_closed(w, -0.2, f"s{i % 16}", i)
    # open one position through the wallet, close it at a loss -> the 20th closed trade
    w.settle()
    monkeypatch.setattr(g, "ENABLED", False)                                       # open it without the new gates
    p = pos(strategy="x", tf="15m")
    decide(w, p)
    monkeypatch.setattr(g, "ENABLED", True)
    assert len(w.open_positions()) == 1
    w.on_research_close(p, 90.0, "stop_loss")
    assert w.wallet_pause_state() is not None


# ------------------------------------------------------------------ F7 idle state
def test_f7_states(w, monkeypatch):
    monkeypatch.setattr(wallet, "eligible_strategy_count", lambda: 0)
    assert w.idle_state()["state"] == "NO_ELIGIBLE_STRATEGY"
    monkeypatch.setattr(wallet, "eligible_strategy_count", lambda: 1)
    assert w.idle_state() == {"state": "ACTIVE", "reason": "1 eligible strategies; waiting for a signal that passes every gate", "idle": False}
    monkeypatch.setattr(g, "btc_state", lambda ex, now=None: "trending_down")
    assert w.idle_state()["state"] == "REGIME_DOWN"
    monkeypatch.setattr(g, "btc_state", lambda ex, now=None: "volatile")
    assert w.idle_state()["state"] == "VOLATILE"
    monkeypatch.setattr(g, "btc_state", lambda ex, now=None: "ranging")
    monkeypatch.setattr(g, "btc_vs_ma", lambda ex, now=None: (90.0, 100.0))
    s = w.idle_state()
    assert s["state"] == "REGIME_DOWN" and "200-day" in s["reason"]
    monkeypatch.setattr(w, "daily_limit_hit", lambda: (True, 94.0, 100.0))
    assert w.idle_state()["state"] == "DAILY_LOSS_LIMIT"


def test_f7_is_in_the_summary(w):
    s = w.summary()
    assert s["idle"]["state"] in {"NO_ELIGIBLE_STRATEGY", "ACTIVE", "REGIME_DOWN", "VOLATILE"} and s["epoch"] == 2


def test_f7_real_validation_file_has_no_eligible_strategy(w):
    # GRAND2 S2: the 1d Ichimoku was FRAGILE on 5 Nov but its Phase 1 lockbox verdict is FAIL (PF 1.17), so it is FAILED now: nothing is eligible
    assert w.eligible_strategy_count() == 0


# ------------------------------------------------------------------ F8 epoch restart
def fresh_with_history(w, open_one=False):
    """Simulate the production wallet: epoch-1 rows and no epoch key."""
    for i in range(5):
        put_closed(w, -0.3, f"s{i}", i)
    with w.storage.get_conn() as conn:
        conn.execute("DELETE FROM wallet_state WHERE k IN (?, ?)", (f"{w.WALLET_ID}:epoch", f"{w.WALLET_ID}:epoch_started_at"))
        conn.execute("DELETE FROM wallet_state WHERE k = ?", (f"{w.WALLET_ID}:epoch2_pending",))
    w._set("cash", "76.04831176")
    w._epoch_ok[0] = None


def test_f8_archive_and_restart_keeps_every_trade(w):
    fresh_with_history(w)
    before = w._rows("SELECT * FROM wallet_positions")
    assert w.maybe_start_epoch2() is True
    assert w.cash() == 100.0 and w.closed_positions() == [] and w.open_positions() == []
    info = w.epoch_info()
    assert info["epoch"] == 2 and info["archived_epoch1_trades"] == 5 and info["epoch_started_at"]
    after = w._rows("SELECT * FROM wallet_positions")
    assert len(after) == len(before) == 5 and {r["id"] for r in after} == {r["id"] for r in before}      # nothing deleted
    assert {r["wallet_id"] for r in after} == {"MAIN_WALLET#E1"}
    assert w._rows("SELECT v FROM wallet_state WHERE k = 'MAIN_WALLET#E1:cash'")[0]["v"] == "76.04831176"   # old state kept under the archive key
    assert w.maybe_start_epoch2() is False                                                                   # idempotent
    assert journal_rows(w, "info")[-1]["reason"].startswith("EPOCH_2_STARTED")


def test_f8_waits_for_open_positions(w, monkeypatch):
    fresh_with_history(w)
    w._set("cash", "99.0")                                         # keep the drawdown throttle out of this test
    monkeypatch.setattr(g, "ENABLED", False)
    p = pos(strategy="x", tf="15m")
    d = decide(w, p)
    assert d["decision"] == "opened", d
    monkeypatch.setattr(g, "ENABLED", True)
    with w.storage.get_conn() as conn:
        conn.execute("DELETE FROM wallet_state WHERE k = ?", (f"{w.WALLET_ID}:epoch",))
    w._epoch_ok[0] = None
    assert w.maybe_start_epoch2() is False and w.epoch_info()["epoch2_pending"] is True           # open position: no invented exit
    w.on_research_close(p, 101.0, "take_profit")                                                  # last epoch-1 position closes -> epoch 2
    info = w.epoch_info()
    assert info["epoch"] == 2 and w.cash() == 100.0 and info["archived_epoch1_trades"] == 6


def test_f8_a_new_wallet_is_epoch_2(w):
    assert w.epoch_info()["epoch"] == 2 and w.epoch_info()["archived_epoch1_trades"] == 0


def test_failed_btc_reads_are_not_retried_every_call(monkeypatch):
    g._cache.clear()
    calls = []

    def boom(*a, **k):
        calls.append(1)
        raise RuntimeError("no data")
    monkeypatch.setattr("data_engine.resample.get_ohlcv", boom)
    assert g.btc_vs_ma("okx", 1000.0) is None and g.btc_vs_ma("okx", 1100.0) is None
    assert len(calls) == 1                                  # second call inside the 5-minute window does not hit the network
    assert g.btc_vs_ma("okx", 1400.0) is None and len(calls) == 2
    g._cache.clear()
