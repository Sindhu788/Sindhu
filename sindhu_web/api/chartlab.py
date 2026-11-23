"""NX N6 Chart Lab API (owner only, PAPER ONLY, SHADOW: signals are recorded, nothing is ever traded). Guests get 403.

GET /api/chartlab/meta                  label, coins, timeframes, flag state
GET /api/chartlab/view?coin=&tf=        closed candles + overlays (sweep / OB / FVG / candle patterns / nearest S/R) + Hinglish checklist
GET /api/chartlab/scan?refresh=0|1      scanner over the first 8 coins x (1h, 4h); runs in a background thread, the page polls
GET /api/chartlab/log?limit=            shadow log rows + summary (net of costs, 'too few' under 30 closed signals)
Not part of the web demo (demo_web is a separate app and has no route to this module)."""
import json

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from sindhu_web.api.school_v6 import owner_only

router = APIRouter()


def _off():
    return {"ok": True, "enabled": False, "message": "Chart Lab shadow band hai (flag chartlab_shadow OFF).", "paper_only": True}


@router.get("/api/chartlab/meta")
def meta(request: Request):
    owner_only(request)
    from paper_trading import chartlab as C
    from school import data
    return {"ok": True, "enabled": C.enabled(), "label": C.LABEL, "tfs": list(C.TFS), "coins": data.coins(), "scan_coins": data.coins()[:C.SCAN_COIN_COUNT],
            "scan_tfs": list(C.SCAN_TFS), "paper_only": True, "library": "TradingView Lightweight Charts 4.2.3 (Apache-2.0)"}


@router.get("/api/chartlab/view")
def view(request: Request, coin: str = "BTCUSDT", tf: str = "1h"):
    owner_only(request)
    from paper_trading import chartlab as C
    if not C.enabled():
        return _off()
    if tf not in C.TFS:
        raise HTTPException(400, "unknown timeframe")
    try:
        body, _ = C.view(coin.upper(), tf)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except RuntimeError as e:
        return {"ok": False, "empty": True, "message": "abhi is coin ka data nahi mila", "detail": str(e)[:200], "paper_only": True}
    body["enabled"] = True
    return Response(content=json.dumps(body, separators=(",", ":"), default=float), media_type="application/json")


@router.get("/api/chartlab/scan")
def scan(request: Request, refresh: int = 0):
    owner_only(request)
    from paper_trading import chartlab as C
    if not C.enabled():
        return _off()
    return {"ok": True, "enabled": True, "paper_only": True, **C.scan_cached(force=bool(refresh))}


@router.get("/api/chartlab/log")
def log(request: Request, limit: int = 200):
    owner_only(request)
    from paper_trading import chartlab as C
    if not C.enabled():
        return _off()
    rows, sm = C.log_rows(min(max(limit, 1), 500))
    return {"ok": True, "enabled": True, "rows": rows, "summary": sm, "label": C.LABEL, "paper_only": True}
