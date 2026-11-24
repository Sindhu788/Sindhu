"""P6: why-idle explainer (read only, counts add up, MAIN_WALLET rows untouched), arrows for win % / PnL / RR, books labels, edge last scan."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import ggm, home_explainer as HE
from tests.test_ggm import db, _exec, _main_trade, _lab_trade  # noqa: F401
from tests.test_ggm import pa, client  # noqa: F401

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)


def _j(i, event, reason, age_h=1.0, wallet="MAIN_WALLET"):
    ts = (NOW - timedelta(hours=age_h)).isoformat()
    _exec("INSERT INTO wallet_journal (id, wallet_id, created_at, event, reason) VALUES (?,?,?,?,?)", (f"J{i}", wallet, ts, event, reason))


def _fingerprint():
    from data_engine import storage
    import hashlib
    with storage.get_conn() as c:
        rows = []
        for t in ("wallet_journal", "wallet_positions", "wallet_state", "wallets"):
            try:
                rows += [tuple(map(str, r)) for r in c.execute(f"SELECT * FROM {t} ORDER BY 1").fetchall()]
            except Exception:
                pass
    return hashlib.md5(json.dumps(rows).encode()).hexdigest()


@pytest.mark.parametrize("reason,cid", [
    ("wallet is long-only (paper spot account; shorting is not modelled)", "LONG_ONLY"),
    ("strategy auto-paused for the wallet", "AUTO_PAUSED"),
    ("SHADOW_VALIDATION_CLASS: FAILED class is shadow-only", "FAILED_CLASS_SHADOW"),
    ("SHADOW_TIMEFRAME: 5m not allowed", "TIMEFRAME_COIN_SHADOW"),
    ("BTC_BELOW_200D: BTC 90000 is below its 200-day average", "MARKET_REGIME"),
    ("daily loss limit: equity 94 is 5% or more below today's start", "DAILY_LIMIT"),
    ("wallet full (3 of 3 positions open)", "SIZING_LIMITS"),
    ("kill switch active", "SAFETY_BRAKE"),
    ("something nobody wrote a rule for", "OTHER"),
    (None, "OTHER"),
])
def test_classify(reason, cid):
    assert HE.classify(reason)[0] == cid


def test_why_idle_counts_add_up_and_window_is_3_days(db):
    for i in range(5):
        _j(i, "reject", "wallet is long-only (paper spot account; shorting is not modelled)")
    for i in range(5, 8):
        _j(i, "reject", "strategy auto-paused for the wallet")
    for i in range(8, 10):
        _j(i, "shadow", "SHADOW_VALIDATION_CLASS: FAILED class")
    _j(10, "reject", "wallet is long-only", age_h=80)                    # older than 3 days: not counted
    _j(11, "reject", "wallet is long-only", wallet="LAB_1")             # other wallet: not counted
    _j(12, "pause", "auto-paused for MAIN_WALLET after 5 trades")
    _j(13, "entry", "opened")
    out = HE.why_idle(3, now=NOW, with_idle_state=False)
    ids = {r["id"]: r["count"] for r in out["reasons"]}
    assert ids == {"LONG_ONLY": 5, "AUTO_PAUSED": 3, "FAILED_CLASS_SHADOW": 2}
    assert out["signals_seen"] == 10 and sum(r["count"] for r in out["reasons"]) == out["signals_seen"]
    assert out["entries"] == 1 and out["auto_paused_events"] == 1
    assert out["reasons"][0]["id"] == "LONG_ONLY" and out["reasons"][0]["pct"] == 50.0       # sorted by count
    assert out["main_wallet_trades_total"] == 0 and out["ok"] is True
    assert "intentionally idle" in out["statement_en"] and out["statement_hi"]
    assert all(r["en"] and r["hi"] for r in out["reasons"])


def test_why_idle_is_read_only(db):
    _j(1, "reject", "wallet is long-only")
    before = _fingerprint()
    HE.why_idle(3, now=NOW, with_idle_state=False)
    HE.why_idle(3, now=NOW, with_idle_state=True)
    assert _fingerprint() == before


def test_why_idle_database_error_says_not_verified(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("down")
    monkeypatch.setattr(HE, "_rows", boom)
    out = HE.why_idle(3, now=NOW, with_idle_state=False)
    assert out["ok"] is False and out["error"] == "RuntimeError" and out["reasons"] == [] and out["main_wallet_trades_total"] is None


def test_arrows_for_win_pct_pnl_rr(db):
    now = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)
    # today (since 00:00): 2 wins 1 loss; yesterday: 1 win 2 losses
    for i, (pnl, h) in enumerate([(2.0, 3), (2.0, 4), (-1.0, 5)]):
        _main_trade(i, pnl, (now - timedelta(hours=h)).isoformat())
    for i, (pnl, h) in enumerate([(1.0, 20), (-2.0, 21), (-2.0, 22)], start=10):
        _main_trade(i, pnl, (now - timedelta(hours=h)).isoformat())
    strip = ggm.perf_strip(now=now, closes={})
    main = strip["rows"][0]["periods"]["today"]
    assert main["win_pct"] == 66.7 and main["prev_win_pct"] == 33.3 and main["win_arrow"] == "up"
    assert main["arrow"] == "up" and main["rr_arrow"] == "up"
    assert main["rr"] == 2.0 and main["prev_rr"] == 0.5


def test_arrow_is_none_without_trades(db):
    p = ggm.perf_strip(now=NOW, closes={})["rows"][0]["periods"]["today"]
    assert p["win_arrow"] is None and p["rr_arrow"] is None and p["trades"] == 0


def test_every_row_names_its_books_and_never_blends(db):
    rows = ggm.perf_strip(now=NOW, closes={})["rows"]
    assert [r["row"] for r in rows] == ["MAIN", "LAB", "FORWARD"]
    assert "MAIN_WALLET only" in rows[0]["books"] and "independent virtual books" in rows[1]["books"] and "S-A-vt" in rows[2]["books"]
    assert not any("combined balance" in json.dumps(r).lower() for r in rows)


def test_edge_status_has_last_scan_key(db):
    e = ggm.edge_status()
    assert "last_scan_at" in e and e["total"] >= 40


def test_why_idle_api_owner_only_and_read_only(client):
    from tests.test_p2_private_access import _owner
    assert client.get("/api/v6/ggm/why-idle").status_code == 401
    _owner(client)
    r = client.get("/api/v6/ggm/why-idle?days=3")
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["read_only"] is True and j["paper_only"] is True and "reasons" in j
    assert client.post("/api/v6/ggm/why-idle").status_code in (401, 403, 405)   # writes need the token anyway; no POST route exists


def test_front_end_has_card_and_arrows():
    import re
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] / "sindhu_web" / "static" / "js" / "v2"
    home = (root / "pages_home.js").read_text(encoding="utf-8")
    ggm_js = (root / "pages_ggm.js").read_text(encoding="utf-8")
    assert "S2.whyIdle" in home and "Why does MAIN_WALLET have 0 trades?" in home and 'id="whyHost"' in home
    assert "win_arrow" in ggm_js and "rr_arrow" in ggm_js and "r.books" in ggm_js and "Aakhri scan" in ggm_js
    assert not re.search(r"combined balance", home + ggm_js, re.I)
