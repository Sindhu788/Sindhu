"""Master plan V3 L1 / L2 / X10 wiring: tags stored, lesson gate + owner approval, decay warning, edge report section."""
from paper_trading import learning_wiring as lw, edge_report


def test_tags_stored_once_for_losing_trade_only(test_db):
    t = {"entry": 100.0, "exit": 90.0, "stop": 90.0, "target": 120.0, "pnl": -1.0, "exit_reason": "stop"}
    assert lw.record_close_tags("research", "p1", t, "s1", lowest=89.0, highest=100.0) is not None
    lw.record_close_tags("research", "p1", t, "s1", lowest=89.0, highest=100.0)       # duplicate: ignored
    assert lw.record_close_tags("research", "p2", dict(t, pnl=2.0), "s1") == []        # winner: no tags
    share = lw.tag_loss_share()
    assert share["n_losses"] == 1
    assert abs(sum(1 for v in share["share"].values() if v > 0) - 1) <= 1


def test_tagging_never_raises(test_db):
    assert lw.record_close_tags("research", None, {}, None) is None
    assert lw.record_close_tags("research", "x", {"pnl": -1.0}, None) is None        # missing entry -> swallowed


def test_edge_report_shows_loss_share_sentence(test_db):
    lw.record_close_tags("wallet", "w1", {"entry": 100.0, "exit": 95.0, "stop": 94.0, "target": 110.0, "pnl": -1.0, "exit_reason": "stop"},
                         "s1", lowest=99.0, highest=100.0)
    md = edge_report.render_markdown({}, "2026-11-08T00:00:00Z")
    assert "Loss share by mistake tag" in md and "Most losses are NORMAL_LOSS" in md and "NORMAL_LOSS: 100.0%" in md


def test_edge_report_without_tags_is_not_verified(test_db):
    assert "NOT VERIFIED" in edge_report.render_markdown({}, "t", loss_tags={"share": {}, "n_losses": 0})


def _seed(storage_mod, n, sid="s1", sym="BTC/USDT", pct=-1.0):
    pass


def test_lesson_needs_gate_and_approval(test_db, monkeypatch):
    from data_engine import storage
    closed = [{"pnl_pct": -3.0 + (i % 2) * 0.1, "symbol": "BTC/USDT", "market_state": "trend", "session": "us"} for i in range(40)]
    closed += [{"pnl_pct": 1.0 + (i % 5) * 0.2, "symbol": "ETH/USDT", "market_state": "range", "session": "asia"} for i in range(60)]
    monkeypatch.setattr(storage, "list_closed_paper_positions", lambda limit=0, strategy_id=None, **k: closed)
    assert lw.lesson_allowed("s1", "BTC/USDT", "trend", "us") is False               # SUGGESTION but no owner approval
    assert lw.approve_lesson(lw.lesson_key("s1", "BTC/USDT", "trend", "us"), "owner")
    assert lw.lesson_allowed("s1", "BTC/USDT", "trend", "us") is True
    assert lw.approve_lesson("x", "") is False


def test_lesson_insufficient_evidence_blocked_even_if_approved(test_db, monkeypatch):
    from data_engine import storage
    closed = [{"pnl_pct": -3.0, "symbol": "BTC/USDT", "market_state": "trend", "session": "us"} for _ in range(10)]
    monkeypatch.setattr(storage, "list_closed_paper_positions", lambda limit=0, strategy_id=None, **k: closed)
    lw.approve_lesson(lw.lesson_key("s1", "BTC/USDT", "trend", "us"), "owner")
    assert lw.lesson_allowed("s1", "BTC/USDT", "trend", "us") is False


def test_lesson_errors_mean_blocked(monkeypatch):
    from data_engine import storage
    monkeypatch.setattr(storage, "list_closed_paper_positions", lambda **k: 1 / 0)
    assert lw.lesson_allowed("s1", "a", "b", "c") is False


def test_decay_warning_fires_alert_once_and_never_pauses():
    lw._decay_monitors.clear()
    good = [{"strategy_id": "sd", "pnl_pct": 2.0 + (i % 3) * 0.1} for i in range(60)]
    bad = [{"strategy_id": "sd", "pnl_pct": -1.0} for i in range(30)]
    calls = []
    lw.run_decay_checks(good + bad, alert=lambda *a: calls.append(a))
    lw.run_decay_checks(good + bad, alert=lambda *a: calls.append(a))                # 2nd check -> weak streak 2; alert once overall
    assert len(calls) == 1 and calls[0][2] == "WARN" and "sd" in calls[0][0]


def test_decay_ok_no_alert():
    lw._decay_monitors.clear()
    calls = []
    ok = [{"strategy_id": "so", "pnl_pct": 1.0 + (i % 4) * 0.5} for i in range(60)]
    res = lw.run_decay_checks(ok, alert=lambda *a: calls.append(a))
    assert res["so"]["status"] == "OK" and not calls
