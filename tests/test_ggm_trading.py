"""GGM Phase 1 R4/R5 + Phase 2 T1-T10 + W1 catch-up log. PAPER ONLY; MAIN tables and the tracker are never written."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import ggm_jobs as J, ggm_prereg as R, ggm_trading as T
from tests.test_ggm import NOW, _exec, _lab_trade, _main_trade, db  # noqa: F401
from tests.test_mobile_p3 import _fingerprint
from tests.test_p2_private_access import _owner, client, pa  # noqa: F401

UTC = timezone.utc


@pytest.fixture(autouse=True)
def _reset():
    R._ready[0] = None
    yield


def _closes(n=60, start=100.0, step=1.0):
    return {(NOW - timedelta(days=n - 1 - i)).strftime("%Y-%m-%d"): start + step * i for i in range(n)}


# ------------------------------------------------------------------ T8 benchmarks
def test_benchmarks_bh_and_dca():
    c = _closes(60)
    b = T.benchmarks(NOW - timedelta(days=59), NOW, 100.0, c)
    assert b["available"] and len(b["bh"]) == 60 == len(b["dca"])
    cost = 0.0015
    assert b["bh"][0]["equity"] == pytest.approx(100 * (1 - cost), abs=1e-3)
    assert b["bh"][-1]["equity"] == pytest.approx(100 * (1 - cost) * c[max(c)] / c[min(c)], abs=1e-3)
    assert b["dca"][0]["equity"] < 100.0 and b["dca"][-1]["equity"] < b["bh"][-1]["equity"]   # rising market: DCA buys later, higher
    assert not T.benchmarks(NOW, NOW, 100.0, {})["available"]


# ------------------------------------------------------------------ T9 heatmap + streaks, T5 leaderboard
def test_heatmap_streaks_and_leaderboard(db):
    _main_trade(1, 1.0, "2026-10-05 08:00:00")
    _main_trade(2, 2.0, "2026-10-06 08:00:00")
    _main_trade(3, -1.0, "2026-11-02 08:00:00")
    _lab_trade(1, "LAB-1", 0.5, "2026-11-19 09:00:00")
    _lab_trade(2, "LAB-1", -0.2, "2026-11-19 10:00:00")
    _lab_trade(3, "LAB-1", -0.1, "2026-11-19 11:00:00")
    before = _fingerprint()
    h = {r["id"]: r for r in T.heatmap()["rows"]}
    assert h["MAIN_WALLET"]["months"]["2026-10"]["ret_pct"] == 3.0 and h["MAIN_WALLET"]["months"]["2026-11"]["ret_pct"] == pytest.approx(-100 / 103, abs=1e-3)
    assert h["MAIN_WALLET"]["streaks"] == {"current": -1, "longest_win": 2, "longest_loss": 1}
    assert h["LAB-1"]["streaks"]["longest_loss"] == 2 and h["LAB-1"]["months"]["2026-11"]["few"] is True
    assert set(h) >= {"MAIN_WALLET", "LAB-1", "LAB-5", "SAVT"}
    lb = T.leaderboard(NOW)
    assert "NOT a recommendation" in lb["note"]
    row = [r for r in lb["windows"]["7d"] if r["source"] == "LAB"][0]
    assert row["trades"] == 3 and row["net_pnl"] == pytest.approx(0.2) and row["few"] is True
    assert [r for r in lb["windows"]["90d"] if r["source"] == "MAIN"][0]["trades"] == 3
    assert _fingerprint() == before


# ------------------------------------------------------------------ T6 risk of ruin, T7 sizer
def test_risk_of_ruin_extremes_and_determinism():
    sure_loss = T.risk_of_ruin(win_pct=0, avg_win_r=1, avg_loss_r=1, risk_pct=2.0, n_trades=200, paths=200)
    assert sure_loss["p_dd50_pct"] == 100.0
    sure_win = T.risk_of_ruin(win_pct=100, avg_win_r=1, avg_loss_r=1, risk_pct=2.0, n_trades=200, paths=200)
    assert sure_win["p_dd50_pct"] == 0.0 and sure_win["median_max_dd_pct"] == 0.0
    a = T.risk_of_ruin(win_pct=40, avg_win_r=2, avg_loss_r=1, risk_pct=1, paths=300)
    assert a == T.risk_of_ruin(win_pct=40, avg_win_r=2, avg_loss_r=1, risk_pct=1, paths=300)
    assert T.risk_of_ruin(r_multiples=[1.0, -1.0], risk_pct=1, paths=200)["source"].startswith("bootstrap")


def test_position_size_spot_only():
    s = T.position_size(1000, 1, 100, 95)
    assert s["qty"] == 2.0 and s["risk_usd"] == 10.0 and s["notional"] == 200.0 and s["leverage"] == 1 and not s["capped_by_account"]
    c = T.position_size(100, 2, 100, 99.9)                           # tiny stop -> capped at the account size (no leverage)
    assert c["capped_by_account"] and c["notional"] == 100.0
    for bad in ((1000, 3, 100, 95), (1000, 1, 100, 100), (0, 1, 100, 95)):
        with pytest.raises(ValueError):
            T.position_size(*bad)


# ------------------------------------------------------------------ T2 / T3 / T1
def test_execution_quality_and_shadow_real(db):
    _exec("INSERT INTO paper_positions (id, exchange, symbol, direction, entry_price, size, entry_time, created_at) VALUES (?,?,?,?,?,?,?,?)",
          ("R1", "okx", "ETH/USDT", "long", 100.0, 1.0, 0, "2026-11-19 09:00:00"))
    _exec("INSERT INTO lab_trades (id, wallet_id, strategy_id, research_position_id, symbol, timeframe, side, entry_price, exit_price, qty, notional, "
          "fee_entry, fee_exit, pnl, opened_at, closed_at, close_reason) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
          ("LX", "LAB-2", "s1", "R1", "ETH/USDT", "1h", "long", 100.05, 110.0, 0.1, 10.005, 0.010005, 0.011, 0.97, "2026-11-19 09:00:00", "2026-11-19 10:00:00", "tp"))
    q = T.execution_quality()
    r = q["rows"][0]
    assert r["slippage_obs_pct"] == pytest.approx(0.05, abs=1e-6) and r["fee_obs_pct"] == pytest.approx(0.10, abs=1e-6) and not q["alert"]
    _exec("UPDATE lab_trades SET entry_price = 100.5 WHERE id = 'LX'")    # 0.5 % slippage: far off the model
    assert T.execution_quality()["alert"] is True
    sr = T.shadow_real()
    assert sr["rows"][0]["if_real_pnl"] < sr["rows"][0]["paper_pnl"] and sr["rows"][0]["real_cost_per_side_pct"] >= 0.15
    pv = T.paper_vs_live()
    assert pv["enabled"] is False and pv["status"] == "no live account"


# ------------------------------------------------------------------ T4 replay
def test_replay_with_fake_candles(db):
    _lab_trade(9, "LAB-3", 0.4, "2026-11-19 10:00:00")
    got = {}

    def fake(sym, tf, a, b):
        got.update(sym=sym, tf=tf)
        return [{"t": "2026-11-19T09:00:00", "o": 1, "h": 2, "l": 0.5, "c": 1.5}]
    r = T.replay("L9", fetch=fake)
    assert r["symbol"] == "ETH/USDT" and r["candles_available"] and got["tf"] == "1h" and r["source"] == "LAB"
    with pytest.raises(KeyError):
        T.replay("nope")


# ------------------------------------------------------------------ T10 S-A-vt alert (tracker read-only)
def _tracker(day, target, equity):
    _exec("INSERT INTO p13_shadow (day, key, payload) VALUES (?,?,?)", (day, "SAVT:1000", json.dumps({"target": target, "equity": equity, "trades": []})))


def test_savt_alert_once_per_change(db):
    from data_engine import storage
    with storage.get_conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS p13_shadow (day TEXT, key TEXT, payload TEXT, PRIMARY KEY (day, key))")
    _tracker("2026-11-19", {"BTC": 0.0, "ETH": 0.0}, 1000.0)
    _tracker("2026-11-20", {"BTC": 0.5, "ETH": 0.0}, 999.0)
    sent = []
    with storage.get_conn() as c:
        before = c.execute("SELECT * FROM p13_shadow ORDER BY day").fetchall()
    ch = T.savt_alert(send=sent.append)
    assert ch and ch["opened"] == ["BTC"] and len(sent) == 1 and "BTC 50%" in sent[0] and "Paper only" in sent[0]
    assert T.savt_alert(send=sent.append) is None and len(sent) == 1       # once per day
    with storage.get_conn() as c:
        assert c.execute("SELECT * FROM p13_shadow ORDER BY day").fetchall() == before


# ------------------------------------------------------------------ W1 catch-up log
def test_scan_gap_logged_once(db):
    rows = [{"started_at": "2026-11-20 01:00:00"}, {"started_at": "2026-11-20 01:05:00"}, {"started_at": "2026-11-20 03:05:00"}]
    new = J.scan_gaps(NOW, rows=rows)
    assert len(new) == 1 and new[0]["minutes"] == 120.0
    assert J.scan_gaps(NOW, rows=rows) == []
    assert J.catchup_log()[-1]["kind"] == "scan_gap"


# ------------------------------------------------------------------ R4 pre-registration
def test_prereg_immutable_and_hash_checked(db):
    p = R.create({"title": "BTC trend 1d test", "hypothesis": "Daily BTC above 200-day mean keeps rising more often than not.",
                  "rules": "Long BTC when close > SMA200 at the daily close, flat otherwise; rebalance daily."})
    assert p["status"] == "registered" and p["verified"] and p["pass_criteria"] == R.STANDARD_BAR and p["code_commit"]
    with pytest.raises(PermissionError):
        R.record_run(p["id"], "0" * 64, "x")
    r = R.record_run(p["id"], p["content_sha256"], "lockbox run: FAIL (Sharpe below BTC)")
    assert r["status"] == "run" and len(r["run_log"]) == 1
    assert "SHA-256" in R.markdown(r) and "Pre-registration" in R.markdown(r)
    with pytest.raises(ValueError):
        R.create({"title": "x", "hypothesis": "short", "rules": "short"})
    with pytest.raises(ValueError):
        R.create({"title": "Peek test", "hypothesis": "h" * 30, "rules": "r" * 30, "data_window": "use the sealed fresh data"})


# ------------------------------------------------------------------ R5 scoreboard + PDF
def test_scoreboard_and_pdf(db):
    _lab_trade(1, "LAB-1", 0.5, "2026-10-19 09:00:00")
    sent = []
    sb = J.monthly_scoreboard(datetime(2026, 11, 1, 4, tzinfo=UTC), send=sent.append)
    assert sb["month"] == "2026-10" and "Pass strategies: 0/45" in sb["text"] and len(sent) == 1
    assert J.monthly_scoreboard(datetime(2026, 11, 1, 5, tzinfo=UTC), send=sent.append)["month"] == "2026-10" and len(sent) == 1
    pdf = J.pdf_bytes("t", sb["text"].splitlines() * 20)
    import re
    n_lines = 2 + len(sb["text"].splitlines()) * 20
    pages = int(re.search(rb"/Count (\d+)", pdf).group(1))
    assert pdf.startswith(b"%PDF-1.4") and pdf.rstrip().endswith(b"%%EOF") and pages == -(-n_lines // 60) and pages >= 2


# ------------------------------------------------------------------ API
def test_ggm_api_endpoints(client):
    h = _owner(client)
    for path in ("/api/v6/ggm/prereg", "/api/v6/ggm/scoreboard", "/api/v6/ggm/paper-vs-live", "/api/v6/ggm/execution", "/api/v6/ggm/shadow-real",
                 "/api/v6/ggm/leaderboard", "/api/v6/ggm/ruin?win_pct=40&avg_win_r=2&risk_pct=1", "/api/v6/ggm/position-size?account=1000&risk_pct=1&entry=100&stop=95",
                 "/api/v6/ggm/heatmap", "/api/v6/ggm/catchup", "/api/v6/ggm/flags", "/api/v6/ggm/scoreboard/2026-10.pdf"):
        r = client.get(path)
        assert r.status_code == 200, (path, r.text[:200])
    assert client.get("/api/v6/ggm/position-size?account=1000&risk_pct=5&entry=100&stop=95").status_code == 400
    assert client.post("/api/v6/ggm/prereg", json={"title": "Trend test one"}).status_code == 401          # no CSRF token
    assert client.post("/api/v6/ggm/prereg", json={"title": "Trend test one"}, headers=h).status_code == 400  # no confirm
    ok = client.post("/api/v6/ggm/prereg", json={"title": "Trend test one", "hypothesis": "h" * 30, "rules": "r" * 30, "confirm": True}, headers=h)
    assert ok.status_code == 200, ok.text
    pid = ok.json()["item"]["id"]
    assert client.get(f"/api/v6/ggm/prereg/{pid}.md").text.startswith(f"# Pre-registration {pid}")
    assert client.get("/api/v6/ggm/replay/none").status_code == 404


# ------------------------------------------------------------------ W8 alerts page, W9 restore drill button
def test_alerts_collect_and_history(db):
    from paper_trading import ggm_alerts as AL, grand_risk as G
    G._send("SINDHU test alert: something happened", send=lambda t: None)
    J._log({"kind": "scan_gap", "gap_start": "2026-11-20T01:05:00+00:00", "minutes": 120.0, "action": "logged"})
    d = AL.collect()
    kinds = {e["kind"] for e in d["items"]}
    assert {"alert", "scan_gap"} <= kinds and all(e["explain_hi"] for e in d["items"])
    assert d["items"] == sorted(d["items"], key=lambda e: str(e["at"]), reverse=True)


def test_restore_drill_button_rate_limited(db, monkeypatch):
    from paper_trading import ggm_alerts as AL, grand_risk as G
    calls = []
    monkeypatch.setattr(G, "restore_drill", lambda now=None, send=None: calls.append(1) or {"ok": True, "tables": 3, "problems": [], "at": "x"})
    assert AL.drill_now()["ok"] is True
    with pytest.raises(ValueError):
        AL.drill_now()
    assert len(calls) == 1


def test_alerts_api(client):
    h = _owner(client)
    assert client.get("/api/v6/ggm/alerts").status_code == 200
    assert client.get("/api/v6/ggm/backup").status_code == 200
    assert client.post("/api/v6/ggm/restore-drill", json={}, headers=h).status_code == 400


# ------------------------------------------------------------------ R3 research history table (cut-off enforced)
def test_history_sync_writes_until_cutoff_only(db):
    from paper_trading import ggm_history_sync as HS
    rows = {"2026-11-03": (1, 2, 0.5, 1.5, 10), "2026-11-04": (1, 2, 0.5, 1.6, 10), "2026-11-05": (1, 2, 0.5, 1.7, 10)}
    out = HS.sync_once(fetchers={"bitstamp": lambda s: rows}, majors=("BTC",))
    assert out == {"bitstamp:BTC": 2}
    c = HS.counts()["bitstamp:BTC"]
    assert c["n"] == 2 and c["last"] == "2026-11-04"
    assert HS.sync_once(fetchers={"bitstamp": lambda s: rows}, majors=("BTC",)) == {"bitstamp:BTC": "complete"}


def test_history_quality_helpers():
    from research.ggm import history as H
    r = {"2020-01-01": (1, 1, 1, 100, 1), "2020-01-02": (1, 1, 1, 200, 1), "2020-01-04": (1, 1, 1, 210, 1)}
    q = H.quality(r)
    assert q["missing_days"] == 1 and q["outlier_moves"] == ["2020-01-02"] and q["after_cutoff"] == 0
    x = H.cross(r, {"2020-01-01": (1, 1, 1, 100, 1), "2020-01-02": (1, 1, 1, 190, 1)})
    assert x["common_days"] == 2 and x["disagree_days"] == 1
