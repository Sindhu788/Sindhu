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
        if os.path.basename(p).startswith("g1_"):               # Grand Phase 1 files have their own loader (_g1_results)
            continue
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


def _g1_results():
    """Grand Phase 1 library results: imported into the backtest_runs table (idempotent), read back from there; the JSON files are the fallback."""
    try:
        from paper_trading import backtest_store as B
        B.import_files()
        got = B.latest()
        if got:
            return got
    except Exception:
        pass
    out = {}
    for p in sorted(glob.glob(os.path.join(BT, "results", "g1_*_lockbox.json"))):
        try:
            r = json.load(open(p, encoding="utf-8"))
            out[r["strategy_id"]] = r
        except Exception:
            continue
    return out


def _slim_g1(r):
    if not r or not r.get("design"):
        return None
    lk = r.get("lockbox")
    out = {"config_hash": r.get("config_hash"), "design": r["design"], "verdict": r.get("verdict") or "NOT RUN", "why": r.get("why"),
           "frozen_at_utc": r.get("frozen_at_utc"), "source": "grand-phase1", "partial": r.get("partial"), "coins_finished": r.get("coins_finished"),
           "by_btc_regime": r.get("whole_year_by_btc_regime")}
    if lk:
        out["lockbox"] = {k: lk.get(k) for k in ("period", "metrics", "benchmarks", "regime", "per_month")}
        out["lockbox"]["verdict"], out["lockbox"]["why"] = r.get("verdict"), r.get("why")
        out["lockbox"]["per_coin_top"] = dict(sorted((lk.get("per_coin") or {}).items(), key=lambda kv: -kv[1]["trades"])[:10])
    return out


def _summary(rows):
    """Top 5 / bottom 5 by lockbox profit factor (only strategies with >= 50 lockbox trades have a meaningful PF), counts per verdict, notes."""
    sized = [r for r in rows if r.get("backtest") and r["backtest"].get("lockbox") and (r["backtest"]["lockbox"]["metrics"].get("trades") or 0) >= 50
             and r["backtest"]["lockbox"]["metrics"].get("profit_factor") is not None]
    sized.sort(key=lambda r: -r["backtest"]["lockbox"]["metrics"]["profit_factor"])
    pick = lambda r: {"short": r["short"], "id": r["id"], "name": r["name"], "pf": r["backtest"]["lockbox"]["metrics"]["profit_factor"],
                      "trades": r["backtest"]["lockbox"]["metrics"]["trades"], "verdict": r["backtest"]["verdict"]}
    counts = {}
    for r in rows:
        v = (r.get("backtest") or {}).get("verdict") or "NOT RUN"
        counts[v] = counts.get(v, 0) + 1
    try:
        learned = json.load(open(os.path.join(BT, "results", "g1_summary.json"), encoding="utf-8")).get("learned", [])
    except Exception:
        learned = []
    return {"top": [pick(r) for r in sized[:5]], "bottom": [pick(r) for r in sized[-5:][::-1]], "counts": counts, "sized": len(sized), "learned": learned}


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


def _edge():
    """GRAND2 D: older-data edge research (docs/research). Candidates for a LAB forward test only; never MAIN."""
    out = {}
    for i in ("E1", "E2", "E3"):
        try:
            r = json.load(open(os.path.join(ROOT, "docs", "research", f"edge_{i}.json"), encoding="utf-8"))
        except Exception:
            continue
        lk, ds = r["lockbox"], r["design"]
        out[i] = {"verdict": lk["verdict"], "overall": lk["overall"], "by_regime": lk["by_regime"], "regime_verdict": lk.get("regime_verdict"), "random": lk.get("random"),
                  "beats_random_pct": lk.get("beats_random_pct"), "buy_and_hold_pct": lk["buy_and_hold_equal_weight_pct"], "design": ds["overall"], "design_by_regime": ds["by_regime"],
                  "by_fee_level": r.get("lockbox_by_fee_level"), "config_hash": r.get("config_hash"), "less_history_coins": len(lk.get("less_history_coins") or [])}
    return out


def build():
    from paper_trading import strategy_switch as S, wallet
    names, ids, sw, pz = S.build_names(), S._all_ids(), S._kv(), wallet.paused()
    res, reg = _results(), _register()
    g1 = _g1_results()
    rows = []
    for sid, meta in ids.items():
        c = S.classify(sid, meta, sw, pz)
        last = [x for x in reg if x["strategy_id"] == sid]
        rows.append({"short": names[sid], "id": sid, "name": meta.get("name") or sid, "status": c["status"], "reasons": c["reasons"], "vclass": c["vclass"],
                     "entry_tf": c["entry_tf"], "wallet_eligible": c["wallet_eligible"], "manual": c["manual"], "backtest": _slim(res.get(sid)) or _slim_g1(g1.get(sid)),
                     "lockbox_attempts": len(last), "lockbox_verdict": last[-1].get("verdict") if last else None,
                     "candidate": bool(((_slim(res.get(sid)) or _slim_g1(g1.get(sid)) or {}).get("verdict")) == "PASS")})
    rows.sort(key=lambda r: int(r["short"][2:]))
    try:
        idle = wallet.idle_state()
    except Exception:
        idle = {}
    try:
        elig = int(wallet.eligible_strategy_count())
    except Exception:
        elig = 0
    n_active = sum(1 for r in rows if r["status"] == "active")
    verdicts = {}
    for r in rows:
        v = (r.get("backtest") or {}).get("verdict") or "NOT RUN"
        verdicts[v] = verdicts.get(v, 0) + 1
    why = []
    if elig == 0:
        why.append("Koi strategy MAIN wallet ke liye eligible nahi: har ek ya to FAILED/INCONCLUSIVE hai ya research-only timeframe par hai. Isliye MAIN cash mein rehta hai (jaan boojh kar).")
    if not verdicts.get("PASS"):
        why.append("Lockbox par abhi tak koi strategy PASS nahi hui; PASS ke baad bhi MAIN ke liye forward-test proof chahiye.")
    if (idle.get("state") or "") not in ("", "ACTIVE", None):
        why.append(f"Wallet ki abhi ki halat: {idle.get('state')} ({idle.get('reason') or ''}).")
    main_cash = {"eligible_strategies": elig, "active": n_active, "verdicts": verdicts, "why": why, "idle_state": idle.get("state")}
    not_testable = [{"coin": "RNDRUSDT", "jobs": 42,
                     "reason": "RNDRUSDT has no candle data in the local store (the token was renamed RENDER on the exchange); those jobs are NOT TESTABLE, not failures."}]
    return {"edge": _edge(), "main_cash": main_cash, "not_testable": not_testable, "strategies": rows, "lockbox_register": reg, "change_log": S.change_log(30), "market_gate": {"state": idle.get("state"), "reason": idle.get("reason")},
            "min_lockbox_trades": 50, "paper_only": True, "summary": _summary(rows)}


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
