"""Grand Phase 2 required experiment (2.3). Pre-registered, frozen BEFORE the run:
  design (entries 2025-11-03..2026-07-31): baseline, every single rule, every allowed combination; selection rule = highest design expectancy R among the
  combinations that keep >= 60 % of the baseline trades (so a rule cannot win by simply taking fewer trades); ties -> fewer rules.
  lockbox (entries 2026-08-01..2026-11-04): ONLY baseline vs the frozen best combination, ONCE (register id g2exit:<hash>).
  python -m research.g2.run_exit_study freeze | design | lockbox"""
import gzip
import hashlib
import itertools
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from research.g2 import whatif as W  # noqa: E402
from research.p4 import framework as F  # noqa: E402

DATA = os.path.join(ROOT, "docs", "backtests", "whatif_trades.json.gz")
RES = os.path.join(ROOT, "docs", "backtests", "results")
RULES = {
    "a_min_rr_target": {"min_rr": 2.0, "min_target": True},
    "b_partial_50_at_1R": {"partial_tp": {"at_r": 1.0, "fraction": 0.5}},
    "c_breakeven_at_1R": {"breakeven": {"at_r": 1.0}},
    "d_trail_atr_after_1R": {"trail_atr": {"after_r": 1.0, "mult": 2.0}},
    "e_time_stop_6_bars": {"time_stop": {"bars": 6, "min_progress_r": 0.5}},
    "f_cooldown_6_bars": {"cooldown": {"bars": 6}},
}
KEEP_FRACTION = 0.60


def combos():
    names = list(RULES)
    out = []
    for k in range(1, len(names) + 1):
        for c in itertools.combinations(names, k):
            if "b_partial_50_at_1R" in c and "c_breakeven_at_1R" in c:      # b already contains the breakeven move
                continue
            out.append(c)
    return out


def merge(c):
    r = {}
    for n in c:
        r.update(RULES[n])
    return r


def load():
    d = json.load(gzip.open(DATA, "rt"))
    return d["trades"], hashlib.sha256(open(DATA, "rb").read()).hexdigest()[:16]


def cfg_record(sha):
    return {"experiment": "g2 exit study", "dataset_sha": sha, "rules": RULES, "combos": ["+".join(c) for c in combos()], "keep_fraction": KEEP_FRACTION,
            "selection": "highest design expectancy R among combos keeping >= 60 % of baseline trades; ties -> fewer rules",
            "design": "entries 2025-11-03..2026-07-31", "lockbox": "entries 2026-08-01..2026-11-04, baseline vs best combo only, once",
            "costs": "0.10 % fee + 0.05 % slippage per fill", "engine_version": 2, "worst_case": "stop first inside a candle; moved stops active from the next candle; strict_ordering sensitivity (same-candle retrace = stopped) reported for single rules",
            "note": "engine v1 (strict ordering as the default) was run once on the design period only, before any lockbox look; it counted the entry candle as retracing to breakeven (artifact), so v2 is the primary and v1 is kept as the strict sensitivity"}


def chash(rec):
    return hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest()[:16]


def frozen_path(rec):
    return os.path.join(F.FROZEN_DIR, f"g2_exit_{chash(rec)}.json")


def freeze():
    tr, sha = load()
    rec = cfg_record(sha)
    p = frozen_path(rec)
    os.makedirs(F.FROZEN_DIR, exist_ok=True)
    if not os.path.exists(p):
        json.dump(dict(rec, config_hash=chash(rec), frozen_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), code_commit=F._git_commit()), open(p, "w"), indent=1)
    print("frozen", p)
    return p


def design():
    tr, sha = load()
    rec = cfg_record(sha)
    if not os.path.exists(frozen_path(rec)):
        raise PermissionError("freeze first")
    dtr = [t for t in tr if t["period"] == "design"]
    base = W.metrics(W.replay(dtr, {}))
    rows = {"baseline": {"rules": {}, "result": W.compare(dtr, {})}}
    for n, r in RULES.items():
        rows[n] = {"rules": r, "result": W.compare(dtr, r)}
    strict = {n: W.compare(dtr, dict(r, strict_ordering=True), {"strict_ordering": True}) for n, r in RULES.items()}
    best = None
    for c in combos():
        r = merge(c)
        res = W.compare(dtr, r)
        key = "+".join(c)
        rows[key] = {"rules": r, "result": res}
        keep = res["after"]["trades"] / max(1, base["trades"])
        e = res["after"]["expectancy_r"]
        if keep >= KEEP_FRACTION and e is not None:
            cand = (e, -len(c))
            if best is None or cand > best[0]:
                best = (cand, key, r)
    out = {"config_hash": chash(rec), "dataset_sha": sha, "design_trades": len(dtr), "baseline": base, "rows": rows, "strict_ordering_singles": strict,
           "best_combination": best[1] if best else None, "best_rules": best[2] if best else None}
    os.makedirs(RES, exist_ok=True)
    json.dump(out, open(os.path.join(RES, "g2_exit_design.json"), "w"), indent=1)
    print("design trades", len(dtr), "baseline", base)
    for k, v in sorted(rows.items(), key=lambda kv: -(kv[1]["result"]["after"]["expectancy_r"] or -9))[:8]:
        a = v["result"]["after"]
        print(f"{k:60s} n={a['trades']:4d} PF={a['profit_factor']} E={a['expectancy_r']} DD={a['max_drawdown_r']} saved={v['result']['stopped_trades_saved']}/{v['result']['original_stopped']}")
    print("BEST", out["best_combination"])


def lockbox():
    tr, sha = load()
    rec = cfg_record(sha)
    h = chash(rec)
    d = json.load(open(os.path.join(RES, "g2_exit_design.json")))
    if d["config_hash"] != h:
        raise PermissionError("design result does not match the frozen config")
    if not d["best_rules"]:
        raise RuntimeError("no best combination in design")
    attempt = F.lockbox_guard("g2exit:" + h, h)
    ltr = [t for t in tr if t["period"] == "lockbox"]
    res = W.compare(ltr, d["best_rules"])
    a, b = res["after"], res["before"]
    better = (a["expectancy_r"] or 0) > (b["expectancy_r"] or 0) and (a["profit_factor"] or 0) > (b["profit_factor"] or 0)
    verdict = "INCONCLUSIVE" if a["trades"] < 50 else ("BETTER_THAN_BASELINE" if better else "NOT_BETTER")
    out = {"config_hash": h, "best_combination": d["best_combination"], "rules": d["best_rules"], "lockbox_trades_in_set": len(ltr), "result": res, "verdict": verdict,
           "equity_before": W.equity_curve(W.replay(ltr, {})), "equity_after": W.equity_curve(W.replay(ltr, d["best_rules"])), "attempt": attempt}
    F.lockbox_log("g2exit:" + h, h, attempt, {"verdict": verdict, "lockbox_trades": a["trades"], "best": d["best_combination"]})
    json.dump(out, open(os.path.join(RES, "g2_exit_lockbox.json"), "w"), indent=1)
    print(verdict, "before", b, "after", a, "saved", res["stopped_trades_saved"], "cut", res["winners_or_timeouts_cut"])


if __name__ == "__main__":
    {"freeze": freeze, "design": design, "lockbox": lockbox}[sys.argv[1]]()
