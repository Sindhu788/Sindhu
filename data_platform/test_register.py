"""Master plan V3 V3: the project-wide multiple-testing register.

Every test ever run (strategy x parameter set x universe x window) is one row in docs/TEST_REGISTER.json, written BEFORE its result is
read (add() with result=None, then set_result()). The false-discovery-rate correction is the project's own Benjamini-Hochberg
(data_platform.rigor.bh_fdr, q = 0.05 - method and threshold unchanged) applied over ALL rows that have a p-value, not per run.
docs/TEST_REGISTER.md is a rendered copy for people.

Seeded on 2026-11-08 from the earlier runs: 42 library strategies (D:/sindhu_data/experiments/protocol_rigor.json, null-model p),
2 V2 benchmark strategies (paper_trading/benchmark_v2_summary.json, OOS block-bootstrap p) and the candidate evaluations found in
D:/sindhu_data/candidates (counted as tests; p-value where stored)."""
import json
import os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTER = os.path.join(ROOT, "docs", "TEST_REGISTER.json")
MARKDOWN = os.path.join(ROOT, "docs", "TEST_REGISTER.md")
Q = 0.05


def load(path=REGISTER):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)["tests"]


def _save(rows, path=REGISTER):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"note": "master plan V3 multiple-testing register; edit only through data_platform/test_register.py", "tests": rows},
                  f, indent=1)
    os.replace(tmp, path)


def add(test_id, strategy, params, universe, window, source, path=REGISTER, p_value=None, result=None):
    """Register a test (before reading its result). Re-adding the same id is a no-op (idempotent)."""
    rows = load(path)
    if any(r["id"] == test_id for r in rows):
        return False
    rows.append({"id": test_id, "registered_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "strategy": strategy,
                 "params": params, "universe": universe, "window": window, "source": source, "p_value": p_value, "result": result})
    _save(rows, path)
    return True


def set_result(test_id, p_value, result, path=REGISTER):
    rows = load(path)
    for r in rows:
        if r["id"] == test_id:
            r["p_value"], r["result"] = p_value, result
            _save(rows, path)
            return True
    raise KeyError(f"{test_id} is not registered: register it before running it")


def corrected(path=REGISTER, q=Q):
    """BH over every registered test with a p-value. Returns (n_tests_total, n_with_p, {id: {raw_p, significant_raw, passes_fdr}})."""
    from data_platform.rigor import bh_fdr
    rows = load(path)
    withp = [r for r in rows if isinstance(r.get("p_value"), (int, float))]
    keep = bh_fdr([r["p_value"] for r in withp], q) if withp else []
    keep = list(keep) if not isinstance(keep, (set, frozenset)) else keep
    out = {}
    for i, r in enumerate(withp):
        passes = (i in keep) if isinstance(keep, (set, frozenset)) else bool(keep[i])
        out[r["id"]] = {"raw_p": r["p_value"], "significant_raw": r["p_value"] < q, "passes_fdr": passes}
    return len(rows), len(withp), out


def render(path=REGISTER, md=MARKDOWN):
    rows = load(path)
    n, n_p, corr = corrected(path)
    raw_sig = sum(1 for v in corr.values() if v["significant_raw"])
    passed = sum(1 for v in corr.values() if v["passes_fdr"])
    lines = ["# Test register (master plan V3 V3)", "",
             f"{n} tests registered, {n_p} with a p-value. Benjamini-Hochberg q = {Q} over ALL of them: "
             f"{raw_sig} would look significant without correction, {passed} remain after it.", "",
             "| # | id | strategy | params | universe | window | source | raw p | passes FDR |", "|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        c = corr.get(r["id"], {})
        p = "" if r.get("p_value") is None else f"{r['p_value']:.4f}"
        lines.append(f"| {i} | {r['id']} | {r['strategy']} | {json.dumps(r['params'])[:60]} | {r['universe']} | {r['window']} | {r['source']} | {p} | "
                     f"{'yes' if c.get('passes_fdr') else ('no' if c else '-')} |")
    with open(md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return n, n_p, raw_sig, passed


def seed(path=REGISTER, dataset="D:/sindhu_data"):
    """Idempotent: add the earlier runs. Returns the number of rows added."""
    added = 0
    rig = os.path.join(dataset, "experiments", "protocol_rigor.json")
    if os.path.exists(rig):
        res = json.load(open(rig, encoding="utf-8")).get("results", {})
        for sid, v in sorted(res.items()):
            added += add(f"lib42:{sid}", sid, {}, "dataset universe (protocol)", "development window (protocol, before 2026-09-01)",
                         "experiments/protocol_rigor.json", path, p_value=v.get("null_p"), result={"pf": v.get("pf"), "positions": v.get("positions")})
    bv2 = os.path.join(ROOT, "paper_trading", "benchmark_v2_summary.json")
    if os.path.exists(bv2):
        for u in json.load(open(bv2, encoding="utf-8")).get("units", []):
            if u.get("verdict") is None:
                continue                              # benchmarks themselves are not tests
            added += add(f"bv2:{u['id']}", u["name"], {}, "daily universe", "walk-forward (BENCHMARK_PREREGISTRATION_V2)",
                         "paper_trading/benchmark_v2_summary.json", path, p_value=u.get("oos_block_bootstrap_p"), result={"verdict": u["verdict"]})
    cand = os.path.join(dataset, "candidates")
    if os.path.isdir(cand):
        for d in sorted(os.listdir(cand)):
            pr = os.path.join(cand, d, "protocol_rigor.json")
            if os.path.exists(pr):
                res = json.load(open(pr, encoding="utf-8")).get("results", {})
                for sid, v in res.items():
                    added += add(f"cand:{d}:{sid}", sid, {}, "candidate evaluation", "development window", f"candidates/{d}", path,
                                 p_value=v.get("null_p"), result={"pf": v.get("pf")})
            elif os.path.isdir(os.path.join(cand, d)) and "sensitivity" in d:
                added += add(f"cand:{d}", d, {"grid": "see folder"}, "candidate evaluation", "development window", f"candidates/{d}", path)
    return added


if __name__ == "__main__":
    print("added", seed())
    print("render (tests, with p, raw significant, pass FDR):", render())
