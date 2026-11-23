"""GGM Phase 4 server side: /api/mobile/v1/ggm/* (read), /devices (M6 last seen), /crash (M3, sanitised), and the owner writes through
/control/action (lab_custom_create, lab_strategy_pause / resume) with the control-token rules. PAPER ONLY; MAIN never a target."""
import os

import pytest

from paper_trading import ggm_crash as C, lab_buckets as LB, lab_web as L, multi_wallet as MW
from sindhu_web import mobile_auth as MA
from tests.test_mobile_p3 import SAMPLE, _control, _fingerprint, _pair, _reauth, _store, client  # noqa: F401

API = "/api/mobile/v1"


@pytest.fixture(autouse=True)
def _fresh(test_db):
    MW._ready[0] = None
    C._reset_for_tests()
    L._reset_rate_for_tests()
    yield
    C._reset_for_tests()


def _act(client, h, ct, action, target="", params=None):
    hh = {**h, "X-Control-Token": ct, "Idempotency-Key": "k-" + os.urandom(6).hex()}
    body = {"action": action, "target": target}
    if params is not None:
        body["params"] = params
    return client.post(API + "/control/action", json=body, headers=hh)


READS = ("/ggm/edge", "/ggm/performance", "/ggm/scorecard", "/ggm/leaderboard", "/ggm/heatmap", "/ggm/alerts", "/ggm/widget", "/ggm/lab",
         "/ggm/lab-strategies", "/devices")


def test_reads_need_auth_and_answer(client):
    for p in READS:
        assert client.get(API + p).status_code == 401, p
    _store(SAMPLE)
    LB.create_snapshot()
    _, h = _pair(client)
    for p in READS:
        r = client.get(API + p, headers=h)
        assert r.status_code == 200, (p, r.text[:300])
        assert r.json()["ok"] is True and r.headers.get("etag")
    sc = client.get(API + "/ggm/scorecard", headers=h).json()["data"]
    assert sc["passing"] == 0 and sc["total"] == 45 and len(sc["library"]) == 42 and "after" in sc["library"][0]
    e = client.get(API + "/ggm/edge", headers=h).json()["data"]
    assert e["line"].startswith("Pass strategies: 0/45")
    perf = client.get(API + "/ggm/performance", headers=h).json()["data"]
    assert {r["row"] for r in perf["rows"]} == {"MAIN", "LAB", "FORWARD"}
    w = client.get(API + "/ggm/widget", headers=h).json()["data"]
    assert w["forward_days_total"] == 90 and w["edge_line"].startswith("Pass strategies")
    lab = client.get(API + "/ggm/lab", headers=h).json()["data"]
    assert [c["id"] for c in lab["auto"]] == list(LB.WALLET_IDS) and lab["custom"] == []
    d = client.get(API + "/ggm/lab/LAB-2", headers=h).json()["data"]
    assert d["kind"] == "auto" and {m["status"] for m in d["members"]} <= {"active", "manual", "decay"}


def test_main_and_bad_ids_refused(client):
    _, h = _pair(client)
    assert client.get(API + "/ggm/lab/MAIN_WALLET", headers=h).status_code == 403
    assert client.get(API + "/ggm/lab/LAB-9", headers=h).status_code == 404
    assert client.get(API + "/ggm/lab/LAB-1%27%3B--", headers=h).status_code == 404
    assert client.get(API + "/ggm/replay/x'%20or%201=1", headers=h).status_code == 404
    assert client.get(API + "/ggm/replay/nope", headers=h).status_code == 404


def test_demo_device_is_forbidden(client, monkeypatch):
    dev = MA._create_device("demo test", MA.SCOPE_DEMO, MA.now_utc())
    h = {"Authorization": "Bearer " + dev["access_token"]}
    for p in ("/ggm/edge", "/ggm/lab", "/devices"):
        r = client.get(API + p, headers=h)
        assert r.status_code == 403 and r.json()["error"] == "demo_forbidden", p
    assert client.post(API + "/crash", json={"kind": "x", "message": "y"}, headers=h).status_code == 403


def test_custom_lab_create_and_strategy_pause_via_control(client):
    _store(SAMPLE)
    LB.create_snapshot()
    _, h = _pair(client)
    ct = _control(client, h)
    from paper_trading import wallet
    wallet.ensure()
    MW.ensure()                                                   # a fresh test DB: create MAIN's own tables first, then compare
    MW.summary("MAIN_WALLET")                                     # MAIN's own existing day roll (day_start_equity) happens on any MAIN view
    before = _fingerprint()
    sid = sorted(MW.known_strategy_ids())[0]
    bad = _act(client, h, ct, "lab_custom_create", "has space", {"start_balance": 100, "strategies": [sid]})
    assert bad.status_code == 400 and bad.json()["error"] == "invalid_input:name"
    ok = _act(client, h, ct, "lab_custom_create", "phone-lab", {"start_balance": 150, "strategies": [sid], "exit_profile": "none"})
    assert ok.status_code == 200, ok.text
    wid = ok.json()["data"]["wallet_id"]
    lab = client.get(API + "/ggm/lab", headers=h).json()["data"]
    assert [c["id"] for c in lab["custom"]] == [wid] and lab["custom"][0]["start_cash"] == 150
    r = _act(client, h, ct, "lab_strategy_pause", f"{wid}:{sid}")
    assert r.status_code == 200 and r.json()["data"]["status"] == "manual"
    d = client.get(API + f"/ggm/lab/{wid}", headers=h).json()["data"]
    assert d["members"][0]["status"] == "manual"
    assert _act(client, h, ct, "lab_strategy_pause", f"MAIN_WALLET:{sid}").json()["error"] == "main_forbidden"
    assert {k: v for k, v in _fingerprint().items() if k != "wallets"} == {k: v for k, v in before.items() if k != "wallets"}
    assert any(x["endpoint"].startswith("control:lab_custom_create") for x in MA.audit_tail(50))


def test_devices_last_seen(client):
    _, h = _pair(client, "my phone")
    d = client.get(API + "/devices", headers=h).json()["data"]
    me = [x for x in d["devices"] if x["name"] == "my phone"][0]
    assert me["last_seen"] and me["days_since_seen"] == 0 and me["stale"] is False and d["active"] >= 1
    raw = repr(d)
    assert "hash" not in raw and "access_token" not in raw


# ------------------------------------------------------------------ M3 crash reports
def test_sanitize_removes_secrets_money_and_emails():
    s = C.sanitize("Bearer abc.def-ghi token=supersecret owner@example.com https://x.io/a?k=v balance $1,234.56 pnl 12.3456 "
                   "eq 1,000.25 at main.dart:42 " + "f" * 40 + " " + "A" * 40, 2000)
    for bad in ("abc.def-ghi", "supersecret", "owner@example.com", "k=v", "1,234.56", "12.3456", "1,000.25", "f" * 40, "A" * 40):
        assert bad not in s, bad
    assert "main.dart:42" in s and "[amount]" in s and "[email]" in s


def test_crash_endpoint_stores_counts_and_limits(client):
    dev, h = _pair(client)
    r = client.post(API + "/crash", json={"kind": "FlutterError", "message": "boom at $12.50", "stack": "a.dart:1", "screen": "/home",
                                          "app_version": "1.2.0", "platform": "android"}, headers=h)
    assert r.status_code == 200 and r.json()["data"]["stored"] is True and r.headers["cache-control"] == "no-store"
    again = client.post(API + "/crash", json={"kind": "FlutterError", "message": "boom at $12.50", "stack": "a.dart:1", "screen": "/home",
                                              "app_version": "1.2.0", "platform": "android"}, headers=h)
    assert again.json()["data"]["counted"] is True
    rows = C.recent()
    assert len(rows) == 1 and rows[0]["count"] == 2 and "12.50" not in rows[0]["message"]
    from data_engine import storage
    with storage.get_conn() as c:
        dump = repr(c.execute("SELECT * FROM ggm_crash_reports").fetchall())
    assert dev not in dump
    assert client.post(API + "/crash", json={}, headers=h).status_code == 400
    assert client.post(API + "/crash", json={"kind": "x"}).status_code == 401
    for i in range(C.MAX_PER_DEVICE_PER_HOUR):
        client.post(API + "/crash", json={"kind": f"k{i}", "message": "m"}, headers=h)
    assert client.post(API + "/crash", json={"kind": "late", "message": "m"}, headers=h).status_code == 429


def test_crash_daily_summary_once(client):
    _, h = _pair(client)
    client.post(API + "/crash", json={"kind": "StateError", "message": "bad state", "screen": "/lab"}, headers=h)
    sent = []
    s = C.daily_summary(send=sent.append)
    assert s and s["total"] == 1 and len(sent) == 1 and "StateError @ /lab" in sent[0]
    assert C.daily_summary(send=sent.append) is None and len(sent) == 1
