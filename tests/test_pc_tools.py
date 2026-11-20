"""GGM Phase 5: the PC research runner (pre-registration locked, cut-off enforced, ledger write) and the PC helper scripts exist."""
import os

import pytest

from research.ggm import runner as RN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def prereg(test_db, tmp_path, monkeypatch):
    from paper_trading import grand_risk, ggm_prereg
    grand_risk._ready[0] = None
    ggm_prereg._ready[0] = None
    monkeypatch.setattr(RN, "LOG_DIR", str(tmp_path / "logs"))
    p = ggm_prereg.create({"title": "Runner test", "hypothesis": "h" * 30, "rules": "Line one of the rules.\nLine two.", "universe": "BTC/USDT"})
    return p, ggm_prereg.markdown(p)


def job_ok(cfg):
    return {"metrics": {"sharpe": 0.1}, "verdict": "FAIL", "data_window": {"start": "2020-01-01", "end": "2026-10-31"}, "data_source": "test"}


def job_peek(cfg):
    return {"metrics": {}, "verdict": "PASS", "data_window": {"start": "2020-01-01", "end": "2026-11-10"}, "data_source": "test"}


def test_parse_roundtrip(prereg):
    p, md = prereg
    rec = RN.parse_prereg_md(md)
    assert rec["id"] == p["id"] and rec["rules"] == p["rules"] and RN.verify(rec, p["content_sha256"]) == p["content_sha256"]


def test_run_records_ledger_and_prereg(prereg):
    from research import ledger
    p, md = prereg
    out = RN.run(md, p["content_sha256"], job_ok, {"end": "2026-10-31"})
    assert out["verdict"] == "FAIL" and out["prereg_logged"] is True
    row = ledger.get(out["ledger_id"])
    assert row["strategy_id"] == p["id"] and row["verdict"] == "FAIL"
    from paper_trading import ggm_prereg
    assert ggm_prereg.get(p["id"])["status"] == "run"


def test_refusals(prereg):
    p, md = prereg
    with pytest.raises(RN.RunRefused):
        RN.run(md, "0" * 64, job_ok)                                     # wrong sha
    with pytest.raises(RN.RunRefused):
        RN.run(md.replace("Line two.", "Line two changed."), p["content_sha256"], job_ok)   # rules edited after registration
    with pytest.raises(RN.RunRefused):
        RN.run(md, p["content_sha256"], job_ok, {"end": "2026-11-05"})  # config reaches the sealed data
    with pytest.raises(RN.RunRefused):
        RN.run(md, p["content_sha256"], job_peek)                         # job used data after the cut-off
    assert os.environ.get("SINDHU_FRESH_UNSEAL") == "0"


def test_runner_never_imports_live_trading():
    src = open(os.path.join(ROOT, "research", "ggm", "runner.py"), encoding="utf-8").read()
    for bad in ("paper_trading.engine", "paper_trading import wallet", "multi_wallet", "lab_buckets", "p13_shadow", "market_candles_fresh"):
        assert bad not in src


def test_pc_scripts_exist_and_never_delete():
    d = os.path.join(ROOT, "scripts", "pc")
    for f in ("close_safe_worktrees.ps1", "refresh_market_data.ps1", "register_refresh_task.ps1", "weekly_backup.ps1", "disk_check.ps1", "run_research.ps1"):
        p = os.path.join(d, f)
        assert os.path.exists(p), f
        src = open(p, encoding="utf-8").read().lower()
        assert "remove-item" not in src and " rmdir" not in src and "del " not in src.replace("model", ""), f
    assert "-whatif" in open(os.path.join(d, "close_safe_worktrees.ps1"), encoding="utf-8").read().lower() or \
        "$apply" in open(os.path.join(d, "close_safe_worktrees.ps1"), encoding="utf-8").read().lower()
