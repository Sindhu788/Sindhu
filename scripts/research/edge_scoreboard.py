"""Monthly one-page Edge scoreboard. Read-only on docs/research/*.json; writes docs/research/scoreboards/EDGE_SCOREBOARD_<YYYY-MM>.md.

    python scripts/research/edge_scoreboard.py [--month 2026-12] [--today 2026-12-01] [--out DIR]

Inputs: every docs/research/*_VERDICTS.json (NX and P9 format), TRIAL_COUNTER.json, NEXT_IDEAS.md. No database, no network, no secrets."""
import argparse
import datetime as dt
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, "docs", "research")
FORWARD_END = dt.date(2027, 2, 15)


def load_verdicts(docs=DOCS):
    studies = {}
    for f in sorted(glob.glob(os.path.join(docs, "*_VERDICTS.json"))):
        name = os.path.basename(f).replace("_VERDICTS.json", "")
        d = json.load(open(f, encoding="utf-8"))
        rows = {}
        for k, v in d.items():
            label = v.get("label") or ("PASS-ALL-10" if v.get("all_pass") else "FAIL")
            rows[k] = {"label": label, "passed": v.get("passed", 0)}
        studies[name] = rows
    return studies


def next_idea(docs=DOCS, month=None):
    p = os.path.join(docs, "NEXT_IDEAS.md")
    if not os.path.exists(p):
        return "no NEXT_IDEAS.md yet"
    rows = [l for l in open(p, encoding="utf-8").read().splitlines() if re.match(r"\|\s*20\d\d-\d\d\s*\|", l)]
    pick = [r for r in rows if month and r.strip().startswith(f"| {month}")] or [r for r in rows if r.rstrip().endswith("proposed |")][:1]
    if not pick:
        return "no open idea: add one to NEXT_IDEAS.md"
    c = [x.strip() for x in pick[0].strip("|").split("|")]
    return f"**{c[0]}**: {c[1]} (why: {c[2]}; data: {c[3]}; status: {c[-1]})"


def build(month, today, docs=DOCS):
    studies = load_verdicts(docs)
    counter = json.load(open(os.path.join(docs, "TRIAL_COUNTER.json"), encoding="utf-8"))
    tested = sum(1 for r in studies.values() for v in r.values() if v["label"] != "BLOCKED")
    passed = sum(1 for r in studies.values() for v in r.values() if v["label"] == "PASS-ALL-10")
    best = max(((v["passed"], f"{s}:{k}") for s, r in studies.items() for k, v in r.items() if v["label"] != "BLOCKED"), default=(0, "none"))
    lines = []
    for s, r in studies.items():
        cnt = {}
        for v in r.values():
            cnt[v["label"]] = cnt.get(v["label"], 0) + 1
        lines.append(f"- **{s}**: " + ", ".join(f"{n} {k}" for k, n in sorted(cnt.items())) + ". " + "; ".join(f"{k} {v['passed']}/10" for k, v in r.items() if v["label"] != "BLOCKED"))
    headline = ("No strategy has passed all 10 checks, so MAIN_WALLET stays idle." if passed == 0 else
                f"{passed} candidate(s) passed all 10 checks: they are only CANDIDATES for a 90-day paper forward test and an owner decision.")
    left = (FORWARD_END - today).days
    vals = {"month": month, "headline": headline, "trials": counter["total"], "studies": ", ".join(studies) or "none", "tested": tested, "passed": passed,
            "closest": f"{best[1]} ({best[0]}/10)", "main_state": "idle by design (see Home 'why idle' card)" if passed == 0 else "unchanged (an owner decision is needed)",
            "days_left": max(left, 0), "verdict_lines": "\n".join(lines) or "- none", "next_idea": next_idea(docs, month), "generated": today.isoformat()}
    t = open(os.path.join(docs, "EDGE_SCOREBOARD_TEMPLATE.md"), encoding="utf-8").read()
    for k, v in vals.items():
        t = t.replace("{{" + k + "}}", str(v))
    return t


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", default=dt.date.today().isoformat())
    ap.add_argument("--month", default=None)
    ap.add_argument("--out", default=os.path.join(DOCS, "scoreboards"))
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today)
    month = a.month or today.strftime("%Y-%m")
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"EDGE_SCOREBOARD_{month}.md")
    open(path, "w", encoding="utf-8").write(build(month, today))
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
