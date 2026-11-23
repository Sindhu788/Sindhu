"""Grand Phase 2: owner-only What-If machine. PURE research: it replays recorded trades (docs/backtests/whatif_trades.json.gz) under an alternative
exit rule set (research/g2/whatif.py) and stores the result in the what_if_runs table. It never touches a wallet, a position or a setting.

GET  /api/v5/whatif/options      rule definitions with plain explanations, scopes, dataset facts, exit profiles
POST /api/v5/whatif/run          {"rules": {...}, "scope": {"strategy": "all|ST-PB4H|ST-BR4H", "coins": [...], "period": "design|lockbox|all"}, "name": "..."}
GET  /api/v5/whatif/runs         saved runs (newest first)
GET  /api/v5/whatif/runs/{id}    one saved run (with the equity curves)
Guests: the Prompt 2 allowlist answers 403 for everything but the guest view; re-checked here."""
import gzip
import json
import os
import threading
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request

router = APIRouter()
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "docs", "backtests", "whatif_trades.json.gz")
_lock = threading.Lock()
_cache = {}
_DDL = """CREATE TABLE IF NOT EXISTS what_if_runs (
    id TEXT PRIMARY KEY, created_at TEXT, actor TEXT, name TEXT, rules_json TEXT, scope_json TEXT, result_json TEXT)"""

# plain-language (Hinglish) explanations, shown as "explain" tooltips next to every number
EXPLAIN = {
    "trades": "Kitne trades is rule set ke baad bache. Kam trades = nateeja kam pakka.",
    "win_pct": "100 mein se kitne trade profit mein band hue (fees ke baad).",
    "profit_factor": "Kul profit / kul loss. 1.0 = barabar. 1.2 se upar achha, 1 se neeche paisa ghat raha hai.",
    "expectancy_r": "Har trade par average kamayi, 'R' mein. 1R = utna jitna stop-loss par khona tha. Negative = average trade loss mein.",
    "max_drawdown_r": "Sabse bada giravat (peak se neeche) R mein. Jitna chhota utna behtar.",
    "avg_win_r": "Jeet wale trade ka average, R mein.",
    "avg_loss_r": "Haar wale trade ka average, R mein (-1 = poora stop-loss).",
    "stopped": "Kitne trade stop-loss par band hue.",
    "net_r": "Sab trades ka jod, R mein (fees aur slippage ke baad).",
    "saved": "Pehle stop-loss par band hone wale trade, jo ab behtar nikle ('bache').",
    "cut": "Pehle jeetne wale ya time-exit wale trade, jo ab kharab nikle ('kate').",
    "dropped": "Filter ya cooldown ne itne trade lene hi nahi diye.",
}
RULE_DEFS = [
    {"key": "min_rr", "label": "Minimum net RR", "type": "number", "default": 2.0, "min": 1.0, "max": 5.0, "step": 0.1,
     "help": "Aise trade skip karo jin ka fees ke baad reward/risk is se kam ho. 2.0 = jitna risk, uska 2 guna reward."},
    {"key": "min_target", "label": "Minimum target distance", "type": "bool", "default": True,
     "help": "Target kam se kam max(1 %, 4 x fees, 1.5 x ATR) door ho, warna trade skip."},
    {"key": "partial_tp", "label": "Partial take-profit", "type": "pair", "default": {"at_r": 1.0, "fraction": 0.5},
     "help": "Aadha (ya fraction) hissa +1R par bech do, baaki ka stop entry par le aao. Partial par bhi fee lagti hai."},
    {"key": "breakeven", "label": "Stop to entry at +R", "type": "number", "default": 1.0, "min": 0.5, "max": 3.0, "step": 0.1,
     "help": "Jab price +1R chali jaye, stop ko entry price par le aao (loss se bachao, par kai jeetne wale trade bhi kat jate hain)."},
    {"key": "trail_atr", "label": "ATR trailing stop", "type": "pair", "default": {"after_r": 1.0, "mult": 2.0},
     "help": "+1R ke baad stop price ke peeche peeche chalta hai (sabse ooncha close minus mult x ATR), kabhi neeche nahi."},
    {"key": "time_stop", "label": "Time stop (no progress)", "type": "pair", "default": {"bars": 6, "min_progress_r": 0.5},
     "help": "N candle baad agar trade kabhi +0.5R tak nahi pahunchi, to close par band kar do."},
    {"key": "cooldown", "label": "Cooldown after stop-out", "type": "number", "default": 6, "min": 1, "max": 30, "step": 1,
     "help": "Stop lagne ke baad usi coin mein N candle tak naya trade nahi (badla lene wali entry nahi)."},
    {"key": "strict_ordering", "label": "Strict worst-case ordering", "type": "bool", "default": False,
     "help": "Ek hi candle mein trigger aur wapsi dono ho to maan lo stop pehle laga (bahut sakht test)."},
]


def _owner_only(request):
    from sindhu_web import private_access as pa
    if pa.guest_from_request(request) is not None:
        raise HTTPException(403, "forbidden")


def _dataset():
    with _lock:
        if "d" not in _cache:
            with gzip.open(DATA, "rt", encoding="utf-8") as f:
                _cache["d"] = json.load(f)
        return _cache["d"]


def _num(v, lo, hi, name):
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise HTTPException(400, f"{name}: number chahiye")
    if not (lo <= x <= hi):
        raise HTTPException(400, f"{name}: {lo} se {hi} ke beech rakhein")
    return x


def sanitize(rules):
    """Whitelist + range check. Returns a clean rule dict for research.g2.whatif."""
    out = {}
    rules = rules or {}
    if rules.get("min_rr") not in (None, "", False):
        out["min_rr"] = _num(rules["min_rr"], 1.0, 5.0, "min_rr")
    if rules.get("min_target"):
        out["min_target"] = True
    p = rules.get("partial_tp")
    if p:
        out["partial_tp"] = {"at_r": _num(p.get("at_r", 1.0), 0.5, 3.0, "partial at_r"), "fraction": _num(p.get("fraction", 0.5), 0.1, 0.9, "partial fraction")}
    b = rules.get("breakeven")
    if b:
        out["breakeven"] = {"at_r": _num(b.get("at_r", 1.0) if isinstance(b, dict) else b, 0.5, 3.0, "breakeven at_r")}
    t = rules.get("trail_atr")
    if t:
        out["trail_atr"] = {"after_r": _num(t.get("after_r", 1.0), 0.5, 3.0, "trail after_r"), "mult": _num(t.get("mult", 2.0), 0.5, 5.0, "trail mult")}
    ts = rules.get("time_stop")
    if ts:
        out["time_stop"] = {"bars": int(_num(ts.get("bars", 6), 1, 29, "time stop bars")), "min_progress_r": _num(ts.get("min_progress_r", 0.5), 0.0, 3.0, "min progress")}
    c = rules.get("cooldown")
    if c:
        out["cooldown"] = {"bars": int(_num(c.get("bars", 6) if isinstance(c, dict) else c, 1, 30, "cooldown bars"))}
    if rules.get("strict_ordering"):
        out["strict_ordering"] = True
    return out


def select(trades, scope):
    scope = scope or {}
    st = scope.get("strategy") or "all"
    per = scope.get("period") or "design"
    if st not in ("all", "ST-PB4H", "ST-BR4H"):
        raise HTTPException(400, "strategy: all, ST-PB4H ya ST-BR4H")
    if per not in ("design", "lockbox", "all"):
        raise HTTPException(400, "period: design, lockbox ya all")
    coins = scope.get("coins") or []
    if not isinstance(coins, list) or len(coins) > 60:
        raise HTTPException(400, "coins: list")
    coins = {str(c).upper() for c in coins}
    out = [t for t in trades if (st == "all" or t["strategy"] == st) and (per == "all" or t["period"] == per) and (not coins or t["sym"] in coins)]
    return out, {"strategy": st, "period": per, "coins": sorted(coins)}


def _ensure():
    from data_engine import storage
    with storage.get_conn() as conn:
        conn.execute(_DDL)


def run_what_if(rules, scope, name=None, actor="owner", save=True):
    from research.g2 import whatif as W
    trades, sc = select(_dataset()["trades"], scope)
    if not trades:
        raise HTTPException(400, "is scope mein koi trade nahi")
    clean = sanitize(rules)
    strict = {"strict_ordering": bool(clean.get("strict_ordering"))}
    cmp_ = W.compare(trades, clean, strict)
    res = {"id": uuid.uuid4().hex[:12], "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "name": (name or "what-if")[:60], "rules": clean,
           "scope": sc, "scope_trades": len(trades), "compare": cmp_, "equity_before": W.equity_curve(W.replay(trades, strict)),
           "equity_after": W.equity_curve(W.replay(trades, clean)), "exploratory": sc["period"] != "design", "paper_only": True,
           "note": "Research replay only: no wallet, position or setting is touched. A look at the lockbox period here is exploratory and changes no verdict."}
    if save:
        try:
            from data_engine import storage
            _ensure()
            with storage.get_conn() as conn:
                conn.execute("INSERT INTO what_if_runs (id, created_at, actor, name, rules_json, scope_json, result_json) VALUES (?,?,?,?,?,?,?)",
                             (res["id"], res["created_at"], actor, res["name"], json.dumps(clean), json.dumps(sc), json.dumps(res, separators=(",", ":"))))
        except Exception:
            res["saved"] = False
    return res


@router.get("/api/v5/whatif/options")
def options(request: Request):
    _owner_only(request)
    d = _dataset()
    from paper_trading import exit_profiles
    ts = d["trades"]
    return {"rules": RULE_DEFS, "explain": EXPLAIN, "strategies": ["all", "ST-PB4H", "ST-BR4H"], "periods": ["design", "lockbox", "all"],
            "coins": sorted({t["sym"] for t in ts}), "trades": {"design": sum(1 for t in ts if t["period"] == "design"), "lockbox": sum(1 for t in ts if t["period"] == "lockbox")},
            "dataset": d.get("meta"), "profiles": {k: exit_profiles.rules(k) for k in exit_profiles.names()}, "paper_only": True}


@router.post("/api/v5/whatif/run")
async def run(request: Request):
    _owner_only(request)
    try:
        body = await request.json()
    except Exception:
        body = {}
    return run_what_if((body or {}).get("rules"), (body or {}).get("scope"), (body or {}).get("name"))


@router.get("/api/v5/whatif/runs")
def runs(request: Request):
    _owner_only(request)
    try:
        from data_engine import storage
        _ensure()
        with storage.get_conn() as conn:
            rows = conn.execute("SELECT id, created_at, name, rules_json, scope_json, result_json FROM what_if_runs ORDER BY created_at DESC LIMIT 50").fetchall()
    except Exception:
        rows = []
    out = []
    for r in rows:
        try:
            res = json.loads(r[5])
            out.append({"id": r[0], "created_at": r[1], "name": r[2], "rules": json.loads(r[3]), "scope": json.loads(r[4]), "before": res["compare"]["before"],
                        "after": res["compare"]["after"]})
        except Exception:
            continue
    return {"runs": out}


@router.get("/api/v5/whatif/runs/{run_id}")
def one(run_id: str, request: Request):
    _owner_only(request)
    from data_engine import storage
    _ensure()
    with storage.get_conn() as conn:
        row = conn.execute("SELECT result_json FROM what_if_runs WHERE id = ?", (run_id[:32],)).fetchone()
    if not row:
        raise HTTPException(404, "not found")
    return json.loads(row[0])
