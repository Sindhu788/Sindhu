"""Grand plan R1: experiments ledger. Every research backtest run stores what is needed to reproduce it: code commit, config hash +
config, data window + source, cost model, random seed, metrics and verdict. Append-only (no update / delete API). Research only.

Table research_experiments (RLS on, no anon / authenticated rights). Migration sql/grand_research_p1.sql, rollback
sql/grand_research_p1_rollback.sql."""
import hashlib
import json
import os
import subprocess
import uuid
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = "research_experiments"
_DDL = [
    "CREATE TABLE IF NOT EXISTS research_experiments (id TEXT PRIMARY KEY, created_at TEXT, kind TEXT, strategy_id TEXT, name TEXT, "
    "code_commit TEXT, config_hash TEXT, config TEXT, data_window TEXT, data_source TEXT, cost_model TEXT, seed INTEGER, metrics TEXT, "
    "verdict TEXT, survivorship_risk INTEGER, notes TEXT)",
]
_ready = [None]
VERDICTS = {"PASS", "FAIL", "INCONCLUSIVE", "REPORT_ONLY", None}


def _conn():
    from data_engine import storage
    return storage.get_conn()


def _ident():
    try:
        from data_engine import db_backend, storage
        return "pg" if db_backend.IS_POSTGRES else str(storage.DB_PATH)
    except Exception:
        return "?"


def ensure():
    if _ready[0] == _ident():
        return
    from data_engine import db_backend
    with _conn() as c:
        for q in _DDL:
            c.execute(q)
        if db_backend.IS_POSTGRES:
            c.execute(f"ALTER TABLE {TABLE} ENABLE ROW LEVEL SECURITY")
            c.execute(f"REVOKE ALL ON {TABLE} FROM anon, authenticated")
    _ready[0] = _ident()


def code_commit():
    c = os.environ.get("RENDER_GIT_COMMIT") or os.environ.get("GITHUB_SHA")
    if c:
        return c[:12]
    try:
        return subprocess.run(["git", "-C", ROOT, "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def config_hash(cfg):
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, default=str).encode()).hexdigest()[:16]


def record(*, kind, strategy_id, name, config, data_window, data_source, cost_model, metrics, seed=0, verdict=None,
           survivorship_risk=False, notes="", commit=None, now=None):
    """Append one experiment row. Returns the row id."""
    if verdict not in VERDICTS:
        raise ValueError("bad verdict")
    ensure()
    rid = "EXP-" + uuid.uuid4().hex[:12]
    row = (rid, (now or datetime.now(timezone.utc)).isoformat(), str(kind), str(strategy_id), str(name), commit or code_commit(),
           config_hash(config), json.dumps(config, sort_keys=True, default=str), json.dumps(data_window, default=str), str(data_source),
           json.dumps(cost_model, sort_keys=True, default=str), int(seed), json.dumps(metrics, sort_keys=True, default=_num),
           verdict, 1 if survivorship_risk else 0, str(notes)[:2000])
    with _conn() as c:
        c.execute("INSERT INTO research_experiments (id, created_at, kind, strategy_id, name, code_commit, config_hash, config, data_window, "
                  "data_source, cost_model, seed, metrics, verdict, survivorship_risk, notes) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", row)
    return rid


def _num(x):
    try:
        return float(x)
    except Exception:
        return str(x)


def _row(r):
    keys = ["id", "created_at", "kind", "strategy_id", "name", "code_commit", "config_hash", "config", "data_window", "data_source",
            "cost_model", "seed", "metrics", "verdict", "survivorship_risk", "notes"]
    d = dict(zip(keys, r))
    for k in ("config", "data_window", "cost_model", "metrics"):
        try:
            d[k] = json.loads(d[k]) if d[k] else None
        except Exception:
            pass
    d["survivorship_risk"] = bool(d["survivorship_risk"])
    return d


def list_experiments(kind=None, strategy_id=None, page=1, page_size=50, with_config=False):
    ensure()
    where, args = [], []
    if kind:
        where.append("kind = ?")
        args.append(kind)
    if strategy_id:
        where.append("strategy_id = ?")
        args.append(strategy_id)
    w = (" WHERE " + " AND ".join(where)) if where else ""
    page = max(1, int(page))
    with _conn() as c:
        total = c.execute(f"SELECT COUNT(*) FROM research_experiments{w}", tuple(args)).fetchone()[0]
        rows = c.execute(f"SELECT id, created_at, kind, strategy_id, name, code_commit, config_hash, config, data_window, data_source, cost_model, "
                         f"seed, metrics, verdict, survivorship_risk, notes FROM research_experiments{w} ORDER BY created_at DESC, id DESC "
                         f"LIMIT ? OFFSET ?", tuple(args) + (page_size, (page - 1) * page_size)).fetchall()
    items = [_row(r) for r in rows]
    if not with_config:
        for it in items:
            it.pop("config", None)
    return {"items": items, "page": page, "page_size": page_size, "total": int(total), "has_more": page * page_size < total}


def get(exp_id):
    ensure()
    with _conn() as c:
        r = c.execute("SELECT id, created_at, kind, strategy_id, name, code_commit, config_hash, config, data_window, data_source, cost_model, "
                      "seed, metrics, verdict, survivorship_risk, notes FROM research_experiments WHERE id = ?", (str(exp_id),)).fetchone()
    if not r:
        raise KeyError(exp_id)
    return _row(r)
