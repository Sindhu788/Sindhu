"""SINDHU School tables (additive: CREATE TABLE IF NOT EXISTS only). Rollback = DROP TABLE for each name in TABLES (nothing else is touched).

school_concepts      one row per exam unit (concept@tf): status, class, config hashes, latest verdicts
school_exams         one row per (unit, stage, attempt): metrics, verdict, why, licence, payload (full result JSON)
school_exam_items    a capped sample of the answers (Long / Short / Wait) of each exam for the Exams page
school_licences      (unit, condition) granted by a LOCKBOX pass
school_attempts      every lockbox opening (also in docs/backtests/LOCKBOX_REGISTER.json)
school_teacher_marks owner Right / Wrong marks
school_mistakes      mistake-tag summaries per unit and week
school_practice      concepts attached to SHADOW practice or to a LAB wallet (owner approved)
"""
import glob
import json
import os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "docs", "school")
TABLES = ("school_concepts", "school_exams", "school_exam_items", "school_licences", "school_attempts", "school_teacher_marks", "school_mistakes", "school_practice")
_DDL = [
    """CREATE TABLE IF NOT EXISTS school_concepts (unit TEXT PRIMARY KEY, concept TEXT, tf TEXT, class_no INTEGER, status TEXT, unit_hash TEXT, concept_hash TEXT,
        design_verdict TEXT, lockbox_verdict TEXT, why TEXT, updated_at TEXT)""",
    """CREATE TABLE IF NOT EXISTS school_exams (id TEXT PRIMARY KEY, unit TEXT, stage TEXT, attempt INTEGER, unit_hash TEXT, period TEXT, trades INTEGER, win_pct REAL,
        profit_factor REAL, expectancy_r REAL, max_drawdown_r REAL, random_percentile REAL, verdict TEXT, why TEXT, partial INTEGER, licence TEXT, payload TEXT, created_at TEXT)""",
    """CREATE TABLE IF NOT EXISTS school_exam_items (exam_id TEXT, n INTEGER, coin TEXT, decided_at TEXT, side TEXT, answer TEXT, correct INTEGER, r REAL, condition TEXT, why TEXT,
        PRIMARY KEY (exam_id, n))""",
    """CREATE TABLE IF NOT EXISTS school_licences (unit TEXT, condition TEXT, granted_at TEXT, exam_id TEXT, trades INTEGER, profit_factor REAL, PRIMARY KEY (unit, condition))""",
    """CREATE TABLE IF NOT EXISTS school_attempts (unit TEXT, unit_hash TEXT, stage TEXT, attempt INTEGER, opened_at TEXT, verdict TEXT, PRIMARY KEY (unit, unit_hash, stage))""",
    """CREATE TABLE IF NOT EXISTS school_teacher_marks (id TEXT PRIMARY KEY, concept TEXT, coin TEXT, tf TEXT, ann_id TEXT, window_end TEXT, mark TEXT, note TEXT, created_at TEXT)""",
    """CREATE TABLE IF NOT EXISTS school_mistakes (unit TEXT, week TEXT, payload TEXT, created_at TEXT, PRIMARY KEY (unit, week))""",
    """CREATE TABLE IF NOT EXISTS school_practice (unit TEXT PRIMARY KEY, mode TEXT, wallet_id TEXT, approved_by TEXT, approved_at TEXT, note TEXT)""",
]


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def ensure():
    from data_engine import storage
    with storage.get_conn() as conn:
        for d in _DDL:
            conn.execute(d)


def rows(sql, params=()):
    from data_engine import storage
    with storage.get_conn() as conn:
        cur = conn.execute(sql, params)
        data = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
    return [dict(zip(cols, r)) for r in data]


def run(sql, params=()):
    from data_engine import storage
    with storage.get_conn() as conn:
        conn.execute(sql, params)


def drop_all():
    from data_engine import storage
    with storage.get_conn() as conn:
        for t in TABLES:
            conn.execute(f"DROP TABLE IF EXISTS {t}")


STATUS_ORDER = ["LEARNING", "EXAM_PASSED", "PRACTICE", "JOB", "FAILED", "SHADOW"]


def import_exams(directory=RES):
    """Load docs/school/exam_*.json (idempotent: same id -> replaced). One connection and one transaction for all files (fast). Returns number of exams written."""
    from data_engine import storage
    ensure()
    n = 0
    with storage.get_conn() as conn:
        for p in sorted(glob.glob(os.path.join(directory, "exam_*.json"))):
            try:
                r = json.load(open(p, encoding="utf-8"))
            except Exception:
                continue
            if not r.get("id") or not r.get("unit"):
                continue
            m = r.get("metrics") or {}
            conn.execute("DELETE FROM school_exams WHERE id = ?", (r["id"],))
            conn.execute("DELETE FROM school_exam_items WHERE exam_id = ?", (r["id"],))
            conn.execute("INSERT INTO school_exams (id, unit, stage, attempt, unit_hash, period, trades, win_pct, profit_factor, expectancy_r, max_drawdown_r, random_percentile, verdict, why, partial, licence, payload, created_at) "
                         "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                         (r["id"], r["unit"], r["stage"], r.get("attempt", 1), r.get("unit_hash"), r.get("period"), m.get("trades"), m.get("win_pct"), m.get("profit_factor"), m.get("expectancy_r"),
                          m.get("max_drawdown_r"), (r.get("random") or {}).get("percentile"), r.get("verdict"), r.get("why"), 1 if r.get("partial") else 0, json.dumps(r.get("licence") or {}),
                          json.dumps(r, separators=(",", ":")), r.get("created_at") or now()))
            for i, it in enumerate(r.get("items") or []):
                conn.execute("INSERT INTO school_exam_items (exam_id, n, coin, decided_at, side, answer, correct, r, condition, why) VALUES (?,?,?,?,?,?,?,?,?,?)",
                             (r["id"], i, it.get("coin"), it.get("t"), it.get("side"), it.get("answer"), 1 if it.get("correct") else 0, it.get("r"), it.get("cond"), it.get("why")))
            if r["stage"] == "lockbox":
                conn.execute("DELETE FROM school_attempts WHERE unit = ? AND unit_hash = ? AND stage = 'lockbox'", (r["unit"], r.get("unit_hash")))
                conn.execute("INSERT INTO school_attempts (unit, unit_hash, stage, attempt, opened_at, verdict) VALUES (?,?,?,?,?,?)",
                             (r["unit"], r.get("unit_hash"), "lockbox", r.get("attempt", 1), r.get("opened_at"), r.get("verdict")))
                for cond, lic in (r.get("licence") or {}).items():
                    conn.execute("DELETE FROM school_licences WHERE unit = ? AND condition = ?", (r["unit"], cond))
                    conn.execute("INSERT INTO school_licences (unit, condition, granted_at, exam_id, trades, profit_factor) VALUES (?,?,?,?,?,?)",
                                 (r["unit"], cond, r.get("opened_at"), r["id"], lic.get("trades"), lic.get("profit_factor")))
            n += 1
    refresh_concepts()
    return n


def refresh_concepts():
    """Derive one status row per unit from the exams (never invents: no exam = LEARNING)."""
    ensure()
    exams = rows("SELECT unit, stage, verdict, why, unit_hash, created_at FROM school_exams ORDER BY created_at")
    last = {}
    for e in exams:
        d = last.setdefault(e["unit"], {})
        d[e["stage"]] = e
    prac = {p["unit"]: p for p in rows("SELECT * FROM school_practice")}
    for unit, d in last.items():
        concept, tf = unit.split("@")
        lb, dg = d.get("lockbox"), d.get("design")
        verdict = lb["verdict"] if lb else None
        status = "LEARNING"
        if verdict == "PASS":
            status = "EXAM_PASSED"
        elif verdict == "FAIL":
            status = "FAILED"
        if verdict == "PASS" and unit in prac:
            status = "JOB" if prac[unit]["mode"] == "lab" else "PRACTICE"
        from school import concepts as K
        run("DELETE FROM school_concepts WHERE unit = ?", (unit,))
        run("INSERT INTO school_concepts (unit, concept, tf, class_no, status, unit_hash, concept_hash, design_verdict, lockbox_verdict, why, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (unit, concept, tf, (K.CLASS_ORDER.index(concept) + 1) if concept in K.CLASS_ORDER else 7, status, (lb or dg or {}).get("unit_hash"), None, dg["verdict"] if dg else None, verdict, (lb or dg or {}).get("why"), now()))
