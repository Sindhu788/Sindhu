"""Master plan V3 O2: daily digest and weekly scorecard verified with stubbed senders (no real Telegram)."""
import os
from datetime import datetime, timezone

import pytest

from data_engine import config as base_config
from paper_trading import alerts_v3 as a
from paper_trading import scorecard, telegram_bot

_SAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "samples")


@pytest.fixture(autouse=True)
def isolated_config(tmp_path, monkeypatch):
    monkeypatch.setattr(base_config, "CONFIG_DIR", str(tmp_path))
    a._last_warn.clear()


def _trades():
    out = []
    for i in range(40):
        out.append({"symbol": "BTCUSDT", "entry": None, "pnl": -2.0 if i % 4 else 1.0, "strategy_id": "s1",
                    "strategy": "Sample Strategy A", "confidence": 60.0, "group": "g"})
    return out


EDGE = {"s1": {"status": "NO EDGE DEMONSTRATED"}, "__SYSTEM__": {"status": "NO EDGE DEMONSTRATED"}}
LIMITS = {"level": "WARN", "reasons": ["memory 430 MB (free plan 512 MB)"]}


def _msg(**kw):
    card = scorecard.build(_trades())
    args = dict(edge=EDGE, drift_line="Drift: 1 of 3 strategies flagged: s1.", limits=LIMITS,
                strategy_counts={"active": 3, "paused": 1}, drift_flagged=["s1"],
                now=datetime(2026, 11, 8, 18, 0, tzinfo=timezone.utc))
    args.update(kw)
    return scorecard.build_weekly_message(card, **args)


def test_weekly_message_content_and_sample():
    m = _msg()
    for part in ("Strategies:", "Closed trades 40", "Edge:", "Drift: 1 of 3", "Limits: WARN", "Top issues:"):
        assert part in m
    assert len([l for l in m.splitlines() if l[:2] in ("1.", "2.", "3.")]) <= 3
    os.makedirs(_SAMPLES, exist_ok=True)
    with open(os.path.join(_SAMPLES, "weekly_scorecard_SAMPLE.txt"), "w", encoding="utf-8") as f:
        f.write("SAMPLE - generated from stubbed data, not real results\n\n" + m + "\n")


def test_weekly_missing_inputs_not_verified_and_no_secrets():
    m = scorecard.build_weekly_message({"overall": {}, "recommendations": {}}, now=datetime(2026, 11, 8, tzinfo=timezone.utc))
    assert "Edge: NOT VERIFIED" in m and "Drift: NOT VERIFIED" in m and "Limits: NOT VERIFIED" in m
    s = _msg(limits={"level": "WARN", "reasons": ["token=123456:ABCDEFGHIJKLMNOPQRSTUVWX"]})
    assert "ABCDEFGHIJ" not in s


def test_weekly_schedule_once_per_week_and_failure_retries():
    box = []
    sat = datetime(2026, 11, 7, 19, tzinfo=timezone.utc)
    early = datetime(2026, 11, 8, 10, tzinfo=timezone.utc)
    sun = datetime(2026, 11, 8, 18, 5, tzinfo=timezone.utc)
    ok = lambda t: box.append(t) or {"ok": True}
    assert a.send_weekly_if_due(ok, lambda: "x", now=sat)["reason"] == "not yet"
    assert a.send_weekly_if_due(ok, lambda: "x", now=early)["reason"] == "not yet"
    assert a.send_weekly_if_due(lambda t: {"ok": False}, lambda: "x", now=sun)["sent"] is False
    assert a.send_weekly_if_due(ok, lambda: "x", now=sun)["sent"] is True
    assert a.send_weekly_if_due(ok, lambda: "x", now=sun)["sent"] is False
    assert len(box) == 1


def test_weekly_builder_failure_is_soft():
    def boom():
        raise RuntimeError("x")
    assert a.send_weekly_if_due(lambda t: {"ok": True}, boom, now=datetime(2026, 11, 8, 19, tzinfo=timezone.utc))["sent"] is False


def test_telegram_wrappers_private_only(monkeypatch):
    calls = []
    monkeypatch.setattr(telegram_bot, "send_private_message", lambda t: calls.append(t) or {"ok": True})
    monkeypatch.setattr(telegram_bot, "_raw_send", lambda *a_, **k: (_ for _ in ()).throw(AssertionError("public path")))
    monkeypatch.setattr(scorecard, "gather_weekly_message", lambda: "weekly body")
    monkeypatch.setattr(a, "_now", lambda: datetime(2026, 11, 8, 19, tzinfo=timezone.utc))
    assert telegram_bot.send_weekly_scorecard_if_due()["sent"] is True
    assert calls == ["weekly body"]


def test_gather_runs_failsoft(test_db):
    assert "SINDHU weekly scorecard" in scorecard.gather_weekly_message()


def test_daily_digest_sample_and_hour():
    assert a.DIGEST_HOUR_UTC == 18
    box = []
    a.queue_info("Report ready", "weekly report generated")
    a.queue_info("Backup done", "ok", )
    a.queue_info("Backup done", "ok 2")
    day = datetime(2026, 11, 8, 18, 1, tzinfo=timezone.utc)
    assert a.send_digest_if_due(lambda t: box.append(t) or {"ok": True}, now=day)["sent"] is True
    os.makedirs(_SAMPLES, exist_ok=True)
    with open(os.path.join(_SAMPLES, "daily_digest_SAMPLE.txt"), "w", encoding="utf-8") as f:
        f.write("SAMPLE - generated from stubbed data, not real events\n\n" + box[0] + "\n")


# ---------------------------------------------------------------- master plan V4 A1: weekly Hinglish section
def _wk_rows(now):
    from datetime import timedelta
    return [{"closed_at": (now - timedelta(days=10)).isoformat(), "pnl": 2.0, "strategy_name": "Old"},
            {"closed_at": (now - timedelta(days=3)).isoformat(), "pnl": 1.5, "strategy_name": "Alpha"},
            {"closed_at": (now - timedelta(days=1)).isoformat(), "pnl": -0.5, "strategy_name": "Beta"},
            {"closed_at": (now - timedelta(hours=2)).isoformat(), "pnl": 0.25, "strategy_name": "Alpha"}]


def test_a1_wallet_week_equity_curve_and_best_worst():
    now = datetime(2026, 11, 15, 18, 0, tzinfo=timezone.utc)
    wk = scorecard.wallet_week(_wk_rows(now), 100.0, now)
    assert wk["start_equity"] == 102.0 and wk["end_equity"] == 103.25 and wk["trades"] == 3
    assert len(wk["points"]) == 7 and wk["points"][0][1] == 102.0 and wk["points"][-1][1] == 103.25
    assert wk["best"] == ("Alpha", 1.75) and wk["worst"] == ("Beta", -0.5)


def test_a1_btc_buy_and_hold_only_with_last_week_price():
    from datetime import timedelta
    now = datetime(2026, 11, 15, 18, 0, tzinfo=timezone.utc)
    assert scorecard.btc_week(None, {}, now)["status"] == "NOT VERIFIED"
    assert scorecard.btc_week(110.0, {}, now)["status"] == "NOT VERIFIED"
    assert scorecard.btc_week(110.0, {"price": 100.0, "at": (now - timedelta(days=2)).isoformat()}, now)["status"] == "NOT VERIFIED"
    ok = scorecard.btc_week(110.0, {"price": 100.0, "at": (now - timedelta(days=7)).isoformat()}, now)
    assert ok["status"] == "OK" and ok["pct"] == 10.0


def test_a1_weekly_message_hinglish_utc_pkt_and_reminder_last():
    from datetime import timedelta
    now = datetime(2026, 11, 15, 18, 0, tzinfo=timezone.utc)
    weekly = {"wallet": scorecard.wallet_week(_wk_rows(now), 100.0, now),
              "btc": scorecard.btc_week(105.0, {"price": 100.0, "at": (now - timedelta(days=7)).isoformat()}, now),
              "tags": {"share": {"late_entry": 0.5, "stop_too_tight": 0.25}, "n_losses": 8}}
    m = _msg(now=now, weekly=weekly)
    for part in ("Hafte ka hisaab", "Equity: $102.00 -> $103.25", "Roz ka equity", "BTC buy-and-hold isi hafte: +5.00%",
                 "wallet BTC se peeche", "Sabse achhi strategy: Alpha", "Sabse kharab strategy: Beta",
                 "Galtiyon se seekha (ab tak ke 8 losing trades): late_entry 50%", "UTC", "PKT"):
        assert part in m, part
    assert m.splitlines()[-1] == "Yaad rakho: ye paper trading hai, asli paisa nahi."
    assert len(m) <= 3500
    long = _msg(now=now, weekly=weekly, drift_line="Drift: " + "x" * 5000)
    assert long.splitlines()[-1] == scorecard.REMINDER and len(long) <= 3500


def test_a1_missing_data_is_not_verified():
    m = scorecard.build_weekly_message({"overall": {}, "recommendations": {}}, now=datetime(2026, 11, 15, tzinfo=timezone.utc),
                                       weekly={"wallet": None, "btc": {"status": "NOT VERIFIED", "why": "x"}, "tags": {}})
    assert "Equity: NOT VERIFIED" in m and "BTC buy-and-hold: NOT VERIFIED" in m and "abhi koi tag nahi" in m
    assert m.endswith(scorecard.REMINDER)


def test_a1_weekly_review_saves_btc_mark_once_per_week(test_db):
    from paper_trading import wallet
    wallet._reset_for_tests()
    wallet.ensure()
    now = datetime(2026, 11, 8, 18, 0, tzinfo=timezone.utc)
    wallet.mark("BTC/USDT", 100.0)
    assert scorecard.weekly_review(now=now)["btc"]["status"] == "NOT VERIFIED"
    wallet.mark("BTC/USDT", 101.0)
    scorecard.weekly_review(now=now.replace(hour=19))                             # a retry the same week keeps last week's mark
    wallet.mark("BTC/USDT", 110.0)
    r = scorecard.weekly_review(now=datetime(2026, 11, 15, 18, 0, tzinfo=timezone.utc))
    assert r["btc"]["status"] == "OK" and r["btc"]["pct"] == 10.0
    assert r["wallet"]["start_equity"] == 100.0
    wallet._reset_for_tests()
