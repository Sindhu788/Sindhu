"""Master plan V4 U1/U3: "Aaj ka haal" numbers and the daily Hinglish report. Numbers only from stored rows; missing = NOT VERIFIED;
saved without OWNER_CHAT_ID; sent to the owner's private chat only (Cloud, OWNER_CHAT_ID set); exact format, fixed last line."""
import uuid
from datetime import datetime, timezone

import pytest

from paper_trading import daily_hinglish_report as dr


NOW = datetime(2026, 11, 9, 18, 30, tzinfo=timezone.utc)          # 23:30 PKT on 9 Nov; the PKT day started 8 Nov 19:00 UTC


@pytest.fixture
def db(test_db, monkeypatch):
    monkeypatch.setattr(dr, "_engine_state", lambda: {"running": True, "last_tick_at": "2026-11-09T18:29:00+00:00"})
    monkeypatch.setattr(dr, "_kill_switch", lambda: False)
    monkeypatch.setattr(dr, "_wallet_flags", lambda: {"daily_limit_hit": False, "equity": 100.84})
    monkeypatch.setattr(dr, "_system", lambda: {"trading": "enabled", "candles": None})
    monkeypatch.delenv("OWNER_CHAT_ID", raising=False)
    monkeypatch.delenv("SINDHU_CLOUD_MODE", raising=False)
    monkeypatch.delenv("SINDHU_DAILY_REPORT_SEND", raising=False)
    return test_db


def _seed(conn_rows):
    from data_engine import storage
    from paper_trading import wallet
    wallet.ensure()
    with storage.get_conn() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS paper_scan_log (
            id TEXT PRIMARY KEY, started_at TEXT NOT NULL, completed_at TEXT NOT NULL, kind TEXT NOT NULL, outcome TEXT NOT NULL, reason TEXT NOT NULL,
            coins_scanned INTEGER NOT NULL, candidates INTEGER NOT NULL, rejected INTEGER NOT NULL, accepted INTEGER NOT NULL,
            no_trade INTEGER NOT NULL, errors INTEGER NOT NULL, market_json TEXT NOT NULL)''')
        for kind, at, *rest in conn_rows:
            if kind == "scan":
                conn.execute("INSERT INTO paper_scan_log VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                             (uuid.uuid4().hex, at, at, "tick", "complete", "", 10, 0, 0, 0, 0, rest[0], "[]"))
            elif kind == "journal":
                conn.execute("INSERT INTO wallet_journal (id, wallet_id, created_at, event) VALUES (?, 'MAIN_WALLET', ?, ?)", (uuid.uuid4().hex, at, rest[0]))
            elif kind == "closed":
                conn.execute("INSERT INTO wallet_positions (id, wallet_id, strategy_id, strategy_name, status, pnl, closed_at) "
                             "VALUES (?, 'MAIN_WALLET', ?, ?, 'closed', ?, ?)", (uuid.uuid4().hex, rest[0], rest[0], rest[1], at))


def test_counts_use_the_pkt_day_window_and_real_rows(db):
    _seed([
        ("scan", "2026-11-08T18:59:00+00:00", 5),              # 8 Nov 23:59 PKT: yesterday, not counted
        ("scan", "2026-11-08T19:00:00+00:00", 0),              # 00:00 PKT 9 Nov: counted
        ("scan", "2026-11-09T12:00:00+00:00", 2),
        ("journal", "2026-11-09T01:00:00+00:00", "entry"), ("journal", "2026-11-09T02:00:00+00:00", "entry"),
        ("journal", "2026-11-09T03:00:00+00:00", "reject"), ("journal", "2026-11-08T10:00:00+00:00", "entry"),
        ("closed", "2026-11-09T05:00:00+00:00", "TSMOM_1d", 0.61), ("closed", "2026-11-09T06:00:00+00:00", "RSI_x", 0.23),
        ("closed", "2026-11-08T05:00:00+00:00", "OLD", 9.0),
    ])
    d = dr.collect(NOW)
    assert d["pkt_day"] == "2026-11-09"
    assert (d["scans"], d["errors"], d["signals"], d["trades_opened"], d["trades_closed"]) == (2, 2, 3, 2, 2)
    assert d["pnl_usd"] == 0.84 and d["pnl_pct"] == 0.84
    assert d["mission_pct"] == 28.0 and d["mission_met"] is False
    assert d["best_strategy"] == {"name": "TSMOM_1d", "pnl": 0.61}
    assert d["issues"] == ["Scans mein 2 error(s)"]
    text = dr.render_text(d)
    assert text.splitlines() == [
        "\U0001F4CA SINDHU roz ki report — 9 Nov (18:30 UTC / 23:30 PKT tak)",
        "Engine: chal raha hai ✅ | Scans: 2 | Errors: 2",
        "Signals: 3 | Trades: 2 khule, 2 band",
        "Aaj ka paper P&L: +$0.84 (+0.84%)",
        "Mission $3: 28% ❌",
        "Sabse achhi strategy: TSMOM_1d (+$0.61)",
        "Dhyan do: Scans mein 2 error(s)",
        "Yaad rakho: ye paper trading hai, asli paisa nahi.",
    ]


def test_missing_sources_say_not_verified_never_zero(db, monkeypatch):
    monkeypatch.setattr(dr, "_scan_counts", lambda s, e: (None, None))
    monkeypatch.setattr(dr, "_wallet_counts", lambda s, e: {"signals": None, "opened": None, "closed": None, "pnl": None, "best": None})
    monkeypatch.setattr(dr, "_engine_state", lambda: {"running": None, "last_tick_at": None})
    d = dr.collect(NOW)
    text = dr.render_text(d)
    assert "Engine: NOT VERIFIED | Scans: NOT VERIFIED | Errors: NOT VERIFIED" in text
    assert "Aaj ka paper P&L: NOT VERIFIED (NOT VERIFIED)" in text
    assert "Mission $3: NOT VERIFIED" in text and "Sabse achhi strategy: —" in text
    assert text.splitlines()[-1] == dr.LAST_LINE
    assert d["mission_pct"] is None and d["pnl_usd"] is None


def test_issues_red_lines(db, monkeypatch):
    monkeypatch.setattr(dr, "_engine_state", lambda: {"running": False, "last_tick_at": None})
    monkeypatch.setattr(dr, "_kill_switch", lambda: True)
    monkeypatch.setattr(dr, "_wallet_flags", lambda: {"daily_limit_hit": True, "equity": 94.0})
    iss = dr.collect(NOW)["issues"]
    assert any("Kill switch" in x for x in iss) and any("Engine ruka" in x for x in iss) and any("Daily loss limit" in x for x in iss)


def test_stuck_engine_is_flagged(db, monkeypatch):
    monkeypatch.setattr(dr, "_engine_state", lambda: {"running": True, "last_tick_at": "2026-11-09T16:00:00+00:00"})
    assert any("atka" in x for x in dr.collect(NOW)["issues"])


def test_not_due_before_2330_pkt(db):
    assert dr.run_once(datetime(2026, 11, 9, 18, 29, tzinfo=timezone.utc)) == {"action": "not yet"}
    assert dr.list_reports() == []


def test_saved_without_owner_chat_and_nothing_is_sent(db, monkeypatch):
    sent = []
    monkeypatch.setattr(dr, "_send", lambda t: sent.append(t) or {"ok": True})
    monkeypatch.setenv("SINDHU_CLOUD_MODE", "1")
    r = dr.run_once(NOW)
    assert r["action"] == "saved" and "OWNER_CHAT_ID" in r["status"] and sent == []
    rows = dr.list_reports()
    assert len(rows) == 1 and rows[0]["pkt_day"] == "2026-11-09" and rows[0]["text"].endswith(dr.LAST_LINE)
    assert dr.run_once(NOW)["action"] == "saved" and len(dr.list_reports()) == 1      # once per PKT day


def test_sent_once_to_owner_chat_on_cloud(db, monkeypatch):
    sent = []
    monkeypatch.setattr(dr, "_send", lambda t: sent.append(t) or {"ok": True})
    monkeypatch.setenv("SINDHU_CLOUD_MODE", "1")
    monkeypatch.setenv("OWNER_CHAT_ID", "123456789")
    assert dr.run_once(NOW)["action"] == "sent"
    assert dr.run_once(NOW)["action"] == "saved"
    assert len(sent) == 1 and dr.list_reports()[0]["telegram_status"] == "sent"


def test_laptop_does_not_send_even_with_owner_chat(db, monkeypatch):
    sent = []
    monkeypatch.setattr(dr, "_send", lambda t: sent.append(t) or {"ok": True})
    monkeypatch.setenv("OWNER_CHAT_ID", "123456789")
    assert dr.run_once(NOW)["action"] == "saved" and sent == []


def test_failed_send_retries_at_most_three_times(db, monkeypatch):
    calls = []
    monkeypatch.setattr(dr, "_send", lambda t: calls.append(t) or {"ok": False, "error": "x"})
    monkeypatch.setenv("SINDHU_CLOUD_MODE", "1")
    monkeypatch.setenv("OWNER_CHAT_ID", "123456789")
    for _ in range(5):
        dr.run_once(NOW)
    assert len(calls) == dr.MAX_SEND_ATTEMPTS
    assert dr.list_reports()[0]["telegram_status"].startswith("send failed (3/3)")


def test_private_send_escapes_html_and_uses_owner_chat_only(monkeypatch):
    from paper_trading import telegram_bot
    got = []
    monkeypatch.setattr(telegram_bot, "send_private_message", lambda t: got.append(t) or {"ok": True})
    dr._send("Sabse achhi strategy: A<B & C")
    assert got == ["Sabse achhi strategy: A&lt;B &amp; C"]


def test_api_endpoints_need_login_and_work(test_db, monkeypatch, tmp_path):
    from fastapi.testclient import TestClient
    from sindhu_web import security, auth, assets
    monkeypatch.setattr(auth, "_CRED_FILE", f"auth_v4r_{tmp_path.name}.json")
    monkeypatch.setattr(auth, "_SESSIONS_FILE", f"sess_v4r_{tmp_path.name}.json")
    monkeypatch.setattr(security, "_is_lan_client", lambda h: True)
    assets.reset()
    import cloud_runtime.app as cloud
    c = TestClient(cloud.app, follow_redirects=False)
    for p in ("/api/v4/aaj", "/api/v4/daily-reports", "/api/v4/daily-reports/preview"):
        assert c.get(p).status_code == 401, p
    monkeypatch.setenv("DASHBOARD_PASSWORD", "owner-secret-xyz-1")
    assert c.post("/api/auth/login", json={"username": "owner", "password": "owner-secret-xyz-1"}).status_code == 200
    a = c.get("/api/v4/aaj?refresh=true").json()
    assert a["paper_only"] is True and "pkt_day" in a and "issues" in a and a["mission_target_usd"] == 3.0
    assert c.get("/api/v4/daily-reports").json()["ok"] is True
    pv = c.get("/api/v4/daily-reports/preview").json()
    assert pv["saved"] is False and pv["sent"] is False and pv["text"].endswith(dr.LAST_LINE)
