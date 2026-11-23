"""Master plan V4 D1: public futures funding filter (stubbed sources, no network), wired into the MAIN_WALLET as a stricter-only rule."""
import time

import pytest
import requests

from paper_trading import futures_filter as ff
from paper_trading import wallet


@pytest.fixture(autouse=True)
def clean():
    ff._reset_for_tests()
    yield
    ff._reset_for_tests()


def _src(rates):
    def fn(bases, deadline):
        return {b: {"funding": rates[b], "oi": 123.0} for b in bases if b in rates}
    return fn


def _blocked(code):
    def fn(bases, deadline):
        r = requests.Response()
        r.status_code = code
        raise requests.HTTPError(f"{code}", response=r)
    return fn


def test_high_funding_blocks_long_only():
    ff.refresh(["BTC/USDT", "ETH/USDT"], sources=[("binance", _src({"BTC": 0.0006, "ETH": 0.0001}))])
    ok, why = ff.check("BTC/USDT", background=False)
    assert not ok and why.startswith("d1_funding_high") and "binance" in why
    assert ff.check("ETH/USDT", background=False) == (True, "")
    assert ff.check("BTC/USDT", direction="short", background=False)[0] is True
    assert ff.check("BTCUSDT", background=False)[0] is False                      # both symbol spellings


def test_threshold_edge_and_negative_funding():
    ff.refresh(["A/USDT", "B/USDT", "C/USDT"], sources=[("okx", _src({"A": 0.0005, "B": 0.00049, "C": -0.002}))])
    assert ff.check("A/USDT", background=False)[0] is False
    assert ff.check("B/USDT", background=False)[0] is True
    assert ff.check("C/USDT", background=False)[0] is True


def test_unknown_and_stale_allow():
    assert ff.check("BTC/USDT", background=False) == (True, "")
    ff.refresh(["BTC/USDT"], now=time.time() - ff.CACHE_S - 10, sources=[("binance", _src({"BTC": 0.01}))])
    assert ff.check("BTC/USDT", background=False) == (True, "")                   # stale -> unknown -> allow


def test_451_blocks_source_for_hours_and_falls_back():
    n = ff.refresh(["BTC/USDT"], sources=[("binance", _blocked(451)), ("okx", _src({"BTC": 0.0007}))])
    assert n == 1 and ff._cache["BTC"]["source"] == "okx"
    assert ff._state["blocked"]["binance"] > time.time() + 3600
    calls = []
    ff.refresh(["BTC/USDT"], sources=[("binance", lambda b, d: calls.append(1) or {}), ("okx", _src({"BTC": 0.0001}))])
    assert calls == []                                                            # skipped while blocked


def test_all_sources_fail_soft():
    def boom(b, d):
        raise requests.ConnectionError("down")
    assert ff.refresh(["BTC/USDT"], sources=[("binance", boom), ("okx", boom)]) == 0
    assert ff.check("BTC/USDT", background=False) == (True, "")
    assert "ConnectionError" in ff.status()["last_error"]


def test_check_never_touches_network_in_tests(monkeypatch):
    monkeypatch.setattr(ff, "refresh", lambda *a, **k: (_ for _ in ()).throw(AssertionError("network")))
    assert ff.check("BTC/USDT") == (True, "")
    time.sleep(0.05)


def test_cloud_tries_okx_first(monkeypatch):
    order = []
    monkeypatch.setenv("SINDHU_CLOUD_MODE", "1")
    monkeypatch.setattr(ff, "_from_okx", lambda b, d: order.append("okx") or {"BTC": {"funding": 0.0001, "oi": None}})
    monkeypatch.setattr(ff, "_from_binance", lambda b, d: order.append("binance") or {})
    ff.refresh(["BTC/USDT"])
    assert order == ["okx"]


# ---------------------------------------------------------------- through the wallet
@pytest.fixture
def w(test_db, monkeypatch, tmp_path):
    wallet._reset_for_tests()
    from paper_trading import kill_switch, telegram_bot, shock_watch
    shock_watch._reset_for_tests()
    monkeypatch.setattr(kill_switch, "is_active", lambda: False)
    monkeypatch.setattr(telegram_bot, "validation_class", lambda sid: "ROBUST")
    monkeypatch.setenv("SINDHU_MACRO_EVENTS_FILE", str(tmp_path / "none.json"))
    wallet.ensure()
    yield wallet
    wallet._reset_for_tests()


def _pos(symbol):
    return {"id": f"d1-{symbol}-{time.time()}", "symbol": symbol, "entry_price": 100.0, "stop_loss": 92.0, "take_profit": 110.0,
            "direction": "long", "strategy_id": "s1", "strategy_name": "s1", "exchange": "okx", "timeframe": "1h", "confidence": 60}


def test_wallet_refuses_new_long_when_funding_extreme(w):
    ff.refresh(["BTC/USDT", "ETH/USDT"], sources=[("binance", _src({"BTC": 0.0008, "ETH": 0.0001}))])
    w.offer(_pos("BTC/USDT"), {"entry_price": 100.0}, {})
    d = w.settle()[0]
    assert d["decision"] == "rejected" and "d1_funding_high" in d["reason"]
    w.offer(_pos("ETH/USDT"), {"entry_price": 100.0}, {})
    assert w.settle()[0]["decision"] == "opened"


def test_wallet_unknown_funding_allows(w):
    w.offer(_pos("SOL/USDT"), {"entry_price": 100.0}, {})
    assert w.settle()[0]["decision"] == "opened"
