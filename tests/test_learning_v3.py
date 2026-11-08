"""Master plan V3 L1/L2/X10: hand-built trades per tag, the 30-trade gate, approval required, decay detection."""
import random

from paper_trading import learning_v3 as L

BASE = {"entry": 100.0, "stop": 98.0, "target": 104.0, "pnl": -2.0, "exit_reason": "stop"}


def test_tags_each_and_combined():
    assert L.mistake_tags(dict(BASE, pnl=1.0), [101], [99]) == []
    assert "STOP_TOO_TIGHT" in L.mistake_tags(BASE, [100.5], [97.9], after_exit_highs=[99, 104.5])
    assert "ENTRY_EARLY" in L.mistake_tags(BASE, [99.9, 99.5, 99.0], [98.5, 98.2, 97.9])
    assert "EXIT_LATE" in L.mistake_tags(dict(BASE, exit_reason="time"), [101, 102.5, 101], [99.5, 100, 98.5])
    assert "REGIME_MISMATCH" in L.mistake_tags(dict(BASE, regime="ranging"), [100.2], [97.9], allowed_regimes={"trending_up"})
    assert "SLIPPAGE_HIGH" in L.mistake_tags(dict(BASE, slippage_pct=0.2), [100.2], [97.9])
    assert "DATA_STALE_OR_DEGRADED" in L.mistake_tags(dict(BASE, data_status="DEGRADED"), [100.2], [97.9])
    assert "SHOCK_EVENT" in L.mistake_tags(dict(BASE, shock=True), [100.2], [97.9])
    multi = L.mistake_tags(dict(BASE, shock=True, slippage_pct=0.3), [100.2], [97.9])
    assert {"SHOCK_EVENT", "SLIPPAGE_HIGH"} <= set(multi) and "NORMAL_LOSS" not in multi
    assert L.mistake_tags(dict(BASE, exit_reason="time"), [100.3, 100.2], [99.5, 99.0]) == ["NORMAL_LOSS"]


def test_sample_size_gate_and_approval():
    rnd = random.Random(1)
    base = [rnd.gauss(0.001, 0.01) for _ in range(300)]
    bad = [rnd.gauss(-0.01, 0.005) for _ in range(29)]
    assert L.lesson_gate(bad, base)["status"] == "INSUFFICIENT_EVIDENCE"
    g = L.lesson_gate(bad + [-0.01], base)
    assert g["status"] == "SUGGESTION" and g["n"] == 30
    assert L.apply_lesson(g) == (False, "needs owner approval")
    assert L.apply_lesson(g, approved_by="owner")[0] is True
    assert L.lesson_gate([rnd.gauss(0.001, 0.01) for _ in range(40)], base)["status"] in ("NO_EFFECT", "SUGGESTION")


def test_decay_detects_degradation_not_stability():
    rnd = random.Random(2)
    stable = [rnd.gauss(0.004, 0.01) for _ in range(150)]
    m = L.DecayMonitor()
    assert [m.check(stable[:n])["status"] for n in (100, 125, 150)].count("DECAY_WARNING") == 0
    degrading = stable[:100] + [rnd.gauss(-0.01, 0.01) for _ in range(40)]
    m2 = L.DecayMonitor()
    r1, r2 = m2.check(degrading[:130]), m2.check(degrading)
    assert "DECAY_WARNING" in (r1["status"], r2["status"])
    assert L.DecayMonitor().check(stable[:10])["status"] == "TOO_FEW"
