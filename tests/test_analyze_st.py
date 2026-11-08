"""Master plan V3: the ST analysis registers p-values (only for pre-registered tests), applies costs and classifies honestly."""
import numpy as np
import pandas as pd
import pytest

from data_platform import test_register as reg
from research import analyze_st as an, walk_forward_v3 as wf


def _market(seed=3, n=6000):
    rng = np.random.default_rng(seed)
    idx = pd.date_range(pd.Timestamp(wf.DEV_START_MS, unit="ms", tz="UTC"), periods=n, freq="1h")
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    return pd.DataFrame({"open": close, "high": close * 1.002, "low": close * 0.998, "close": close, "volume": 1.0}, index=idx)


def _random_trades(df, n, seed):
    rng = np.random.default_rng(seed)
    starts = sorted(rng.choice(np.arange(10, len(df) - 30, 40), n, replace=False))
    out = []
    for i in starts:
        j = i + 12
        out.append({"symbol": "AAA", "entry_i": int(i), "exit_i": int(j), "entry_price": float(df.close.iloc[i]),
                    "exit_price": float(df.close.iloc[j]), "entry_time": df.index[i], "exit_time": df.index[j]})
    return out


def test_requires_registration_and_classifies_random_as_not_robust(tmp_path):
    p = str(tmp_path / "reg.json")
    df = _market()
    grid = [{"x": 1}, {"x": 2}]
    trades = {0: _random_trades(df, 120, 1), 1: _random_trades(df, 120, 2)}
    with pytest.raises(KeyError):                                    # not registered -> refuses
        an.analyze("STX", grid, trades, None, {"AAA": df}, 12 * 3600_000, n_runs=200, register_path=p)
    for k in range(2):
        reg.add(f"v3:STX:{k}", "STX", grid[k], "AAA", "dev", "test", path=p)
    r = an.analyze("STX", grid, trades, None, {"AAA": df}, 12 * 3600_000, n_runs=200, register_path=p)
    assert r["class"] in ("FAILED", "FRAGILE", "INSUFFICIENT_DATA") and r["class"] != "ROBUST"
    rows = {x["id"]: x for x in reg.load(p)}
    assert all(rows[f"v3:STX:{k}"]["p_value"] is not None for k in range(2))


def test_costs_are_applied():
    t = an.with_net([{"entry_price": 100.0, "exit_price": 100.0}])[0]
    assert t["net"] < 0                                              # flat trade loses the round-trip cost
