"""Tests for paper_trading.cross_check (D4): injected fake fetchers, no network."""
from paper_trading.cross_check import (AGREE, MISMATCH, UNAVAILABLE, CrossCheckBoard, base_quote, check_close,
                                       entries_allowed, is_top10)
from paper_trading.data_quality import BLOCKED, DEGRADED, check_frame
from tests.test_data_quality import fresh_now, make_frame

T = 1_767_225_600_000


def src(price, name="fake", geo=False):
    return [(name, lambda s, tf, ms: price, geo)]


def boom(*a):
    raise TimeoutError("down")


def test_agree_within_threshold():
    r = check_close("BTC/USDT", "1m", T, 100.0, fetchers=src(100.3))
    assert r["status"] == AGREE and r["source"] == "fake" and r["diff_pct"] < 0.5


def test_mismatch_above_threshold():
    r = check_close("BTCUSDT", "1m", T, 100.0, fetchers=src(101.0))
    assert r["status"] == MISMATCH and r["diff_pct"] > 0.5


def test_unavailable_when_all_fail_and_fallthrough():
    assert check_close("BTC/USDT", "1m", T, 100.0, fetchers=[("a", boom, False)])["status"] == UNAVAILABLE
    r = check_close("BTC/USDT", "1m", T, 100.0, fetchers=[("a", boom, False)] + src(100.0, "b"))
    assert r["status"] == AGREE and r["source"] == "b" and r["tried"] == ["a", "b"]


def test_bad_inputs_never_raise():
    assert check_close("BTC/USDT", "1m", T, None, fetchers=src(1))["status"] == UNAVAILABLE
    assert check_close("BTC/USDT", "1m", T, 100, fetchers=src(0))["status"] == UNAVAILABLE


def test_cloud_skips_geo_blocked():
    called = []
    fn = lambda s, tf, ms: called.append(1) or 100.0
    r = check_close("BTC/USDT", "1m", T, 100.0, fetchers=[("bybit", fn, True)], cloud=True)
    assert r["status"] == UNAVAILABLE and not called and r["tried"] == []


def test_board_blocks_one_candle():
    b = CrossCheckBoard()
    assert b.status() == "NOT AVAILABLE"
    assert b.record("ETH/USDT", {"status": MISMATCH}, T) is True
    assert b.entries_blocked("ETHUSDT", T + 59_999) and not b.entries_blocked("ETH/USDT", T + 60_000)
    assert not b.entries_blocked("BTC/USDT", T)
    assert b.status() == "ACTIVE"
    assert entries_allowed("ETH/USDT", T, board=b) is False


def test_helpers():
    assert base_quote("SOL/USDT") == ("SOL", "USDT") and base_quote("SOLUSDT") == ("SOL", "USDT")
    assert is_top10("BTC/USDT") and not is_top10("PEPE/USDT")


def test_data_quality_cross_check_only_stricter():
    df = make_frame()
    df.iloc[40, df.columns.get_loc("high")] = 150.0
    now = fresh_now(df)
    assert check_frame(df, "1m", now)["status"] == DEGRADED
    assert check_frame(df, "1m", now, cross_check={"status": AGREE, "source": "okx"})["status"] == DEGRADED
    assert check_frame(df, "1m", now, cross_check={"status": UNAVAILABLE})["status"] == DEGRADED
    assert check_frame(df, "1m", now, cross_check={"status": MISMATCH, "source": "okx", "diff_pct": 2})["status"] == BLOCKED
    clean = make_frame()
    assert check_frame(clean, "1m", fresh_now(clean), cross_check={"status": MISMATCH})["status"] == "OK"
