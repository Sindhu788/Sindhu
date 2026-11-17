"""Prompt 4 Part E: owner-only Results + strategy status API. PAPER ONLY. Guests cannot reach it (Prompt 2 allowlist answers 403 for everything but
the guest view; re-checked here).

GET  /api/v4/results                 every strategy: short name (ST1..), real id, status (active/inactive/shadow) + reasons, backtest result
                                     (design / lockbox from docs/backtests), lockbox register, change log
POST /api/v4/results/switch/{id}     body {"state": "on"|"off", "confirm": true}  -> owner switch (cannot bypass any Prompt 1 gate)"""
import glob
import json
import os

from fastapi import APIRouter, HTTPException, Request

router = APIRouter()
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BT = os.path.join(ROOT, "docs", "backtests")


def _owner_only(request):
    from sindhu_web import private_access as pa
    if pa.guest_from_request(request) is not None:
        raise HTTPException(403, "forbidden")


def _results():
    """Latest result file per strategy; a result with an opened lockbox wins over a design-only file."""
    best = {}
    for p in sorted(glob.glob(os.path.join(BT, "results", "*.json"))):
        try:
            r = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        sid = r.get("strategy_id")
        keep = best.get(sid)
        rank = (1 if r.get("lockbox") else 0, os.path.getmtime(p))
        if keep is None or rank > keep[0]:
            best[sid] = (rank, r)
    return {k: v[1] for k, v in best.items()}


def _register():
    try:
        return json.load(open(os.path.join(BT, "LOCKBOX_REGISTER.json"), encoding="utf-8"))
    except Exception:
        return []


def _slim(r):
    if not r:
        return None
    sel = r["grid_design"][r["selected_index"]]
    out = {"config_hash": r.get("config_hash"), "selected_params": r.get("selected_params"), "design": sel["design"], "verdict": r.get("verdict") or "NOT RUN",
           "why": r.get("verdict_why"), "data_range_utc": r.get("data_range_utc"), "frozen_at_utc": r.get("frozen_at_utc")}
    lk = r.get("lockbox")
    if lk:
        out["lockbox"] = {k: lk.get(k) for k in ("period", "metrics", "benchmarks", "regime", "per_month", "attempt", "verdict", "why")}
        out["lockbox"]["per_coin_top"] = dict(sorted((lk.get("per_coin") or {}).items(), key=lambda kv: -kv[1]["trades"])[:10])
    return out


def build():
    from paper_trading import strategy_switch as S, wallet
    names, ids, sw, pz = S.build_names(), S._all_ids(), S._kv(), wallet.paused()
    res, reg = _results(), _register()
    rows = []
    for sid, meta in ids.items():
        c = S.classify(sid, meta, sw, pz)
        last = [x for x in reg if x["strategy_id"] == sid]
        rows.append({"short": names[sid], "id": sid, "name": meta.get("name") or sid, "status": c["status"], "reasons": c["reasons"], "vclass": c["vclass"],
                     "entry_tf": c["entry_tf"], "wallet_eligible": c["wallet_eligible"], "manual": c["manual"], "backtest": _slim(res.get(sid)),
                     "lockbox_attempts": len(last), "lockbox_verdict": last[-1].get("verdict") if last else None})
    rows.sort(key=lambda r: int(r["short"][2:]))
    try:
        idle = wallet.idle_state()
    except Exception:
        idle = {}
    return {"strategies": rows, "lockbox_register": reg, "change_log": S.change_log(30), "market_gate": {"state": idle.get("state"), "reason": idle.get("reason")},
            "min_lockbox_trades": 50, "paper_only": True}


@router.get("/api/v4/results")
def results(request: Request):
    _owner_only(request)
    return build()


@router.post("/api/v4/results/switch/{strategy_id}")
async def switch(strategy_id: str, request: Request):
    _owner_only(request)
    from paper_trading import strategy_switch as S
    try:
        body = await request.json()
    except Exception:
        body = {}
    try:
        c = S.set_switch(strategy_id, str((body or {}).get("state", "")), confirm=bool((body or {}).get("confirm")))
    except KeyError:
        raise HTTPException(404, "unknown strategy")
    except ValueError as e:
        raise HTTPException(400, str(e))
    except PermissionError:
        raise HTTPException(400, "confirmation required")
    return {"ok": True, "status": c}
