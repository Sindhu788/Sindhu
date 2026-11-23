"""Master plan V4 V3-VAL: the validator refuses ROBUST / FRAGILE / PROMISING BUT FRAGILE without benchmark results and a register entry."""
import numpy as np
import pandas as pd

from data_platform import evidence_gate as eg
from data_platform import protocol_rigor
from data_platform import test_register as reg
from research import analyze_st as an, walk_forward_v3 as wf

FULL = {"buy_and_hold": {"total_return": 0.1}, "random_entry": {"n_runs": 1000, "percentile_pf": 99.0}}
GOOD_RIG = {"pf_ci": [1.2, 1.8], "null_p": 0.001, "fdr_pass": True, "obs_mean_net_pct": 0.5, "sma4h_mean_net_pct": 0.1,
            "rsi1h_mean_net_pct": 0.1, "buy_hold_mean_return_pct": 3.0}


def _reg(tmp_path, *ids):
    p = str(tmp_path / "reg.json")
    for i in ids:
        reg.add(i, "s", {}, "u", "w", "t", path=p)
    return p


def test_strong_labels_need_every_piece_of_evidence(tmp_path):
    p = _reg(tmp_path, "t1")
    for lab in ("ROBUST", "FRAGILE", "PROMISING BUT FRAGILE"):
        assert eg.enforce(lab, FULL, "t1", p) == (lab, [])
        assert eg.enforce(lab, {"random_entry": FULL["random_entry"]}, "t1", p)[0] == "INSUFFICIENT_DATA"   # no buy-and-hold
        assert eg.enforce(lab, {"buy_and_hold": FULL["buy_and_hold"]}, "t1", p)[0] == "INSUFFICIENT_DATA"   # no random entry
        assert eg.enforce(lab, FULL, None, p)[0] == "INSUFFICIENT_DATA"                                    # no register id
        assert eg.enforce(lab, FULL, "unregistered", p)[0] == "INSUFFICIENT_DATA"                          # id not in register
        assert eg.enforce(lab, None, "t1", p, fallback="TOO EARLY")[0] == "TOO EARLY"


def test_broken_or_too_small_benchmarks_do_not_count(tmp_path):
    p = _reg(tmp_path, "t1")
    assert eg.enforce("ROBUST", {"buy_and_hold": {"error": "x"}, "random_entry": FULL["random_entry"]}, "t1", p)[0] == "INSUFFICIENT_DATA"
    small = {"buy_and_hold": 0.1, "random_entry": {"n_runs": 200}}
    lab, miss = eg.enforce("ROBUST", small, "t1", p)
    assert lab == "INSUFFICIENT_DATA" and any("200 runs" in m for m in miss)
    assert eg.enforce("ROBUST", {"buy_and_hold": float("nan"), "random_entry": 0.01}, "t1", p)[0] == "INSUFFICIENT_DATA"


def test_weak_labels_pass_through_and_gate_never_upgrades(tmp_path):
    p = _reg(tmp_path)
    for lab in ("FAILED", "NO EDGE DEMONSTRATED", "INSUFFICIENT_DATA", "TOO EARLY"):
        assert eg.enforce(lab, None, None, p) == (lab, [])


def test_legacy_final_label_refuses_without_register_entry(tmp_path):
    p = _reg(tmp_path, "lib42:x")
    assert protocol_rigor.final_label("ROBUST", GOOD_RIG, register_id="lib42:x", register_path=p) == "ROBUST"
    assert protocol_rigor.final_label("ROBUST", GOOD_RIG, register_path=p) == "INSUFFICIENT_DATA"        # no id
    assert protocol_rigor.final_label("FRAGILE", GOOD_RIG, register_id="nope", register_path=p) == "INSUFFICIENT_DATA"
    no_bench = {k: v for k, v in GOOD_RIG.items() if k != "buy_hold_mean_return_pct"}
    assert protocol_rigor.final_label("FRAGILE", no_bench, register_id="lib42:x", register_path=p) == "INSUFFICIENT_DATA"
    no_null = {k: v for k, v in GOOD_RIG.items() if k != "null_p"}
    assert protocol_rigor.final_label("ROBUST", no_null, register_id="lib42:x", register_path=p) == "INSUFFICIENT_DATA"
    weak = dict(GOOD_RIG, null_p=0.4)
    assert protocol_rigor.final_label("ROBUST", weak, register_id="lib42:x", register_path=p) == "FRAGILE"   # old downgrade kept
    assert protocol_rigor.final_label("FAILED", {}, register_path=p) == "FAILED"


def test_v3_class_refuses_when_benchmark_missing(tmp_path, monkeypatch):
    p = str(tmp_path / "reg.json")
    rng = np.random.default_rng(5)
    idx = pd.date_range(pd.Timestamp(wf.DEV_START_MS, unit="ms", tz="UTC"), periods=6000, freq="1h")
    close = 100 * np.exp(np.cumsum(0.0004 + rng.normal(0, 0.004, 6000)))                      # strong up-drift: trades look good
    df = pd.DataFrame({"open": close, "high": close, "low": close, "close": close, "volume": 1.0}, index=idx)
    trades = [{"symbol": "AAA", "entry_i": i, "exit_i": i + 12, "entry_price": float(close[i]), "exit_price": float(close[i + 12]),
               "entry_time": idx[i], "exit_time": idx[i + 12]} for i in range(10, 5900, 40)]
    grid = [{"x": 1}]
    reg.add("v3:STY:0", "STY", grid[0], "AAA", "dev", "test", path=p)
    from backtest_engine import benchmarks_v3 as bm

    def no_random(*a, **k):
        r = real_compare(*a, **k)
        r["random_entry"] = None
        return r
    real_compare = bm.compare
    monkeypatch.setattr(bm, "compare", no_random)
    r = an.analyze("STY", grid, {0: trades}, None, {"AAA": df}, 12 * 3600_000, n_runs=50, register_path=p)
    assert r["class"] not in ("ROBUST", "FRAGILE")
    if r["evidence_missing"]:
        assert r["class"] == "INSUFFICIENT_DATA"
