"""Master plan V4 V3-VAL: no strategy may be labelled ROBUST, FRAGILE or PROMISING BUT FRAGILE without its evidence.

Required evidence (both, always):
  (a) benchmark results: a buy-and-hold result AND a random-entry result (when the random-entry result says how many runs it used,
      it must be at least MIN_RANDOM_RUNS = 1,000)
  (b) a row in the project test register (docs/TEST_REGISTER.json, data_platform/test_register.py) for the exact test id
Missing evidence -> the label is replaced by the caller's "not enough data" label (INSUFFICIENT_DATA in the legacy / V3 code,
TOO EARLY in the V4 R3 labels). The gate can only make a label weaker, never stronger. Labels that claim nothing
(FAILED, NO EDGE DEMONSTRATED, INSUFFICIENT_DATA, TOO EARLY) pass through unchanged.

Used by: data_platform/protocol_rigor.final_label (legacy validator), research/analyze_st.analyze (V3 classes),
data_platform/benchmark_v2_run.verdicts (V2) and research/r1/run_r1 (V4 R3 labels)."""
import math

from data_platform import test_register as reg

STRONG_LABELS = frozenset({"ROBUST", "FRAGILE", "PROMISING BUT FRAGILE"})
MIN_RANDOM_RUNS = 1000


def _present(x):
    if x is None:
        return False
    if isinstance(x, bool):
        return True
    if isinstance(x, (int, float)):
        return math.isfinite(float(x))
    if isinstance(x, dict):
        return bool(x) and not x.get("error")
    return True


def missing_evidence(benchmarks, register_id, register_path=None):
    """List of human-readable missing items (empty list = evidence complete)."""
    miss = []
    b = benchmarks if isinstance(benchmarks, dict) else {}
    if not _present(b.get("buy_and_hold")):
        miss.append("buy-and-hold benchmark result")
    rnd = b.get("random_entry")
    if not _present(rnd):
        miss.append("random-entry benchmark result")
    elif isinstance(rnd, dict) and rnd.get("n_runs") is not None and int(rnd["n_runs"]) < MIN_RANDOM_RUNS:
        miss.append(f"random-entry benchmark has {int(rnd['n_runs'])} runs (< {MIN_RANDOM_RUNS})")
    if not register_id:
        miss.append("test-register id")
    else:
        try:
            ids = {r.get("id") for r in reg.load(register_path or reg.REGISTER)}
        except Exception as e:                              # unreadable register = no evidence
            ids = set()
            miss.append(f"test register unreadable ({type(e).__name__})")
        if register_id not in ids:
            miss.append(f"test-register entry {register_id!r}")
    return miss


def enforce(label, benchmarks, register_id, register_path=None, fallback="INSUFFICIENT_DATA"):
    """Return (label, missing). A strong label without complete evidence becomes `fallback`."""
    if label not in STRONG_LABELS:
        return label, []
    miss = missing_evidence(benchmarks, register_id, register_path)
    return (fallback, miss) if miss else (label, [])
