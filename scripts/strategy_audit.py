"""GRAND2 S1: one table of every strategy (name, id, timeframe, validation class, status, backtest verdict, lockbox, hash).
Read-only: builds the same rows as /api/v4/results, writes docs/STRATEGY_AUDIT.json (+ prints a summary).
Run with SINDHU_DATA_DIR pointing at a scratch folder so no real database is touched."""
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def main():
    from data_engine import storage
    storage.init_db()
    from sindhu_web.api import results_v4
    d = results_v4.build()
    rows = []
    for r in d["strategies"]:
        bt = r.get("backtest") or {}
        lk = bt.get("lockbox") or {}
        m = (lk.get("metrics") or {})
        rows.append({"short": r["short"], "id": r["id"], "name": r["name"], "tf": r["entry_tf"], "class": r["vclass"], "status": r["status"],
                     "wallet_eligible": r["wallet_eligible"], "reasons": r["reasons"], "verdict": bt.get("verdict") or "NOT RUN",
                     "why": bt.get("why"), "hash": bt.get("config_hash"), "lockbox_trades": m.get("trades"), "lockbox_pf": m.get("profit_factor"),
                     "lockbox_attempts": r["lockbox_attempts"], "partial": bt.get("partial")})
    out = {"counts_verdict": Counter(x["verdict"] for x in rows), "counts_status": Counter(x["status"] for x in rows),
           "counts_class": Counter(x["class"] for x in rows), "rows": rows}
    p = os.path.join(ROOT, "docs", "STRATEGY_AUDIT.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1, default=dict)
    print(json.dumps({k: dict(v) for k, v in out.items() if k != "rows"}))
    for x in rows:
        if x["status"] == "active" or x["wallet_eligible"]:
            print("ACTIVE/ELIGIBLE:", x["short"], x["id"], x["name"], x["tf"], x["class"], x["verdict"])
    odd = [x for x in rows if x["status"] != "active" and not x["reasons"]]
    print("inactive without reason:", [x["short"] for x in odd])


if __name__ == "__main__":
    main()
