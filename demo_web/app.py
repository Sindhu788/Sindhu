"""SINDHU Intelligence demo website (separate Render service). Serves the static frontend, guest login / logout, its own session
cookie, and SYNTHETIC sample data. It holds no database key, no Telegram token and no address that reaches the browser:
the only outside call is server-to-server to the real server's narrow bridge (verify / session-check -> {valid, expires_at}).

Env (names only): DEMO_BRIDGE_URL (server side only), DEMO_BRIDGE_SECRET, DEMO_RECHECK_SECONDS (default 60, max 60),
DEMO_SESSION_MAX_SECONDS (default 7200)."""
import hmac
import json
import os
import secrets
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response

import sample

HERE = Path(__file__).resolve().parent
STATIC = HERE / "static"
COOKIE, CSRF_COOKIE = "sid", "csrf"
GENERIC_FAIL = "login_failed"
FILES = {"/": ("index.html", "text/html; charset=utf-8", "no-store"), "/app.js": ("app.js", "text/javascript; charset=utf-8", "public, max-age=600"),
         "/app.css": ("app.css", "text/css; charset=utf-8", "public, max-age=600"), "/icon.svg": ("icon.svg", "image/svg+xml", "public, max-age=86400"),
         "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json", "public, max-age=86400")}
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; "
       "manifest-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests")
SEC_HEADERS = {"Content-Security-Policy": CSP, "Strict-Transport-Security": "max-age=63072000; includeSubDomains",
               "X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
               "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()",
               "X-Robots-Tag": "noindex, nofollow", "Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Resource-Policy": "same-origin"}

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
_sessions = {}
_fails = {}
_hits = {}
_lock = threading.Lock()


def recheck_seconds():
    try:
        return max(1, min(60, int(os.environ.get("DEMO_RECHECK_SECONDS", "60"))))
    except ValueError:
        return 60


def session_max():
    try:
        return max(60, min(7200, int(os.environ.get("DEMO_SESSION_MAX_SECONDS", "7200"))))
    except ValueError:
        return 7200


def now_utc():
    return datetime.now(timezone.utc)


# ------------------------------------------------------------------ bridge client (server-to-server only)
def bridge(path, payload):
    """-> {'valid': bool, 'expires_at': str|None} or raises ConnectionError."""
    url = os.environ.get("DEMO_BRIDGE_URL", "").rstrip("/")
    sec = os.environ.get("DEMO_BRIDGE_SECRET", "")
    if not url or not sec:
        raise ConnectionError("bridge not configured")
    req = urllib.request.Request(url + "/api/demo-bridge/" + path, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "X-Demo-Bridge-Secret": sec, "User-Agent": "sindhu-demo"})
    try:
        with urllib.request.urlopen(req, timeout=75) as r:
            d = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise ConnectionError(f"bridge http {e.code}")
    except Exception as e:
        raise ConnectionError(type(e).__name__)
    return {"valid": d.get("valid") is True, "expires_at": d.get("expires_at")}


# ------------------------------------------------------------------ rate limits + lockout
def _rate(key, limit, window=60.0):
    now = time.time()
    with _lock:
        q = [t for t in _hits.get(key, []) if now - t < window]
        ok = len(q) < limit
        if ok:
            q.append(now)
        _hits[key] = q
        return ok


def _locked(key):
    with _lock:
        f = _fails.get(key)
        return bool(f and f.get("until", 0) > time.time())


def _fail(key):
    """Progressive lockout: 10 fails in 30 min -> 15 min lock, then doubling (max 4 h)."""
    now = time.time()
    with _lock:
        f = _fails.setdefault(key, {"n": 0, "first": now, "locks": 0, "until": 0})
        if now - f["first"] > 1800:
            f.update(n=0, first=now)
        f["n"] += 1
        if f["n"] >= 10:
            f["locks"] += 1
            f["until"] = now + min(4 * 3600, 900 * (2 ** (f["locks"] - 1)))
            f.update(n=0, first=now)


def _reset_for_tests():
    with _lock:
        _sessions.clear()
        _fails.clear()
        _hits.clear()


def _ip(request):
    """Client IP for rate limits. Render's proxy APPENDS the real address to X-Forwarded-For, so the LAST entry is the one a visitor
    cannot fake (the first entry is whatever the visitor sent)."""
    xff = [x.strip() for x in (request.headers.get("x-forwarded-for") or "").split(",") if x.strip()]
    return xff[-1] if xff else (request.client.host if request.client else "")


# ------------------------------------------------------------------ responses
@app.middleware("http")
async def headers(request: Request, call_next):
    try:
        resp = await call_next(request)
    except Exception:
        resp = JSONResponse({"ok": False, "error": "server_error"}, status_code=500)
    for k, v in SEC_HEADERS.items():
        resp.headers[k] = v
    if request.url.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


def j(data, status=200):
    return JSONResponse({"ok": status < 400, "data": data if status < 400 else None, "error": None if status < 400 else data}, status_code=status)


def _set_cookie(resp, name, value, max_age, http_only=True):
    resp.set_cookie(name, value, max_age=max_age, httponly=http_only, secure=True, samesite="strict", path="/")


def _csrf_ok(request):
    c = request.cookies.get(CSRF_COOKIE, "")
    h = request.headers.get("x-csrf-token", "")
    if not c or not h or not hmac.compare_digest(c, h):
        return False
    origin = request.headers.get("origin")
    if origin and origin.split("://", 1)[-1] != request.headers.get("host", ""):
        return False
    return True


# ------------------------------------------------------------------ session handling
def _session(request):
    """-> session dict or None. Re-checks the guest with the bridge at most every DEMO_RECHECK_SECONDS; expiry is enforced here."""
    sid = request.cookies.get(COOKIE, "")
    if not sid:
        return None
    with _lock:
        s = _sessions.get(sid)
    if not s:
        return None
    now = now_utc()
    if now >= s["ends_at"]:
        _end(sid)
        return None
    if (now - s["checked_at"]).total_seconds() >= recheck_seconds():
        try:
            r = bridge("session-check", {"username": s["username"]})
        except ConnectionError:
            if (now - s["checked_at"]).total_seconds() > 2 * recheck_seconds():      # cannot confirm for 2 periods -> fail closed
                _end(sid)
                return None
            return s
        if not r["valid"]:
            _end(sid)
            return None
        exp = _parse(r["expires_at"])
        with _lock:
            s["checked_at"] = now
            if exp:
                s["ends_at"] = min(exp, s["started_at"] + timedelta(seconds=session_max()))
    return s


def _end(sid):
    with _lock:
        _sessions.pop(sid, None)


def _parse(s):
    try:
        d = datetime.fromisoformat(str(s))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def _public(s):
    return {"signed_in": True, "username": s["username"], "ends_at": s["ends_at"].isoformat(), "seconds_left": max(0, int((s["ends_at"] - now_utc()).total_seconds())),
            "recheck_seconds": recheck_seconds()}


# ------------------------------------------------------------------ routes: static
def _static(path):
    name, ctype, cache = FILES[path]
    return FileResponse(STATIC / name, media_type=ctype, headers={"Cache-Control": cache})


@app.get("/")
def index():
    return _static("/")


@app.get("/app.js")
def appjs():
    return _static("/app.js")


@app.get("/app.css")
def appcss():
    return _static("/app.css")


@app.get("/icon.svg")
def icon():
    return _static("/icon.svg")


@app.get("/manifest.webmanifest")
def manifest():
    return _static("/manifest.webmanifest")


@app.get("/robots.txt")
def robots():
    return PlainTextResponse("User-agent: *\nDisallow: /\n")


@app.get("/healthz")
def healthz():
    return PlainTextResponse("ok")


# ------------------------------------------------------------------ routes: auth
@app.get("/api/csrf")
def csrf():
    tok = secrets.token_urlsafe(32)
    resp = j({"token": tok})
    _set_cookie(resp, CSRF_COOKIE, tok, 3600)
    return resp


@app.post("/api/login")
async def login(request: Request):
    if not _csrf_ok(request):
        return j("csrf", 403)
    try:
        b = await request.json()
        b = b if isinstance(b, dict) else {}
    except Exception:
        b = {}
    user = str(b.get("username") or "").strip().lower()[:40]
    pw = str(b.get("password") or "")[:200]
    ip = _ip(request)
    if _locked(("ip", ip)) or _locked(("user", user)):
        return j("too_many", 429)
    if not _rate(("ip", ip), 5) or not _rate(("user", user), 5):
        return j("too_many", 429)
    if not user or not pw:
        _fail(("ip", ip))
        return j(GENERIC_FAIL, 401)
    try:
        r = bridge("verify", {"username": user, "password": pw, "ip": ip})
    except ConnectionError:
        return j("unavailable", 503)
    exp = _parse(r["expires_at"]) if r["valid"] else None
    if not exp or exp <= now_utc():
        _fail(("ip", ip))
        _fail(("user", user))
        return j(GENERIC_FAIL, 401)
    now = now_utc()
    sid = secrets.token_urlsafe(32)
    s = {"username": user, "started_at": now, "checked_at": now, "ends_at": min(exp, now + timedelta(seconds=session_max()))}
    with _lock:
        _sessions[sid] = s
    resp = j(_public(s))
    _set_cookie(resp, COOKIE, sid, max(60, int((s["ends_at"] - now).total_seconds())))
    return resp


@app.post("/api/logout")
def logout(request: Request):
    if not _csrf_ok(request):
        return j("csrf", 403)
    sid = request.cookies.get(COOKIE, "")
    with _lock:
        s = _sessions.pop(sid, None)
    if s:
        try:
            bridge("session-check", {"username": s["username"], "event": "logout"})
        except ConnectionError:
            pass
    resp = j({"logged_out": True})
    resp.delete_cookie(COOKIE, path="/")
    return resp


@app.get("/api/me")
def me(request: Request):
    s = _session(request)
    return j(_public(s)) if s else j({"signed_in": False})      # 200: no console error on the login page


# ------------------------------------------------------------------ routes: synthetic data (session required)
def _data(request, fn, *args):
    if not _session(request):
        return j("unauthorized", 401)
    try:
        return j(fn(*args))
    except KeyError:
        return j("not_found", 404)


@app.get("/api/data/home")
def d_home(request: Request):
    return _data(request, sample.home)


@app.get("/api/data/cells")
def d_cells(request: Request):
    return _data(request, sample.cells)


@app.get("/api/data/cells/{cid}")
def d_cell(cid: str, request: Request):
    return _data(request, sample.cell, cid[:20].lower())


@app.get("/api/data/experiments")
def d_exps(request: Request):
    return _data(request, sample.experiments)


@app.get("/api/data/results")
def d_results(request: Request):
    return _data(request, sample.results)


@app.get("/api/data/events")
def d_events(request: Request, page: int = 1):
    return _data(request, sample.events, max(1, min(page, 100)))


@app.get("/api/data/health")
def d_health(request: Request):
    return _data(request, sample.health)


@app.exception_handler(404)
async def not_found(request, exc):
    return JSONResponse({"ok": False, "error": "not_found"}, status_code=404)


@app.exception_handler(405)
async def not_allowed(request, exc):
    return JSONResponse({"ok": False, "error": "not_found"}, status_code=404)
