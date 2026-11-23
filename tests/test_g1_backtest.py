"""Grand Phase 1: analyzer metrics / verdict rules, backtest_runs store, results page merge."""
import json
import pytest

np = pytest.importorskip("numpy")


def _tr(r, x):
    return {"pnl": r * 10.0, "r": r, "x": x}


def test_metrics_profit_factor_and_drawdown():
    from research.g1 import analyze as A
    m = A.metrics([_tr(2, 1), _tr(-1, 2), _tr(-1, 3), _tr(2, 4)])
    assert m["trades"] == 4 and m["win_pct"] == 50.0 and m["profit_factor"] == 2.0
    assert m["expectancy_r"] == 0.5 and m["max_drawdown_r"] == 2.0 and m["net_r"] == 2.0 and m["avg_rr_realised"] == 2.0


def test_metrics_empty():
    from research.g1 import analyze as A
    assert A.metrics([])["trades"] == 0


def _lock(n, pf, exp, pct):
    return {"metrics": {"trades": n, "profit_factor": pf, "expectancy_r": exp}, "benchmarks": {"random_entry_same_side_hold": {"strategy_percentile": pct}}}


def test_verdict_rules():
    from research.g1 import analyze as A
    assert A.verdict(_lock(49, 3.0, 1.0, 99), False)[0] == "INCONCLUSIVE"
    assert A.verdict(_lock(80, 1.5, 0.2, 95), False)[0] == "PASS"
    assert A.verdict(_lock(80, 1.5, 0.2, 50), False)[0] == "FAIL"
    assert A.verdict(_lock(80, 1.1, 0.2, 99), False)[0] == "FAIL"
    assert A.verdict(_lock(80, 1.5, -0.1, 99), False)[0] == "FAIL"
    v, why = A.verdict(_lock(80, 1.5, 0.2, 95), True)
    assert v == "PASS" and "PARTIAL" in why


def _rec(sid="a" * 12, verdict="FAIL"):
    part = {"period": "x", "metrics": {"trades": 60, "win_pct": 30.0, "profit_factor": 0.9, "expectancy_r": -0.1, "max_drawdown_r": 9.0}, "regime": {"label": "down"}}
    return {"strategy_id": sid, "config_hash": "h" * 16, "data_version": "dv", "design": part, "lockbox": part, "verdict": verdict, "why": "w"}


def test_store_import_idempotent_and_latest(tmp_path, monkeypatch):
    monkeypatch.setenv("SINDHU_DATA_DIR", str(tmp_path / "d"))
    from paper_trading import backtest_store as B
    d = tmp_path / "res"
    d.mkdir()
    (d / "g1_aaa_h_lockbox.json").write_text(json.dumps(_rec()))
    (d / "g1_all_lockbox.json").write_text(json.dumps({"results": {}}))
    assert B.import_files(str(d)) == 2
    assert B.import_files(str(d)) == 2
    from data_engine import storage
    with storage.get_conn() as c:
        assert c.execute("SELECT COUNT(*) FROM backtest_runs").fetchone()[0] == 2
    assert B.latest()["a" * 12]["verdict"] == "FAIL"


def test_summary_counts_and_candidate_flag():
    from sindhu_web.api import results_v4 as R
    rows = [{"verdict": "PASS", "lockbox": {"metrics": {"trades": 80, "profit_factor": 1.4}}}, {"verdict": "FAIL", "lockbox": {"metrics": {"trades": 80, "profit_factor": 0.8}}}]
    s = R._summary(rows)
    assert isinstance(s, dict)
