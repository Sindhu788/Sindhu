"""P13: owner-only Portfolio Lab data (PAPER ONLY, read-only). Guests 403; the QA link may GET. Starts the record-only shadow tracker thread."""
import json
import os

from fastapi import APIRouter, Request

from sindhu_web.api.school_v6 import owner_only

router = APIRouter()
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_RES = os.path.join(_ROOT, "docs", "backtests", "results")


def _json(name):
    try:
        return json.load(open(os.path.join(_RES, name), encoding="utf-8"))
    except Exception:
        return None


try:
    from paper_trading import p13_shadow as _sh
    _sh.start_thread()
except Exception:
    pass


@router.get("/api/p13/lab")
def lab(request: Request):
    owner_only(request)
    from paper_trading import p13_shadow as sh
    hist = {}
    try:
        hist = sh.history()
    except Exception:
        hist = {}
    p12 = _json("p12_lockbox.json") or {}
    return {"paper_only": True, "frozen": sh.FROZEN, "constraints": {"min_notional": sh.MIN_NOTIONAL, "lot_step": sh.STEP, "band": sh.BAND, "fee": sh.FEE, "slippage": sh.SLIP},
            "tracker": hist, "p12_verdicts": _json("p12_verdicts.json"), "p12_lockbox": {k: (v.get("main") if isinstance(v, dict) else v) for k, v in (p12.get("results") or {}).items()},
            "p12_baselines": p12.get("baselines"), "p13": _json("p13_summary.json")}
