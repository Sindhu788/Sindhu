"""SINDHU DEMO server. Same UI as MAIN (MAIN's own static files, served by MAIN's own sindhu_web/assets.py), with NO real data and NO
control power.

What this process never does: import the database layer, Supabase, the Telegram bot, exchange/market scanners, schedulers or research
jobs (see tests/test_demo_mirror.py::test_forbidden_modules_not_imported). Data endpoints answer with empty structures
(demo_mirror/provider.py); every write endpoint answers 403 "Demo mode: read only"; login accepts only guest1..guest5.

Start:   DEMO_MODE=1 python -m uvicorn demo_mirror.main:app --host 0.0.0.0 --port $PORT
Refuses to start when DEMO_MODE != 1 or when any real-system variable exists (names only are logged)."""
import hashlib
import hmac
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response

from demo_mirror import guard
from demo_mirror.guests import SESSION_SECONDS, GuestStore
from demo_mirror.provider import EmptyProvider
from sindhu_web import assets

HERE = Path(__file__).resolve().parent
SESSION_COOKIE = "sindhu_demo_session"
CSRF_COOKIE = "sindhu_login_csrf"
READ_ONLY = {"detail": "Demo mode: read only"}
HEADERS = {"X-Robots-Tag": "noindex, nofollow, noarchive", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
           "X-Frame-Options": "DENY", "Cache-Control": "no-store", "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
           # the browser may talk to THIS origin only: no live-market feed, no analytics, no third-party script can load
           "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; "
                                      "connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"}
INJECT_HEAD = '<meta name="robots" content="noindex,nofollow"><link rel="stylesheet" href="/demo/overlay.css">'
INJECT_BODY = '<script src="/demo/overlay.js" defer></script>'
EMPTY_404 = PlainTextResponse("Not found", status_code=404)


def _client_ip(request):
    """Render's proxy APPENDS the real address to X-Forwarded-For: the LAST entry cannot be faked by the visitor."""
    xff = [x.strip() for x in (request.headers.get("x-forwarded-for") or "").split(",") if x.strip()]
    return xff[-1] if xff else (request.client.host if request.client else "?")


def _https(request):
    return request.headers.get("x-forwarded-proto", request.url.scheme) == "https"


def _same_origin(request):
    origin = request.headers.get("origin")
    if origin is None:
        return request.headers.get("sec-fetch-site", "same-origin") in ("same-origin", "none")
    host = request.headers.get("x-forwarded-host") or request.headers.get("host", "")
    return origin.split("://", 1)[-1].rstrip("/") == host


def _csrf_ok(request):
    """Double-submit token, enforced for browsers (they always send Origin or Sec-Fetch-Site). Same rule as MAIN's login."""
    h = request.headers
    if "origin" not in h and "sec-fetch-site" not in h:
        return True
    if not _same_origin(request):
        return False
    cookie, header = request.cookies.get(CSRF_COOKIE, ""), h.get("x-login-csrf", "")
    return bool(cookie) and hmac.compare_digest(cookie.encode(), header.encode())


_REAL_HOST = re.compile(r"https?://[A-Za-z0-9.-]*onrender\.com", re.I)
_scrub_cache = {}


def _v2_asset(path):
    """True for the hashed URL of a file the signed-in UI needs: css, vendor (fonts, chart libraries), the bundles and the old
    dashboard's own scripts (/legacy). Scripts are served through _scrubbed(): any real service address in them is removed."""
    manifest = assets.state()[0]
    for logical, e in manifest.items():
        if e["url"] == path:
            return logical.startswith(("css/", "vendor/", "js/")) or logical in (assets.BUNDLE_NAME, assets.LOGIN_BUNDLE_NAME)
    return False


def _scrubbed(request, path):
    """MAIN's own asset response, except that a script containing a real onrender.com address (the old dashboard's default cloud URL)
    is served with that address removed (uncompressed; cached per content hash). Everything else goes through MAIN's serve()."""
    e = assets.state()[1].get("/assets/" + path)
    if e is None or not e["logical"].endswith(".js"):
        return assets.serve(request, path)
    key = e["hash"]
    if key not in _scrub_cache:
        data = e["data"] if e["data"] is not None else assets._read(e["logical"])
        txt = data.decode("utf-8", "replace") if isinstance(data, (bytes, bytearray)) else str(data)
        _scrub_cache[key] = _REAL_HOST.sub("", txt).encode("utf-8") if _REAL_HOST.search(txt) else None
    if _scrub_cache[key] is None:
        return assets.serve(request, path)
    return Response(_scrub_cache[key], media_type=e["type"], headers={"Cache-Control": assets.IMMUTABLE, "ETag": f'"{key}-d"', "X-Content-Type-Options": "nosniff"})


def create_app(environ=None, store=None, provider=None):
    guard.assert_demo_env(environ)
    guests = store or GuestStore(environ)
    data = provider or EmptyProvider()
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.state.guests = guests

    def signed_in(request):
        return guests.session(request.cookies.get(SESSION_COOKIE))

    def page(name, extra=None, html=None):
        html = (html if html is not None else assets.render_html(name, extra)).replace(assets.build_tag(), "demo")
        html = html.replace("</head>", INJECT_HEAD + "</head>", 1).replace("</body>", INJECT_BODY + "</body>", 1)
        return HTMLResponse(html, headers={"Cache-Control": "no-cache"})

    @app.middleware("http")
    async def _guard(request: Request, call_next):
        path = request.url.path
        try:
            if request.method not in ("GET", "HEAD", "OPTIONS") and path.startswith("/api/") and path not in ("/api/auth/login", "/api/auth/logout"):
                resp = JSONResponse(READ_ONLY, status_code=403)           # backend read-only, whatever the UI does
            elif path.startswith("/assets/") and not (assets.is_public(path) or (signed_in(request) and _v2_asset(path))):
                resp = EMPTY_404          # signed-out: login files only; signed-in: the v2 UI only (the old dashboard's JS names real services)
            else:
                resp = await call_next(request)
        except Exception:                                                 # no stack trace, no internals, ever
            resp = JSONResponse({"detail": "internal error"}, status_code=500)
        for k, v in HEADERS.items():
            if k != "Cache-Control" or "cache-control" not in resp.headers:
                resp.headers[k] = v
        if _https(request):
            resp.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        return resp

    # ---------------------------------------------------------------- public
    @app.get("/health")
    def health():
        return {"status": "ok", "mode": "demo"}

    @app.api_route("/robots.txt", methods=["GET", "HEAD"])
    def robots():
        return PlainTextResponse(assets.ROBOTS_TXT)

    @app.get("/demo/overlay.js")
    def overlay_js():
        return FileResponse(HERE / "static" / "overlay.js", media_type="text/javascript; charset=utf-8", headers={"Cache-Control": "no-cache"})

    @app.get("/demo/overlay.css")
    def overlay_css():
        return FileResponse(HERE / "static" / "overlay.css", media_type="text/css; charset=utf-8", headers={"Cache-Control": "no-cache"})

    @app.get("/assets/{path:path}")
    def _assets(request: Request, path: str):
        return _scrubbed(request, path)

    @app.get("/login")
    def login_page(request: Request):
        if signed_in(request):
            return RedirectResponse("/")
        return page("login.html")

    @app.get("/")
    def index(request: Request):
        if not signed_in(request):
            return RedirectResponse("/login")
        return page("app2.html")

    @app.get("/legacy")
    def legacy(request: Request):
        """The old dashboard, exactly as MAIN serves it (same file, same renderer) + the demo banner; its data calls get empty answers."""
        if not signed_in(request):
            return RedirectResponse("/login")
        return page("index.html", html=assets.legacy_response(True).body.decode("utf-8"))

    # ---------------------------------------------------------------- auth (same contract as MAIN's /api/auth/*)
    @app.get("/api/auth/csrf")
    def auth_csrf(request: Request):
        token = secrets.token_urlsafe(24)
        resp = JSONResponse({"csrf": token})
        resp.set_cookie(CSRF_COOKIE, token, httponly=True, samesite="strict", secure=_https(request), max_age=7200, path="/api/auth")
        return resp

    @app.get("/api/auth/status")
    def auth_status(request: Request):
        s = signed_in(request)
        exp = datetime.fromtimestamp(s[1], tz=timezone.utc).isoformat() if s else None      # ISO string, like MAIN (the UI parses it)
        return {"configured": True, "logged_in": bool(s), "session_expires_at": exp}

    @app.post("/api/auth/login")
    async def auth_login(request: Request):
        soft = request.headers.get("x-login-soft") == "1"

        def deny(status, detail):
            if soft:                                                       # the login page expects 200 + ok:false (no console noise)
                return JSONResponse({"ok": False, "status": status, "detail": detail})
            return JSONResponse({"detail": detail}, status_code=status)

        if not _csrf_ok(request):
            return deny(403, "This page expired. Reload it and try again.")
        try:
            body = await request.json()
            body = body if isinstance(body, dict) else {}
        except Exception:
            body = {}
        user = str(body.get("username") or "")
        ip = _client_ip(request)
        if guests.locked(ip, user.strip().lower()):
            return deny(429, "Too many failed sign-in attempts. Wait 15 minutes and try again.")
        token = guests.login(user, str(body.get("password") or ""), ip)
        if not token:
            return deny(401, "Incorrect username or password.")
        resp = JSONResponse({"ok": True})
        old = request.cookies.get(SESSION_COOKIE)
        if old:
            guests.logout(old)                                             # session rotation
        resp.set_cookie(SESSION_COOKIE, token, httponly=True, samesite="lax", secure=_https(request), max_age=SESSION_SECONDS, path="/")
        return resp

    @app.post("/api/auth/logout")
    def auth_logout(request: Request):
        if not _same_origin(request):
            return JSONResponse({"detail": "This page expired. Reload it and try again."}, status_code=403)
        guests.logout(request.cookies.get(SESSION_COOKIE))
        resp = JSONResponse({"ok": True})
        resp.delete_cookie(SESSION_COOKIE, path="/")
        return resp

    # ---------------------------------------------------------------- data: empty structures only
    @app.get("/api/token")
    def api_token(request: Request):
        if not signed_in(request):
            return JSONResponse({"detail": "Login required"}, status_code=401)
        return {"token": "demo"}                                           # not a credential: every write is refused anyway

    @app.get("/health/details")
    def health_details(request: Request):
        if not signed_in(request):
            return JSONResponse({"detail": "Login required"}, status_code=401)
        return {}                                                          # System page reads this; empty = "nothing to report"

    @app.get("/api/{rest:path}")
    def api_get(request: Request, rest: str):
        if not signed_in(request):
            return JSONResponse({"detail": "Login required"}, status_code=401)
        shape = data.get("/api/" + rest)
        if shape is None:
            return EMPTY_404
        return JSONResponse(shape)

    @app.exception_handler(404)
    async def _nf(request, exc):
        return EMPTY_404

    @app.exception_handler(405)
    async def _na(request, exc):
        return EMPTY_404

    return app


