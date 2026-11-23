"""Grand Phase 3: owner-only wallets and limits API. PAPER ONLY. Guests never reach it (the Prompt 2 allowlist answers 403 for everything but the guest
view; every handler re-checks).

GET    /api/v5/wallets                         all wallets (MAIN + LAB): count + one summary card each
POST   /api/v5/wallets                         create a LAB wallet {name, start_balance, strategies, exit_profile}
GET    /api/v5/wallets/{id}                    dashboard: equity curve, open positions, trades, PF, win %, drawdown, why-not-taken, limits
POST   /api/v5/wallets/{id}/strategies         LAB only {strategy_ids: [...]}
POST   /api/v5/wallets/{id}/exit-profile       {profile}   (MAIN: only "none")
POST   /api/v5/wallets/{id}/pause | /resume    LAB only
POST   /api/v5/wallets/{id}/archive            LAB only, no open positions
GET    /api/v5/wallets/{id}/limits             values + spec (floor / ceiling / default / locked)
POST   /api/v5/wallets/{id}/limits             {changes: {key: value}, confirm: true}  (all-or-nothing, logged, applies from the next scan)
POST   /api/v5/wallets/{id}/limits/reset       {confirm: true}  back to the safe defaults
GET    /api/v5/strategies                      strategy ids + names + short names for the LAB picker"""
from fastapi import APIRouter, HTTPException, Request

router = APIRouter()


def _owner_only(request):
    from sindhu_web import private_access as pa
    if pa.guest_from_request(request) is not None:
        raise HTTPException(403, "forbidden")


async def _body(request):
    try:
        b = await request.json()
    except Exception:
        b = {}
    return b if isinstance(b, dict) else {}


def _wrap(fn):
    try:
        return fn()
    except KeyError:
        raise HTTPException(404, "unknown wallet")
    except PermissionError as e:
        raise HTTPException(400, str(e) or "confirmation required")
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/api/v5/wallets")
def wallets(request: Request):
    _owner_only(request)
    from paper_trading import multi_wallet as M
    cards = M.all_summaries()
    return {"count": len(cards), "main": [c for c in cards if c["type"] == "MAIN"], "lab": [c for c in cards if c["type"] == "LAB"], "paper_only": True,
            "note": "MAIN = the real paper wallet with every gate. LAB = experiments (not trusted), separate money, never mixed with MAIN."}


@router.post("/api/v5/wallets")
async def create(request: Request):
    _owner_only(request)
    b = await _body(request)
    from fastapi.responses import JSONResponse
    from paper_trading import lab_web as L, multi_wallet as M
    if not L.rate_ok("create"):
        return JSONResponse({"detail": "Bahut zyada badlav, 10 minute baad / Too many changes, try again in 10 minutes."}, status_code=429)
    try:                                                 # same validation + audit + Telegram note as /api/v5/lab/wallets (field-level errors)
        w = L.create_custom(b, actor="owner:web")
    except L.LabInputError as e:
        import logging
        logging.getLogger("sindhu.lab_web").info("[lab-web] create rejected: field=%s", e.field)
        return JSONResponse(e.as_dict(), status_code=400)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True, "wallet": M.summary(w["id"])}


@router.get("/api/v5/wallets/{wallet_id}")
def one(wallet_id: str, request: Request):
    _owner_only(request)
    from paper_trading import multi_wallet as M
    return _wrap(lambda: M.dashboard(wallet_id))


@router.post("/api/v5/wallets/{wallet_id}/strategies")
async def strategies(wallet_id: str, request: Request):
    _owner_only(request)
    b = await _body(request)
    from paper_trading import multi_wallet as M
    return {"ok": True, "strategies": _wrap(lambda: M.set_strategies(wallet_id, b.get("strategy_ids") or []))}


@router.post("/api/v5/wallets/{wallet_id}/exit-profile")
async def exit_profile(wallet_id: str, request: Request):
    _owner_only(request)
    b = await _body(request)
    from paper_trading import multi_wallet as M
    return {"ok": True, "exit_profile": _wrap(lambda: M.set_exit_profile(wallet_id, str(b.get("profile") or "none")))}


@router.post("/api/v5/wallets/{wallet_id}/pause")
async def pause(wallet_id: str, request: Request):
    _owner_only(request)
    from paper_trading import multi_wallet as M
    _wrap(lambda: M.pause_wallet(wallet_id))
    return {"ok": True, "wallet": M.summary(wallet_id)}


@router.post("/api/v5/wallets/{wallet_id}/resume")
async def resume(wallet_id: str, request: Request):
    _owner_only(request)
    from paper_trading import multi_wallet as M
    _wrap(lambda: M.resume_wallet(wallet_id))
    return {"ok": True, "wallet": M.summary(wallet_id)}


@router.post("/api/v5/wallets/{wallet_id}/archive")
async def archive(wallet_id: str, request: Request):
    _owner_only(request)
    b = await _body(request)
    if not b.get("confirm"):
        raise HTTPException(400, "confirmation required")
    from paper_trading import multi_wallet as M
    _wrap(lambda: M.archive_wallet(wallet_id))
    return {"ok": True}


@router.get("/api/v5/wallets/{wallet_id}/limits")
def limits(wallet_id: str, request: Request):
    _owner_only(request)
    from paper_trading import limits_v5 as L, multi_wallet as M
    w = M.get_wallet(wallet_id)
    if not w:
        raise HTTPException(404, "unknown wallet")
    return {"wallet": wallet_id, "type": w["wtype"], "values": L.get_limits(wallet_id), "spec": L.spec_for(w["wtype"]), "defaults": L.defaults(w["wtype"]),
            "applies": "from the next scan; open positions are never changed", "paper_only": True}


@router.post("/api/v5/wallets/{wallet_id}/limits")
async def set_limits(wallet_id: str, request: Request):
    _owner_only(request)
    b = await _body(request)
    from paper_trading import limits_v5 as L
    return {"ok": True, **_wrap(lambda: L.set_limits(wallet_id, b.get("changes"), confirm=bool(b.get("confirm"))))}


@router.post("/api/v5/wallets/{wallet_id}/limits/reset")
async def reset(wallet_id: str, request: Request):
    _owner_only(request)
    b = await _body(request)
    from paper_trading import limits_v5 as L
    return {"ok": True, **_wrap(lambda: L.reset_defaults(wallet_id, confirm=bool(b.get("confirm"))))}


@router.get("/api/v5/strategies")
def strategy_list(request: Request):
    _owner_only(request)
    from paper_trading import strategy_switch as S
    names, ids = S.build_names(), S._all_ids()
    rows = [{"id": i, "short": names.get(i), "name": m.get("name") or i, "class": m.get("class"), "tf": m.get("entry_tf")} for i, m in ids.items()]
    rows.sort(key=lambda r: int(str(r["short"] or "ST999")[2:] or 999))
    return {"strategies": rows}


@router.get("/api/v5/exit-profiles")
def profiles(request: Request):
    _owner_only(request)
    from paper_trading import exit_profiles as E
    return {"profiles": {k: E.rules(k) for k in E.names()}, "main_allowed": list(E.MAIN_ALLOWED)}
