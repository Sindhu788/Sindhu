"""Lightweight protection appropriate for a single-user local/LAN tool --
not full auth infrastructure. Read-only GET requests are always open (so
phones/tablets on the same network can view dashboards without friction);
any state-changing request must carry the token this server generated for
itself on first run, which the frontend picks up automatically from the
page it was served."""

import ipaddress
import json
import os
import secrets
from datetime import datetime, timezone

from fastapi import Request
from fastapi.responses import JSONResponse, PlainTextResponse, RedirectResponse
from starlette.routing import Match

from data_engine.config import env_flag
from data_engine.paths import CONFIG_DIR, ensure_folders
from sindhu_web import auth

_TOKEN_PATH = os.path.join(CONFIG_DIR, "api_token.json")
_TOKEN_CLOUD_SETTING_KEY = "api_token"

_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
_EXEMPT_PATHS = {"/", "/api/token"}

# Master Task 2, Part 5: the login page itself and everything it needs to
# function BEFORE a session exists -- must stay reachable while logged out.
# "/" is deliberately NOT here: index() in server.py decides whether "/"
# serves the dashboard or redirects to /login based on session state, so
# the dashboard's own HTML is never handed out to a logged-out request.
#
# "/health" (lightweight cloud runner only -- see cloud_runtime/app.py) is
# here so an external uptime pinger (e.g. cron-job.org, hitting it every
# few minutes to stop a free-tier host from sleeping the app after 15
# minutes of inactivity) never needs credentials. It reveals nothing
# beyond "the process is up" -- no trading data, no settings, not even
# whether an account has been configured yet.
# Master Task Expansion, Part 1: /strategy-sync/push is a machine-to-machine
# endpoint (a local sync script pushing a strategy config to this cloud
# deployment) -- it has no browser session to log in with, so it is
# exempted here and instead gated by its own X-Sindhu-Sync-Secret header
# (see paper_trading/strategy_sync.py's receive_synced_strategy()), a
# wholly separate secret from both the login session and the X-Sindhu-Token
# below. A wrong/missing secret there returns 401 before the payload is
# ever touched -- exempting this one path from the LOGIN gate does not
# loosen that check at all.
# Login v3 (privacy): /health/details and the old public sign-in scene data are NOT here any more (details need a session; the scene
# endpoint is gone). robots.txt is public and says "Disallow: /".
_LOGIN_EXEMPT_PATHS = {"/login", "/api/auth/status", "/api/auth/setup", "/api/auth/login", "/api/auth/csrf", "/health", "/robots.txt",
                        "/api/paper-trading/strategy-sync/push",
                        # Master Task Expansion, Part 2: the LOCAL machine's cloud-aware
                        # auto-stop scheduler polls this from outside any browser session,
                        # same reasoning as strategy-sync/push above -- gated by the SAME
                        # X-Sindhu-Sync-Secret header/secret instead of a login session.
                        "/api/paper-trading/cloud-status-for-auto-stop",
                        "/api/ops/settings-snapshot-sync",
                        # Phase 7 Item 25: the LOCAL machine's dashboard-load sync health
                        # check fetches this to diff against its own strategy library --
                        # same X-Sindhu-Sync-Secret gate as strategy-sync/push above, no
                        # browser session available for a scheduled/background check either.
                        "/api/paper-trading/strategy-sync/cloud-state",
                        # 2026-09-13: same reasoning as /health above -- a real, credential-
                        # independent network reachability test (paper_trading.telegram_bot.
                        # check_telegram_reachability) needs to be callable without a browser
                        # session so it can be verified directly (e.g. via curl) from outside
                        # the app, and it reveals nothing sensitive (no token, no channel id,
                        # just reachable yes/no + latency).
                        "/api/paper-trading/telegram/network-check"}

# A valid session cookie is a stronger signal than the X-Sindhu-Token
# header below (which exists to distinguish a real browser request from a
# random LAN script) -- these two endpoints are meaningless without
# already being logged in, so they still go through the session check
# above like any other request, they just don't ALSO need the separate
# token header on top of that.
_SESSION_AUTHENTICATES_PATHS = {"/api/auth/logout", "/api/auth/change-password"}


# Lightweight cloud runner support: on the local laptop this stays exactly
# what it always was -- LAN-only, unconditionally. A cloud deployment (e.g.
# Railway) is reached over the real internet by definition, so the LAN
# check would refuse every single visitor including the CEO -- there is no
# "same WiFi network" concept once the app is on a public host. Setting
# SINDHU_CLOUD_MODE=1 (an explicit, separate flag from DATABASE_URL/
# SINDHU_LIVE_CANDLES, so accidentally setting one of THOSE locally for
# testing can never also loosen this) is the ONLY way to bypass the LAN
# check, and it bypasses ONLY the LAN check -- the login-session gate right
# below this in the middleware still runs unconditionally either way, so a
# cloud deployment is never reachable by anyone who hasn't logged in.
CLOUD_MODE = env_flag("SINDHU_CLOUD_MODE")


def _is_lan_client(host):
    """True for loopback (same machine) or any private LAN range
    (192.168.x.x, 10.x.x.x, 172.16-31.x.x) -- i.e. "same WiFi network".
    Anything else (a real internet address) is refused outright.

    Bypassed entirely when CLOUD_MODE is on (see above) -- the login page
    becomes the sole access control in that case, exactly as Step 1 of the
    Railway deployment task requires."""
    if CLOUD_MODE:
        return True
    if not host:
        return False
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    return ip.is_loopback or ip.is_private


def get_or_create_token():
    """Master Task 3, Phase 0.3: on a host with DATABASE_URL set (Postgres),
    this is persisted in the cloud_settings table instead of the local file
    below -- the local file lives on Render's ephemeral filesystem, wiped on
    every restart/redeploy/sleep-wake. A browser tab that already cached the
    old token in localStorage would then send a now-invalid X-Sindhu-Token
    on every state-changing request (Start/Stop Engine, Dry Run toggle,
    ...), which the server correctly rejects with 401 -- from the CEO's
    side this looked exactly like "the buttons don't respond." Same
    Postgres-backed persistence pattern already used for login credentials/
    sessions and Paper Trading settings (see paper_trading/config.py's
    identical comment). Local laptop behavior (DATABASE_URL unset) is
    completely unchanged."""
    from data_engine import db_backend, storage

    if db_backend.IS_POSTGRES:
        saved = storage.get_cloud_setting(_TOKEN_CLOUD_SETTING_KEY)
        if saved and saved.get("token"):
            return saved["token"]
        token = secrets.token_hex(16)
        storage.save_cloud_setting(
            _TOKEN_CLOUD_SETTING_KEY, {"token": token}, datetime.now(timezone.utc).isoformat()
        )
        return token

    ensure_folders()
    if os.path.exists(_TOKEN_PATH):
        with open(_TOKEN_PATH, "r", encoding="utf-8") as f:
            return json.load(f)["token"]
    token = secrets.token_hex(16)
    with open(_TOKEN_PATH, "w", encoding="utf-8") as f:
        json.dump({"token": token}, f)
    return token


from starlette.concurrency import run_in_threadpool


def _matches_any_route(request) -> bool:
    """True when some route or mount of the app matches this path (any method). Pure in-memory regex matching, no I/O.
    If the app's routes cannot be read (unusual test setups), fail open: treat the path as known so nothing is newly blocked."""
    app = request.scope.get("app")
    routes = getattr(getattr(app, "router", None), "routes", None)
    if not routes:
        return True
    scope = dict(request.scope)
    scope["method"] = "GET"
    try:
        for route in routes:
            match, _ = route.matches(scope)
            if match != Match.NONE:
                return True
    except Exception:
        return True
    return False


async def token_guard_middleware(request: Request, call_next):
    path = request.url.path

    # "/health" must survive even a MISCONFIGURED cloud deploy (e.g.
    # SINDHU_CLOUD_MODE not actually set) -- otherwise the one endpoint
    # meant to let the CEO/an uptime pinger diagnose exactly that problem
    # is itself blocked by it, a chicken-and-egg dead end confirmed live:
    # a real deploy had CLOUD_MODE evaluating False and /health returned
    # the SAME "access restricted to the local network" error as every
    # other path, with no way to see cloud_mode's real value without
    # dashboard/log access. Checked BEFORE the LAN gate below (not just
    # the login gate further down) -- it reveals nothing sensitive (no
    # trading data, no settings, not even whether an account exists), so
    # bypassing the LAN check for it unconditionally costs nothing.
    if path in ("/health", "/robots.txt"):     # login v3: /health only says {"status": "ok"}; /health/details needs a session
        return await call_next(request)

    # Master plan A1/S2: a path that matches NO route (bot probes such as /wp-admin, /order, /contact) gets a tiny 404 right here,
    # before the session lookup below. That lookup is a database call: on Cloud every probe used to cost one (and a thread waiting
    # on a slow database), only to end in a redirect to /login. Known routes behave exactly as before.
    if not _matches_any_route(request):                  # login v3: the same plain 404 for everyone, no page, no framework text
        return PlainTextResponse("Not found", status_code=404, headers={"Cache-Control": "no-store"})

    if request.scope.get("sx_guest_ok"):         # Prompt 2: private_access.middleware already vetted this read-only guest request
        return await call_next(request)

    client_host = request.client.host if request.client else None
    if not _is_lan_client(client_host):
        return JSONResponse({"detail": "access restricted to the local network"}, status_code=403)

    if request.scope.get("sx_mobile"):           # Mobile P1: set only by private_access for /api/mobile/v1/*, /internal/*, /api/demo-bridge/*, /privacy
        return await call_next(request)          # (each of those routes checks its own bearer token / cron secret / is public)

    # Master Task 2, Part 5: the login gate. Unlike the token check below
    # (which only ever guarded state-changing requests), this applies to
    # EVERY method including GET -- no dashboard page and no API response
    # is handed out to a request without a valid session. "/" is
    # deliberately excluded here: server.py's index() itself decides
    # whether to serve the dashboard or redirect to /login, so the
    # dashboard's own HTML is still never reached without a session, it's
    # just decided one layer up. Static files stay reachable (app.js/
    # app.css are code, not data -- serving them pre-login leaks nothing,
    # and the login page needs this same static mount available too).
    # Login v3 (privacy): static files are no longer all public -- only the few the sign-in/error pages use (assets.PUBLIC_FILES).
    # Any other /static or /assets file needs a session; without one it is a plain 404, so the app's code cannot be read from outside.
    if path.startswith("/static") or path.startswith("/assets/"):
        from sindhu_web import assets as _a
        if not _a.is_public(path) and not await run_in_threadpool(auth.is_valid_session, request.cookies.get(auth.SESSION_COOKIE)):
            return PlainTextResponse("Not found", status_code=404, headers={"Cache-Control": "no-store"})
    elif path != "/" and path not in _LOGIN_EXEMPT_PATHS:
        session_token = request.cookies.get(auth.SESSION_COOKIE)
        # Blocking DB lookup: run it in the thread pool. Called directly it froze the WHOLE event loop (so /health too) whenever the
        # database was slow or waking up (Day 4 finding).
        if not await run_in_threadpool(auth.is_valid_session, session_token):
            if request.method in _SAFE_METHODS and not path.startswith("/api/") and not path.startswith("/ws"):
                return RedirectResponse(url="/login")
            return JSONResponse({"detail": "login required"}, status_code=401)

    if request.method in _SAFE_METHODS or path in _EXEMPT_PATHS or path in _LOGIN_EXEMPT_PATHS \
            or path in _SESSION_AUTHENTICATES_PATHS \
            or path.startswith("/static") or path.startswith("/ws"):
        return await call_next(request)

    expected = await run_in_threadpool(get_or_create_token)
    provided = request.headers.get("x-sindhu-token")
    if provided != expected:
        return JSONResponse({"detail": "missing or invalid X-Sindhu-Token header"}, status_code=401)
    return await call_next(request)


# ---- master plan V2 LG4: security headers on every HTML response (and nosniff everywhere)
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; "
       "connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'")
# Master plan V4 U6: only the signed-in app page ("/", served after the login check) may also open the exchanges' PUBLIC market-data
# feeds, so the live chart's browser connects to them directly (the server is not loaded). Read-only public data, no keys. The
# sign-in page and every other HTML response keep connect-src 'self' (no exchange name on the public page).
MARKET_FEEDS = ("https://data-api.binance.vision https://api.binance.com wss://data-stream.binance.vision wss://stream.binance.com "
                "https://www.okx.com wss://ws.okx.com:8443")
CSP_APP = CSP.replace("connect-src 'self';", "connect-src 'self' " + MARKET_FEEDS + ";")
_HTML_HEADERS = {"Content-Security-Policy": CSP, "Referrer-Policy": "strict-origin-when-cross-origin",
                 "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()", "X-Frame-Options": "DENY"}


async def security_headers_middleware(request, call_next):
    response = await call_next(request)
    try:
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        # Prompt 2 P2-2: never indexed, cached or referred, on EVERY response (pages, API, errors, redirects)
        response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive, nosnippet"
        if response.headers.get("content-type", "").startswith("text/html"):
            response.headers["Cache-Control"] = "no-store"          # pages are never kept by a browser or proxy
        else:
            response.headers.setdefault("Cache-Control", "no-store")
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers.setdefault("X-Frame-Options", "DENY")
        if response.headers.get("content-type", "").startswith("text/html"):
            app_page = request.url.path == "/" and response.status_code == 200
            for k, v in _HTML_HEADERS.items():
                response.headers.setdefault(k, CSP_APP if app_page and k == "Content-Security-Policy" else v)
    except Exception:
        pass
    return response


def drop_uvicorn_server_header():
    """Login v3 (privacy): remove uvicorn's default "server: uvicorn" response header without changing the start command.
    Called at module level by the app modules, i.e. while uvicorn's Config.load() is importing the app: the headers are already
    computed in that frame's Config, and uvicorn re-reads config.encoded_headers on every tick, so editing them here is enough.
    The start command can also say --no-server-header (render.yaml / Procfile); this covers a dashboard command without it.
    Returns True when a Config was found (False under tests / other servers: nothing to do)."""
    try:
        import sys
        mod = sys.modules.get("uvicorn.config")        # no import here: only act when uvicorn itself is loading this app
        if mod is None:
            return False
        f = sys._getframe(1)
        while f is not None:
            cfg = f.f_locals.get("self")
            if isinstance(cfg, mod.Config):
                cfg.server_header = False
                cfg.encoded_headers = [h for h in getattr(cfg, "encoded_headers", []) if h[0] != b"server"]
                return True
            f = f.f_back
    except Exception:
        pass
    return False
