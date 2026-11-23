"""Master plan V3 X08: strategy return-correlation matrix (runtime), wallet shared same-bet cap, API."""
import math
import time
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import strategy_corr_runtime as rt

NOW = datetime(2026, 11, 8, 12, 0, tzinfo=timezone.utc)


def _rows(sid, pcts_by_day_offset):
    out = []
    for off, pct in pcts_by_day_offset.items():
        t = (NOW - timedelta(days=off)).replace(hour=6)
        out.append((sid, sid, int(t.timestamp() * 1000), pct))
    return out


def _series(f, n=40):
    return {d: f(d) for d in range(1, n + 1)}


def test_identical_strategies_are_the_same_bet_and_independent_ones_are_not():
    a = _series(lambda d: math.sin(d) * 2)
    b = _series(lambda d: math.sin(d) * 2 + 0.01 * d)             # nearly the same bet
    c = _series(lambda d: math.cos(d * 2.3 + 1) * 2)              # unrelated
    rows = _rows("A", a) + _rows("B", b) + _rows("C", c)
    rep = rt.build_from_rows(rows, NOW)
    m90 = rep["windows"]["90"]["matrix"]
    assert m90["A"]["B"] > 0.9 and abs(m90["A"]["C"]) < 0.7
    pairs = {(p["a"], p["b"]) for p in rep["windows"]["90"]["same_bet"]}
    assert ("A", "B") in pairs and ("A", "C") not in pairs
    assert {"A", "B"} in rt.same_bet_clusters(rep)


def test_too_few_trades_or_overlap_is_na():
    rows = _rows("A", _series(lambda d: math.sin(d))) + _rows("TINY", {1: 1.0, 2: -1.0})
    rep = rt.build_from_rows(rows, NOW)
    assert rep["windows"]["90"]["matrix"]["A"]["TINY"] == "n/a"
    assert rep["windows"]["30"]["matrix"]["TINY"]["TINY"] == "n/a"
    assert rt.same_bet_clusters(rep) == []


def test_same_bet_clusters_fail_soft():
    assert rt.same_bet_clusters({"windows": "garbage"}) == []
    assert rt.same_bet_clusters({}) == []


def test_compute_reads_closed_positions_only(test_db):
    from data_engine import storage
    with storage.get_conn() as conn:
        for sid, (off, pct) in [("A", (1, 1.0)), ("A", (2, 2.0))]:
            t = int((NOW - timedelta(days=off)).timestamp() * 1000)
            conn.execute("INSERT INTO paper_positions (id, exchange, symbol, direction, entry_price, size, entry_time, exit_time, pnl_pct, "
                         "strategy_id, status, created_at) VALUES (?, 'okx', 'BTC/USDT', 'long', 100, 1, ?, ?, ?, ?, ?, 'x')",
                         (f"p{off}", t - 1000, t, pct, sid, "closed"))
        conn.execute("INSERT INTO paper_positions (id, exchange, symbol, direction, entry_price, size, entry_time, strategy_id, status, created_at) "
                     "VALUES ('open1', 'okx', 'BTC/USDT', 'long', 100, 1, 1, 'A', 'open', 'x')")
    rep = rt.compute(NOW)
    assert [s["id"] for s in rep["strategies"]] == ["A"]
    assert rep["windows"]["30"]["matrix"]["A"]["A"] == "n/a"      # 2 trades < MIN_TRADES


def test_api_endpoint(test_db):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sindhu_web.api import strategy_corr_api
    rt.reset_cache()
    app = FastAPI()
    app.include_router(strategy_corr_api.router)
    r = TestClient(app).get("/api/strategies/correlation")
    assert r.status_code == 200
    j = r.json()
    assert j["ok"] is True and j["threshold"] == 0.7 and set(j["windows"]) == {"30", "90"} and j["strategies"] == []
    rt.reset_cache()


# ---- wallet shared cap -------------------------------------------------------------------------------------------------------------------
@pytest.fixture
def w(test_db, monkeypatch):
    from paper_trading import wallet, kill_switch, telegram_bot
    wallet._reset_for_tests()
    monkeypatch.setattr(kill_switch, "is_active", lambda: False)
    monkeypatch.setattr(telegram_bot, "validation_class", lambda sid: "ROBUST")
    wallet.ensure()
    yield wallet
    wallet._reset_for_tests()


_n = [0]


def _pos(symbol, strategy):
    _n[0] += 1
    return {"id": f"x{_n[0]}", "symbol": symbol, "entry_price": 100.0, "stop_loss": 92.0, "take_profit": 110.0, "direction": "long",
            "strategy_id": strategy, "strategy_name": strategy, "exchange": "okx", "timeframe": "1h", "confidence": 60}


def _fill(w, strategy_syms):
    out = []
    for sym, sid in strategy_syms:
        w.offer(_pos(sym, sid))
        out.append(w.settle()[0])
    return out


def test_same_bet_strategies_share_one_cap(w, monkeypatch):
    # distinct symbols, low-correlation coins: only the strategy pair can trigger a rejection
    monkeypatch.setattr(rt, "same_bet_clusters", lambda report=None: [{"A", "B"}])
    base = w.settle  # keep reference for clarity
    d = _fill(w, [("AAA/USDT", "A"), ("BBB/USDT", "B"), ("CCC/USDT", "A")])
    assert d[0]["decision"] == "opened" and d[1]["decision"] == "opened"
    assert d[2]["decision"] != "opened" and "risk limit" in str(d[2])
    assert base is w.settle


def test_independent_strategy_not_restricted_and_no_matrix_is_fail_soft(w, monkeypatch):
    monkeypatch.setattr(rt, "same_bet_clusters", lambda report=None: [{"A", "B"}])
    d = _fill(w, [("AAA/USDT", "A"), ("BBB/USDT", "B"), ("CCC/USDT", "Z")])
    assert d[2]["decision"] == "opened"                            # Z is not in the A/B cluster


def test_no_matrix_means_no_extra_restriction(w, monkeypatch):
    monkeypatch.setattr(rt, "same_bet_clusters", lambda report=None: [])
    d = _fill(w, [("DDD/USDT", "A"), ("EEE/USDT", "B"), ("FFF/USDT", "A")])
    assert all(x["decision"] == "opened" for x in d), d               # no matrix => behaviour unchanged
