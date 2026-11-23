"""GGM L5: overnight research runner for this PC (research machine). PAPER / RESEARCH ONLY - it never imports the paper engine, the
wallets or the tracker, so live paper trading cannot be touched.

Contract
  * A run is allowed only against a PRE-REGISTRATION (paper_trading/ggm_prereg.py). The runner reads the exported markdown
    (docs/preregistration/<id>.md, made by GET /api/v6/ggm/prereg/<id>.md or scripts/export_preregs.py), recomputes the SHA-256 of the rules
    text and refuses to run when it differs from the stamped hash or from --sha (the rules must not have changed after registration).
  * Data must end on or before CUTOFF_DAY (2026-11-04): the sealed fresh data starts 2026-11-05 and research must never see it.
    The runner also forces SINDHU_FRESH_UNSEAL=0 for its own process.
  * The job is a Python callable "package.module:function" taking the config dict and returning
        {"metrics": {...}, "verdict": "PASS|FAIL|INCONCLUSIVE|REPORT_ONLY", "data_window": {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"},
         "data_source": "..."}
  * Result -> research_experiments ledger (research/ledger.py, append-only) and, when the pre-registration row exists in the database this
    process uses, ggm_prereg.record_run (hash-checked). A log line goes to D:\\sindhu_research_data\\logs\\runner.log.
Usage
  python -m research.ggm.runner --prereg-md docs/preregistration/PR-....md --sha <64 hex> --job research.some.module:run [--config '{"x":1}']
  Overnight, low priority: scripts/pc/run_research.ps1 (start /low)."""
import argparse
import hashlib
import importlib
import json
import os
import re
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
CUTOFF_DAY = "2026-11-04"
LOG_DIR = os.environ.get("SINDHU_RESEARCH_LOGS", r"D:\sindhu_research_data\logs")
FIELDS = ("title", "hypothesis", "rules", "universe", "timeframe", "data_window", "costs", "pass_criteria")
_TAIL = "Paper / research only. A pass here never changes MAIN by itself: a 90-day paper forward test comes first."


class RunRefused(Exception):
    pass


def parse_prereg_md(text):
    """-> {id, sha256, fields...} from the markdown written by ggm_prereg.markdown()."""
    m = re.search(r"^# Pre-registration (\S+): (.*)$", text, re.M)
    if not m:
        raise RunRefused("not a pre-registration markdown file")
    out = {"id": m.group(1), "title": m.group(2).strip()}
    h = re.search(r"SHA-256 of the rules text: `([0-9a-f]{64})`", text)
    out["sha256"] = h.group(1) if h else None
    names = {k.replace("_", " ").capitalize(): k for k in FIELDS[1:]}
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    for head, body in zip(parts[1::2], parts[2::2]):
        k = names.get(head.strip())
        if k:
            out[k] = body.replace(_TAIL, "").strip()
    return out


def canonical(rec):
    return "\n".join(f"{k}: {str(rec.get(k) or '').strip()}" for k in FIELDS)


def verify(rec, sha):
    calc = hashlib.sha256(canonical(rec).encode("utf-8")).hexdigest()
    if not rec.get("sha256") or calc != rec["sha256"]:
        raise RunRefused("pre-registration text does not match its stamped SHA-256 (rules changed?)")
    if sha != calc:
        raise RunRefused("--sha does not match the pre-registration")
    return calc


def _log(line):
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(os.path.join(LOG_DIR, "runner.log"), "a", encoding="utf-8") as f:
            f.write(f"{datetime.now(timezone.utc).isoformat()} {line}\n")
    except Exception:
        pass


def _load_job(spec):
    if callable(spec):
        return spec
    mod, _, fn = str(spec).partition(":")
    if not mod or not fn:
        raise RunRefused("--job must be package.module:function")
    return getattr(importlib.import_module(mod), fn)


def run(prereg_md_text, sha, job, config=None, now=None):
    """Verify, run, record. Returns {ledger_id, verdict, metrics, prereg_logged}."""
    os.environ["SINDHU_FRESH_UNSEAL"] = "0"
    rec = parse_prereg_md(prereg_md_text)
    sha = verify(rec, sha)
    config = dict(config or {})
    if str(config.get("end") or "") > CUTOFF_DAY:
        raise RunRefused(f"config end {config.get('end')} is after the research cut-off {CUTOFF_DAY} (sealed fresh data)")
    res = _load_job(job)(config) or {}
    win = res.get("data_window") or {}
    if str(win.get("end") or "") > CUTOFF_DAY:
        raise RunRefused(f"the job used data up to {win.get('end')}, after the cut-off {CUTOFF_DAY}: result discarded")
    verdict = res.get("verdict") or "REPORT_ONLY"
    from research import ledger
    lid = ledger.record(kind="ggm_prereg_run", strategy_id=rec["id"], name=rec["title"][:120], config={"prereg_sha256": sha, **config},
                        data_window=win, data_source=res.get("data_source") or "unknown", cost_model={"rule": rec.get("costs")},
                        metrics=res.get("metrics") or {}, verdict=verdict, notes=f"pre-registration {rec['id']} sha {sha[:12]}", now=now)
    logged = False
    try:
        from paper_trading import ggm_prereg
        if ggm_prereg.get(rec["id"]):
            ggm_prereg.record_run(rec["id"], sha, f"{verdict}: ledger {lid}", now=now)
            logged = True
    except Exception:
        logged = False
    _log(f"run {rec['id']} sha {sha[:12]} verdict {verdict} ledger {lid} prereg_logged {logged}")
    return {"ledger_id": lid, "verdict": verdict, "metrics": res.get("metrics") or {}, "prereg_logged": logged}


def main(argv=None):
    ap = argparse.ArgumentParser(description="SINDHU overnight research runner (pre-registration locked, research only)")
    ap.add_argument("--prereg-md", required=True)
    ap.add_argument("--sha", required=True)
    ap.add_argument("--job", required=True)
    ap.add_argument("--config", default="{}")
    a = ap.parse_args(argv)
    try:
        text = open(a.prereg_md, encoding="utf-8").read()
        out = run(text, a.sha, a.job, json.loads(a.config))
    except RunRefused as e:
        _log(f"REFUSED {e}")
        print(f"REFUSED: {e}")
        return 2
    print(json.dumps(out, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
