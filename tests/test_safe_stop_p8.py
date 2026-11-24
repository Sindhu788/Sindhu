"""P8 safe-stop: when the market data is bad (timeouts, HTTP 429, malformed JSON, stale / broken candles) SINDHU must open NO new paper trade,
write the reason down and raise an alert, instead of acting on that data. Layers tested here: the candle guard behind market_state.classify,
the data-quality board + feed guard behind Engine._open_if_allowed, and the scan-failure alert. PAPER ONLY, no network, no database.

NOT covered (UNVERIFIED): the inline error branch of PaperTradingEngine._tick_impl (it calls the same feed guard and writes a 'no_trade'
decision) was read, not executed; a real outage was not induced on the live service."""
import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import requests

from paper_trading import data_quality as DQ, feed_guard as FG, market_state as MS
from paper_trading.market_data_guard import MarketDataRejected

M15 = 15 * 60_000
NOW = (1_800_000_000_000 // M15) * M15 + 20_000          # 20 s after a 15m boundary: the candle that opened one period ago just closed


def frame(n=60, last_open=None, mutate=None):
    last_open = NOW // M15 * M15 - M15 if last_open is None else last_open
    idx = pd.to_datetime([last_open - (n - 1 - i) * M15 for i in range(n)], unit="ms", utc=True)
    rng = np.random.default_rng(7)
    close = 100 + np.cumsum(rng.normal(0, 0.2, n))
    df = pd.DataFrame({"open": close - 0.05, "high": close + 0.3, "low": close - 0.3, "close": close, "volume": rng.uniform(10, 20, n)}, index=idx)
    return mutate(df) if mutate else df


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    monkeypatch.setattr(MS, "_now_ms", lambda: NOW)
    monkeypatch.setattr(DQ, "BOARD", DQ.QualityBoard(alert_on_blocked=False))
    monkeypatch.setattr(FG, "GUARD", FG.FeedGuard(pause_after_s=180, resume_after_ok_checks=2))
    monkeypatch.setattr(MS, "_note_data_quality", lambda *a, **k: None)      # the graded status is tested separately below


def classify_with(monkeypatch, fn):
    monkeypatch.setattr(MS, "get_ohlcv", fn)
    return MS.classify("okx", "BTC/USDT")


def _stale(df):
    return df.set_axis(df.index - pd.Timedelta(minutes=45))               # newest closed candle is 3 periods old


def _nan(df):
    df = df.copy()
    df.iloc[-3, df.columns.get_loc("close")] = np.nan
    return df


def _zero(df):
    df = df.copy()
    df.iloc[-2, df.columns.get_loc("close")] = 0.0
    return df


def _bounds(df):
    df = df.copy()
    df.iloc[-2, df.columns.get_loc("high")] = df.iloc[-2]["low"] - 1
    return df


def _dupes(df):
    return pd.concat([df, df.iloc[[-1]]])


def _gap(df):
    return df.drop(df.index[-5])


def _future(df):
    return df.set_axis(df.index + pd.Timedelta(minutes=45))


def _reversed(df):
    return df.iloc[::-1]


def test_control_fresh_frame_gives_a_snapshot(monkeypatch):
    snap = classify_with(monkeypatch, lambda *a, **k: frame())
    assert snap and snap.get("price")


@pytest.mark.parametrize("name,mutate", [("stale", _stale), ("nan", _nan), ("zero price", _zero), ("high<low", _bounds),
                                          ("duplicate timestamps", _dupes), ("gap", _gap), ("future timestamps", _future), ("unsorted", _reversed)])
def test_bad_candles_are_rejected_not_traded_on(monkeypatch, name, mutate):
    with pytest.raises(MarketDataRejected) as e:
        classify_with(monkeypatch, lambda *a, **k: frame(mutate=mutate))
    assert str(e.value) and "://" not in str(e.value)                   # constant, credential-free reason for the journal


def test_empty_frame_is_rejected(monkeypatch):
    with pytest.raises(MarketDataRejected):
        classify_with(monkeypatch, lambda *a, **k: pd.DataFrame(columns=["open", "high", "low", "close", "volume"]))


def _http_429(*a, **k):
    r = requests.Response()
    r.status_code = 429
    raise requests.HTTPError("429 Too Many Requests", response=r)


def _bad_json(*a, **k):
    return json.loads("{not json")


@pytest.mark.parametrize("fetch", [lambda *a, **k: (_ for _ in ()).throw(requests.Timeout("read timed out")), _http_429, _bad_json,
                                   lambda *a, **k: (_ for _ in ()).throw(ConnectionError("reset"))],
                         ids=["timeout", "http-429", "malformed-json", "connection-reset"])
def test_fetch_failures_never_return_data(monkeypatch, fetch):
    with pytest.raises(Exception) as e:
        classify_with(monkeypatch, fetch)
    assert not isinstance(e.value, AssertionError)


# (invalid OHLC bounds are not graded by the board; the candle guard behind classify rejects them: test_bad_candles_are_rejected_not_traded_on)
@pytest.mark.parametrize("mutate", [_stale, _nan, _zero, _dupes, _gap, None])
def test_data_quality_board_blocks_entries_for_broken_frames(mutate):
    res = DQ.check_frame(frame(mutate=mutate), "15m", NOW)
    if mutate is None:
        assert res["status"] == DQ.OK
        return
    assert res["status"] in (DQ.BLOCKED, DQ.DEGRADED) and res["issues"]
    DQ.BOARD.update("BTC/USDT", "15m", res)
    assert DQ.entries_allowed("BTC/USDT") == (res["status"] != DQ.BLOCKED)


def _open_attempt():
    from paper_trading.engine import PaperTradingEngine
    seen = []
    fake = SimpleNamespace(_log_decision=lambda *a: seen.append(a[3:5]), _guards=None)
    out = PaperTradingEngine._open_if_allowed(fake, "main", "okx", "BTC/USDT", {}, {}, {})
    return out, seen


def test_blocked_coin_opens_nothing_and_logs_the_reason():
    DQ.BOARD.update("BTC/USDT", "15m", {"status": DQ.BLOCKED, "issues": ["stale"]})
    out, seen = _open_attempt()
    assert out == (0, 1) and seen[0][0] == "rejected" and "data quality BLOCKED" in seen[0][1]


def test_repeated_429_pauses_entries_then_recovers_by_itself():
    t = NOW
    assert FG.GUARD.observe_failure(t) is None and FG.GUARD.entries_allowed()
    assert FG.GUARD.observe_failure(t + 400_000) == "paused"
    out, seen = _open_attempt()
    assert out == (0, 1) and seen[0][0] == "rejected" and seen[0][1] == FG.PAUSED_MESSAGE
    t2 = (t + 2_000_000) // M15 * M15 + 5_000                                       # 5 s after a boundary: the newest candle has just closed
    fresh = t2 // M15 * M15 - M15
    assert FG.GUARD.observe(fresh, "15m", t2) is None
    assert not FG.GUARD.entries_allowed()                                           # one good check is not enough
    assert FG.GUARD.observe(fresh, "15m", t2 + 1_000) == "resumed" and FG.GUARD.entries_allowed()


@pytest.mark.parametrize("err", ["Timeout", "HTTPError", "JSONDecodeError"])
def test_three_failed_scans_raise_one_alert(monkeypatch, err):
    from paper_trading import alert_hooks, ops_watch
    monkeypatch.setattr(alert_hooks, "RUN_SYNC", True)
    calls = []
    monkeypatch.setattr(alert_hooks, "ops_alert", lambda code, *a, **k: calls.append((code, a)))
    ops_watch._st["consecutive_failures"] = 0
    for _ in range(3):
        ops_watch.record_scan("error", err)
    assert [c[0] for c in calls] == ["scan_failed"]
    assert "://" not in json.dumps(calls[0][1])                                    # no URL in the alert text
    ops_watch._st["consecutive_failures"] = 0
