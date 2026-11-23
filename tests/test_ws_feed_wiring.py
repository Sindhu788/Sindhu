"""V4 V3-D5: ws feed wiring is a no-op while the flag is OFF, and only a fallback (never a replacement for REST) when ON."""
import pandas as pd
import pytest

from data_engine import ws_feed
from data_engine.resample import _OUT_COLUMNS, _rows_to_df

M = 60_000
T0 = 1_794_161_220_000


def _row(ot, c):
    return (ot, c, c + 1, c - 1, c, 1.0, ot + M - 1, c, 3)


def _base(n=3):
    return _rows_to_df([_row(T0 + i * M, 100.0 + i) for i in range(n)])[_OUT_COLUMNS]


@pytest.fixture
def feed(monkeypatch):
    f = ws_feed.WsFeed(force_enabled=True, clock=lambda: 1000.0)
    f.start = lambda: True          # never open a socket in tests
    monkeypatch.setattr(ws_feed, "_feed", f)
    return f


def test_flag_off_is_noop(monkeypatch, feed):
    monkeypatch.delenv("SINDHU_WS_FEED", raising=False)
    assert ws_feed.arm_if_enabled("binance", "BTCUSDT", "1m") is False
    assert feed._symbols == []
    assert ws_feed.fallback_frame("binance", "BTCUSDT", "1m", _base()) is None


def test_cloud_needs_second_flag(monkeypatch, feed):
    monkeypatch.setenv("SINDHU_WS_FEED", "1")
    monkeypatch.setenv("SINDHU_CLOUD_MODE", "1")
    monkeypatch.delenv("SINDHU_WS_FEED_CLOUD", raising=False)
    assert ws_feed.arm_if_enabled("binance", "BTCUSDT", "1m") is False


def test_arm_only_binance_1m_and_capped(monkeypatch, feed):
    monkeypatch.setenv("SINDHU_WS_FEED", "1")
    monkeypatch.delenv("SINDHU_CLOUD_MODE", raising=False)
    assert ws_feed.arm_if_enabled("okx", "BTCUSDT", "1m") is False
    assert ws_feed.arm_if_enabled("binance", "BTCUSDT", "15m") is False
    assert ws_feed.arm_if_enabled("binance", "BTCUSDT", "1m") is True
    assert feed._symbols == ["BTCUSDT"]
    feed._max_symbols = 1
    ws_feed.arm_if_enabled("binance", "ETHUSDT", "1m")
    assert feed._symbols == ["BTCUSDT"]


def test_fallback_appends_contiguous_closed_rows(monkeypatch, feed):
    monkeypatch.setenv("SINDHU_WS_FEED", "1")
    monkeypatch.delenv("SINDHU_CLOUD_MODE", raising=False)
    feed.set_symbols(["BTCUSDT"])
    base = _base(3)
    last = T0 + 2 * M
    for i, ot in enumerate([last, last + M, last + 2 * M]):
        r = _row(ot, 200.0 + i)
        feed.ingest({"symbol": "BTCUSDT", "open_time": r[0], "open": r[1], "high": r[2], "low": r[3], "close": r[4],
                     "volume": r[5], "close_time": r[6], "quote_volume": r[7], "trades": r[8], "is_closed": True})
    out = ws_feed.fallback_frame("binance", "BTCUSDT", "1m", base)
    assert len(out) == 5
    assert out["close"].iloc[2] == 200.0          # the possibly-forming last REST row replaced by its closed ws version
    assert list(out["close"].iloc[:2]) == list(base["close"].iloc[:2])   # older REST rows untouched
    assert list(out.dtypes) == list(base.dtypes)


def test_fallback_refuses_gap_and_stale(monkeypatch, feed):
    monkeypatch.setenv("SINDHU_WS_FEED", "1")
    monkeypatch.delenv("SINDHU_CLOUD_MODE", raising=False)
    feed.set_symbols(["BTCUSDT"])
    r = _row(T0 + 10 * M, 300.0)                  # far after REST's last row -> gap
    feed.ingest({"symbol": "BTCUSDT", "open_time": r[0], "open": r[1], "high": r[2], "low": r[3], "close": r[4],
                 "volume": r[5], "close_time": r[6], "quote_volume": r[7], "trades": r[8], "is_closed": True})
    assert ws_feed.fallback_frame("binance", "BTCUSDT", "1m", _base(3)) is None
    feed._clock = lambda: 1000.0 + ws_feed.STALE_AFTER_S + 1
    assert ws_feed.fallback_frame("binance", "BTCUSDT", "1m", _base(3)) is None


def test_live_candles_raises_when_rest_fails_and_flag_off(monkeypatch):
    from data_engine import live_candles
    monkeypatch.delenv("SINDHU_WS_FEED", raising=False)
    key = ("binance", "ZZZUSDT", "1m")
    monkeypatch.setitem(live_candles._cache, key, _base(3))
    monkeypatch.setattr(live_candles, "get_exchange_client", lambda ex: object())

    def boom(*a, **k):
        raise ConnectionError("rest down")
    monkeypatch.setattr(live_candles, "_fetch_range", boom)
    with pytest.raises(ConnectionError):
        live_candles.get_ohlcv_live("binance", "ZZZUSDT", "1m", start_ms=T0, end_ms=T0 + 30 * M)
