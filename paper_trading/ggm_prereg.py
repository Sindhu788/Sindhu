"""GGM R4: pre-registration of a research hypothesis BEFORE any data run (owner only). PAPER / research only.

A pre-registration is append-only: once saved it is never edited (a change = a new pre-registration that names the old one). Each record is
stamped with the deployed code commit and the SHA-256 of its own text, so a later run can prove the rules were fixed before the data was seen.
Runs (research/ggm/runner.py) must quote the pre-registration id and its sha256; they append to run_log, never change the rules.
Table ggm_preregistrations (RLS ON, no anon/authenticated grants: sql/ggm.sql, rollback sql/ggm_rollback.sql). Markdown export:
scripts/export_preregs.py -> docs/preregistration/<id>.md"""
import hashlib
import json
import os
import re
import uuid
from datetime import datetime, timezone

STANDARD_BAR = ("PASS only if ALL hold on the out-of-sample window after costs (0.10 % fee + 0.05 % slippage per side, or more): "
                "1) net return > 0 and Sharpe > BTC buy-and-hold Sharpe; 2) DSR >= 0.95 with every config ever tried counted as a trial; "
                "3) PBO < 0.5; 4) >= 60 % of walk-forward folds positive; 5) >= 100 trades (or >= 30 rebalances for allocation strategies); "
                "6) max drawdown no worse than BTC. Then a 90-day paper forward test before any MAIN eligibility.")
DEFAULTS = {"universe": "BTC/USDT, ETH/USDT (spot majors; name every coin)", "timeframe": "4h / 1d", "costs": "0.10 % fee + 0.05 % slippage per side (floor); 2x costs as a stress test",
            "data_window": "design: until 2024-12-31; out-of-sample (lockbox): 2025-01-01 .. latest closed candle before the sealed fresh data",
            "pass_criteria": STANDARD_BAR}
FIELDS = ("title", "hypothesis", "rules", "universe", "timeframe", "data_window", "costs", "pass_criteria")
LIMITS = {"title": (5, 120), "hypothesis": (20, 4000), "rules": (20, 8000), "universe": (2, 1000), "timeframe": (2, 100), "data_window": (5, 1000),
          "costs": (5, 1000), "pass_criteria": (20, 4000)}
_DDL = ("CREATE TABLE IF NOT EXISTS ggm_preregistrations (id TEXT PRIMARY KEY, title TEXT, hypothesis TEXT, rules TEXT, universe TEXT, timeframe TEXT, "
        "data_window TEXT, costs TEXT, pass_criteria TEXT, created_at TEXT, created_by TEXT, code_commit TEXT, content_sha256 TEXT, status TEXT, "
        "supersedes TEXT, run_log TEXT)")
_ready = [None]


def _G():
    from paper_trading import grand_risk
    return grand_risk


def ensure():
    G = _G()
    ident = G._ident()
    if _ready[0] == ident:
        return
    with G._conn() as c:
        c.execute(_DDL)
    _ready[0] = ident


def _rows(sql, params=()):
    ensure()
    return _G()._rows(sql, params)


def _exec(sql, params=()):
    ensure()
    with _G()._conn() as c:
        c.execute(sql, params)


def code_commit():
    for k in ("RENDER_GIT_COMMIT", "SINDHU_BUILD_COMMIT", "GIT_COMMIT"):
        v = (os.environ.get(k) or "").strip()
        if re.fullmatch(r"[0-9a-f]{7,40}", v):
            return v
    try:
        import subprocess
        v = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=5,
                           cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).stdout.strip()
        return v if re.fullmatch(r"[0-9a-f]{40}", v) else "unknown"
    except Exception:
        return "unknown"


def canonical(rec):
    return "\n".join(f"{k}: {str(rec.get(k) or '').strip()}" for k in FIELDS)


def validate(body):
    b = body if isinstance(body, dict) else {}
    rec = {}
    for k in FIELDS:
        v = str(b.get(k) if b.get(k) not in (None, "") else DEFAULTS.get(k, "")).strip()
        lo, hi = LIMITS[k]
        if not (lo <= len(v) <= hi):
            raise ValueError(f"{k}: {lo}-{hi} characters")
        rec[k] = v
    if "sealed" in rec["data_window"].lower() and "before" not in rec["data_window"].lower():
        raise ValueError("data_window: the sealed fresh data cannot be used by research")
    return rec


def create(body, actor="owner", supersedes=None):
    rec = validate(body)
    if supersedes and not get(supersedes):
        raise KeyError(supersedes)
    pid = "PR-" + datetime.now(timezone.utc).strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:6]
    sha = hashlib.sha256(canonical(rec).encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    _exec("INSERT INTO ggm_preregistrations (id, title, hypothesis, rules, universe, timeframe, data_window, costs, pass_criteria, created_at, created_by, "
          "code_commit, content_sha256, status, supersedes, run_log) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
          (pid, rec["title"], rec["hypothesis"], rec["rules"], rec["universe"], rec["timeframe"], rec["data_window"], rec["costs"], rec["pass_criteria"],
           now, str(actor)[:60], code_commit(), sha, "registered", supersedes, "[]"))
    try:
        from data_engine import storage
        storage.record_config_change(f"prereg:{pid}", "", sha, "neutral", True, str(actor)[:60], "pre-registration created (immutable)", now)
    except Exception:
        pass
    return get(pid)


def get(pid):
    r = _rows("SELECT * FROM ggm_preregistrations WHERE id = ?", (str(pid),))
    if not r:
        return None
    r = dict(r[0])
    try:
        r["run_log"] = json.loads(r.get("run_log") or "[]")
    except Exception:
        r["run_log"] = []
    r["verified"] = hashlib.sha256(canonical(r).encode("utf-8")).hexdigest() == r["content_sha256"]
    return r


def list_all():
    out = []
    for r in _rows("SELECT id FROM ggm_preregistrations ORDER BY created_at DESC"):
        g = get(r["id"])
        if g:
            out.append(g)
    return out


def record_run(pid, sha256, summary, now=None):
    """Append a run to the log. Refused when the sha256 does not match (the rules would have changed)."""
    r = get(pid)
    if not r:
        raise KeyError(pid)
    if sha256 != r["content_sha256"] or not r["verified"]:
        raise PermissionError("pre-registration hash mismatch: rules changed or wrong id")
    log = r["run_log"] + [{"at": (now or datetime.now(timezone.utc)).isoformat(), "summary": str(summary)[:2000], "code_commit": code_commit()}]
    _exec("UPDATE ggm_preregistrations SET run_log = ?, status = ? WHERE id = ?", (json.dumps(log), "run", pid))
    return get(pid)


def markdown(r):
    L = [f"# Pre-registration {r['id']}: {r['title']}", "",
         f"- created (UTC): {r['created_at']} by {r['created_by']}", f"- code commit at registration: `{r['code_commit']}`",
         f"- SHA-256 of the rules text: `{r['content_sha256']}` ({'verified' if r.get('verified') else 'MISMATCH'})",
         f"- status: {r['status']}" + (f" (supersedes {r['supersedes']})" if r.get("supersedes") else ""), ""]
    for k in FIELDS[1:]:
        L += [f"## {k.replace('_', ' ').capitalize()}", "", str(r.get(k) or ""), ""]
    if r.get("run_log"):
        L += ["## Runs", ""] + [f"- {x['at']} (commit {x.get('code_commit')}): {x['summary']}" for x in r["run_log"]]
    L += ["", "Paper / research only. A pass here never changes MAIN by itself: a 90-day paper forward test comes first."]
    return "\n".join(L) + "\n"
