"""Master plan V4 V3-CG: CoinGecko down -> Binance then OKX 24h quote-volume ranking (stablecoins / leveraged tokens excluded),
and the last good universe is kept (DB on Postgres, disk locally) so a restart during an outage does not lose it. No network."""
from unittest.mock import MagicMock

import pytest

from data_engine import config as base_config, symbols


def _cg_down(limit):
    raise RuntimeError("429")


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(base_config, "CONFIG_DIR", str(tmp_path))
    symbols._last_saved.update(at=0.0, bases=None)
    monkeypatch.setattr(symbols, "get_top_market_cap_coins", _cg_down)
    yield


def _dead_client(id_="okx"):
    c = MagicMock()
    c.id = id_
    c.get_tickers.side_effect = RuntimeError("down")
    return c


TRADEABLE = {"BTC": "BTC/USDT", "ETH": "ETH/USDT", "SOL": "SOL/USDT", "USDC": "USDC/USDT", "BTC3L": "BTC3L/USDT",
             "ETHUP": "ETHUP/USDT"}


def test_binance_volume_used_when_coingecko_and_active_exchange_fail(monkeypatch):
    calls = []
    monkeypatch.setattr(symbols, "_binance_volumes", lambda q, d: calls.append("binance") or
                        {"BTC": 10.0, "ETH": 30.0, "SOL": 20.0, "USDC": 99.0, "BTC3L": 98.0, "ETHUP": 97.0})
    monkeypatch.setitem(symbols._VOLUME_FETCHERS, "binance", symbols._binance_volumes)
    monkeypatch.setitem(symbols._VOLUME_FETCHERS, "okx", lambda q, d: calls.append("okx") or {})
    out = symbols.pick_top_symbols(_dead_client("okx"), n=2, quote="USDT", tradeable=dict(TRADEABLE))
    assert out == ["ETH/USDT", "SOL/USDT"]            # stablecoin + leveraged tokens never ranked
    assert calls == ["binance"]


def test_okx_used_when_binance_fails_and_binance_skipped_on_cloud(monkeypatch):
    calls = []
    def bn(q, d):
        calls.append("binance"); raise RuntimeError("451")
    monkeypatch.setitem(symbols._VOLUME_FETCHERS, "binance", bn)
    monkeypatch.setitem(symbols._VOLUME_FETCHERS, "okx", lambda q, d: calls.append("okx") or {"SOL": 5.0, "BTC": 9.0})
    assert symbols.pick_top_symbols(_dead_client("bybit"), n=5, quote="USDT", tradeable=dict(TRADEABLE)) == ["BTC/USDT", "SOL/USDT"]
    assert calls == ["binance", "okx"]
    calls.clear()
    monkeypatch.setenv("SINDHU_CLOUD_MODE", "1")
    symbols.pick_top_symbols(_dead_client("bybit"), n=5, quote="USDT", tradeable=dict(TRADEABLE))
    assert calls == ["okx"]                            # Binance is 451-blocked from Render: not even tried


def test_last_good_list_survives_a_restart_when_everything_fails(monkeypatch):
    monkeypatch.setitem(symbols._VOLUME_FETCHERS, "binance", lambda q, d: {"SOL": 5.0, "ETH": 9.0})
    assert symbols.pick_top_symbols(_dead_client("okx"), n=5, quote="USDT", tradeable=dict(TRADEABLE)) == ["ETH/USDT", "SOL/USDT"]
    saved = symbols.load_last_good()
    assert saved["bases"] == ["ETH", "SOL"] and saved["source"] == "volume" and saved["quote"] == "USDT"
    symbols._last_saved.update(at=0.0, bases=None)        # "restart": in-memory state gone, saved list stays
    def down(q, d):
        raise RuntimeError("down")
    monkeypatch.setitem(symbols._VOLUME_FETCHERS, "binance", down)
    monkeypatch.setitem(symbols._VOLUME_FETCHERS, "okx", down)
    # a different exchange's naming still maps by base asset
    out = symbols.pick_top_symbols(_dead_client("gate"), n=5, quote="USDT", tradeable={"ETH": "ETH_USDT", "SOL": "SOL_USDT"})
    assert out == ["ETH_USDT", "SOL_USDT"]


def test_coingecko_success_also_saves_the_last_good_list(monkeypatch):
    monkeypatch.setattr(symbols, "get_top_market_cap_coins", lambda limit: [{"symbol": "eth"}, {"symbol": "btc"}])
    c = MagicMock(); c.id = "okx"
    assert symbols.pick_top_symbols(c, n=2, quote="USDT", tradeable=dict(TRADEABLE)) == ["ETH/USDT", "BTC/USDT"]
    assert symbols.load_last_good()["source"] == "coingecko"


def test_http_json_does_not_retry_a_geo_block(monkeypatch):
    import requests
    n = {"c": 0}
    class R:
        status_code = 451
        def raise_for_status(self):
            raise requests.HTTPError("451")
    def get(*a, **k):
        n["c"] += 1
        return R()
    monkeypatch.setattr(requests, "get", get)
    with pytest.raises(requests.HTTPError):
        symbols._http_json("http://x", deadline=None)
    assert n["c"] == 1


def test_okx_and_binance_parsers(monkeypatch):
    monkeypatch.setattr(symbols, "_http_json", lambda url, params=None, deadline=None: (
        {"data": [{"instId": "BTC-USDT", "volCcy24h": "100"}, {"instId": "BTC-EUR", "volCcy24h": "5"}]} if "okx" in url
        else [{"symbol": "ETHUSDT", "quoteVolume": "7"}, {"symbol": "ETHBTC", "quoteVolume": "9"}]))
    assert symbols._okx_volumes("USDT", None) == {"BTC": 100.0}
    assert symbols._binance_volumes("USDT", None) == {"ETH": 7.0}


def test_coingecko_failure_backs_off_instead_of_retrying_every_scan(monkeypatch):
    import requests
    from data_engine import coingecko_client as cg
    clock = [1000.0]
    monkeypatch.setattr(cg.time, "monotonic", lambda: clock[0])
    cg._cache.update(limit=200, coins=[{"symbol": "btc"}], fetched_at=0.0)
    cg._backoff["until"] = 0.0
    n = {"c": 0}
    def boom(limit, deadline=None):
        n["c"] += 1
        raise requests.ConnectionError("down")
    monkeypatch.setattr(cg, "_fetch_top_market_cap_coins", boom)
    try:
        assert cg.get_top_market_cap_coins(200) == [{"symbol": "btc"}] and n["c"] == 1
        clock[0] += 60
        assert cg.get_top_market_cap_coins(200) == [{"symbol": "btc"}] and n["c"] == 1     # inside the back-off: no network
        clock[0] += cg._FAIL_BACKOFF_S
        cg.get_top_market_cap_coins(200)
        assert n["c"] == 2
    finally:
        cg._cache.update(limit=None, coins=None, fetched_at=0.0)
        cg._backoff["until"] = 0.0
