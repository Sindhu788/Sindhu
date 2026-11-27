"""Prompt 2 (16 Nov 2026): private entry link, access code and expiring read-only guest links. PAPER ONLY, no trading logic here.

Layers (all FAIL-SAFE: an unset env var never locks the owner out, it only logs a warning):
1. Entry token  env SINDHU_ENTRY_TOKEN (>= 48 URL-safe characters). When set, the real sign-in page is reachable only after opening
   /enter/<token>; everything else that is not signed in answers the SAME neutral 404 as an unknown path. When unset: the old /login
   keeps working (warning in /health/details and to the owner).
2. Access code  env SINDHU_ENTRY_CODE. After the token is accepted a minimal box asks for it (/access); 5 wrong tries per IP and 20
   in total per hour -> 15 minute lockout. When unset the layer is skipped (warning, no lockout).
3. Guest links  /g/<token> + own password, expiring, optional max uses, read-only (server-side allowlist, see GUEST_GET_ALLOW).
No secret is stored or logged: guest tokens are kept as SHA-256 hashes, guest passwords as scrypt hashes, cookies are HMAC-signed.
Times are always UTC (+ PKT = UTC+5 in texts shown to people).
"""
import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone

from fastapi.responses import HTMLResponse, PlainTextResponse

ENTRY_COOKIE = "sx_pass"          # signed: the visitor opened the entry link (+ gave the access code when that layer is on)
STAGE_COOKIE = "sx_stage"         # signed: the entry link was right, now the access-code box is shown (10 minutes)
GUEST_COOKIE = "sx_guest"         # signed guest session (id + expiry); re-checked against the database on every request
GSTAGE_COOKIE = "sx_gstage"       # signed: a valid guest link was opened, now the password box is shown (10 minutes)
MIN_TOKEN_LEN = 48
PKT = timezone(timedelta(hours=5))
TTL_OPTIONS = {"30m": 30 * 60, "1h": 3600, "1d": 86400}      # P2-6: the only allowed durations
PW_ALPHABET = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"      # no look-alike characters
_PEPPER = "sindhu-private-access-v1"

# P2-7: the ONLY endpoints a guest may call, GET only. Everything else (every write, Settings, guest management, Telegram, keys, logs,
# kill switch, wallet controls, /api/token, websockets) is 403. Masked: these views carry no keys, tokens or internal logs.
GUEST_GET_ALLOW = frozenset({"/api/guest/view"})      # one purpose-built, masked summary: no keys, tokens, logs or settings
GUEST_PAGES = frozenset({"/guest", "/guest.js"})

_lock = threading.RLock()
_ready = [None]
_fails = {}           # ("ip", ip) / ("all",) -> [timestamps of wrong access codes]
_lockout = {}         # ("ip", ip) / ("all",) -> locked until (epoch seconds)
_cache = {}           # guest link id -> (checked_at, row or None)
_notice_seen = {}     # (link id, kind) -> time, to rate-limit "failed attempt" notices


# ------------------------------------------------------------------ config (validated by config_v4: stricter only)
def _cfg(key):
    try:
        from paper_trading import config_v4
        return config_v4.get(key)
    except Exception:
        from paper_trading import config_v4 as c
        return c.SPEC[key][0]


def now_utc():
    return datetime.now(timezone.utc)


def utc_pkt(ts=None):
    d = ts if isinstance(ts, datetime) else (datetime.fromisoformat(ts) if isinstance(ts, str) else now_utc())
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return f"{d:%Y-%m-%d %H:%M} UTC ({d.astimezone(PKT):%H:%M} PKT)"


# ------------------------------------------------------------------ neutral responses (identical for every "no")
def neutral_404():
    """THE one 404 of the site: the same body, status and headers for an unknown path, a wrong token, an expired/revoked/used-up link."""
    return PlainTextResponse("Not found", status_code=404, headers={"Cache-Control": "no-store"})


_BOX_STYLE = ("body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#111;color:#ddd;"
              "font:16px system-ui,sans-serif}form{display:flex;gap:8px}input{padding:10px;border:1px solid #444;background:#1b1b1b;"
              "color:#eee;border-radius:6px}button{padding:10px 16px;border:0;border-radius:6px;background:#333;color:#eee}")


def box_page(action, field, kind="password", error=False):
    """The minimal box: no logo, no words that say what this site is, no scripts."""
    msg = '<p style="position:fixed;top:12px;color:#c66">Incorrect.</p>' if error else ""
    html = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex,nofollow,noarchive,nosnippet"><title>.</title><style>{_BOX_STYLE}</style></head><body>{msg}'
            f'<form method="post" action="{action}" autocomplete="off"><input name="{field}" type="{kind}" autofocus required '
            f'autocomplete="off" aria-label="code"><button type="submit">OK</button></form></body></html>')
    return HTMLResponse(html, headers={"Cache-Control": "no-store"})


# ------------------------------------------------------------------ env layer
def entry_token():
    v = (os.environ.get("SINDHU_ENTRY_TOKEN") or "").strip()
    return v if len(v) >= MIN_TOKEN_LEN and re.fullmatch(r"[A-Za-z0-9_\-]+", v) else ""


def entry_code():
    return (os.environ.get("SINDHU_ENTRY_CODE") or "").strip()


def token_mode():
    """True when the secret entry path is on (the old public /login is then a 404 for strangers)."""
    return bool(entry_token())


def status_fields():
    """For /health/details (owner only): booleans and warnings, never a value."""
    raw = (os.environ.get("SINDHU_ENTRY_TOKEN") or "").strip()
    warn = []
    if not entry_token():
        warn.append("SINDHU_ENTRY_TOKEN is not set" + (" (value too short or not URL-safe: needs 48+ characters)" if raw else "")
                    + ": the public /login page is still reachable (fail-safe)")
    if not entry_code():
        warn.append("SINDHU_ENTRY_CODE is not set: the access-code box is skipped")
    return {"private_access": {"entry_token_set": bool(entry_token()), "entry_code_set": bool(entry_code()), "warnings": warn}}


def _key(label):
    base = (entry_token() + "|" + entry_code()) if token_mode() else ""
    try:
        from sindhu_web.security import get_or_create_token
        base += "|" + get_or_create_token()
    except Exception:
        pass
    return hashlib.sha256(f"{_PEPPER}|{label}|{base}".encode()).digest()


def _sign(label, payload):
    return hmac.new(_key(label), payload.encode(), hashlib.sha256).hexdigest()


def make_cookie(label, ttl_s, extra=""):
    exp = int(time.time()) + int(ttl_s)
    payload = f"{exp}|{extra}"
    return f"{payload}|{_sign(label, payload)}"


def read_cookie(label, value):
    """The `extra` text of a valid, unexpired signed cookie, else None. Constant-time signature compare."""
    try:
        parts = str(value).split("|")
        exp, extra, sig = parts[0], "|".join(parts[1:-1]), parts[-1]
        if int(exp) < time.time():
            return None
        if not hmac.compare_digest(_sign(label, f"{exp}|{extra}"), sig):
            return None
        return extra
    except Exception:
        return None


def has_entry_pass(request):
    """True when the visitor passed the entry layers (or token mode is off)."""
    if not token_mode():
        return True
    return read_cookie("pass", request.cookies.get(ENTRY_COOKIE, "")) is not None


def set_cookie(response, name, value, request, max_age):
    https = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    response.set_cookie(name, value, max_age=max_age, httponly=True, secure=https, samesite="strict", path="/")


def client_ip(request):
    fwd = request.headers.get("x-forwarded-for", "")
    return fwd.split(",")[0].strip() or (request.client.host if request.client else "?")


def _ip_tag(ip):
    return "ip#" + hashlib.sha256(ip.encode()).hexdigest()[:10]


def log_event(kind, request=None, extra=""):
    """One log line, UTC + PKT, never a token, code or password."""
    tag = _ip_tag(client_ip(request)) if request is not None else ""
    print(f"[private-access] {utc_pkt()} {kind} {tag} {extra}".rstrip(), flush=True)


# ------------------------------------------------------------------ constant-time compare
def same(a, b):
    return hmac.compare_digest(hashlib.sha256(str(a).encode()).digest(), hashlib.sha256(str(b).encode()).digest())


# ------------------------------------------------------------------ rate limit for the access code (P2-5)
def _prune(key, now, window):
    lst = [t for t in _fails.get(key, []) if now - t < window]
    _fails[key] = lst
    return lst


def code_locked(request, now=None):
    now = time.time() if now is None else now
    with _lock:
        return any(_lockout.get(k, 0) > now for k in (("ip", client_ip(request)), ("all",)))


def code_failed(request, now=None):
    now = time.time() if now is None else now
    window = int(_cfg("entry_code_window_s"))
    with _lock:
        for key, limit in ((("ip", client_ip(request)), int(_cfg("entry_code_max_fails_ip"))), (("all",), int(_cfg("entry_code_max_fails_global")))):
            lst = _prune(key, now, window)
            lst.append(now)
            if len(lst) >= limit:
                _lockout[key] = now + int(_cfg("entry_code_lockout_s"))
                _fails[key] = []
    log_event("access-code wrong", request)


def code_ok(request):
    with _lock:
        _fails.pop(("ip", client_ip(request)), None)


def _reset_for_tests():
    with _lock:
        _fails.clear()
        _lockout.clear()
        _cache.clear()
        _notice_seen.clear()
        _ready[0] = None


# ------------------------------------------------------------------ guest links: storage
_SCHEMA = [
    """CREATE TABLE IF NOT EXISTS guest_links (
        id TEXT PRIMARY KEY, label TEXT, token_hash TEXT, password_hash TEXT, created_at TEXT, expires_at TEXT, max_uses INTEGER,
        uses INTEGER, first_opened_at TEXT, revoked_at TEXT, created_by TEXT, failed_attempts INTEGER, locked_at TEXT,
        warned_5min INTEGER, expired_notified INTEGER)""",
    """CREATE TABLE IF NOT EXISTS guest_notices (
        id TEXT PRIMARY KEY, created_at TEXT, label TEXT, kind TEXT, text TEXT, sent INTEGER)""",
]


def ensure():
    from data_engine import storage
    ident = _ident()
    with _lock:
        if _ready[0] == ident:
            return
        with storage.get_conn() as conn:
            for stmt in _SCHEMA:
                conn.execute(stmt)
        _ready[0] = ident


def _ident():
    try:
        from data_engine import db_backend, storage
        return "postgres" if db_backend.IS_POSTGRES else str(storage.DB_PATH)
    except Exception:
        return "unknown"


def _rows(sql, params=()):
    from data_engine import storage
    ensure()
    with storage.get_conn() as conn:
        cur = conn.execute(sql, params)
        cols = [d[0] for d in cur.description] if cur.description else []
        return [dict(zip(cols, r)) for r in cur.fetchall()]


def _exec(sql, params=()):
    from data_engine import storage
    ensure()
    with storage.get_conn() as conn:
        conn.execute(sql, params)


def token_hash(token):
    return hashlib.sha256(f"{_PEPPER}|guest|{token}".encode()).hexdigest()


# scrypt as in sindhu_web/auth.py (stdlib; argon2/bcrypt are not installed): "scrypt$N$r$p$salt$hash"
_N, _R, _P = 2 ** 14, 8, 1


def hash_password(password):
    salt = os.urandom(16)
    h = hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P, maxmem=64 * 1024 * 1024, dklen=32)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${h.hex()}"


def verify_password(password, stored):
    try:
        _, n, r, p, salt, h = str(stored).split("$")
        calc = hashlib.scrypt(str(password).encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), maxmem=64 * 1024 * 1024, dklen=32)
        return hmac.compare_digest(calc.hex(), h)
    except Exception:
        hash_password("dummy")          # a malformed hash still costs the same time
        return False


def _dummy_work():
    """Same cost as a real password check, used when the link is unknown (no timing hint)."""
    try:
        hashlib.scrypt(b"x", salt=b"0" * 16, n=_N, r=_R, p=_P, maxmem=64 * 1024 * 1024, dklen=32)
    except Exception:
        pass


def create_link(label, ttl, max_uses, created_by="owner"):
    """Returns (row, token, password). The token and the password are returned ONCE and never stored in plain text."""
    if ttl not in TTL_OPTIONS:
        raise ValueError("ttl must be 30m, 1h or 1d")
    cap = int(_cfg("guest_max_uses_cap"))
    max_uses = max(1, min(int(max_uses or 1), cap))
    label = (label or "guest").strip()[:60] or "guest"
    token = secrets.token_urlsafe(48)[:64]
    password = "".join(secrets.choice(PW_ALPHABET) for _ in range(12))
    created = now_utc()
    row = {"id": uuid.uuid4().hex, "label": label, "token_hash": token_hash(token), "password_hash": hash_password(password),
           "created_at": created.isoformat(), "expires_at": (created + timedelta(seconds=TTL_OPTIONS[ttl])).isoformat(),
           "max_uses": max_uses, "uses": 0, "first_opened_at": None, "revoked_at": None, "created_by": created_by,
           "failed_attempts": 0, "locked_at": None, "warned_5min": 0, "expired_notified": 0}
    _exec("INSERT INTO guest_links (id, label, token_hash, password_hash, created_at, expires_at, max_uses, uses, first_opened_at, "
          "revoked_at, created_by, failed_attempts, locked_at, warned_5min, expired_notified) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
          tuple(row[k] for k in ("id", "label", "token_hash", "password_hash", "created_at", "expires_at", "max_uses", "uses",
                                 "first_opened_at", "revoked_at", "created_by", "failed_attempts", "locked_at", "warned_5min", "expired_notified")))
    log_event("guest link created", extra=f"id={row['id'][:8]} ttl={ttl} max_uses={max_uses}")
    return row, token, password


def link_state(row, now=None):
    """'active' or why not: 'revoked' | 'expired' | 'used_up' | 'locked'."""
    now = now or now_utc()
    if row.get("revoked_at"):
        return "revoked"
    if datetime.fromisoformat(row["expires_at"]) <= now:
        return "expired"
    if row.get("locked_at"):
        return "locked"
    return "active"


def find_by_token(token):
    rows = _rows("SELECT * FROM guest_links WHERE token_hash = ?", (token_hash(token),))
    return rows[0] if rows else None


def get_link(link_id):
    rows = _rows("SELECT * FROM guest_links WHERE id = ?", (link_id,))
    return rows[0] if rows else None


def can_open(row, now=None):
    """The link may still be OPENED (password box): active and uses left."""
    if row is None:
        return False
    if link_state(row, now) != "active":
        return False
    return int(row.get("uses") or 0) < int(row.get("max_uses") or 1)


def password_attempt(row, password):
    """True when right (counts one use). Wrong: counts a failure; the max-th failure locks the link for good."""
    ok = verify_password(password, row["password_hash"])
    if ok:
        first = row.get("first_opened_at") or now_utc().isoformat()
        _exec("UPDATE guest_links SET uses = COALESCE(uses, 0) + 1, first_opened_at = ?, failed_attempts = 0 WHERE id = ? AND locked_at IS NULL",
              (first, row["id"]))
        _cache.pop(row["id"], None)
        if not row.get("first_opened_at"):
            notify(row["label"], "opened", f"{row['label']} opened the link at {utc_pkt()}")
        return True
    fails = int(row.get("failed_attempts") or 0) + 1
    if fails >= int(_cfg("guest_password_max_fails")):
        _exec("UPDATE guest_links SET failed_attempts = ?, locked_at = ? WHERE id = ?", (fails, now_utc().isoformat(), row["id"]))
        notify(row["label"], "locked", f"{row['label']} link locked after wrong passwords at {utc_pkt()}")
    else:
        _exec("UPDATE guest_links SET failed_attempts = ? WHERE id = ?", (fails, row["id"]))
    _cache.pop(row["id"], None)
    return False


def revoke(link_id):
    row = get_link(link_id)
    if not row or row.get("revoked_at"):
        return False
    _exec("UPDATE guest_links SET revoked_at = ? WHERE id = ?", (now_utc().isoformat(), link_id))
    _cache.pop(link_id, None)
    notify(row["label"], "revoked", f"{row['label']} link revoked at {utc_pkt()}")
    return True


def revoke_all():
    n = 0
    for r in _rows("SELECT id FROM guest_links WHERE revoked_at IS NULL"):
        n += 1 if revoke(r["id"]) else 0
    return n


def list_links():
    """Owner view: never a hash, token or password."""
    now = now_utc()
    out = []
    for r in _rows("SELECT * FROM guest_links ORDER BY created_at DESC LIMIT 200"):
        st = link_state(r, now)
        if st == "active" and int(r.get("uses") or 0) >= int(r.get("max_uses") or 1):
            st = "used_up"
        left = max(0, int((datetime.fromisoformat(r["expires_at"]) - now).total_seconds()))
        out.append({"id": r["id"], "label": r["label"], "status": st, "seconds_left": 0 if st != "active" else left,
                    "uses": int(r.get("uses") or 0), "max_uses": int(r.get("max_uses") or 1),
                    "created_at": r["created_at"], "created_text": utc_pkt(r["created_at"]),
                    "expires_at": r["expires_at"], "expires_text": utc_pkt(r["expires_at"]),
                    "first_opened_text": utc_pkt(r["first_opened_at"]) if r.get("first_opened_at") else None})
    return out


# ------------------------------------------------------------------ guest session
def start_guest_session(row):
    """Signed cookie value that lasts until the link expires; the database is re-checked on every request."""
    left = max(1, int((datetime.fromisoformat(row["expires_at"]) - now_utc()).total_seconds()))
    return make_cookie("guest", left, extra=row["id"]), left


def guest_from_request(request):
    """The active guest link row for this request's cookie, else None. DB re-check cached 3 s (a revoke bites within seconds)."""
    raw = request.cookies.get(GUEST_COOKIE)
    if not raw:
        return None
    link_id = read_cookie("guest", raw)
    if not link_id:
        return None
    now = time.time()
    hit = _cache.get(link_id)
    if hit and now - hit[0] < 3:
        row = hit[1]
    else:
        try:
            row = get_link(link_id)
        except Exception:
            row = None
        _cache[link_id] = (now, row)
    if row is None or link_state(row) != "active":
        return None
    return row


def guest_allowed(method, path):
    """P2-7: explicit allowlist. GET/HEAD of the listed API paths, the guest page and the shared static files only."""
    if method not in ("GET", "HEAD"):
        return False
    return path in GUEST_GET_ALLOW or path in GUEST_PAGES


# ------------------------------------------------------------------ notices (Telegram to the owner only; in-app list otherwise)
def notify(label, kind, text):
    """Store the notice in the in-app list and, when a bot token and OWNER_CHAT_ID exist, send it to the owner's private chat.
    The text holds only the label and a time: no token, password or data."""
    try:
        nid = uuid.uuid4().hex
        sent = 0
        if not os.environ.get("PYTEST_CURRENT_TEST"):
            def _send():
                try:
                    from paper_trading import telegram_bot
                    res = telegram_bot.send_private_message(text)
                    if res and res.get("ok"):
                        _exec("UPDATE guest_notices SET sent = 1 WHERE id = ?", (nid,))
                except Exception:
                    pass
            threading.Thread(target=_send, daemon=True, name="guest-notice").start()
        _exec("INSERT INTO guest_notices (id, created_at, label, kind, text, sent) VALUES (?,?,?,?,?,?)",
              (nid, now_utc().isoformat(), label, kind, text, sent))
    except Exception:
        pass


def notices(limit=50):
    return _rows("SELECT created_at, label, kind, text, sent FROM guest_notices ORDER BY created_at DESC LIMIT ?", (int(limit),))


def note_dead_link_attempt(row):
    """Someone opened an expired / revoked / used-up / locked link: tell the owner (at most once per link per 10 minutes)."""
    key = (row["id"], "dead")
    now = time.time()
    if now - _notice_seen.get(key, 0) < 600:
        return
    _notice_seen[key] = now
    notify(row["label"], "failed_attempt", f"Failed attempt on the {link_state(row)} link of {row['label']} at {utc_pkt()}")


def tick(now=None):
    """Called every minute (ops_watch): '5 minutes left' and 'expired' notices, once each. Never raises."""
    try:
        now = now or now_utc()
        for r in _rows("SELECT * FROM guest_links WHERE revoked_at IS NULL"):
            exp = datetime.fromisoformat(r["expires_at"])
            left = (exp - now).total_seconds()
            if 0 < left <= 300 and not r.get("warned_5min") and r.get("first_opened_at"):
                _exec("UPDATE guest_links SET warned_5min = 1 WHERE id = ?", (r["id"],))
                notify(r["label"], "expires_soon", f"{r['label']} link expires in 5 minutes ({utc_pkt(exp)})")
            if left <= 0 and not r.get("expired_notified"):
                _exec("UPDATE guest_links SET expired_notified = 1 WHERE id = ?", (r["id"],))
                notify(r["label"], "expired", f"{r['label']} link expired at {utc_pkt(exp)}")
    except Exception:
        pass
    try:
        _startup_warning_once()
    except Exception:
        pass


_warned = [False]


def _startup_warning_once():
    if _warned[0] or os.environ.get("PYTEST_CURRENT_TEST"):
        return
    _warned[0] = True
    w = status_fields()["private_access"]["warnings"]
    if w:
        log_event("WARNING", extra="; ".join(w))
        try:
            from paper_trading import alert_hooks
            alert_hooks.fire("Private access not fully set", "; ".join(w) + ". See docs/PRIVATE_ACCESS.md", "WARN")
        except Exception:
            pass


# ------------------------------------------------------------------ the middleware (outside token_guard; see sindhu_web/security.py)
async def middleware(request, call_next):
    from fastapi.responses import JSONResponse, RedirectResponse
    from starlette.concurrency import run_in_threadpool
    from sindhu_web import auth

    path, method = request.url.path, request.method
    if path in ("/health", "/robots.txt"):
        return await call_next(request)
    # Mobile P1: the phone app (bearer token, checked by the mobile router itself), the cron endpoints (own secret header, neutral
    # 404 otherwise) and the public privacy page skip the browser layers. Unknown paths under them still get the neutral 404.
    # Web demo bridge (/api/demo-bridge/*): server-to-server only, guarded by its own secret header (sindhu_web/api/demo_bridge.py).
    if path.startswith("/api/mobile/v1/") or path.startswith("/internal/") or path.startswith("/api/demo-bridge/") or path == "/privacy":
        from sindhu_web import security as _sec
        if not _sec._matches_any_route(request):
            return neutral_404()
        request.scope["sx_mobile"] = True
        return await call_next(request)

    async def form(field):
        try:
            data = await request.form()
            return str(data.get(field) or "")[:200]
        except Exception:
            return ""

    # ---- entry link: /enter/<token>  (answered by a redirect, so the token never stays in the address bar)
    if path.startswith("/enter/"):
        if not token_mode() or not same(path[len("/enter/"):], entry_token()):
            log_event("entry link wrong", request)
            return neutral_404()
        if entry_code():
            r = RedirectResponse("/access", status_code=303)
            set_cookie(r, STAGE_COOKIE, make_cookie("stage", 600), request, 600)
        else:
            r = RedirectResponse("/login", status_code=303)
            set_cookie(r, ENTRY_COOKIE, make_cookie("pass", 8 * 3600), request, 8 * 3600)
        r.headers["Referrer-Policy"] = "no-referrer"
        log_event("entry link ok", request)
        return r

    # ---- GRAND2 M1: QA link /qa/<token> -> read-only owner view for a short time (cookie, DB re-checked on every request)
    if path.startswith("/qa/"):
        from sindhu_web import qa_access as qa
        try:
            qrow = await run_in_threadpool(qa.find_by_token, path[4:])
        except Exception:
            qrow = None
        if qrow is None or qa.state(qrow) != "active":
            await run_in_threadpool(_dummy_work)
            return neutral_404()
        await run_in_threadpool(qa.open_link, qrow)
        val, left = qa.cookie_for(qrow, make_cookie)
        r = RedirectResponse("/", status_code=303)
        set_cookie(r, qa.QA_COOKIE, val, request, left)
        r.headers["Referrer-Policy"] = "no-referrer"
        log_event("qa link opened", request, f"id={qrow['id'][:8]}")
        return r

    if path == "/access":
        if not token_mode() or not entry_code() or read_cookie("stage", request.cookies.get(STAGE_COOKIE, "")) is None:
            return neutral_404()
        if method == "POST":
            if code_locked(request):
                log_event("access-code locked out", request)
                return neutral_404()
            if same(await form("code"), entry_code()):
                code_ok(request)
                r = RedirectResponse("/login", status_code=303)
                set_cookie(r, ENTRY_COOKIE, make_cookie("pass", 8 * 3600), request, 8 * 3600)
                r.delete_cookie(STAGE_COOKIE, path="/")
                log_event("access-code ok", request)
                return r
            code_failed(request)
            return box_page("/access", "code", error=True)
        return box_page("/access", "code")

    # ---- guest link: /g/<token> -> password box -> read-only session
    if path.startswith("/g/"):
        try:
            row = await run_in_threadpool(find_by_token, path[3:])
        except Exception:
            row = None
        if row is None:
            await run_in_threadpool(_dummy_work)
            return neutral_404()
        if not can_open(row):
            await run_in_threadpool(note_dead_link_attempt, row)
            return neutral_404()
        r = RedirectResponse("/guest-access", status_code=303)
        set_cookie(r, GSTAGE_COOKIE, make_cookie("gstage", 600, extra=row["id"]), request, 600)
        r.headers["Referrer-Policy"] = "no-referrer"
        return r

    if path == "/guest-access":
        link_id = read_cookie("gstage", request.cookies.get(GSTAGE_COOKIE, ""))
        row = await run_in_threadpool(get_link, link_id) if link_id else None
        if row is None or not can_open(row):
            return neutral_404()
        if method == "POST":
            ok = await run_in_threadpool(password_attempt, row, await form("password"))
            if not ok:
                row2 = await run_in_threadpool(get_link, row["id"])
                if row2 is None or not can_open(row2):
                    return neutral_404()
                return box_page("/guest-access", "password", error=True)
            val, left = await run_in_threadpool(start_guest_session, row)
            r = RedirectResponse("/guest", status_code=303)
            set_cookie(r, GUEST_COOKIE, val, request, left)
            r.delete_cookie(GSTAGE_COOKIE, path="/")
            log_event("guest session started", request, f"id={row['id'][:8]}")
            return r
        return box_page("/guest-access", "password")

    # unknown paths (bot probes) cost nothing: same neutral 404, no session or database lookup
    from sindhu_web import security as _sec
    if not _sec._matches_any_route(request):
        return neutral_404()

    # ---- guest session: read-only allowlist, everything else is 403
    grow = await run_in_threadpool(guest_from_request, request) if request.cookies.get(GUEST_COOKIE) else None
    sess = request.cookies.get(auth.SESSION_COOKIE)
    owner_session = bool(sess) and await run_in_threadpool(auth.is_valid_session, sess)
    if not owner_session and grow is None and request.cookies.get("sx_qa"):
        from sindhu_web import qa_access as qa
        qrow = await run_in_threadpool(qa.from_request, request, read_cookie)
        if qrow is not None:
            if qa.denied(method, path):
                await run_in_threadpool(qa.log_use, qrow["id"], method, path, 403)
                return JSONResponse({"detail": "forbidden (QA link is read-only)"}, status_code=403, headers={"Cache-Control": "no-store"})
            request.scope["sx_guest_ok"] = qrow["id"]
            request.scope["sx_qa"] = qrow["id"]
            resp = await call_next(request)
            await run_in_threadpool(qa.log_use, qrow["id"], method, path, resp.status_code)
            if "application/json" in resp.headers.get("content-type", ""):
                from starlette.responses import Response
                body = b"".join([c async for c in resp.body_iterator])
                hdrs = {k: v for k, v in resp.headers.items() if k.lower() not in ("content-length", "content-encoding")}
                return Response(qa.mask_body(body), status_code=resp.status_code, headers=hdrs, media_type="application/json")
            return resp
    if grow is not None and not owner_session:
        if guest_allowed(method, path):
            request.scope["sx_guest_ok"] = grow["id"]
            return await call_next(request)
        log_event("guest forbidden", request, f"{method} {path[:60]}")
        return JSONResponse({"detail": "forbidden"}, status_code=403, headers={"Cache-Control": "no-store"})

    # ---- everyone else: without a session the public face is the neutral 404 (and in token mode the sign-in page is hidden too)
    if not owner_session:
        # Private link OFF: /login is public anyway, so a plain visit to "/" goes there. Private link ON: "/" stays the neutral 404.
        if path == "/" and method in ("GET", "HEAD") and not token_mode():
            return RedirectResponse("/login", status_code=303, headers={"Cache-Control": "no-store"})
        if path in ("/", "/legacy", "/ui-kit") or path in GUEST_PAGES:      # /guest without a guest session must not hint that it exists
            return neutral_404()
        sign_in = path == "/login" or path.startswith("/api/auth/") or path.startswith("/static") or path.startswith("/assets/")
        if token_mode() and sign_in and not has_entry_pass(request):
            return neutral_404()
    return await call_next(request)
