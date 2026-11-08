"""Master plan V3 wiring: reports/safety endpoints are login-gated, the acknowledge POST needs the token, settings saves
need confirm for looser changes (409), and the priority-alert hooks fire fail-soft."""
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def anon():
    import cloud_runtime.app as cloud
    return TestClient(cloud.app, follow_redirects=False)


@pytest.fixture
def client(monkeypatch):
    from sindhu_web import security, auth
    monkeypatch.setattr(security, "_is_lan_client", lambda h: True)
    monkeypatch.setattr(auth, "is_valid_session", lambda t: True)
    import cloud_runtime.app as cloud
    c = TestClient(cloud.app)
    c.headers.update({"x-sindhu-token": c.get("/api/token").json()["token"]})
    return c


@pytest.mark.parametrize("path", ["/api/edge-report", "/api/drift-report", "/api/champion", "/api/safety-status"])
def test_gets_need_login(anon, path):
    assert anon.get(path).status_code in (401, 403)


def test_acknowledge_needs_login_and_token(anon, client):
    assert anon.post("/api/wallet/drawdown/acknowledge").status_code in (401, 403)
    # logged in but without the CSRF-style token header -> refused
    from sindhu_web import security, auth
    import cloud_runtime.app as cloud
    bare = TestClient(cloud.app)
    r = bare.post("/api/wallet/drawdown/acknowledge")
    assert r.status_code in (401, 403)


def test_reports_work_when_logged_in(client):
    for path in ("/api/edge-report", "/api/drift-report", "/api/champion"):
        r = client.get(path)
        assert r.status_code == 200 and r.json()["ok"] is True, path
    assert "do not predict" in client.get("/api/edge-report").json()["disclaimer"]
    assert client.get("/api/champion").json()["pairs"] == []


def test_safety_tiles_plain_words(client):
    tiles = client.get("/api/safety-status").json()["tiles"]
    assert [t["key"] for t in tiles] == ["drawdown", "shock", "events", "depeg", "crosscheck", "context", "limits", "quality"]
    assert all(t["text"] and t["label"] for t in tiles)


def test_events_tile_says_no_events_listed(client, monkeypatch):
    from paper_trading import event_calendar
    monkeypatch.setattr(event_calendar, "status", lambda *a, **k: {"active": False, "status": "no events listed", "in_window": False, "event": ""})
    tile = [t for t in client.get("/api/safety-status").json()["tiles"] if t["key"] == "events"][0]
    assert tile["text"] == "No events listed."


def test_tile_failure_is_isolated(client, monkeypatch):
    from paper_trading import shock_watch
    monkeypatch.setattr(shock_watch, "status", lambda: 1 / 0)
    tiles = {t["key"]: t for t in client.get("/api/safety-status").json()["tiles"]}
    assert tiles["shock"]["level"] == "unknown" and tiles["drawdown"]["text"]


def test_acknowledge_logged_in(client):
    r = client.post("/api/wallet/drawdown/acknowledge")
    assert r.status_code == 200 and r.json()["ok"] is True and r.json()["cleared"] in (True, False)


def test_wallet_looser_needs_confirm(client):
    from paper_trading import wallet
    wallet.ensure()
    r = client.post("/api/wallet/settings", json={"risk_per_trade_pct": 1.5})
    assert r.status_code == 409 and r.json()["detail"]["status"] == "needs_confirm"
    assert wallet.settings()["risk_per_trade_pct"] == 1.0
    assert client.post("/api/wallet/settings", json={"risk_per_trade_pct": 1.5, "confirm": True}).status_code == 200
    assert wallet.settings()["risk_per_trade_pct"] == 1.5
    assert client.post("/api/wallet/settings", json={"risk_per_trade_pct": 0.5}).status_code == 200      # stricter: no confirm
    # past a hard floor: refused even with confirm
    r = client.post("/api/wallet/settings", json={"max_open_positions": 6, "confirm": True})
    assert r.status_code == 409 and r.json()["detail"]["status"] == "rejected"
    from data_engine import storage
    assert any(c["setting_key"] == "risk_per_trade_pct" and c["direction"] == "looser" for c in storage.list_config_changes())


def test_paper_settings_looser_needs_confirm_and_stricter_goes_through(client):
    from paper_trading import config as pt
    cur = pt.load()["max_open_trades"]
    r = client.post("/api/paper-trading/settings", json={"max_open_trades": cur + 1})
    assert r.status_code == 409 and r.json()["detail"]["fields"] == ["max_open_trades"]
    assert pt.load()["max_open_trades"] == cur
    assert client.post("/api/paper-trading/settings", json={"max_open_trades": cur + 1, "confirm": True}).status_code == 200
    assert pt.load()["max_open_trades"] == cur + 1
    assert client.post("/api/paper-trading/settings", json={"max_open_trades": cur}).status_code == 200
    assert client.post("/api/paper-trading/settings", json={"daily_goal_pct": 3.0}).status_code == 200   # neutral


def test_default_risk_save_needs_confirm_when_raised(client):
    from data_engine import config
    cfg = config.load_persistent("settings_app", "app_settings.json", config.DEFAULTS["app_settings.json"])
    up = float(cfg.get("default_risk_pct") or 1.0) + 1
    assert client.post("/api/settings", json={"default_risk_pct": up}).status_code == 409
    assert client.post("/api/settings", json={"default_risk_pct": up, "confirm": True}).status_code == 200


# ---------------------------------------------------------------- priority alert hooks
@pytest.fixture
def fired(monkeypatch):
    from paper_trading import alert_hooks
    calls = []
    monkeypatch.setattr(alert_hooks, "FORCE_IN_TESTS", True)
    monkeypatch.setattr(alert_hooks, "RUN_SYNC", True)
    monkeypatch.setattr(alert_hooks, "_send", lambda t, b, l: calls.append((t, l)))
    return calls


def test_feed_guard_pause_alerts_once(fired):
    from paper_trading import feed_guard
    g = feed_guard.FeedGuard(pause_after_s=60, alert_on_pause=True)
    assert g.observe_failure(0) is None
    assert g.observe_failure(10_000_000) == "paused"
    assert g.observe_failure(10_001_000) is None
    assert len(fired) == 1 and fired[0][1] == "WARN"
    quiet = feed_guard.FeedGuard(pause_after_s=60)           # default instances never alert
    quiet.observe_failure(0); quiet.observe_failure(10_000_000)
    assert len(fired) == 1


def test_data_quality_blocked_transition_alerts(fired):
    from paper_trading import data_quality as dq
    b = dq.QualityBoard(alert_on_blocked=True)
    b.update("BTC/USDT", "1h", {"status": dq.DEGRADED, "issues": []})
    assert fired == []
    b.update("BTC/USDT", "1h", {"status": dq.BLOCKED, "issues": ["gap"]})
    b.update("BTC/USDT", "1h", {"status": dq.BLOCKED, "issues": ["gap"]})
    assert len(fired) == 1


def test_alert_failure_never_raises(monkeypatch):
    from paper_trading import alert_hooks, data_quality as dq
    monkeypatch.setattr(alert_hooks, "FORCE_IN_TESTS", True)
    monkeypatch.setattr(alert_hooks, "RUN_SYNC", True)
    from paper_trading import telegram_bot
    monkeypatch.setattr(telegram_bot, "send_priority_alert", lambda *a, **k: 1 / 0)
    b = dq.QualityBoard(alert_on_blocked=True)
    assert b.update("X/USDT", "1h", {"status": dq.BLOCKED, "issues": []}) is True


def test_kill_switch_activate_fires_critical(fired):
    from paper_trading import kill_switch
    kill_switch.activate(reason="t", actor="test", close_positions=False)
    assert ("Kill switch ON", "CRITICAL") in fired
