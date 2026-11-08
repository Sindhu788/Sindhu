"""Tests for paper_trading.data_quality (D2): pure, fast, no network."""
import math

import pandas as pd

from paper_trading.data_quality import (BLOCKED, DEGRADED, OK, QualityBoard, check_frame, entries_allowed,
                                        timeframe_ms)

T0 = 1_767_225_600_000  # 2026-01-01T00:00:00Z
MIN = 60_000


def make_frame(n=60, period=MIN, start=T0, drop=(), volume=10.0):
    rows, idx = [], []
    for i in range(n):
        if i in drop:
            continue
        c = 100 + 0.1 * math.sin(i)
        rows.append({"open": c, "high": c + 0.2, "low": c - 0.2, "close": c, "volume": volume})
        idx.append(pd.Timestamp(start + i * period, unit="ms", tz="UTC"))
    return pd.DataFrame(rows, index=pd.DatetimeIndex(idx))


def open_ms(ts):
    return int((ts.tz_convert("UTC").tz_localize(None) - pd.Timestamp("1970-01-01")) // pd.Timedelta(milliseconds=1))


def fresh_now(df, period=MIN):
    """now_ms 30 s after the last candle closed."""
    return open_ms(df.index[-1]) + period + 30_000


def test_clean_frame_is_ok():
    df = make_frame()
    r = check_frame(df, "1m", fresh_now(df))
    assert r["status"] == OK, r
    assert r["issues"] == [] and r["gaps"] == 0 and r["spikes"] == 0 and r["stale"] is False


def test_timeframe_parsing():
    assert timeframe_ms("1m") == MIN and timeframe_ms("4h") == 4 * 3_600_000 and timeframe_ms("1d") == 86_400_000


def test_one_missing_candle_is_degraded():
    df = make_frame(drop=(20,))
    r = check_frame(df, "1m", fresh_now(df))
    assert r["status"] == DEGRADED and r["gaps"] == 1 and r["max_gap"] == 1


def test_three_missing_candles_block():
    df = make_frame(drop=(20, 21, 22))
    r = check_frame(df, "1m", fresh_now(df))
    assert r["status"] == BLOCKED and r["gaps"] == 3 and r["max_gap"] == 3


def test_duplicates_block():
    df = make_frame()
    df = pd.concat([df.iloc[:30], df.iloc[29:30], df.iloc[30:]])
    r = check_frame(df, "1m", fresh_now(df))
    assert r["status"] == BLOCKED and r["duplicates"] == 1 and r["gaps"] == 0


def test_out_of_order_blocks():
    df = make_frame()
    now = fresh_now(df)
    order = list(range(len(df)))
    order[10], order[11] = order[11], order[10]
    r = check_frame(df.iloc[order], "1m", now)
    assert r["status"] == BLOCKED and r["out_of_order"] >= 1 and r["gaps"] == 0


def test_single_huge_candle_is_degraded_spike():
    df = make_frame()
    df.iloc[40, df.columns.get_loc("high")] = 150.0  # bad print: huge wick, close normal
    r = check_frame(df, "1m", fresh_now(df))
    assert r["status"] == DEGRADED and r["spikes"] == 1


def test_bad_close_print_counted_once():
    df = make_frame()
    for col in ("open", "high", "low", "close"):
        df.iloc[40, df.columns.get_loc(col)] = 150.0
    r = check_frame(df, "1m", fresh_now(df))
    assert r["status"] == DEGRADED and r["spikes"] == 1


def test_confirmed_level_shift_is_not_a_spike():
    df = make_frame()
    for col in ("open", "high", "low", "close"):
        df.iloc[40:, df.columns.get_loc(col)] += 50.0
    r = check_frame(df, "1m", fresh_now(df))
    assert r["status"] == OK and r["spikes"] == 0 and r["spikes_confirmed"] == 1


def test_zero_volume_is_degraded():
    df = make_frame()
    df.iloc[[5, 6], df.columns.get_loc("volume")] = 0.0
    r = check_frame(df, "1m", fresh_now(df))
    assert r["status"] == DEGRADED and r["zero_volume"] == 2


def test_stale_feed_blocks():
    df = make_frame()
    r = check_frame(df, "1m", fresh_now(df) + 3 * MIN)  # newest closed candle closed 3.5 minutes ago
    assert r["stale"] is True and r["status"] == BLOCKED


def test_forming_last_candle_not_counted_as_stale():
    df = make_frame()
    last_open = open_ms(df.index[-1])
    df.iloc[-1, df.columns.get_loc("volume")] = 0.0  # forming candle just started: no volume yet
    r = check_frame(df, "1m", last_open + 30_000)  # last candle still forming
    assert r["stale"] is False and r["status"] == OK and r["zero_volume"] == 0
    assert r["newest_closed_open_ms"] == last_open - MIN


def test_hourly_frame():
    df = make_frame(period=3_600_000)
    assert check_frame(df, "1h", fresh_now(df, 3_600_000))["status"] == OK


def test_empty_frame_blocks():
    assert check_frame(make_frame().iloc[:0], "1m", T0)["status"] == BLOCKED


def test_board_reports_change_only_once():
    board = QualityBoard()
    ok = {"status": OK, "issues": []}
    bad = {"status": BLOCKED, "issues": ["gap"]}
    assert board.update("BTCUSDT", "1m", ok) is False  # unknown counts as OK: no startup noise
    assert board.update("BTCUSDT", "1m", bad) is True
    assert board.update("BTCUSDT", "1m", bad) is False
    assert board.update("BTCUSDT", "1m", bad) is False
    assert board.status("BTCUSDT") == BLOCKED
    assert entries_allowed("BTCUSDT", board) is False
    assert board.update("BTCUSDT", "1m", ok) is True
    assert entries_allowed("BTCUSDT", board) is True


def test_board_worst_status_and_summary():
    board = QualityBoard()
    board.update("BTCUSDT", "1m", {"status": OK})
    board.update("BTCUSDT", "15m", {"status": DEGRADED})
    board.update("ETHUSDT", "1m", {"status": BLOCKED})
    board.update("SOLUSDT", "1m", {"status": OK})
    assert board.status("BTCUSDT") == DEGRADED
    assert board.status("UNKNOWN") == OK
    s = board.summary()
    assert s[OK] == 1 and s[DEGRADED] == 1 and s[BLOCKED] == 1
    assert s["coins"] == {"BTCUSDT": DEGRADED, "ETHUSDT": BLOCKED, "SOLUSDT": OK}
