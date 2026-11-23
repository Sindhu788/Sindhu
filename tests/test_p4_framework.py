"""Prompt 4 Part C: the backtest framework's enforced rules (no real market data needed)."""
import numpy as np
import pytest

from research.p4 import framework as F


@pytest.fixture(autouse=True)
def reg(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "DOCS", str(tmp_path))
    monkeypatch.setattr(F, "FROZEN_DIR", str(tmp_path / "frozen"))
    monkeypatch.setattr(F, "RESULT_DIR", str(tmp_path / "results"))
    monkeypatch.setattr(F, "REGISTER", str(tmp_path / "LOCKBOX_REGISTER.json"))


def cfg(**kw):
    c = F.default_config("ST-X", "ST-PB4H", [{"rsi_lo": 40, "rsi_hi": 55, "dist": 0.5}], ["BTCUSDT"], "x")
    c.update(kw)
    return c


def test_costs_are_fee_plus_slippage():
    assert F.FEE == 0.001 and F.SLIP == 0.0005 and abs(F.R.SIDE_COST - 0.0015) < 1e-12


def test_hash_changes_with_any_parameter():
    assert F.config_hash(cfg()) == F.config_hash(cfg())
    assert F.config_hash(cfg()) != F.config_hash(cfg(min_lockbox_trades=10))


def test_run_refuses_without_freeze():
    fake = {"BTCUSDT": {"meta": {"rows_1m": 1, "first_ms": 0, "last_ms": 1}}}
    with pytest.raises(PermissionError, match="not frozen"):
        F._check_frozen(cfg(), fake)


def test_run_refuses_when_data_changed_after_freeze():
    fake = {"BTCUSDT": {"meta": {"rows_1m": 1, "first_ms": 0, "last_ms": 1}}}
    c = cfg()
    F.freeze(c, fake)
    F._check_frozen(c, fake)
    changed = {"BTCUSDT": {"meta": {"rows_1m": 2, "first_ms": 0, "last_ms": 2}}}
    with pytest.raises(PermissionError, match="data changed"):
        F._check_frozen(c, changed)


def test_lockbox_once_per_hash_and_max_two_attempts():
    assert F.lockbox_guard("ST-X", "aaa") == 1
    F.lockbox_log("ST-X", "aaa", 1, {"verdict": "FAIL"})
    with pytest.raises(PermissionError, match="already opened"):
        F.lockbox_guard("ST-X", "aaa")                          # same config: refused
    assert F.lockbox_guard("ST-X", "bbb") == 2                  # changed config = logged new attempt
    F.lockbox_log("ST-X", "bbb", 2, {"verdict": "FAIL"})
    with pytest.raises(PermissionError, match="maximum 2"):
        F.lockbox_guard("ST-X", "ccc")                          # third attempt: refused
    assert F.lockbox_guard("ST-OTHER", "aaa") == 1              # per strategy


def test_can_leave_shadow_only_after_pass():
    assert F.can_leave_shadow("ST-X") is False
    F.lockbox_log("ST-X", "aaa", 1, {"verdict": "INCONCLUSIVE"})
    assert F.can_leave_shadow("ST-X") is False
    F.lockbox_log("ST-X", "bbb", 2, {"verdict": "PASS"})
    assert F.can_leave_shadow("ST-X") is True


def test_verdict_needs_enough_trades():
    c = cfg()
    lock = {"metrics": {"trades": 12, "profit_factor": 3.0, "expectancy_r": 0.9}, "benchmarks": {"random_entry_same_stop_target": {"strategy_percentile_expectancy_r": 99}}}
    assert F.verdict(c, lock)[0] == "INCONCLUSIVE"
    lock["metrics"]["trades"] = 80
    assert F.verdict(c, lock)[0] == "PASS"
    lock["benchmarks"]["random_entry_same_stop_target"]["strategy_percentile_expectancy_r"] = 40
    assert F.verdict(c, lock)[0] == "FAIL"


def test_metrics_net_of_costs_and_split():
    tr = [{"net": 0.02, "r": 2.0, "fraction": 0.1, "exit_ms": 2, "entry_ms": 1_700_000_000_000, "reason": "target", "symbol": "A"},
          {"net": -0.01, "r": -1.0, "fraction": 0.1, "exit_ms": 3, "entry_ms": 1_700_100_000_000, "reason": "stop", "symbol": "B"}]
    m = F.metrics(tr)
    assert m["trades"] == 2 and m["profit_factor"] == 2.0 and m["expectancy_r"] == 0.5 and m["avg_rr_realised"] == 2.0
    pc, pm = F.split(tr)
    assert set(pc) == {"A", "B"} and sum(v["trades"] for v in pm.values()) == 2


def test_resample_drops_partial_and_future_bars():
    import pandas as pd
    t = np.arange(0, 3 * F.H4_MS // F.MIN_MS) * F.MIN_MS + 14 * F.H4_MS
    df = pd.DataFrame({"open_time": t, "open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 1.0})
    out = F._resample(df.iloc[10:], F.H4_MS)                    # first bar incomplete -> dropped
    assert len(out) == 2
    out2 = F._resample(df.iloc[:-5], F.H4_MS)                   # last bar incomplete -> dropped
    assert len(out2) == 2
