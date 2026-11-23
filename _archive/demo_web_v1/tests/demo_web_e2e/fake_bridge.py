"""FAKE bridge for local preview and CI end-to-end tests of demo_web (never deployed). Same contract as the real one:
POST /api/demo-bridge/verify and /session-check -> {valid, expires_at}. Test-only admin endpoints add / revoke / expire guests."""
import hmac
import os
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
SECRET = os.environ.get("DEMO_BRIDGE_SECRET", "e2e-only-bridge-secret-not-used-anywhere-else-000")
G = {"guest-river07": {"pw": "oak-river-moon-123", "exp": datetime.now(timezone.utc) + timedelta(hours=1), "revoked": False}}


def _out(valid, exp=None, status=200):
    return JSONResponse({"valid": valid, "expires_at": exp}, status_code=status)


def _ok(req):
    return hmac.compare_digest(req.headers.get("x-demo-bridge-secret", "").encode(), SECRET.encode())


def _valid(g):
    return bool(g) and not g["revoked"] and g["exp"] > datetime.now(timezone.utc)


@app.post("/api/demo-bridge/verify")
async def verify(req: Request):
    if not _ok(req):
        return _out(False, None, 401)
    b = await req.json()
    g = G.get(b.get("username"))
    ok = _valid(g) and g["pw"] == b.get("password")
    return _out(ok, g["exp"].isoformat() if ok else None)


@app.post("/api/demo-bridge/session-check")
async def check(req: Request):
    if not _ok(req):
        return _out(False, None, 401)
    b = await req.json()
    g = G.get(b.get("username"))
    return _out(_valid(g), g["exp"].isoformat() if _valid(g) else None)


@app.post("/admin/add")
async def add(req: Request):
    b = await req.json()
    G[b["username"]] = {"pw": b["password"], "exp": datetime.now(timezone.utc) + timedelta(seconds=int(b.get("seconds", 3600))), "revoked": False}
    return {"ok": True}


@app.post("/admin/revoke")
async def revoke(req: Request):
    b = await req.json()
    if b["username"] in G:
        G[b["username"]]["revoked"] = True
    return {"ok": True}
