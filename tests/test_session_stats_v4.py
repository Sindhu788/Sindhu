"""Master plan V4 D2: session statistics - bucketing, n >= 30 rule, consistency test, both books, login-protected read-only API."""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

from paper_trading import session_stats as ss

MON = datetime(2026, 9, 7, tzinfo=timezone.utc)     # a Monday


def _t(day, hour, pnl):
    return {"at": (MON + timedelta(days=day, hours=hour)).isoformat(), "pnl": pnl}


def _by(rep):
    return {s["session"]: s for s in rep["sessions"]}


def test_hour_boundaries_and_time_formats():
    assert ss.session_of(MON.replace(hour=0)) == "Asia" and ss.session_of(MON.replace(hour=7, minute=59)) == "Asia"
    assert ss.session_of(MON.replace(hour=8)) == "Europe" and ss.session_of(MON.replace(hour=15, minute=59)) == "Europe"
    assert ss.session_of(MON.replace(hour=16)) == "US" and ss.session_of(MON.replace(hour=23, minute=59)) == "US"
    ms = int(MON.replace(hour=9).timestamp() * 1000)
    assert ss.session_of(ss.parse_time(ms)) == "Europe" and ss.session_of(ss.parse_time(str(ms // 1000))) == "Europe"
    assert ss.session_of(ss.parse_time("2026-09-07T03:00:00+05:00")) == "US"      # 03:00 PKT = 22:00 UTC the day before
    assert ss.parse_time("garbage") is None


def test_labels_show_utc_and_pkt():
    s = _by(ss.compute([]))
    assert s["Asia"]["hours"] == "00:00-08:00 UTC (05:00-13:00 PKT)"
    assert s["US"]["hours"] == "16:00-00:00 UTC (21:00-05:00 PKT)"


def test_stats_and_too_early_below_30():
    rep = ss.compute([_t(0, 9, 2.0), _t(0, 10, -1.0), _t(1, 9, 1.0), {"at": None, "pnl": 1}, {"at": MON.isoformat(), "pnl": "x"}])
    e = _by(rep)["Europe"]
    assert e["n"] == 3 and e["win_rate_pct"] == 66.7 and e["profit_factor"] == 3.0 and e["net_pnl"] == 2.0
    assert e["flag"] == ss.TOO_EARLY and rep["skipped_unreadable"] == 2 and rep["flagged"] == []


def test_consistent_loser_needs_30_trades_and_negative_weeks():
    trades = [_t(7 * w + d, 17, -1.0 if d % 3 else 0.5) for w in range(5) for d in range(6)]     # 30 US trades, every week negative
    us = _by(ss.compute(trades))["US"]
    assert us["n"] == 30 and us["net_pnl"] < 0 and us["profit_factor"] < 1 and us["negative_weeks"] == 5
    assert us["flag"] == ss.CONSISTENT
    assert ss.compute(trades)["flagged"] == ["US"]
    assert _by(ss.compute(trades[:29]))["US"]["flag"] == ss.TOO_EARLY                  # 29 trades: never flagged


def test_loss_from_one_bad_week_is_not_consistent():
    trades = [_t(7 * w + d, 2, 0.2) for w in range(4) for d in range(7)]                # 28 small wins over 4 weeks
    trades += [_t(35, 2, -5.0), _t(35, 3, -5.0)]                                        # one bad week
    a = _by(ss.compute(trades))["Asia"]
    assert a["n"] == 30 and a["net_pnl"] < 0 and a["flag"] == ss.NOT_CONSISTENT


def test_winning_session_has_no_flag_and_no_loss_pf_is_none():
    a = _by(ss.compute([_t(d, 1, 1.0) for d in range(30)]))["Asia"]
    assert a["flag"] == ss.NO_FLAG and a["profit_factor"] is None and a["profit_factor_note"] == "no losing trade"


def test_report_books_fail_soft():
    def broken():
        raise RuntimeError("table missing")
    rep = ss.report(loaders={"MAIN_WALLET": lambda: [_t(0, 9, 1.0)], "research": broken})
    assert rep["books"]["MAIN_WALLET"]["status"] == "OK" and rep["books"]["MAIN_WALLET"]["trades"] == 1
    assert rep["books"]["research"] == {"status": "NOT VERIFIED", "why": "RuntimeError"}
    assert "UTC (" in rep["generated"] and rep["paper_only"] is True


def test_report_reads_real_tables(test_db):
    rep = ss.report(days=30)                         # empty test database: both books readable, nothing flagged
    assert rep["books"]["MAIN_WALLET"]["status"] == "OK" and rep["books"]["research"]["status"] == "OK"
    assert rep["books"]["MAIN_WALLET"]["trades"] == 0


def test_api_route_registered_and_read_only():
    from sindhu_web.api import session_stats_v4
    app = FastAPI()
    app.include_router(session_stats_v4.router)
    c = TestClient(app)
    paths = {(r.path, tuple(sorted(r.methods))) for r in session_stats_v4.router.routes}
    assert paths == {("/api/v4/session-stats", ("GET",))}
    assert c.post("/api/v4/session-stats").status_code == 405


def test_api_needs_login_on_cloud_app(test_db, monkeypatch):
    from sindhu_web import security
    monkeypatch.setattr(security, "_is_lan_client", lambda h: True)
    import cloud_runtime.app as cloud
    c = TestClient(cloud.app, follow_redirects=False)
    assert c.get("/api/v4/session-stats").status_code == 401
    from sindhu_web import auth
    auth.set_credentials("sindhu", "account-pass-123")
    assert c.post("/api/auth/login", json={"username": "sindhu", "password": "account-pass-123"}).status_code == 200
    r = c.get("/api/v4/session-stats?days=30")
    assert r.status_code == 200 and set(r.json()["books"]) == {"MAIN_WALLET", "research"}
