"""Master plan V4 U1 + U3: small READ-ONLY endpoints for the "Aaj ka haal" home and the Reports view. Behind login like every /api/
path (sindhu_web/security.py). Paper trading only; nothing here changes any state except creating the empty report table on first read.

GET /api/v4/aaj                    today's numbers (PKT day so far), cached 20 s
GET /api/v4/daily-reports          saved daily Hinglish reports, newest first
GET /api/v4/daily-reports/preview  today's report text as it would look right now (not saved, not sent)"""
import threading
import time

from fastapi import APIRouter

router = APIRouter()
_TTL_S = 20
_cache = {"at": 0.0, "data": None}
_lock = threading.Lock()


def _meta():
    from paper_trading import daily_hinglish_report as dr
    return {"owner_chat_set": dr.owner_chat_set(), "send_allowed": dr.send_allowed(),
            "report_time": "18:30 UTC (23:30 PKT)", "mission_target_usd": dr.MISSION_TARGET_USD}


@router.get("/api/v4/aaj")
def aaj(refresh: bool = False):
    from paper_trading import daily_hinglish_report as dr
    now = time.time()
    with _lock:
        if not refresh and _cache["data"] is not None and now - _cache["at"] < _TTL_S:
            return {**_cache["data"], "cached": True}
    data = {**dr.collect(), **_meta()}
    with _lock:
        _cache.update(at=time.time(), data=data)
    return {**data, "cached": False}


@router.get("/api/v4/daily-reports")
def daily_reports(limit: int = 30):
    from paper_trading import daily_hinglish_report as dr
    try:
        rows = dr.list_reports(limit)
    except Exception as e:
        return {"ok": False, "error": type(e).__name__, "reports": [], **_meta()}
    return {"ok": True, "reports": rows, **_meta()}


@router.get("/api/v4/daily-reports/preview")
def daily_report_preview():
    from paper_trading import daily_hinglish_report as dr
    d = dr.collect()
    return {"ok": True, "text": dr.render_text(d), "data": d, "saved": False, "sent": False, **_meta()}


@router.get("/api/v4/confidence-display")
def confidence_display():
    """V4 R5: whether the UI may show the confidence figure (hidden unless a stored out-of-sample AUC >= 0.55 exists AND the owner un-hid it)."""
    from paper_trading import confidence_display as cd
    return cd.status()
