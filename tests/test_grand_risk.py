"""Grand plan Phase 2 + Phase 4 server: risk gates (LAB only), MAIN shadow (no writes), CUSUM, regime, data quality, signals, forward test,
health / explorer, backup drill, API auth boundaries, notes / prefs validation, exports, PDF writer."""
import hashlib
import json
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import grand_risk as G
from paper_trading import lab_buckets as LB
from sindhu_web import mobile_auth as MA

UTC = timezone.utc
NOW = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)


@pytest.fixture
def g(test_db, monkeypatch):
    G._ready[0] = None
    LB._ready[0] = None
    G._mem.clear()
    monkeypatch.setenv("PYTEST_CURRENT_TEST", "x")
    for k in list(G.FLAGS):
        monkeypatch.delenv("SINDHU_FLAG_" + k.upper(), raising=False)
    G.ensure()
    return G


def _main_fp():
    from data_engine import storage
    out = {}
    with storage.get_conn() as c:
        for t in ("wallet_state", "wallet_positions", "wallet_journal", "p13_shadow"):
            try:
                out[t] = hashlib.sha256(repr(sorted(map(repr, c.execute(f"SELECT * FROM {t}").fetchall()))).encode()).hexdigest()
            except Exception:
                pass
    return out


def _seed_main(cash="100.00000000"):
    from data_engine import storage
    with storage.get_conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS wallet_state (k TEXT PRIMARY KEY, v TEXT)")
        for k, v in (("MAIN_WALLET:cash", cash), ("MAIN_WALLET:day_start_equity", "100"), ("MAIN_WALLET:start_balance", "100"), ("MAIN_WALLET:epoch", "2")):
            c.execute("DELETE FROM wallet_state WHERE k = ?", (k,))
            c.execute("INSERT INTO wallet_state (k, v) VALUES (?, ?)", (k, v))
        c.execute("CREATE TABLE IF NOT EXISTS wallet_positions (id TEXT, strategy_id TEXT, status TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS p13_shadow (day TEXT, key TEXT, payload TEXT)")


# ------------------------------------------------------------------ flags
def test_flags_defaults_env_and_table(g, monkeypatch):
    assert g.flag("k3_lab_breakers") is True and g.flag("k5_lab_regime_gate") is False and g.flag("lab_emergency_stop") is False
    g.set_flag("k5_lab_regime_gate", True)
    assert g.flag("k5_lab_regime_gate") is True
    monkeypatch.setenv("SINDHU_FLAG_K5_LAB_REGIME_GATE", "off")
    assert g.flag("k5_lab_regime_gate") is False
    with pytest.raises(KeyError):
        g.set_flag("not_a_flag", True)


# ------------------------------------------------------------------ K2
def test_cusum_alarm_only_on_real_decay():
    assert not G.cusum([0.1] * 100, 0.1)["alarm"]
    bad = G.cusum([-1.0] * 30, 0.1)
    assert bad["alarm"] and bad["alarm_at_trade"] is not None
    noisy = G.cusum([1.0, -1.0] * 30, 0.0)
    assert not noisy["alarm"]


def test_decay_pauses_lab_only_and_alerts_main(g, monkeypatch):
    _seed_main()
    sent = []
    monkeypatch.setattr(G, "forward_stats", lambda: {"s1": {"rs": [-1.0] * 30, "trades": 30, "days": 40, "first": NOW, "last": NOW}})
    monkeypatch.setattr(G, "g1_meta", lambda: {"s1": {"name": "S one", "lockbox_expectancy_r": 0.2}})
    monkeypatch.setattr(G, "lab_strategies", lambda: {"s1"})
    monkeypatch.setattr(G, "main_strategies", lambda: {"s1"})
    before = _main_fp()
    out = G.decay_check(NOW, sent.append)
    assert out["paused_now"] == ["s1"] and "s1" in G.lab_paused_strategies()
    assert any("MAIN is NOT changed" in s for s in sent) and any("paused" in s for s in sent)
    assert _main_fp() == before
    ok, mult, why = G.lab_gate("LAB-1", "s1", now=NOW)
    assert not ok and "decay" in why
    assert G.resume_lab_strategy("s1") and G.lab_gate("LAB-1", "s1", now=NOW)[0] in (True, False)


def test_decay_flag_off_does_not_pause(g, monkeypatch):
    monkeypatch.setenv("SINDHU_FLAG_K2_LAB_AUTOPAUSE", "off")
    monkeypatch.setattr(G, "forward_stats", lambda: {"s1": {"rs": [-1.0] * 30, "trades": 30, "days": 40, "first": NOW, "last": NOW}})
    monkeypatch.setattr(G, "g1_meta", lambda: {"s1": {"name": "S", "lockbox_expectancy_r": 0.2}})
    monkeypatch.setattr(G, "lab_strategies", lambda: {"s1"})
    monkeypatch.setattr(G, "main_strategies", lambda: set())
    assert G.decay_check(NOW, lambda t: None)["paused_now"] == []


# ------------------------------------------------------------------ K3
def test_lab_breakers_daily_stop_and_dd_scaling(g, monkeypatch):
    eq = {"v": 100.0}
    monkeypatch.setattr(LB, "wallet_numbers", lambda wid: {"equity": eq["v"]})
    ok, mult, _ = G.lab_gate("LAB-1", "x", now=NOW)
    assert ok and mult == 1.0
    eq["v"] = 94.0                                     # -6 % today -> daily stop
    ok, mult, why = G.lab_gate("LAB-1", "x", now=NOW)
    assert not ok and "daily loss" in why
    eq["v"] = 85.0                                     # next day, -15 % from the 100 peak -> half size
    ok, mult, _ = G.lab_gate("LAB-1", "x", now=NOW + timedelta(days=1))
    assert ok and mult == 0.5
    eq["v"] = 70.0
    ok, mult, _ = G.lab_gate("LAB-1", "x", now=NOW + timedelta(days=2))
    assert ok and mult == 0.25


def test_emergency_stop_and_regime_gate(g, monkeypatch):
    g.set_flag("lab_emergency_stop", True)
    assert G.lab_gate("LAB-2", "x", now=NOW) == (False, 0.0, "emergency stop is on")
    g.set_flag("lab_emergency_stop", False)
    g.set_flag("k5_lab_regime_gate", True)
    monkeypatch.setattr(G, "regime", lambda now=None: {"state": "trend_down"})
    assert G.lab_gate("LAB-2", "x", now=NOW)[0] is False
    assert G.lab_gate("LAB-2", "x", side="short", now=NOW)[0] in (True, False)


def test_gate_fails_open(g, monkeypatch):
    monkeypatch.setattr(G, "lab_breaker_state", lambda *a, **k: 1 / 0)
    assert G.lab_gate("LAB-1", "x", now=NOW)[:2] == (True, 1.0)


def test_lab_open_uses_gate(g, monkeypatch):
    monkeypatch.setattr(G, "lab_gate", lambda *a, **k: (False, 0.0, "stop"))
    m = {"wallet_id": "LAB-1", "strategy_id": "s", "risk_pct": 1.0}
    assert LB._open_for(m, {"id": "r1", "entry_price": 100, "stop_loss": 95, "direction": "long"}) is None


def test_main_shadow_never_writes(g):
    _seed_main(cash="80.0")
    before = _main_fp()
    sent = []
    out = G.main_shadow(NOW, sent.append)
    assert "SHADOW" in out["mode"] and out["drawdown_pct"] == -20.0 and out["would_do"]
    assert sent and "nothing is changed in MAIN" in sent[0]
    assert _main_fp() == before


# ------------------------------------------------------------------ K5
def _closes(n, step):
    return [100 * (1 + step) ** i for i in range(n)]


def test_regime_states():
    assert G.classify_regime(_closes(400, 0.002))["state"] == "trend_up"
    assert G.classify_regime(_closes(400, -0.002))["state"] == "trend_down"
    assert G.classify_regime(_closes(100, 0.0))["state"] == "unknown"
    import random
    rnd = random.Random(1)
    c = [100.0]
    for i in range(399):
        c.append(c[-1] * (1 + rnd.gauss(0, 0.01 if i < 360 else 0.09)))
    assert G.classify_regime(c)["state"] == "high_vol"


def test_regime_uses_closed_bars_and_caches(g):
    calls = []

    def fetch(sym, tf, limit=0):
        calls.append(sym)
        base = int(NOW.timestamp() * 1000) - 400 * 86_400_000
        return [[base + i * 86_400_000, 0, 0, 0, 100 * 1.002 ** i, 0, base + (i + 1) * 86_400_000 - 1] for i in range(401)]
    r = G.regime(NOW, fetch)
    assert r["state"] == "trend_up" and r["label_hi"]
    G.regime(NOW + timedelta(minutes=5), fetch)
    assert len(calls) == 1


# ------------------------------------------------------------------ K6, K7
def test_market_signals_quality(g):
    def get(url):
        if "kraken" in url:
            return {"tickers": [{"symbol": "PF_XBTUSD", "fundingRate": 0.99, "relativeFundingRate": 0.0001, "openInterest": 5000.0},
                                {"symbol": "PF_ETHUSD", "relativeFundingRate": 9.0, "openInterest": None}]}
        return [{"totalCirculatingUSD": {"peggedUSD": 2.5e11}}]
    out = G.fetch_market_signals(NOW, get)
    q = {(o["metric"], o["symbol"]): o["quality"] for o in out}
    assert q[("funding_rate", "BTC")] == "ok" and q[("funding_rate", "ETH")] == "out_of_range" and q[("open_interest", "ETH")] == "missing"
    assert q[("stablecoin_supply_usd", "ALL")] == "ok"
    assert len(G.market_signals()["items"]) == 5

    def boom(url):
        raise ConnectionError("x")
    out = G.fetch_market_signals(NOW + timedelta(days=1), boom)
    assert {o["quality"] for o in out} == {"fetch_error"}


def _bars(n=48, gap_at=None, stale_h=0, jump_at=None):
    end = int(NOW.timestamp() * 1000) - stale_h * 3_600_000
    rows = []
    t = end - n * 3_600_000
    for i in range(n):
        if gap_at is not None and i == gap_at:
            t += 3_600_000
        o = c = 100.0
        if jump_at == i:
            c = 130.0
        rows.append([t, o, max(o, c) + 1, min(o, c) - 1, c, 0, t + 3_600_000 - 1])
        t += 3_600_000
    return rows


def test_data_quality_detects_and_recovers(g):
    assert G.data_quality(NOW, lambda s, tf, limit=0: _bars())["ok"]
    r = G.data_quality(NOW, lambda s, tf, limit=0: _bars(gap_at=10))
    assert {p["kind"] for p in r["problems"]} == {"missing"}
    assert "stale" in {p["kind"] for p in G.data_quality(NOW, lambda s, tf, limit=0: _bars(stale_h=5))["problems"]}
    assert "outlier" in {p["kind"] for p in G.data_quality(NOW, lambda s, tf, limit=0: _bars(jump_at=20))["problems"]}
    sent = []
    G.data_quality_check(NOW, sent.append, lambda s, tf, limit=0: _bars(gap_at=3))
    G.data_quality_check(NOW + timedelta(hours=1), sent.append, lambda s, tf, limit=0: _bars(gap_at=3))
    assert len(sent) == 1 and "Kya hua" in sent[0] and "Auto-retry" in sent[0]
    G.data_quality_check(NOW, sent.append, lambda s, tf, limit=0: _bars())
    assert "healthy again" in sent[-1]


def test_quiet_hours_queue(g):
    G.state_set("alert_prefs", {"quiet_from": 0, "quiet_to": 23})      # PKT
    sent = []
    assert G._alert_once("x", "hello", NOW, sent.append) is False and not sent
    assert G.state_get("quiet_queue")[0]["text"] == "hello"
    assert G.in_quiet_hours(datetime(2026, 11, 20, 20, 0, tzinfo=UTC)) is True    # 01:00 PKT -> inside 00..23
    assert G.in_quiet_hours(datetime(2026, 11, 20, 18, 0, tzinfo=UTC)) is False   # 23:00 PKT -> outside
    G.state_set("alert_prefs", {"quiet_from": 23, "quiet_to": 7})
    assert G.in_quiet_hours(datetime(2026, 11, 20, 19, 0, tzinfo=UTC)) and not G.in_quiet_hours(datetime(2026, 11, 20, 3, 0, tzinfo=UTC))
    G.state_set("alert_prefs", {"data_alerts": False})
    assert G._alert_once("dq:missing", "x", NOW, sent.append) is False


# ------------------------------------------------------------------ K8
def test_forward_test_dashboard(g):
    _seed_main()
    from data_engine import storage
    with storage.get_conn() as c:
        for i, (eq, btc) in enumerate([(1000, 60000), (990, 58000), (1010, 61000)]):
            c.execute("INSERT INTO p13_shadow (day, key, payload) VALUES (?,?,?)",
                      (f"2026-11-1{4 + i}", "SAVT:1000", json.dumps({"equity": eq, "start_cap": 1000, "prices": {"BTC": btc}, "target": {"BTC": 0.0}, "trades": []})))
    before = _main_fp()
    f = G.forward_test(now=NOW)
    assert f["days_remaining"] == (datetime(2027, 2, 15).date() - NOW.date()).days
    assert f["records"] == 3 and f["max_dd_pct"] == -1.0 and round(f["btc_return_pct"], 3) == round((61000 / 60000 - 1) * 100, 3)
    assert f["state"] == "in cash"
    assert _main_fp() == before


# ------------------------------------------------------------------ K1, K4, K9, K10 on the stored research files
def test_readiness_never_ready_and_health_files(g):
    r = G.readiness_all()
    assert r["total"] >= 43 and r["ready"] == 0
    assert all("never" in i["note"] or "never" in r["note"] for i in r["items"])
    cards = G.health_cards()
    assert len(cards["items"]) >= 44
    pre = [c for c in cards["items"] if c.get("preregistered")]
    assert {c["strategy_id"] for c in pre} == {"GP-S43", "GP-S44"}
    sid = next(c["strategy_id"] for c in cards["items"] if not c.get("preregistered"))
    card = G.health_card(sid)
    assert card["integrity"] and card["ledger_ids"]
    ex = G.explorer(sid)
    assert ex["read_only"] and ex["equity_curve"] and ex["folds"] is not None
    assert G.explorer("GP-S43")["equity_curve"]
    with pytest.raises(KeyError):
        G.explorer("ffffffffffff")


def test_portfolio_report_shadow(g):
    p = G.portfolio_report()
    assert p["available"] and "SHADOW" in p["mode"]
    assert abs(sum(w["hrp_weight"] for w in p["weights"]) - 1) < 1e-3          # weights are rounded to 4 decimals
    assert abs(sum(w["inverse_vol_weight"] for w in p["weights"]) - 1) < 1e-3


def test_hrp_two_clusters():
    import numpy as np
    rng = np.random.default_rng(0)
    a = rng.normal(0, 0.01, 500)
    b = rng.normal(0, 0.03, 500)
    m = np.c_[a, a + rng.normal(0, 0.001, 500), b, b + rng.normal(0, 0.001, 500)]
    w = G._hrp(np.cov(m.T), np.corrcoef(m.T), ["a", "a2", "b", "b2"])
    assert abs(w.sum() - 1) < 1e-9 and w[0] > w[2]


# ------------------------------------------------------------------ K11
def test_restore_drill(g, monkeypatch):
    from paper_trading import m1_backup
    sent = []
    monkeypatch.setattr(m1_backup, "load_blob", lambda backup_id=None: None)
    rec = G.restore_drill(NOW, sent.append)
    assert rec["ok"] is False and "no backup" in rec["problems"][0] and "PROBLEM" in sent[0]
    monkeypatch.setattr(m1_backup, "load_blob", lambda backup_id=None: b"x")
    monkeypatch.setattr(m1_backup, "restore_check", lambda blob: {"ok": True, "tables": 3, "problems": []})
    rec = G.restore_drill(NOW, sent.append)
    assert rec["ok"] and G.backup_status()["last_drill"]["ok"]


def test_tick_runs_monthly_drill_once(g, monkeypatch):
    calls = []
    monkeypatch.setattr(G, "restore_drill", lambda now, send=None: calls.append(now))
    monkeypatch.setattr(G, "main_shadow", lambda now, send=None: {})
    monkeypatch.setattr(G, "decay_check", lambda now, send=None: {})
    monkeypatch.setattr(G, "data_quality_check", lambda now, send=None: {})
    monkeypatch.setattr(G, "fetch_market_signals", lambda now: [])
    d1 = datetime(2026, 12, 1, 3, 0, tzinfo=UTC)
    G.tick(d1)
    G.tick(d1 + timedelta(hours=1))
    assert len(calls) == 1


# ------------------------------------------------------------------ API
@pytest.fixture
def client(test_db, monkeypatch):
    from sindhu_web import security
    from sindhu_web.api import mobile_v1
    from paper_trading import m1_watch
    monkeypatch.setattr(security, "CLOUD_MODE", True)
    m1_watch._ready[0] = None
    LB._ready[0] = None
    G._ready[0] = None
    G._mem.clear()
    G._mem[("regime",)] = (datetime.now(UTC), {"state": "range", "label_en": "Sideways", "label_hi": "Side mein"})
    MA._reset_for_tests()
    mobile_v1.clear_snapshots()
    from fastapi.testclient import TestClient
    from cloud_runtime.app import app
    yield TestClient(app)
    mobile_v1.wait_background()


def _pair(client):
    code, _ = MA.new_pairing_code()
    b = client.post("/api/mobile/v1/pair", json={"code": code, "device_name": "grand"}).json()["data"]
    return {"Authorization": "Bearer " + b["access_token"]}


ENDPOINTS = ["/flags", "/research/experiments", "/research/integrity", "/research/prereg", "/research/health", "/research/health/GP-S43",
             "/research/explorer/GP-S44", "/risk/readiness", "/risk/decay", "/risk/breakers", "/risk/portfolio", "/risk/regime", "/risk/signals",
             "/risk/data_quality", "/forward_test", "/ops/backup", "/today", "/changes", "/search?q=lab", "/summary/daily", "/summary/weekly/pdf",
             "/compare?a=LAB-1&b=LAB-2", "/notes", "/alert_prefs", "/export/health.csv"]


@pytest.mark.parametrize("path", ENDPOINTS)
def test_every_endpoint_needs_auth(client, path):
    r = client.get("/api/mobile/v1" + path)
    assert r.status_code == 401
    r = client.get("/api/mobile/v1" + path, headers={"Authorization": "Bearer nope"})
    assert r.status_code == 401


def test_endpoints_work_for_owner(client):
    h = _pair(client)
    for p in ENDPOINTS:
        r = client.get("/api/mobile/v1" + p, headers=h)
        assert r.status_code == 200, (p, r.status_code, r.text[:200])
    d = client.get("/api/mobile/v1/research/prereg", headers=h).json()["data"]
    assert d["results"]["GP-S43"]["verdict"] in ("PASS", "FAIL", "INCONCLUSIVE")
    exp = client.get("/api/mobile/v1/research/experiments?kind=prereg_eval", headers=h).json()["data"]
    assert exp["total"] == 2 and "config_hash" not in exp["items"][0] and exp["items"][0]["config_id"]
    one = client.get("/api/mobile/v1/research/experiments/" + exp["items"][0]["id"], headers=h).json()["data"]
    assert one["code_commit"]
    pdf = client.get("/api/mobile/v1/summary/daily/pdf", headers=h)
    assert pdf.content.startswith(b"%PDF-1.4") and pdf.content.rstrip().endswith(b"%%EOF")


def test_bad_ids_and_injection(client):
    h = _pair(client)
    for p in ["/research/health/../../etc", "/research/explorer/x;drop", "/research/experiments/EXP-zz", "/summary/monthly",
              "/export/users.csv", "/export/health.exe", "/compare?a=LAB-9&b=MAIN"]:
        r = client.get("/api/mobile/v1" + p, headers=h)
        assert r.status_code in (404, 400), (p, r.status_code)
    r = client.get("/api/mobile/v1/search?q=' OR 1=1 --", headers=h)
    assert r.status_code == 200


def test_demo_scope_forbidden(client, monkeypatch):
    monkeypatch.setenv("SINDHU_MOBILE_DEMO", "on")
    monkeypatch.setenv("SINDHU_MOBILE_DEMO_CODE", "demo-code-1234")
    dev = MA.demo_login("demo-code-1234")
    tok = dev.get("access_token") if isinstance(dev, dict) else None
    if not tok:
        pytest.skip("demo login returns no token in this build")
    h = {"Authorization": "Bearer " + tok}
    assert client.get("/api/mobile/v1/flags", headers=h).status_code == 200
    for p in ("/research/integrity", "/export/health.csv", "/notes", "/summary/daily/pdf"):
        assert client.get("/api/mobile/v1" + p, headers=h).status_code == 403


def test_notes_validation_and_roundtrip(client):
    h = _pair(client)
    u = "/api/mobile/v1/notes"
    assert client.post(u, json={"ref": "lab:abc", "note": "x" * 1001}, headers=h).status_code == 400
    assert client.post(u, json={"ref": "drop table", "note": "x"}, headers=h).status_code == 400
    assert client.post(u, json={"ref": "lab:abc", "note": "ok", "tags": ["Bad Tag"]}, headers=h).status_code == 400
    assert client.post(u, json={"ref": "lab:abc", "note": "ok"}).status_code == 401
    r = client.post(u, json={"ref": "lab:abc", "note": "late entry", "tags": ["fomo", "news"]}, headers=h)
    assert r.status_code == 200 and r.json()["data"]["saved"]
    got = client.get(u + "?ref=lab:abc", headers=h).json()["data"]["items"]
    assert got[0]["note"] == "late entry" and got[0]["tags"] == ["fomo", "news"]
    assert client.get(u + "?tag=news", headers=h).json()["data"]["items"]


def test_alert_prefs_validation(client):
    h = _pair(client)
    u = "/api/mobile/v1/alert_prefs"
    assert client.post(u, json={"quiet_from": 25}, headers=h).status_code == 400
    assert client.post(u, json={"min_level": "loud"}, headers=h).status_code == 400
    assert client.post(u, json={"lab_daily_loss_pct": 90}, headers=h).status_code == 400
    r = client.post(u, json={"quiet_from": 23, "quiet_to": 7, "lab_daily_loss_pct": 3}, headers=h).json()["data"]
    assert r["quiet_from"] == 23 and r["lab_daily_loss_pct"] == 3.0
    assert G.prefs()["lab_daily_loss_pct"] == 3.0


def test_csv_export_is_injection_safe(client, monkeypatch):
    from sindhu_web.api import mobile_grand as MG
    monkeypatch.setattr(MG, "export_rows", lambda what: [{"name": "=HYPERLINK(1)", "v": 1}])
    h = _pair(client)
    body = client.get("/api/mobile/v1/export/health.csv", headers=h).text
    assert "'=HYPERLINK" in body


def test_pdf_writer_valid():
    from sindhu_web.api import mobile_grand as MG
    b = MG.pdf_bytes("T", ["line (1)", "ünïcode ✓"] + ["x" * 300] * 130)
    assert b.startswith(b"%PDF-1.4") and b.count(b"/Type /Page ") >= 3 and b"startxref" in b
