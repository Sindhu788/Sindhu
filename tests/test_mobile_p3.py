"""Mobile P3 server tests: the five backtest-bucket LAB wallets (Part A), owner controls (Part B), update check (Part E), push flag (Part D)."""
import hashlib
import json
import os
import re
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import lab_buckets as LB
from sindhu_web import mobile_auth as MA
from sindhu_web import mobile_control as MC

UTC = timezone.utc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN_TABLES = ("wallet_state", "wallet_positions", "wallet_journal", "wallets", "paper_positions", "p13_shadow", "p13_daily")


# ------------------------------------------------------------------ helpers
def _store(rows):
    from data_engine import storage
    from paper_trading import backtest_store
    backtest_store.ensure()
    with storage.get_conn() as c:
        for i, (sid, trades, win, net_r) in enumerate(rows):
            payload = {"strategy_id": sid, "name": "Strategy " + sid, "lockbox": {"metrics": {"trades": trades, "win_pct": win, "net_r": net_r}}}
            c.execute("INSERT INTO backtest_runs (strategy_id, config_hash, stage, kind, period, data_version, trades, win_pct, profit_factor, "
                      "expectancy_r, max_drawdown_r, verdict, why, regime, payload, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (sid, "cfg" + sid, "lockbox", "library", "p", None, trades, win, 1.0, (net_r / trades) if trades else 0, 1.0, "FAIL", "",
                       "null", json.dumps(payload), f"2026-11-19 21:13:{i:02d}"))
            c.execute("INSERT INTO backtest_runs (strategy_id, config_hash, stage, kind, period, data_version, trades, win_pct, profit_factor, "
                      "expectancy_r, max_drawdown_r, verdict, why, regime, payload, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (sid, "cfg" + sid, "design", "library", "p", None, 999, 99.0, 9.0, 9.0, 1.0, None, None, "null", "{}", "2026-11-19 21:13:00"))


def _fingerprint():
    from data_engine import storage
    out = {}
    with storage.get_conn() as c:
        for t in MAIN_TABLES:
            try:
                rows = c.execute(f"SELECT * FROM {t}").fetchall()
            except Exception:
                continue
            out[t] = hashlib.sha256(repr(sorted(map(repr, rows))).encode()).hexdigest()
    return out


SAMPLE = [("s50", 120, 50.00, -10.0), ("s4999", 120, 49.99, -3.0), ("s40", 80, 40.00, 5.0), ("s3999", 80, 39.99, -1.0),
          ("s30", 60, 30.00, -2.0), ("s2999", 500, 29.99, 12.5), ("few", 49, 70.0, 99.0), ("zero", 50, 10.0, 0.0)]


@pytest.fixture
def lab(test_db):
    LB._ready[0] = None
    _store(SAMPLE)
    info = LB.create_snapshot(datetime(2026, 11, 20, 1, 0, tzinfo=UTC))
    return info


@pytest.fixture
def client(test_db, monkeypatch):
    from sindhu_web import security
    from sindhu_web.api import mobile_v1
    from paper_trading import m1_watch
    monkeypatch.setattr(security, "CLOUD_MODE", True)
    m1_watch._ready[0] = None
    LB._ready[0] = None
    MA._reset_for_tests()
    MC._reset_for_tests()
    mobile_v1.clear_snapshots()
    from fastapi.testclient import TestClient
    from cloud_runtime.app import app
    yield TestClient(app)
    mobile_v1.wait_background()


def _pair(client, name="p3"):
    code, _ = MA.new_pairing_code()
    b = client.post("/api/mobile/v1/pair", json={"code": code, "device_name": name}).json()["data"]
    return b["device_id"], {"Authorization": "Bearer " + b["access_token"]}


def _reauth(now=None):
    return {"method": "pin", "ok": True, "at": (now or datetime.now(UTC)).isoformat()}


def _control(client, h):
    r = client.post("/api/mobile/v1/control/session", json={"reauth": _reauth()}, headers=h)
    assert r.status_code == 200, r.text
    return r.json()["data"]["control_token"]


def _act(client, h, ct, action, target="", key=None):
    hh = dict(h)
    if ct is not None:
        hh["X-Control-Token"] = ct
    hh["Idempotency-Key"] = key if key is not None else ("k-" + os.urandom(6).hex())
    return client.post("/api/mobile/v1/control/action", json={"action": action, "target": target}, headers=hh)


# ------------------------------------------------------------------ Part A: bucket rule
@pytest.mark.parametrize("win,expected", [(50.00, "LAB-1"), (49.99, "LAB-2"), (40.00, "LAB-2"), (39.99, "LAB-3"), (30.00, "LAB-3"),
                                          (29.99, "LAB-4"), (0.0, "LAB-4"), (100.0, "LAB-1")])
def test_bucket_boundaries(win, expected):
    assert LB.buckets_for(win, -1.0, 50) == [expected]


def test_lab5_needs_strictly_positive_net_and_overlaps():
    assert LB.buckets_for(45.0, 0.01, 60) == ["LAB-2", "LAB-5"]
    assert LB.buckets_for(45.0, 0.0, 60) == ["LAB-2"]
    assert LB.buckets_for(45.0, None, 60) == ["LAB-2"]


def test_eligibility_needs_50_trades():
    assert LB.buckets_for(60.0, 5.0, 49) == []
    assert LB.buckets_for(60.0, 5.0, 50) == ["LAB-1", "LAB-5"]
    assert LB.buckets_for(None, 5.0, 500) == []
    assert "49" in LB.ineligible_reason(49, 60.0)


def test_snapshot_buckets_ineligible_and_overlap(lab):
    c = lab["counts"]
    assert c == {"LAB-1": 1, "LAB-2": 2, "LAB-3": 2, "LAB-4": 2, "LAB-5": 2}
    assert [i["strategy_id"] for i in lab["ineligible"]] == ["few"]
    ids = {w: [m["strategy_id"] for m in LB.members(w)] for w in LB.WALLET_IDS}
    assert ids["LAB-1"] == ["s50"] and set(ids["LAB-2"]) == {"s4999", "s40"} and set(ids["LAB-3"]) == {"s3999", "s30"}
    assert set(ids["LAB-4"]) == {"s2999", "zero"} and set(ids["LAB-5"]) == {"s40", "s2999"}
    m = LB.members("LAB-2")[0]
    assert m["win_pct"] in (49.99, 40.0) and abs(float(m["sub_alloc"]) - 50.0) < 1e-9          # 100 USD split equally
    ov = LB.overview()
    assert {o["strategy_id"] for o in ov["in_more_than_one"]} == {"s40", "s2999"}
    assert ov["disclaimer"].startswith("Research only.") and "robustness" in ov["disclaimer"]


def test_snapshot_is_frozen_and_never_reshuffles(lab):
    _store([("late", 300, 80.0, 50.0)])
    again = LB.create_snapshot()
    assert again["snapshot_id"] == lab["snapshot_id"]
    assert "late" not in [m["strategy_id"] for m in LB.members("LAB-1")]


def test_empty_bucket_is_an_empty_wallet(test_db):
    LB._ready[0] = None
    _store([("a", 100, 35.0, -1.0)])
    LB.create_snapshot()
    ov = {w["id"]: w for w in LB.overview()["wallets"]}
    assert ov["LAB-1"]["status"] == "empty" and ov["LAB-1"]["status_text"] == "No eligible strategy" and ov["LAB-1"]["members"] == 0
    assert ov["LAB-1"]["equity"] == 0 and ov["LAB-3"]["status"] == "active" and ov["LAB-3"]["equity"] == 100.0


def test_no_snapshot_without_backtests(test_db):
    LB._ready[0] = None
    from paper_trading import backtest_store
    backtest_store.ensure()
    assert LB.create_snapshot() is None and LB.overview()["wallets"][0]["members"] == 0


# ------------------------------------------------------------------ Part A: paper mechanics + isolation
def _pos(pid, sid, side="long", entry=100.0, stop=95.0, target=110.0, sym="BTC/USDT"):
    return {"id": pid, "strategy_id": sid, "symbol": sym, "direction": side, "entry_price": entry, "stop_loss": stop, "take_profit": target,
            "timeframe": "1h"}


def test_signal_mirrors_with_costs_and_sub_allocation(lab):
    opened = LB.on_signal(_pos("R1", "s40"))                      # s40 is in LAB-2 and LAB-5 -> one mirror in each
    assert len(opened) == 2
    p = [x for x in LB.detail("LAB-2")["open"]][0]
    fill = 100.0 * (1 + LB.SLIPPAGE_PCT / 100)
    assert abs(p["entry_price"] - fill) < 1e-9
    risk = 50.0 * 0.01                                            # 1 % of a 50 USD sub-allocation
    assert abs(p["qty"] * (fill - 95.0) - risk) < 1e-6
    assert LB.on_signal(_pos("R1", "s40")) == []                  # same research position never twice
    closed = LB.on_close(_pos("R1", "s40"), 110.0, "tp")
    assert len(closed) == 2
    t = LB.trades("LAB-2")["items"][0]
    px = 110.0 * (1 - LB.SLIPPAGE_PCT / 100)
    expect = (px - fill) * p["qty"] - p["qty"] * px * LB.FEE_PCT / 100 - p["notional"] * LB.FEE_PCT / 100
    assert abs(t["pnl"] - expect) < 1e-9 and t["pnl"] > 0
    n = LB.wallet_numbers("LAB-2", {})
    assert abs(n["equity"] - (100.0 + t["pnl"])) < 1e-6 and n["open_positions"] == 0


def test_short_signal_and_paused_wallet(lab):
    LB.set_paused("LAB-4", True)
    assert LB.on_signal(_pos("R2", "s2999", side="short", entry=100.0, stop=104.0, target=90.0)) != []      # LAB-5 still active
    assert LB.detail("LAB-4")["open"] == [] and len(LB.detail("LAB-5")["open"]) == 1
    LB.on_close(_pos("R2", "s2999"), 90.0, "tp")
    assert LB.trades("LAB-5")["items"][0]["pnl"] > 0
    with pytest.raises(PermissionError):
        LB.set_paused("MAIN_WALLET", True)


def test_lab_never_writes_main_tables(lab):
    from paper_trading import wallet
    wallet.ensure()
    before = _fingerprint()
    LB.on_signal(_pos("R3", "s50"))
    LB.on_close(_pos("R3", "s50"), 90.0, "sl")
    LB.record_equity()
    LB.tick(datetime(2026, 11, 20, 5, 0, tzinfo=UTC))
    assert _fingerprint() == before


def test_lab_source_has_no_main_writes():
    src = open(os.path.join(ROOT, "paper_trading", "lab_buckets.py"), encoding="utf-8").read()
    for t in MAIN_TABLES + ("paper_strategy_config", "lab_positions", "lab_journal"):
        assert not re.search(rf"(INSERT INTO|UPDATE|DELETE FROM)\s+{t}\b", src), t
    for bad in ("place_order", "create_order", "api_key", "ccxt"):
        assert bad not in src


def test_hooks_are_fail_soft(lab, monkeypatch):
    from paper_trading import multi_wallet
    monkeypatch.setattr(LB, "on_signal", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    multi_wallet.on_offer(_pos("R4", "s50"))                       # must not raise
    monkeypatch.setattr(LB, "_rows", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("db down")))
    assert LB.tick() is False or LB.tick() is True                 # never raises


# ------------------------------------------------------------------ Part A: API
def test_lab_api_auth_and_payloads(client, monkeypatch):
    _store(SAMPLE)
    LB.create_snapshot()
    for path in ("/lab/wallets", "/lab/wallets/LAB-1", "/lab/wallets/LAB-1/trades", "/lab/wallets/LAB-1/equity"):
        assert client.get("/api/mobile/v1" + path).status_code == 401
    _, h = _pair(client)
    d = client.get("/api/mobile/v1/lab/wallets", headers=h)
    assert d.status_code == 200 and d.headers.get("etag")
    body = d.json()["data"]
    assert len(body["wallets"]) == 5 and body["disclaimer"].startswith("Research only.")
    assert client.get("/api/mobile/v1/lab/wallets", headers={**h, "If-None-Match": d.headers["etag"]}).status_code == 304
    w = client.get("/api/mobile/v1/lab/wallets/lab-2", headers=h).json()["data"]
    assert w["id"] == "LAB-2" and len(w["members_list"]) == 2 and w["members_list"][0]["signal_status"]
    assert client.get("/api/mobile/v1/lab/wallets/MAIN_WALLET", headers=h).status_code == 404
    assert client.get("/api/mobile/v1/lab/wallets/LAB-9", headers=h).status_code == 404
    assert client.get("/api/mobile/v1/lab/wallets/LAB-1%27%3B--/trades", headers=h).status_code == 404
    t = client.get("/api/mobile/v1/lab/wallets/LAB-2/trades?page=1", headers=h).json()["data"]
    assert t["items"] == [] and t["has_more"] is False
    e = client.get("/api/mobile/v1/lab/wallets/LAB-2/equity", headers=h).json()["data"]
    assert e["start_cash"] == 100.0


# ------------------------------------------------------------------ Part B: owner controls
def test_control_session_needs_fresh_reauth(client):
    _, h = _pair(client)
    assert client.post("/api/mobile/v1/control/session", json={}, headers=h).status_code == 403
    old = _reauth(datetime.now(UTC) - timedelta(minutes=10))
    assert client.post("/api/mobile/v1/control/session", json={"reauth": old}, headers=h).status_code == 403
    assert client.post("/api/mobile/v1/control/session", json={"reauth": {**_reauth(), "method": "none"}}, headers=h).status_code == 403
    assert client.post("/api/mobile/v1/control/session", json={"reauth": _reauth()}).status_code == 401
    r = client.post("/api/mobile/v1/control/session", json={"reauth": _reauth()}, headers=h)
    assert r.status_code == 200 and r.headers["cache-control"] == "no-store" and r.json()["data"]["expires_in"] == 600


def test_control_pause_resume_lab(client):
    _store(SAMPLE)
    LB.create_snapshot()
    _, h = _pair(client)
    ct = _control(client, h)
    r = _act(client, h, ct, "lab_pause", "LAB-2")
    assert r.status_code == 200 and r.json()["data"]["paused"] is True and LB.is_paused("LAB-2")
    w = client.get("/api/mobile/v1/lab/wallets", headers=h).json()["data"]["wallets"]
    assert [x for x in w if x["id"] == "LAB-2"][0]["status"] == "paused"
    assert _act(client, h, ct, "lab_resume", "LAB-2").status_code == 200 and not LB.is_paused("LAB-2")
    rows = MA.audit_tail(50)
    assert any(r["endpoint"] == "control:lab_pause:LAB-2" and r["status"] == 200 for r in rows)


def test_control_main_is_rejected_and_audited(client):
    _, h = _pair(client)
    ct = _control(client, h)
    for target in ("MAIN_WALLET", "main_wallet", "MAIN"):
        r = _act(client, h, ct, "lab_pause", target)
        assert r.status_code == 403 and r.json()["error"] == "main_forbidden"
    assert any(r["endpoint"].startswith("control:lab_pause:MAIN") and r["status"] == 403 for r in MA.audit_tail(50))
    assert _act(client, h, ct, "drop_tables", "x").status_code == 403
    assert _act(client, h, ct, "lab_pause", "LAB-1' OR 1=1--").status_code == 403


def test_control_expired_token_and_wrong_device(client, monkeypatch):
    _, h1 = _pair(client, "one")
    _, h2 = _pair(client, "two")
    ct = _control(client, h1)
    assert _act(client, h2, ct, "health_check").status_code == 403           # token belongs to the other phone
    assert _act(client, h1, None, "health_check").status_code == 403         # no control token
    assert _act(client, h1, "x" * 43, "health_check").status_code == 403
    real_now = MC._now
    monkeypatch.setattr(MC, "_now", lambda: real_now() + timedelta(seconds=MC.CONTROL_TTL_S + 5))
    r = _act(client, h1, ct, "health_check")
    assert r.status_code == 403 and r.json()["error"] == "control_token_invalid"


def test_control_rate_limit_and_idempotency(client, monkeypatch):
    from paper_trading import m1_watch
    calls = []
    monkeypatch.setattr(m1_watch, "run_checks", lambda *a, **k: calls.append(1) or [{"code": "x", "ok": True}])
    _, h = _pair(client)
    ct = _control(client, h)
    first = _act(client, h, ct, "health_check", key="same-key-123")
    again = _act(client, h, ct, "health_check", key="same-key-123")
    assert first.status_code == again.status_code == 200 and len(calls) == 1 and again.json()["data"]["replayed"] is True
    assert _act(client, h, ct, "health_check", key="").status_code == 400
    for i in range(4):
        assert _act(client, h, ct, "health_check").status_code == 200
    r = _act(client, h, ct, "health_check")
    assert r.status_code == 429 and len(calls) == 5
    assert any(x["endpoint"] == "control:health_check" and x["status"] == 429 for x in MA.audit_tail(80))


def test_control_revoke_device_and_demo_is_not_owner(client, monkeypatch):
    other, h_other = _pair(client, "old phone")
    _, h = _pair(client)
    ct = _control(client, h)
    r = _act(client, h, ct, "device_revoke", other)
    assert r.status_code == 200 and r.json()["data"]["revoked"] is True
    assert client.get("/api/mobile/v1/me", headers=h_other).status_code == 401
    assert MC.is_owner({"scopes": "demo", "revoked": 0}) is False and MC.is_owner({"scopes": "read", "revoked": 0}) is True


def test_control_tokens_are_hashed_at_rest(client):
    _, h = _pair(client)
    ct = _control(client, h)
    from data_engine import storage
    with storage.get_conn() as c:
        dump = repr(c.execute("SELECT * FROM mobile_control_tokens").fetchall())
    assert ct not in dump and len(dump) > 10


# ------------------------------------------------------------------ Part E / D
def test_app_version_public_and_push_flag_off(client, monkeypatch):
    d = client.get("/api/mobile/v1/app_version")
    assert d.status_code == 200
    v = d.json()["data"]
    assert set(v) >= {"latest_version", "min_supported_version", "release_notes", "published_at"} and v["auto_install"] is False
    assert re.fullmatch(r"\d+\.\d+\.\d+", v["latest_version"]) and re.fullmatch(r"\d+\.\d+\.\d+", v["min_supported_version"])
    assert client.post("/api/mobile/v1/push/register", json={"token": "x"}).status_code == 401
    _, h = _pair(client)
    monkeypatch.delenv("SINDHU_PUSH_ENABLED", raising=False)
    r = client.post("/api/mobile/v1/push/register", json={"token": "x"}, headers=h)
    assert r.status_code == 503 and r.json()["error"] == "push_disabled"


def test_p3_sql_migration_has_rls_and_rollback():
    up = open(os.path.join(ROOT, "sql", "lab_wallets_p3.sql"), encoding="utf-8").read()
    down = open(os.path.join(ROOT, "sql", "lab_wallets_p3_rollback.sql"), encoding="utf-8").read()
    for t in LB.TABLES + MC.TABLES:
        assert f"ALTER TABLE public.{t} ENABLE ROW LEVEL SECURITY" in up and f"DROP TABLE IF EXISTS public.{t}" in down
    assert "FORCE ROW LEVEL SECURITY" not in up and "GRANT" not in up.replace("REVOKE", "")
    for t in ("lab_positions", "lab_journal", "wallet_state", "wallet_positions"):
        assert f"public.{t} " not in down and f"public.{t};" not in down


def test_home_market_regime_is_the_btc_gate_reading_not_the_state(monkeypatch):
    from paper_trading import p1_gates as g
    from sindhu_web.api import mobile_v1
    monkeypatch.setattr(g, "_cache", {("ma", "binance", 200): (1.0, (91000.0, 98000.0))})
    assert mobile_v1._regime_text() == "BTC below its 200-day average (91,000 vs 98,000)"
    monkeypatch.setattr(g, "_cache", {})
    assert mobile_v1._regime_text() is None


def test_telegram_pair_command_gives_a_working_one_time_code(test_db):
    from paper_trading import telegram_commands as tc
    MA._reset_for_tests()
    text = tc._COMMANDS["/pair"]("")
    code = re.search(r"code: (\d{6})", text).group(1)
    assert "5 min" in text
    bundle = MA.redeem_pairing_code(code, "phone")
    assert bundle["scopes"] == ["read"]
    with pytest.raises(PermissionError):
        MA.redeem_pairing_code(code, "again")                       # one use


def test_sub_allocations_add_up_to_exactly_100(test_db):
    LB._ready[0] = None
    _store([("a", 100, 35.0, -1.0), ("b", 100, 36.0, -1.0), ("c", 100, 37.0, -1.0)])
    LB.create_snapshot()
    ms = LB.members("LAB-3")
    assert len(ms) == 3 and sum(float(m["sub_alloc"]) for m in ms) == 100.0
    n = LB.wallet_numbers("LAB-3", {})
    assert n["equity"] == 100.0 and n["pnl"] == 0.0
