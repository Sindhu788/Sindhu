"""Master plan V3 X08: GET /api/strategies/correlation (read-only; behind login like every /api route)."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/api/strategies/correlation")
def strategy_correlation(refresh: bool = False):
    from paper_trading import strategy_corr_runtime as rt
    try:
        rep = rt.cached(force=bool(refresh))
    except Exception as e:
        return {"ok": False, "error": type(e).__name__, "strategies": [], "windows": {}}
    return {"ok": True, **rep}
