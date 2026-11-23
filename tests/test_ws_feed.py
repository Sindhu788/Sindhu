import pandas as pd

from data_engine import ws_feed
from data_engine.resample import _OUT_COLUMNS, _rows_to_df
from data_engine.ws_feed import WsFeed, WsTransport, merge_ws_into_rest

T0 = 1_700_000_040_000  # multiple of 60000


def row(i, sym="BTCUSDT", closed=True):
    p = 100 + i * 0.37
    return {"symbol": sym, "open_time": T0 + i * 60000, "open": p, "high": p + 1, "low": p - 1, "close": p + 0.5,
            "volume": 10 + i * 0.1, "close_time": T0 + i * 60000 + 59999, "quote_volume": (10 + i * 0.1) * p,
            "trades": 50 + i, "is_closed": closed}


def tup(m):
    return (m["open_time"], m["open"], m["high"], m["low"], m["close"], m["volume"], m["close_time"],
            m["quote_volume"], m["trades"])


class FakeT(WsTransport):
    def __init__(self, script):
        self.script, self.closed = script, False

    def connect(self, symbols):
        if isinstance(self.script, Exception):
            raise self.script

    def recv(self, timeout):
        if not self.script:
            return None
        x = self.script.pop(0)
        if isinstance(x, Exception):
            raise x
        return x

    def close(self):
        self.closed = True


class Clock:
    t = 0.0

    def __call__(self):
        return self.t


def feed(factory=None, **kw):
    f = WsFeed(transport_factory=factory, clock=kw.pop("clock", Clock()), sleep=kw.pop("sleep", lambda s: None),
               force_enabled=True, **kw)
    f.set_symbols(["BTCUSDT"])
    return f


def test_off_by_default(monkeypatch):
    for v in ("SINDHU_WS_FEED", "SINDHU_WS_FEED_CLOUD", "SINDHU_CLOUD_MODE"):
        monkeypatch.delenv(v, raising=False)
    assert not ws_feed.is_enabled()
    assert WsFeed().start() is False
    monkeypatch.setenv("SINDHU_WS_FEED", "1")
    assert ws_feed.is_enabled()
    monkeypatch.setenv("SINDHU_CLOUD_MODE", "1")
    assert not ws_feed.is_enabled()
    monkeypatch.setenv("SINDHU_WS_FEED_CLOUD", "1")
    assert ws_feed.is_enabled()
    assert ws_feed.status()["transport_verified"] is False


def test_closed_only_and_dedupe():
    f = feed()
    assert not f.ingest(row(0, closed=False))
    assert f.ingest(row(0))
    assert not f.ingest(row(0))
    assert f.ingest(row(1))
    assert not f.ingest(row(0))  # out of order
    assert not f.ingest(row(5, sym="ETHUSDT"))  # not armed
    assert [r[0] for r in f.closed_rows("btcusdt")] == [T0, T0 + 60000]
    s = f.status()
    assert s["forming_dropped"] == 1 and s["duplicates"] == 1 and s["out_of_order"] == 1


def test_gap_clears_tail():
    f = feed()
    for i in (0, 1, 2, 5):
        f.ingest(row(i))
    assert [r[0] for r in f.closed_rows("BTCUSDT")] == [T0 + 5 * 60000]
    assert f.status()["gaps"] == 1


def test_memory_bound():
    f = feed(maxlen=10, max_symbols=2)
    for i in range(100):
        f.ingest(row(i))
    assert len(f.closed_rows("BTCUSDT")) == 10
    f.set_symbols(["A", "B", "C"])
    assert f.status()["symbols"] == ["A", "B"]
    assert f.status()["buffered"] == {}  # BTC buffer freed


def test_staleness():
    c = Clock()
    f = feed(clock=c, stale_after_s=100)
    assert f.is_stale() and f.closed_rows("BTCUSDT") == []
    f.ingest(row(0))
    assert not f.is_stale() and len(f.closed_rows("BTCUSDT")) == 1
    c.t = 101
    assert f.is_stale() and f.closed_rows("BTCUSDT") == []


def test_reconnect_backoff():
    sleeps, made = [], []
    scripts = [[row(0), ConnectionError("boom")], ConnectionError("down"), [row(1)]]

    def factory():
        t = FakeT(scripts[len(made)])
        made.append(t)
        return t

    f = feed(factory, sleep=sleeps.append)
    assert f.step() == "msg"
    assert f.step() == "reconnect" and made[0].closed
    assert f.step() == "reconnect"
    assert f.step() == "msg" and f.step() == "idle"
    assert sleeps == [1.0, 2.0]
    assert f._backoff == 1.0  # reset after success
    assert [r[0] for r in f.closed_rows("BTCUSDT")] == [T0, T0 + 60000]
    assert f.status()["reconnects"] == 2 and "ConnectionError" in f.status()["last_error"]


def test_missing_websockets_lib_is_failsoft(monkeypatch):
    import builtins
    real = builtins.__import__

    def imp(name, *a, **k):
        if name.startswith("websockets"):
            raise ImportError("no ws")
        return real(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", imp)
    f = WsFeed(sleep=lambda s: None, force_enabled=True)
    f.set_symbols(["BTCUSDT"])
    assert f.step() == "reconnect"


def _rest_frame(n):
    return _rows_to_df([tup(row(i)) for i in range(n)])[_OUT_COLUMNS]


def test_merge_bit_equal_with_rest():
    full = _rest_frame(60)
    rest = full.iloc[:50]
    ws = [tup(row(i)) for i in range(45, 60)]  # overlap 45..49 must be ignored (REST wins)
    merged = merge_ws_into_rest(rest, ws)
    pd.testing.assert_frame_equal(merged, full, check_exact=True)
    assert merged.index.name == full.index.name


def test_merge_ignores_gapped_or_noncontiguous_ws():
    full = _rest_frame(60)
    rest = full.iloc[:50]
    assert merge_ws_into_rest(rest, [tup(row(52))]) is rest
    assert merge_ws_into_rest(rest, []) is rest
    m = merge_ws_into_rest(rest, [tup(row(i)) for i in (50, 51, 53)])
    pd.testing.assert_frame_equal(m, full.iloc[:52], check_exact=True)


def test_merge_into_empty_rest():
    m = merge_ws_into_rest(pd.DataFrame(columns=_OUT_COLUMNS), [tup(row(0)), tup(row(1))])
    assert len(m) == 2
