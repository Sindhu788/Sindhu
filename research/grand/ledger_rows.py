"""Grand plan R1: turn the stored R6 / R8-R10 result files into experiments-ledger rows (one per run) and write them
(a) into the local DB through research.ledger.record, or (b) as an idempotent SQL file for the production ledger.
Usage: python -m research.grand.ledger_rows sql OUT.sql"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from research import execution as X, ledger as L  # noqa: E402

RES = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "docs", "backtests", "results")


def rows():
    out = []
    integ = json.load(open(os.path.join(RES, "grand_integrity.json"), encoding="utf-8"))
    for r in integ["strategies"]:
        out.append(dict(kind="integrity_r6", strategy_id=r["strategy_id"], name=r["name"], config={"g1_config_hash": r["config_hash"], "tf": r["tf"]},
                        data_window=integ["window"], data_source="g1 stored trades (D:/sindhu_g1_run/trades), Binance spot 1m",
                        cost_model=integ["cost_model"], seed=0, verdict="REPORT_ONLY", survivorship_risk=True,
                        metrics={k: r[k] for k in ("trades", "sharpe_r4", "maxdd_r4", "dsr", "psr0", "wf_share_positive", "gross_total",
                                                   "net_total_engine", "net_total_r4", "fee_drag_share", "overfit_suspect")},
                        notes=f"official verdict unchanged: {r['verdict']}; trials {integ['n_trials']}; library PBO {integ['library_pbo']['pbo']}"))
    ev = json.load(open(os.path.join(RES, "grand_s43_s44.json"), encoding="utf-8"))
    for sid, v in ev["results"].items():
        m = v["metrics"]
        out.append(dict(kind="prereg_eval", strategy_id=sid, name="S43 relative-strength rotation" if sid == "GP-S43" else "S44 dip-in-uptrend",
                        config=v["config"], data_window=ev["window"], data_source="Binance public archive spot 1d (D:/sindhu_p12_data)",
                        cost_model=ev["cost_model"], seed=0, verdict=v["verdict"], survivorship_risk=v["survivorship_risk"],
                        metrics={"trades": m["trades"], "cagr": m.get("cagr"), "sharpe": m.get("sharpe"), "maxdd": m.get("maxdd"),
                                 "gross_total": m.get("gross_total"), "net_total": m.get("total"), "cost_drag": m.get("cost_drag"),
                                 "dsr_amended": v["dsr_amended"]["dsr"], "dsr_original": v["dsr_original"]["dsr"], "pbo": v["pbo"]["pbo"],
                                 "criteria": {str(c["id"]): c["pass"] for c in v["criteria"]}, "btc_sharpe": v["btc"].get("sharpe"),
                                 "btc_maxdd": v["btc"].get("maxdd")},
                        notes=f"pre-registered {ev['prereg']} @ {ev['prereg_commit']}; one run", commit=ev["code_commit"]))
        for n in v["neighbourhood"]:
            out.append(dict(kind="prereg_neighbourhood", strategy_id=sid, name=f"{sid} neighbour {n['config']}", config={**v["config"], **n["config"]},
                            data_window=ev["window"], data_source="Binance public archive spot 1d", cost_model=ev["cost_model"], seed=0,
                            verdict="REPORT_ONLY", survivorship_risk=v["survivorship_risk"],
                            metrics={k: n[k] for k in ("total", "sharpe", "maxdd", "trades")}, notes="robustness neighbourhood", commit=ev["code_commit"]))
    return out


def _compact_cost(cm):
    """the full model is in research/execution.py describe(); the ledger keeps the reference + the floor (keeps rows small)"""
    return {"model": "research.execution (R4)", "floor_per_side": cm.get("floor_per_side"), "rule": cm.get("rule")}


def _q(s):
    return "'" + str(s).replace("'", "''") + "'"


def _rid(it):
    import hashlib
    return "EXP-" + hashlib.sha256(f"{it['kind']}|{it['strategy_id']}|{json.dumps(it['config'], sort_keys=True)}".encode()).hexdigest()[:12]


def _vals(it, commit):
    return [_rid(it), "2026-11-20T00:30:00+00:00", it["kind"], it["strategy_id"], it["name"], it.get("commit") or commit, L.config_hash(it["config"]),
                json.dumps(it["config"], sort_keys=True), json.dumps(it["data_window"]), it["data_source"], json.dumps(_compact_cost(it["cost_model"]), sort_keys=True),
                it["seed"], json.dumps(it["metrics"], sort_keys=True, default=float), it["verdict"], 1 if it["survivorship_risk"] else 0, it["notes"]]


def import_results(commit="results-files"):
    """Idempotent: insert every stored result row whose deterministic id is not in the ledger yet. Returns rows added."""
    L.ensure()
    added = 0
    items = rows()
    with L._conn() as c:
        have = {r[0] for r in c.execute("SELECT id FROM research_experiments").fetchall()}
        for it in items:
            v = _vals(it, commit)
            if v[0] in have:
                continue
            c.execute("INSERT INTO research_experiments (id, created_at, kind, strategy_id, name, code_commit, config_hash, config, data_window, "
                      "data_source, cost_model, seed, metrics, verdict, survivorship_risk, notes) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", tuple(v))
            added += 1
    return added


def to_sql(items, commit):
    lines = []
    for it in items:
        vals = _vals(it, commit)
        lines.append("(" + ", ".join(str(v) if isinstance(v, int) else _q(v) for v in vals) + ")")
    return ("INSERT INTO research_experiments (id, created_at, kind, strategy_id, name, code_commit, config_hash, config, data_window, data_source, "
            "cost_model, seed, metrics, verdict, survivorship_risk, notes) VALUES\n" + ",\n".join(lines) + "\nON CONFLICT (id) DO NOTHING;\n")


if __name__ == "__main__":
    if sys.argv[1] == "sql":
        open(sys.argv[2], "w", encoding="utf-8").write(to_sql(rows(), L.code_commit()))
        print(len(rows()), "rows")
    _ = X
