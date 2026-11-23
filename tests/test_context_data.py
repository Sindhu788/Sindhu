"""Tests for paper_trading.context_data (D3): injected fetchers and clock, no network."""
from paper_trading.context_data import NOT_CHECKED, NOT_REACHABLE, REACHABLE, ContextData


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def make(fetchers, clock=None):
    return ContextData(fetchers, clock=clock or Clock())


def test_fetch_cache_and_ttl():
    clock, calls = Clock(), []
    def f(sym):
        calls.append(sym)
        return {"value": 0.0001}
    c = make({"funding_rate": f}, clock)
    r = c.get("funding_rate", "BTC/USDT")
    assert r["available"] and r["value"] == 0.0001 and r["fetched_at"] == 1000.0
    c.get("funding_rate", "BTCUSDT")
    assert len(calls) == 1  # cached, symbol normalised
    clock.t += 301
    c.get("funding_rate", "BTC/USDT")
    assert len(calls) == 2
    assert len(c.history("funding_rate", "BTC/USDT")) == 2


def test_failure_is_soft_and_reported():
    def boom(sym):
        raise TimeoutError("x")
    clock = Clock()
    c = make({"fear_greed": boom}, clock)
    r = c.get("fear_greed")
    assert r["available"] is False and "value" not in r
    rc = c.reachability()
    assert rc["fear_greed"] == NOT_REACHABLE and rc["funding_rate"] == NOT_CHECKED
    n = []
    c._fetchers["fear_greed"] = lambda s: n.append(1) or boom(s)
    c.get("fear_greed")
    c.get("fear_greed")
    assert len(n) <= 1  # negative cache stops hammering


def test_recovery_marks_reachable_and_snapshot():
    def boom(sym):
        raise OSError("x")
    clock = Clock()
    c = make({"fear_greed": boom, "funding_rate": lambda s: {"value": 0.01},
              "open_interest": boom, "stablecoin_supply": lambda s: {"value": 1e11}}, clock)
    snap = c.snapshot("ETH/USDT")
    assert snap["fear_greed"] is None and snap["funding_rate"] == 0.01 and snap["stablecoin_supply"] == 1e11
    clock.t += 100
    c._fetchers["fear_greed"] = lambda s: {"value": 55}
    assert c.get("fear_greed")["value"] == 55
    assert c.reachability()["fear_greed"] == REACHABLE


def test_unknown_source_and_per_symbol_keys():
    c = make({"open_interest": lambda s: {"value": hash(s) % 7}})
    assert c.get("nope")["available"] is False
    a, b = c.get("open_interest", "BTC/USDT"), c.get("open_interest", "ETH/USDT")
    assert len(c._cache) == 2 and a["available"] and b["available"]
