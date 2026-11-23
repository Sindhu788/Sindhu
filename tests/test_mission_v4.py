"""Master plan V4 M1: Mission ($3/day) measures honestly and its only rule is stricter-only."""
from paper_trading import mission, wallet
from tests.test_wallet_x12_x01 import decide, pos, set_equity, w  # noqa: F401  (fixture re-use)


def test_progress_and_pct_of_wallet(w):
    set_equity(w, 100.0)
    w._set("cash", "101.50000000")              # +$1.50 today
    st = mission.status()
    assert st["today"]["net_usd"] == 1.5
    assert st["today"]["progress_pct"] == 50.0
    assert st["today"]["pct_of_wallet"] == 1.5
    assert st["today"]["target_reached"] is False
    assert st["label"].startswith("PAPER TRADING")
    assert st["paper_only"] is True


def test_target_reached_blocks_new_entries(w):
    set_equity(w, 100.0)
    w._set("cash", "103.00000000")              # +$3.00 today
    assert mission.target_reached() is True
    r = decide(w, pos(symbol="BTC/USDT"))
    assert r["decision"] == "rejected" and "mission target reached" in r["reason"]


def test_below_target_entries_still_follow_normal_rules(w):
    set_equity(w, 100.0)
    w._set("cash", "102.99000000")
    assert decide(w, pos(symbol="BTC/USDT"))["decision"] == "opened"


def test_daily_loss_limit_still_wins(w):
    set_equity(w, 100.0)
    w._set("cash", "94.00000000")               # -6 %: the daily loss limit, not the mission, rejects
    r = decide(w, pos(symbol="BTC/USDT"))
    assert r["decision"] == "rejected" and "daily loss limit" in r["reason"]


def test_mission_never_changes_risk_rules(w):
    before = dict(wallet.settings())
    set_equity(w, 100.0)
    w._set("cash", "103.00000000")
    mission.status()
    assert wallet.settings() == before
    assert wallet.DEFAULTS["risk_per_trade_pct"] == 1.0


def test_btc_benchmark_not_verified_without_price(w):
    wallet._marks.clear()
    assert mission.status()["btc_buy_hold"]["status"] == mission.NV


def test_btc_benchmark_same_period(w):
    w.mark("BTC/USDT", 100.0)
    assert mission.status()["btc_buy_hold"]["pct"] == 0.0
    w.mark("BTC/USDT", 110.0)
    assert mission.status()["btc_buy_hold"]["pct"] == 10.0


def test_errors_fail_soft(monkeypatch):
    monkeypatch.setattr(mission, "today_net", lambda w=None: 1 / 0)
    assert mission.target_reached() is False


def test_api_route_is_mounted(w):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sindhu_web.api import reports_v3
    app = FastAPI()
    app.include_router(reports_v3.router)
    r = TestClient(app).get("/api/v4/mission")
    assert r.status_code == 200 and r.json()["target_usd"] == 3.0 and r.json()["paper_only"] is True


def test_mission_api_needs_login():
    """Through the real app the route sits behind the login middleware like every other /api route."""
    from fastapi.testclient import TestClient
    from sindhu_web import server
    app = server.create_app() if hasattr(server, "create_app") else server.app
    assert TestClient(app).get("/api/v4/mission").status_code in (401, 403)
