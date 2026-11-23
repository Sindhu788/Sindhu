"""SINDHU School monthly RE-EXAM (laptop only, research venv; never on Render). PAPER ONLY.

  D:/sindhu_venv_bt/Scripts/python.exe -m school.reexam [--from=2026-11-05] [--min-days=30] [--workers=2] [--cap-min=120]

What it does: runs the SAME frozen units (same concept config hash, same trade rule, same costs) on candles that came AFTER the lockbox window (default start
2026-11-05). That window was never used for design or the lockbox, so it is a fresh forward test and it does NOT touch docs/backtests/LOCKBOX_REGISTER.json.
  * refuses (exit 2) when fewer than --min-days of new data exist: nothing is invented;
  * refuses (exit 3) when the concept config no longer matches the frozen hash: a changed concept is a NEW unit and needs a fresh freeze first;
  * writes docs/school/reexam_<UTC date>_<unit>.json + reexam_summary_<date>.json (same verdict rules: >= 50 taken trades else INCONCLUSIVE, PF >= 1.2,
    expectancy > 0, better than the 95th percentile of 400 random entries). A re-exam NEVER grants a licence and never changes a status by itself:
    a concept that FAILS a re-exam is only flagged (SHADOW) in the report for the owner to review.
Schedule it (Windows Task Scheduler, monthly, laptop on): see docs/SCHOOL_REEXAM.md.
"""
import json
import os
import sys
from datetime import datetime, timezone

from school import exam as E

RUN2 = r"D:\sindhu_school_run\reexam"


def main(argv):
    args = {a.split("=")[0]: a.split("=")[1] for a in argv if "=" in a}
    frm = E.F.ms(args.get("--from", "2026-11-05"))
    min_days = float(args.get("--min-days", 30))
    # data end: newest 1h candle available in the local copy (BTC is always present)
    E.END_MS = int(datetime.now(timezone.utc).timestamp() * 1000) // E.DAY * E.DAY
    E.A_MS = frm
    data_end = int(E.F._raw_1m("BTCUSDT")["open_time"].max()) + 60_000       # end of the newest closed 1m candle in the local copy
    days = (min(E.END_MS, data_end) - frm) / E.DAY
    if days < min_days:
        print(f"NOT ENOUGH NEW DATA: {days:.1f} days after {args.get('--from', '2026-11-05')} (need {min_days:.0f}). Refresh the candle files first (data job), then run again.")
        return 2
    E.END_MS = min(E.END_MS, data_end)
    for u in E.units():
        rec = json.load(open(next(p for p in __import__("glob").glob(os.path.join(E.FROZEN, f"school_{u.replace('@', '_')}_*.json")))))
        if E.frozen_hash(u) != rec.get("unit_hash"):
            print(f"CONCEPT CHANGED for {u}: frozen hash mismatch. Freeze it as a new unit first.")
            return 3
    E.RUN, E.CACHE, E.ITEMS = RUN2, os.path.join(RUN2, "cache"), os.path.join(RUN2, "items")
    os.makedirs(RUN2, exist_ok=True)
    E.prep(int(args.get("--workers", 2)), float(args.get("--cap-min", 120)))
    partial = bool(json.load(open(os.path.join(RUN2, "prep_done.json"))).get("partial"))
    items = {tf: E.load_items(tf) for tf in E.TFS}
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out, summary = E.OUT, []
    os.makedirs(out, exist_ok=True)
    for u in E.units():
        concept, tf = u.split("@")
        res = E.stage_unit(u, items[tf], frm, E.END_MS, "reexam")
        res["licence"] = {}                                        # a re-exam never grants a licence
        rec = {"id": f"reexam_{day}_{u.replace('@', '_')}", "unit": u, "stage": "reexam", "attempt": 0, "partial": partial, "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
               "period": f"{datetime.fromtimestamp(frm / 1000, timezone.utc):%Y-%m-%d} .. {datetime.fromtimestamp((E.END_MS - 1) / 1000, timezone.utc):%Y-%m-%d} UTC", **res}
        json.dump(rec, open(os.path.join(out, f"reexam_{day}_{u.replace('@', '_')}.json"), "w"), indent=1)
        m = res["metrics"]
        print(f"{u:12s} reexam trades {m['trades']:5d} PF {m['profit_factor']} exp {m['expectancy_r']} -> {res['verdict']}", flush=True)
        summary.append({"unit": u, "verdict": res["verdict"], "why": res["why"], "trades": m["trades"], "flag": "SHADOW" if res["verdict"] == "FAIL" else ""})
    json.dump({"date": day, "days_of_new_data": round(days, 1), "partial": partial, "units": summary}, open(os.path.join(out, f"reexam_summary_{day}.json"), "w"), indent=1)
    return 0


if __name__ == "__main__":
    E.F.low_priority()
    sys.exit(main(sys.argv[1:]))
