"""Narrow server-to-server bridge for the SINDHU Intelligence demo website. Only the demo server calls it (the browser never does).

POST /api/demo-bridge/verify         {username, password, ip?}  -> {valid, expires_at}
POST /api/demo-bridge/session-check  {username, event?}         -> {valid, expires_at}
Auth: header X-Demo-Bridge-Secret must equal env DEMO_BRIDGE_SECRET (constant-time compare). No env -> 503 (bridge off).
Nothing else is ever returned. Rate limited (per caller IP and globally). Every call is audited in demo_guest_events."""
import hmac
import os
import threading
import time

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

router = APIRouter()
BASE = "/api/demo-bridge"
RATE_PER_MIN = 120
_hits = {}
_lock = threading.Lock()


def _ip(request):
    return (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "") or "").split(",")[0].strip()


def _rate_ok(key, limit=None, window=60.0):
    limit = RATE_PER_MIN if limit is None else limit
    now = time.time()
    with _lock:
        q = [t for t in _hits.get(key, []) if now - t < window]
        if len(q) >= limit:
            _hits[key] = q
            return False
        q.append(now)
        _hits[key] = q
        return True


def _reset_for_tests():
    with _lock:
        _hits.clear()


def _out(valid, expires_at=None, status=200):
    return JSONResponse({"valid": bool(valid), "expires_at": expires_at}, status_code=status, headers={"Cache-Control": "no-store"})


def _auth(request):
    want = os.environ.get("DEMO_BRIDGE_SECRET", "")
    if len(want) < 32:
        return _out(False, None, 503)
    got = request.headers.get("x-demo-bridge-secret", "")
    if not hmac.compare_digest(got.encode(), want.encode()):
        return _out(False, None, 401)
    if not _rate_ok(("ip", _ip(request))) or not _rate_ok(("all",), RATE_PER_MIN * 3):
        return _out(False, None, 429)
    return None


async def _body(request):
    try:
        b = await request.json()
        return b if isinstance(b, dict) else {}
    except Exception:
        return {}


@router.post(BASE + "/verify")
async def verify(request: Request):
    err = _auth(request)
    if err is not None:
        return err
    b = await _body(request)
    from starlette.concurrency import run_in_threadpool
    from paper_trading import web_guests as W
    try:
        r = await run_in_threadpool(W.verify, b.get("username"), b.get("password"), str(b.get("ip") or "")[:64] or None)
    except Exception:
        return _out(False, None, 503)
    return _out(r["valid"], r["expires_at"])


@router.post(BASE + "/session-check")
async def session_check(request: Request):
    err = _auth(request)
    if err is not None:
        return err
    b = await _body(request)
    from starlette.concurrency import run_in_threadpool
    from paper_trading import web_guests as W
    ev = "logout" if b.get("event") == "logout" else None
    try:
        r = await run_in_threadpool(W.session_check, b.get("username"), ev)
    except Exception:
        return _out(False, None, 503)
    return _out(r["valid"], r["expires_at"])
