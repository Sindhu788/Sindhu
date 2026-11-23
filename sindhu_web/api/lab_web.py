"""Web LAB wallets API (owner only, session cookie + X-Sindhu-Token on writes via sindhu_web/security.py). PAPER ONLY.

GET  /api/v5/lab/overview                                   MAIN card (+ NO_ELIGIBLE_STRATEGY explanation), LAB-1..5, custom LAB, correct total
GET  /api/v5/lab/strategies                                 picker: verdict, backtest win ratio, backtest trades, live signal source
GET  /api/v5/lab/wallets/{id}                               detail: header numbers, members (+ status/reason), open positions, equity + drawdown
GET  /api/v5/lab/wallets/{id}/trades?page&size&sort&dir      closed trades (paged, sortable)
GET  /api/v5/lab/wallets/{id}/trades.csv                    CSV export
GET  /api/v5/lab/wallets/{id}/why-not?days=7                skip reasons + counts + plain-language explanation
POST /api/v5/lab/wallets                                    create custom LAB {name, start_balance, strategies, exit_profile}
POST /api/v5/lab/wallets/{id}/{pause|resume|archive}        {confirm: true}   (archive: custom only, soft)
POST /api/v5/lab/wallets/{id}/strategies/{sid}/{pause|resume}  {confirm: true, confirm_decay?: true}

MAIN_WALLET (or any non-LAB id) on a write -> 403 and an audit row. Writes are rate limited (429)."""
import logging

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

router = APIRouter()
log = logging.getLogger("sindhu.lab_web")
P = "/api/v5/lab"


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


def _read(fn):
    try:
        return fn()
    except PermissionError:
        raise HTTPException(403, "MAIN_WALLET is not a LAB wallet")
    except KeyError:
        raise HTTPException(404, "unknown LAB wallet or strategy")


def _write(request, wallet_id, what, fn, bucket="write"):
    from paper_trading import lab_web as L
    if L.kind_of(wallet_id) == "main" or str(wallet_id).upper().startswith("MAIN"):
        L.audit(f"lab_web:rejected:{str(wallet_id)[:40]}", "", what, "owner", "write to MAIN rejected (403)")
        log.warning("[lab-web] rejected %s on MAIN (403)", what)
        return JSONResponse({"detail": "MAIN_WALLET is protected: LAB controls never touch MAIN."}, status_code=403)
    if not L.rate_ok(bucket):
        return JSONResponse({"detail": "Bahut zyada badlav, 10 minute baad / Too many changes, try again in 10 minutes."}, status_code=429)
    try:
        return fn()
    except L.LabInputError as e:
        log.info("[lab-web] %s rejected: field=%s", what, e.field)
        return JSONResponse(e.as_dict(), status_code=400)
    except PermissionError as e:
        if str(e) == "decay_confirm_required":
            return JSONResponse({"detail": "Ye strategy decay monitor ne roki thi. Dobara chalane ke liye confirm_decay bhejein.",
                                 "field": "confirm_decay"}, status_code=409)
        L.audit(f"lab_web:rejected:{str(wallet_id)[:40]}", "", what, "owner", f"rejected: {e}")
        return JSONResponse({"detail": str(e)}, status_code=403)
    except KeyError:
        return JSONResponse({"detail": "unknown LAB wallet or strategy"}, status_code=404)
    except ValueError as e:
        log.info("[lab-web] %s rejected: %s", what, str(e)[:80])
        return JSONResponse({"detail": str(e)}, status_code=400)


@router.get(P + "/overview")
async def overview(request: Request):
    _owner_only(request)
    from paper_trading import lab_web as L
    return await run_in_threadpool(L.overview)


@router.get(P + "/strategies")
async def strategies(request: Request):
    _owner_only(request)
    from paper_trading import lab_web as L
    return {"strategies": await run_in_threadpool(L.strategy_catalogue), "note": "LAB-only list: none of these passed validation, so none can trade in MAIN."}


@router.get(P + "/wallets/{wallet_id}")
async def detail(wallet_id: str, request: Request):
    _owner_only(request)
    from paper_trading import lab_web as L
    return await run_in_threadpool(_read, lambda: L.detail(wallet_id))


@router.get(P + "/wallets/{wallet_id}/trades")
async def trades(wallet_id: str, request: Request, page: int = 1, size: int = 25, sort: str = "closed_at", dir: str = "desc"):
    _owner_only(request)
    from paper_trading import lab_web as L
    return await run_in_threadpool(_read, lambda: L.trades(wallet_id, page, size, sort, dir))


@router.get(P + "/wallets/{wallet_id}/trades.csv")
async def trades_csv(wallet_id: str, request: Request):
    _owner_only(request)
    from paper_trading import lab_web as L
    text = await run_in_threadpool(_read, lambda: L.trades_csv(wallet_id))
    safe = "".join(c for c in wallet_id if c.isalnum() or c in "-_")[:40] or "lab"
    return Response(text, media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="{safe}_trades.csv"', "Cache-Control": "no-store"})


@router.get(P + "/wallets/{wallet_id}/why-not")
async def why_not(wallet_id: str, request: Request, days: int = 7):
    _owner_only(request)
    from paper_trading import lab_web as L
    return await run_in_threadpool(_read, lambda: L.why_not(wallet_id, max(1, min(30, days))))


@router.post(P + "/wallets")
async def create(request: Request):
    _owner_only(request)
    b = await _body(request)
    from paper_trading import lab_web as L, multi_wallet as M

    def go():
        w = L.create_custom(b, actor="owner:web")
        return {"ok": True, "wallet": L._custom_card(M.get_wallet(w["id"])),
                "message_hi": "LAB wallet ban gaya. Ye experiment hai; MAIN par koi asar nahi.", "message_en": "LAB wallet created. Experiment only; MAIN is not affected."}
    return await run_in_threadpool(_write, request, "new", "create", go, "create")


@router.post(P + "/wallets/{wallet_id}/{action}")
async def wallet_action(wallet_id: str, action: str, request: Request):
    _owner_only(request)
    b = await _body(request)
    from paper_trading import lab_web as L
    if action not in ("pause", "resume", "archive"):
        raise HTTPException(404, "unknown action")

    def go():
        if not b.get("confirm"):
            raise ValueError("confirmation required")
        return {"ok": True, **L.wallet_action(wallet_id, action, actor="owner:web")}
    return await run_in_threadpool(_write, request, wallet_id, action, go)


@router.post(P + "/wallets/{wallet_id}/strategies/{strategy_id}/{action}")
async def strategy_action(wallet_id: str, strategy_id: str, action: str, request: Request):
    _owner_only(request)
    b = await _body(request)
    from paper_trading import lab_web as L
    if action not in ("pause", "resume"):
        raise HTTPException(404, "unknown action")

    def go():
        if not b.get("confirm"):
            raise ValueError("confirmation required")
        return {"ok": True, **L.set_strategy_paused(wallet_id, strategy_id, action == "pause", actor="owner:web", confirm_decay=bool(b.get("confirm_decay")))}
    return await run_in_threadpool(_write, request, wallet_id, "strategy_" + action, go)


@router.post(P + "/wallets/{wallet_id}/shorts")
async def shorts(wallet_id: str, request: Request):
    """GGM W5: allow / stop simulated shorts in ONE custom LAB wallet (also needs the global flag w5_lab_shorts, default OFF)."""
    _owner_only(request)
    b = await _body(request)
    from paper_trading import lab_web as L, multi_wallet as M

    def go():
        if not b.get("confirm"):
            raise ValueError("confirmation required")
        if L.kind_of(wallet_id) != "custom":
            raise PermissionError("simulated shorts exist only for custom LAB wallets")
        M.set_allow_shorts(wallet_id, bool(b.get("on")), actor="owner:web")
        L.audit(f"lab_web:{wallet_id}:allow_shorts", "", str(bool(b.get("on"))), "owner:web", M.SHORT_LABEL)
        return {"ok": True, "wallet_id": wallet_id, "allow_shorts": bool(b.get("on")), "active_now": M.shorts_allowed(wallet_id),
                "label": M.SHORT_LABEL}
    return await run_in_threadpool(_write, request, wallet_id, "shorts", go)
