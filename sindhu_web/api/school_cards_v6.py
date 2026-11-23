"""SINDHU School: exams, report cards, teacher marks, mistakes, practice / job. Owner only (guests: 403). PAPER ONLY, MAIN_WALLET is never touched.

GET  /api/school/overview            class ladder (counts per status), units, today's lesson, next exam
GET  /api/school/exams[?unit=]       list of exams; GET /api/school/exams/{id} full result (+ sample of Long/Short/Wait answers)
GET  /api/school/cards               report card per exam unit
GET  /api/school/teacher/task        one teacher task (batch seed + i); POST /api/school/teacher/mark; GET /api/school/teacher/summary
GET  /api/school/mistakes            mistake tags and suggested rules (suggestions only, never applied automatically)
POST /api/school/practice            {unit, mode: shadow|lab, wallet_id?, confirm: true}  owner approval; needs a lockbox PASS
GET  /api/school/practice
"""
import glob
import hashlib
import json
import os
import random
import time
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request

from sindhu_web.api.school_v6 import owner_only

router = APIRouter()
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, "docs", "school")
_sig = {"v": None}
STATUS_HELP = {"LEARNING": "abhi seekh raha (exam baaki ya INCONCLUSIVE)", "EXAM_PASSED": "exam pass (lockbox)", "PRACTICE": "SHADOW practice: signal record, trade nahi",
               "JOB": "LAB wallet par (owner ki manzoori se)", "FAILED": "exam fail", "SHADOW": "monthly re-exam ke baad shadow"}


def _body(request):
    return request.json()


def sync():
    """Import docs/school/exam_*.json into the school tables when the files changed (idempotent)."""
    from school import store
    files = sorted(glob.glob(os.path.join(DOCS, "exam_*.json")))
    sig = tuple((os.path.basename(f), os.path.getmtime(f)) for f in files)
    store.ensure()
    if sig != _sig["v"]:
        try:
            store.import_exams(DOCS)
            _sig["v"] = sig
        except Exception:
            pass


def _json(s, d=None):
    try:
        return json.loads(s)
    except Exception:
        return d


def _mistakes():
    out = {}
    for p in glob.glob(os.path.join(DOCS, "mistakes_*.json")):
        try:
            r = json.load(open(p, encoding="utf-8"))
            out[r["unit"]] = r
        except Exception:
            continue
    return out


def _teacher_agreement():
    from school import store
    rows = store.rows("SELECT concept, mark, COUNT(*) AS n FROM school_teacher_marks GROUP BY concept, mark")
    d = {}
    for r in rows:
        x = d.setdefault(r["concept"], {"right": 0, "wrong": 0})
        x[r["mark"]] = r["n"]
    out = {}
    for c, x in d.items():
        n = x["right"] + x["wrong"]
        out[c] = {"right": x["right"], "wrong": x["wrong"], "n": n, "agreement_pct": round(100 * x["right"] / n, 1) if n else None,
                  "flag": bool(n >= 5 and x["right"] / n < 0.6)}
    return out


def _cards():
    from school import store
    from school import concepts as K
    sync()
    store.refresh_concepts()
    ex = store.rows("SELECT id, unit, stage, attempt, verdict, why, partial, payload, created_at FROM school_exams ORDER BY created_at")
    by = {}
    for e in ex:
        by.setdefault(e["unit"], {})[e["stage"]] = e
    teach, mist = _teacher_agreement(), _mistakes()
    st = {r["unit"]: r for r in store.rows("SELECT * FROM school_concepts")}
    lic = {}
    for r in store.rows("SELECT unit, condition, trades, profit_factor FROM school_licences"):
        lic.setdefault(r["unit"], {})[r["condition"]] = {"trades": r["trades"], "profit_factor": r["profit_factor"]}
    prac = {r["unit"]: r for r in store.rows("SELECT * FROM school_practice")}
    cards = []
    from school import units as exam_units
    for u in exam_units.UNITS:
        concept, tf = u.split("@")
        d = by.get(u, {})
        lb, dg = d.get("lockbox"), d.get("design")
        pl = _json(lb["payload"], {}) if lb else {}
        pd_ = _json(dg["payload"], {}) if dg else {}
        cards.append({"unit": u, "concept": concept, "tf": tf, "class_no": (K.CLASS_ORDER.index(concept) + 1) if concept in K.CLASS_ORDER else 7,
                      "status": (st.get(u) or {}).get("status", "LEARNING"), "status_help": STATUS_HELP.get((st.get(u) or {}).get("status", "LEARNING")),
                      "design": {"verdict": dg["verdict"] if dg else None, "metrics": pd_.get("metrics"), "random": pd_.get("random"), "why": dg["why"] if dg else None} if dg else None,
                      "lockbox": {"verdict": lb["verdict"], "why": lb["why"], "metrics": pl.get("metrics"), "random": pl.get("random"), "conditions": pl.get("conditions"), "waits": pl.get("waits"),
                                  "answers": pl.get("answers"), "benchmarks": pl.get("benchmarks"), "opened_at": pl.get("opened_at"), "attempt": lb["attempt"], "partial": bool(lb["partial"]), "unit_hash": pl.get("unit_hash")} if lb else None,
                      "licence": lic.get(u, {}), "teacher": teach.get(concept), "mistakes": (mist.get(u) or {}).get("top3"), "practice": ({k: prac[u][k] for k in ("mode", "wallet_id", "approved_at")} if u in prac else None),
                      "lab_only": concept == "combo"})
    return cards


@router.get("/api/school/overview")
def overview(request: Request):
    owner_only(request)
    from school import concepts as K, explain
    cards = _cards()
    counts = {}
    for c in cards:
        counts[c["status"]] = counts.get(c["status"], 0) + 1
    day = int(time.time() // 86400)
    key = K.CLASS_ORDER[day % len(K.CLASS_ORDER)]
    ev = [c for c in cards if c["lockbox"]]
    return {"ladder": [{"status": s, "count": counts.get(s, 0), "help": STATUS_HELP[s]} for s in ("LEARNING", "EXAM_PASSED", "PRACTICE", "JOB", "FAILED", "SHADOW")],
            "units": cards, "total_units": len(cards), "exams_done": len(ev), "licences": sum(len(c["licence"]) for c in cards),
            "today_lesson": {"concept": key, "lesson": explain.LESSONS.get(key), "term": explain.TERMS.get(key if key != "candle" else "pattern")},
            "next_exam": "Lockbox sirf ek baar khulta hai; naye data (nayi candles) ke baad fresh lockbox. Monthly re-exam: laptop par `python -m school.reexam`.",
            "paper_only": True, "explain": explain.PAGES["home"]}


@router.get("/api/school/exams")
def exams(request: Request, unit: str = ""):
    owner_only(request)
    from school import store
    sync()
    q = "SELECT id, unit, stage, attempt, verdict, why, trades, win_pct, profit_factor, expectancy_r, max_drawdown_r, random_percentile, partial, period, created_at FROM school_exams"
    rows = store.rows(q + (" WHERE unit = ?" if unit else "") + " ORDER BY created_at DESC", (unit,) if unit else ())
    return {"exams": rows, "explain": __import__("school.explain", fromlist=["x"]).PAGES["exams"], "paper_only": True}


@router.get("/api/school/exams/{exam_id}")
def exam_one(exam_id: str, request: Request):
    owner_only(request)
    from school import store
    sync()
    r = store.rows("SELECT payload FROM school_exams WHERE id = ?", (exam_id,))
    if not r:
        raise HTTPException(404, "unknown exam")
    return _json(r[0]["payload"], {})


@router.get("/api/school/cards")
def cards(request: Request):
    owner_only(request)
    from school import explain
    return {"cards": _cards(), "explain": explain.PAGES["cards"], "paper_only": True}


@router.get("/api/school/mistakes")
def mistakes(request: Request):
    owner_only(request)
    from school import explain
    m = _mistakes()
    flat = []
    for u, r in m.items():
        for t in r.get("top3") or []:
            flat.append(dict(t, unit=u, week=r.get("week")))
    flat.sort(key=lambda t: -t["losing_trades"])
    return {"units": m, "top3_overall": flat[:3], "explain": explain.PAGES["mistakes"], "paper_only": True, "rule": "Suggestions only. Applying a rule needs the owner's approval; test it on the What-If page first."}


# ------------------------------------------------------------------ teacher
def _task_rng(batch):
    return random.Random(int(hashlib.sha256(str(batch).encode()).hexdigest()[:8], 16))


@router.get("/api/school/teacher/task")
def teacher_task(request: Request, batch: str = "", i: int = 0):
    owner_only(request)
    from school import concepts as K, data
    if not batch:
        batch = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
    if not (0 <= i < 10):
        raise HTTPException(400, "i must be 0..9")
    rng = _task_rng(batch + ":" + str(i))
    coin = rng.choice(data.coins())
    tf = rng.choice(["1h", "4h"])
    concept = K.CLASS_ORDER[(i % 5) + 1]                          # sr, sweep, ob, fvg, candle (regime shading is judged on the chart page)
    lo = int(datetime(2025, 12, 15, tzinfo=timezone.utc).timestamp() * 1000)
    hi = int(datetime(2026, 7, 20, tzinfo=timezone.utc).timestamp() * 1000)       # design period only: the lockbox months stay unseen
    end = rng.randrange(lo, hi)
    try:
        res = data.fetch(coin, tf, 400, end)
    except Exception:
        return {"ok": False, "message": "data nahi mila, agla task try karo", "i": i}
    from sindhu_web.api.school_v6 import _compute, _cfg
    cfg, h = _cfg()
    comp = _compute(res, cfg, h)
    shown = res["candles"][-220:]
    t_lo, t_hi = shown[0][0], shown[-1][0]
    anns = [a for a in comp["annotations"].get(concept, []) if a["t0"] >= t_lo and a["confirmed_at"] <= t_hi + data.TF_MS[tf] and (a["side"] != "neutral" or concept == "sr")]
    if not anns:
        return {"ok": False, "message": "is window mein is concept ka koi example nahi", "i": i, "coin": coin, "tf": tf, "concept": concept}
    a = {k: v for k, v in anns[rng.randrange(len(anns))].items() if k not in ("outcome", "meta")}     # the outcome is hidden: the owner judges the drawing, not the result
    return {"ok": True, "task_id": f"{batch}:{i}", "i": i, "coin": coin, "tf": tf, "concept": concept, "end": end, "ann": a, "candles": shown,
            "explain": "Dekho SINDHU ne ye cheez pehchani. Kya ye theek hai? Right ya Wrong dabao.", "paper_only": True}


@router.post("/api/school/teacher/mark")
async def teacher_mark(request: Request):
    owner_only(request)
    from school import store
    try:
        b = await request.json()
    except Exception:
        b = {}
    mark = str((b or {}).get("mark") or "")
    if mark not in ("right", "wrong"):
        raise HTTPException(400, "mark: right ya wrong")
    concept = str(b.get("concept") or "")
    if concept not in ("regime", "sr", "sweep", "ob", "fvg", "candle"):
        raise HTTPException(400, "unknown concept")
    store.ensure()
    mid = uuid.uuid4().hex[:12]
    store.run("INSERT INTO school_teacher_marks (id, concept, coin, tf, ann_id, window_end, mark, note, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
              (mid, concept, str(b.get("coin") or "")[:20], str(b.get("tf") or "")[:5], str(b.get("ann_id") or "")[:120], str(b.get("window_end") or "")[:30], mark, str(b.get("note") or "")[:300], store.now()))
    return {"ok": True, "id": mid, "summary": _teacher_agreement()}


@router.get("/api/school/teacher/summary")
def teacher_summary(request: Request):
    owner_only(request)
    from school import store, explain
    store.ensure()
    s = _teacher_agreement()
    return {"agreement": s, "disagree_with": [c for c, x in s.items() if x["flag"]], "total_marks": sum(x["n"] for x in s.values()), "explain": explain.PAGES["teacher"],
            "rule": "Teacher marks only flag a concept for review. They never change a parameter.", "paper_only": True}


# ------------------------------------------------------------------ practice / job (owner approval, never MAIN)
@router.get("/api/school/practice")
def practice_list(request: Request):
    owner_only(request)
    from school import store
    store.ensure()
    return {"practice": store.rows("SELECT * FROM school_practice"), "paper_only": True}


@router.post("/api/school/practice")
async def practice_set(request: Request):
    owner_only(request)
    from school import store
    try:
        b = await request.json()
    except Exception:
        b = {}
    b = b or {}
    unit, mode = str(b.get("unit") or ""), str(b.get("mode") or "")
    if not b.get("confirm"):
        raise HTTPException(400, "confirmation required")
    if mode not in ("shadow", "lab"):
        raise HTTPException(400, "mode: shadow ya lab")
    sync()
    store.ensure()
    ex = store.rows("SELECT verdict FROM school_exams WHERE unit = ? AND stage = 'lockbox' ORDER BY created_at DESC", (unit,))
    if not ex or ex[0]["verdict"] != "PASS":
        raise HTTPException(400, "pehle lockbox exam PASS hona chahiye (ye concept pass nahi hua)")
    if unit.startswith("combo@") and mode != "lab":
        raise HTTPException(400, "combo sirf LAB experiment hai")
    lic = store.rows("SELECT condition FROM school_licences WHERE unit = ?", (unit,))
    if mode == "lab":
        if not lic:
            raise HTTPException(400, "licence chahiye (kam se kam ek market condition mein pass)")
        pr = store.rows("SELECT approved_at FROM school_practice WHERE unit = ?", (unit,))
        if not unit.startswith("combo@") and (not pr or pr[0]["approved_at"] > datetime.fromtimestamp(time.time() - 7 * 86400, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")):
            raise HTTPException(400, "LAB se pehle kam se kam 7 din SHADOW practice chahiye")
        wid = str(b.get("wallet_id") or "")
        from paper_trading import multi_wallet as M
        w = M.get_wallet(wid)
        if not w or w["wtype"] != "LAB":
            raise HTTPException(400, "sirf LAB wallet (MAIN kabhi nahi)")
    else:
        wid = ""
    store.run("DELETE FROM school_practice WHERE unit = ?", (unit,))
    store.run("INSERT INTO school_practice (unit, mode, wallet_id, approved_by, approved_at, note) VALUES (?,?,?,?,?,?)", (unit, mode, wid, "owner", store.now(), str(b.get("note") or "")[:200]))
    store.refresh_concepts()
    return {"ok": True, "unit": unit, "mode": mode, "wallet_id": wid, "note": "SHADOW = sirf signal record; LAB = experiment, MAIN_WALLET kabhi nahi chhuta."}
