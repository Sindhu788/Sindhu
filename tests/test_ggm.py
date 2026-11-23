"""GGM: scorecard (R1/R2), edge status (R6), performance strip (P1) and the later GGM read features. PAPER ONLY; MAIN / tracker never written."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import ggm
from tests.test_mobile_p3 import _fingerprint

UTC = timezone.utc
NOW = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)


@pytest.fixture
def db(test_db):
    from paper_trading import grand_risk, lab_buckets as LB, multi_wallet as MW, wallet
    grand_risk._ready[0] = None
    LB._ready[0] = None
    MW._ready[0] = None
    wallet.ensure()
    MW.ensure()
    LB.ensure()
    grand_risk.ensure()
    return test_db


def _exec(sql, params=()):
    from data_engine import storage
    with storage.get_conn() as c:
        c.execute(sql, params)


def _main_trade(i, pnl, closed, wallet_id="MAIN_WALLET"):
    _exec("INSERT INTO wallet_positions (id, wallet_id, symbol, strategy_id, pnl, notional, fee_entry, fee_exit, entry_price, exit_price, qty, opened_at, "
          "closed_at, status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
          (f"M{i}", wallet_id, "BTC/USDT", "s", pnl, 10.0, 0.01, 0.01, 100.0, 101.0, 0.1, closed, closed, "closed"))


def _lab_trade(i, wid, pnl, closed):
    _exec("INSERT INTO lab_trades (id, wallet_id, strategy_id, research_position_id, symbol, timeframe, side, entry_price, exit_price, qty, notional, "
          "fee_entry, fee_exit, pnl, opened_at, closed_at, close_reason) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
          (f"L{i}", wid, "s1", f"R{i}", "ETH/USDT", "1h", "long", 100.0, 101.0, 0.1, 10.0, 0.01, 0.01, pnl, closed, closed, "tp"))


# ------------------------------------------------------------------ R1 / R2 scorecard file
def test_scorecard_file_is_report_only_and_honest():
    s = ggm.scorecard()
    assert s["total"] == 45 and s["passing"] == 0
    assert "never changes MAIN eligibility" in s["note"]
    assert len(s["library"]) == 42 and {r["name"] for r in s["daily"]} >= {"S43", "S44"}
    for r in s["library"]:                       # after fees can never beat before fees (costs only subtract)
        assert r["after"]["total_pct"] <= r["before"]["total_pct"] + 1e-9
        assert r["after"]["trades"] == r["before"]["trades"]
    for k in s["fee_killers"]:
        assert k["before_pct"] > 0 > k["after_pct"]


def test_scorecard_matches_integrity_report_trade_counts():
    s = ggm.scorecard()
    integ = {r["strategy_id"]: r for r in json.load(open(ggm.RES + "/grand_integrity.json", encoding="utf-8"))["strategies"]}
    for r in s["library"]:
        assert r["after"]["trades"] == integ[r["strategy_id"]]["trades"]
        assert abs(r["before"]["total_pct"] - round(100 * integ[r["strategy_id"]]["gross_total"], 2)) < 0.02


# ------------------------------------------------------------------ stats helpers
def test_stats_after_fees_numbers():
    tr = [{"pnl": 2.0, "closed_at": "2026-11-20 01:00:00", "fee_entry": 0.1, "fee_exit": 0.1}, {"pnl": -1.0, "closed_at": "2026-11-20 02:00:00"},
          {"pnl": -1.0, "closed_at": "2026-11-20 03:00:00"}, {"pnl": 3.0, "closed_at": "2026-11-20 04:00:00"}]
    s = ggm.stats(tr, 100.0)
    assert s["trades"] == 4 and s["win_pct"] == 50.0 and s["net_pnl"] == 3.0 and s["fees"] == 0.2
    assert s["rr"] == 2.5 and s["pf"] == 2.5 and s["few"] is True
    assert abs(s["max_dd_pct"] - (100 * (100.0 / 102.0 - 1))) < 1e-3


def test_btc_daily_cache_and_return(db):
    calls = []

    def fake(url):
        calls.append(url)
        d0 = int(datetime(2026, 11, 13, tzinfo=UTC).timestamp())
        return {"result": {"XXBTZUSD": [[d0 + 86400 * i, "0", "0", "0", str(100 + i), "0", "0", 0] for i in range(8)]}}
    c = ggm.btc_daily(fetch=fake)
    assert c["2026-11-20"] == 107.0 and len(calls) == 1
    assert ggm.btc_daily(fetch=fake) == c and len(calls) == 1            # cached
    assert ggm.btc_return(datetime(2026, 11, 13, tzinfo=UTC), datetime(2026, 11, 20, tzinfo=UTC), c) == 7.0


# ------------------------------------------------------------------ P1 performance strip
def test_perf_strip_rows_are_separate_and_match_sql(db):
    from data_engine import storage
    _exec("DELETE FROM wallet_state WHERE k = 'MAIN_WALLET:epoch'")
    _exec("INSERT INTO wallet_state (k, v) VALUES ('MAIN_WALLET:epoch', '2')")
    _main_trade(1, 1.5, "2026-11-20 08:00:00")
    _main_trade(2, -0.5, "2026-11-19 08:00:00")
    _main_trade(3, 9.0, "2026-11-10 08:00:00", wallet_id="MAIN_WALLET#E1")  # archived epoch 1: never counted
    _lab_trade(1, "LAB-2", 0.3, "2026-11-20 09:00:00")
    _lab_trade(2, "LAB-4", -0.2, "2026-11-16 09:00:00")
    closes = {(NOW - timedelta(days=i)).strftime("%Y-%m-%d"): 100.0 + (7 - i) for i in range(0, 40)}
    before = _fingerprint()
    p = ggm.perf_strip(NOW, closes)
    assert _fingerprint() == before                                       # read only
    rows = {r["row"]: r for r in p["rows"]}
    assert set(rows) == {"MAIN", "LAB", "FORWARD"}
    m = rows["MAIN"]["periods"]
    assert m["today"]["net_pnl"] == 1.5 and m["yesterday"]["net_pnl"] == -0.5 and m["7d"]["trades"] == 2 and m["1m"]["net_pnl"] == 1.0
    with storage.get_conn() as c:                                        # SQL spot-check: 7-day MAIN net pnl of the current epoch
        sql = c.execute("SELECT SUM(pnl) FROM wallet_positions WHERE status = 'closed' AND wallet_id = 'MAIN_WALLET' AND closed_at >= ?",
                        ((NOW - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S"),)).fetchone()[0]
    assert abs(m["7d"]["net_pnl"] - sql) < 1e-9
    lab = rows["LAB"]
    assert lab["periods"]["7d"]["net_pnl"] == pytest.approx(0.1) and lab["periods"]["today"]["trades"] == 1
    per = {w["wallet_id"]: w for w in lab["wallets"]}
    assert per["LAB-2"]["periods"]["today"]["net_pnl"] == 0.3 and per["LAB-4"]["periods"]["7d"]["net_pnl"] == -0.2
    assert m["today"]["few"] is True and p["few_hi"].startswith("Data kam hai")
    assert m["7d"]["btc_pct"] is not None and m["7d"]["vs_btc_pct"] == pytest.approx(m["7d"]["ret_pct"] - m["7d"]["btc_pct"], abs=1e-6)
    assert m["today"]["arrow"] == "up" and m["today"]["delta"] == 1.5          # previous equal period = yesterday 12:00 .. today 00:00 (no trade)
    assert m["7d"]["prev_net_pnl"] == 0.0


def test_edge_status_line(db):
    e = ggm.edge_status()
    assert e["passing"] == 0 and e["total"] == 45 and e["line"].startswith("Pass strategies: 0/45 | Forward test: day")
    assert "LAB (after fees)" in e["line"]


def test_ggm_api_owner_only(client):
    from tests.test_p2_private_access import _owner
    assert client.get("/api/v6/ggm/edge").status_code == 401
    _owner(client)
    for path in ("/api/v6/ggm/edge", "/api/v6/ggm/scorecard", "/api/v6/ggm/performance"):
        r = client.get(path)
        assert r.status_code == 200, (path, r.text)
    assert client.get("/api/v6/ggm/edge").json()["total"] == 45


from tests.test_p2_private_access import pa, client  # noqa: E402,F401
