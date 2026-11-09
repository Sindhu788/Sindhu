"""Master plan V4 D2: read-only session statistics API (mounted through reports_v3's router, so it sits behind the login session)."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/api/v4/session-stats")
def session_stats(days: int = 90):
    from paper_trading import session_stats as ss
    days = max(1, min(int(days), 365))
    try:
        return ss.report(days=days)
    except Exception as exc:        # fail-soft: the page shows NOT VERIFIED instead of breaking
        return {"status": "NOT VERIFIED", "why": type(exc).__name__, "paper_only": True}
