"""Master plan V4 M1: read-only Mission API (behind the login session like every other /api route). Paper trading only."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/api/v4/mission")
def mission_status():
    from paper_trading import mission
    try:
        return mission.status()
    except Exception as exc:          # fail-soft: the page shows NOT VERIFIED instead of breaking
        return {"label": mission.PAPER_LABEL, "truth": mission.TRUTH, "target_usd": mission.target_usd(),
                "status": mission.NV, "why": type(exc).__name__, "paper_only": True}
