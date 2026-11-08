"""Tests for data_engine.clock_drift (no network: fake fetchers only)."""

import threading

from data_engine import clock_drift as cd


class FakeClock:
    """now() returns successive values from a list (seconds)."""

    def __init__(self, values):
        self.values = list(values)
        self.i = 0

    def __call__(self):
        v = self.values[min(self.i, len(self.values) - 1)]
        self.i += 1
        return v


def test_drift_uses_midpoint_and_rtt():
    # send at 1000.0 s, receive at 1000.4 s -> midpoint 1000.2 s = 1_000_200 ms
    clock = FakeClock([1000.0, 1000.4])
    r = cd.measure([("binance", lambda: 1_000_500)], now=clock)
    assert r["source"] == "binance"
    assert r["drift_ms"] == 300
    assert r["rtt_ms"] == 400
    assert r["status"] == "OK"
    assert r["at"].startswith("1970-01-01T00:16:40")


def test_thresholds():
    def run(server_ms):
        return cd.measure([("x", lambda: server_ms)], now=FakeClock([1000.0, 1000.0]))["status"]
    base = 1_000_000
    assert run(base + 1000) == "OK"
    assert run(base + 1001) == "WARN"
    assert run(base - 4000) == "WARN"
    assert run(base + 5000) == "WARN"
    assert run(base + 5001) == "CLOCK_DRIFT"
    assert run(base - 60_000) == "CLOCK_DRIFT"


def test_fallback_to_second_source():
    def boom():
        raise ConnectionError("blocked 451")
    r = cd.measure([("binance", boom), ("okx", lambda: 1_000_000)], now=FakeClock([1000.0, 1000.0]))
    assert r["source"] == "okx"
    assert r["drift_ms"] == 0
    assert r["status"] == "OK"


def test_dict_fetchers_accepted():
    r = cd.measure({"okx": lambda: 1_000_002}, now=FakeClock([1000.0, 1000.0]))
    assert r["source"] == "okx" and r["drift_ms"] == 2


def test_unknown_when_all_fail():
    def boom():
        raise TimeoutError()
    r = cd.measure([("binance", boom), ("okx", boom)], now=FakeClock([1000.0]))
    assert r["status"] == "UNKNOWN"
    assert r["source"] is None and r["drift_ms"] is None and r["rtt_ms"] is None
    assert cd.measure([], now=FakeClock([1000.0]))["status"] == "UNKNOWN"


def test_never_raises_on_garbage():
    garbage = [
        ("none", lambda: None),
        ("str", lambda: "not-a-number"),
        ("dict", lambda: {"serverTime": "x"}),
        ("nan", lambda: float("nan")),
        ("neg", lambda: -5),
        ("inf", lambda: float("inf")),
        "not-a-pair",
        None,
    ]
    r = cd.measure(garbage, now=FakeClock([1000.0, 1000.0]))
    assert r["status"] == "UNKNOWN"
    # garbage then a good one -> the good one wins
    r = cd.measure(garbage + [("ok", lambda: "1000000")], now=FakeClock([1000.0, 1000.0]))
    assert r["source"] == "ok" and r["status"] == "OK"
    # fetchers itself garbage, now() raising
    assert cd.measure(fetchers=12345)["status"] == "UNKNOWN"

    def bad_now():
        raise RuntimeError("clock broke")
    assert cd.measure([("x", lambda: 1)], now=bad_now)["status"] == "UNKNOWN"


def test_real_fetchers_parse_payloads(monkeypatch):
    monkeypatch.setattr(cd, "_http_json", lambda url: {"serverTime": 1700000000123}
                        if url == cd.BINANCE_TIME_URL else {"code": "0", "data": [{"ts": "1700000000456"}]})
    assert cd.fetch_binance() == 1700000000123
    assert cd.fetch_okx() == 1700000000456


def test_default_order(monkeypatch):
    monkeypatch.delenv("SINDHU_CLOCK_SOURCES", raising=False)
    monkeypatch.delenv("SINDHU_CLOUD_MODE", raising=False)
    assert [n for n, _ in cd.default_fetchers()] == ["binance", "okx"]
    monkeypatch.setenv("SINDHU_CLOUD_MODE", " True ")
    assert [n for n, _ in cd.default_fetchers()] == ["okx", "binance"]
    monkeypatch.setenv("SINDHU_CLOCK_SOURCES", "binance")
    assert [n for n, _ in cd.default_fetchers()] == ["binance"]


def test_monitor_rate_limit():
    calls = []

    def fetch():
        calls.append(1)
        return 1_000_000

    mono = [0.0]
    m = cd.DriftMonitor(every_s=300, fetchers=[("x", fetch)],
                        now=lambda: 1000.0, monotonic=lambda: mono[0])
    assert m.last() is None and m.status() == "UNKNOWN"
    r1 = m.maybe_check()
    assert r1["status"] == "OK" and len(calls) == 1
    mono[0] = 299.0
    r2 = m.maybe_check()
    assert len(calls) == 1 and r2 == r1
    mono[0] = 300.0
    m.maybe_check()
    assert len(calls) == 2
    m.maybe_check(force=True)
    assert len(calls) == 3
    assert m.status() == "OK"


def test_monitor_thread_safe_single_measure():
    calls = []
    lock = threading.Lock()

    def fetch():
        with lock:
            calls.append(1)
        return 1_000_000

    m = cd.DriftMonitor(every_s=300, fetchers=[("x", fetch)], now=lambda: 1000.0)
    threads = [threading.Thread(target=m.maybe_check) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(calls) == 1


def test_wall_clock_trustworthy():
    def mon(server_ms):
        m = cd.DriftMonitor(fetchers=[("x", lambda: server_ms)], now=lambda: 1000.0)
        m.maybe_check()
        return m
    assert cd.wall_clock_trustworthy(mon(1_000_000)) is True
    assert cd.wall_clock_trustworthy(mon(1_002_000)) is True      # WARN
    assert cd.wall_clock_trustworthy(mon(1_010_000)) is False     # CLOCK_DRIFT
    assert cd.wall_clock_trustworthy(cd.DriftMonitor(fetchers=[])) is True  # never measured
    unknown = cd.DriftMonitor(fetchers=[])
    unknown.maybe_check()
    assert unknown.status() == "UNKNOWN" and cd.wall_clock_trustworthy(unknown) is True
    assert isinstance(cd.MONITOR, cd.DriftMonitor) and cd.MONITOR.every_s == 300
