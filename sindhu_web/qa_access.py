"""GRAND2 M1: owner-generated QA link. Short-lived, GET-only, sees every owner page, never secrets.

The owner makes the link in Settings (30/60/120 min). The token is shown once and only a hash is stored. A QA session can
read (GET/HEAD) but every POST/PUT/PATCH/DELETE is 403; it can never create/revoke access, read auth/account/guest endpoints, and every
JSON response is masked (tokens, passwords, keys, hashes, Telegram/chat ids). Every use is logged. Paper trading only.
"""
import hashlib
import json
import re
import secrets
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone

QA_COOKIE = "sx_qa"
TTL_MINUTES = (30, 60, 120)
_PEPPER = "sindhu-qa-access-v1"
_lock = threading.RLock()
_ready = [None]
_cache = {}          # link id -> (checked_at, row)

# GET paths a QA session may never read (access management, auth, secrets, sockets). Everything else under /api is readable (masked).
DENY_PREFIXES = ("/api/qa-links", "/api/guest-links", "/api/auth", "/api/account", "/ws", "/api/settings/security",
                 "/api/backup/download", "/api/telegram")
_SECRET_KEY = re.compile(r"(token|secret|passw|passcode|api[_-]?key|apikey|hash|cookie|authorization|dsn|database_url|webhook|"
                         r"chat_id|telegram_id|tg_id|user_id|bot_id|private|credential|env_var|signature|salt|session)", re.I)
_SECRET_VALUE = [re.compile(r"\b\d{7,12}:[A-Za-z0-9_-]{30,}\b"),                 # Telegram bot token
                 re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),   # JWT
                 re.compile(r"\b(?:sk|pk|rk|gsk|AIza)[-_A-Za-z0-9]{20,}\b"),
                 re.compile(r"postgres(?:ql)?://[^\s\"']+", re.I)]
_SCHEMA = [
    """CREATE TABLE IF NOT EXISTS qa_links (
        id TEXT PRIMARY KEY, token_hash TEXT, created_at TEXT, expires_at TEXT, revoked_at TEXT, uses INTEGER,
        first_used_at TEXT, last_used_at TEXT, minutes INTEGER)""",
    """CREATE TABLE IF NOT EXISTS qa_uses (
        id TEXT PRIMARY KEY, link_id TEXT, at TEXT, method TEXT, path TEXT, status INTEGER)""",
]


def now_utc():
    return datetime.now(timezone.utc)


def _ident():
    try:
        from data_engine import db_backend, storage
        return "postgres" if db_backend.IS_POSTGRES else str(storage.DB_PATH)
    except Exception:
        return "unknown"


def ensure():
    from data_engine import storage
    ident = _ident()
    with _lock:
        if _ready[0] == ident:
            return
        with storage.get_conn() as conn:
            for s in _SCHEMA:
                conn.execute(s)
        _ready[0] = ident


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
    return hashlib.sha256(f"{_PEPPER}|{token}".encode()).hexdigest()


def create(minutes=60):
    """Returns (row, token). The token is shown once; only its hash is stored."""
    minutes = int(minutes)
    if minutes not in TTL_MINUTES:
        raise ValueError("minutes must be 30, 60 or 120")
    token = secrets.token_urlsafe(48)[:64]
    created = now_utc()
    row = {"id": uuid.uuid4().hex, "token_hash": token_hash(token), "created_at": created.isoformat(),
           "expires_at": (created + timedelta(minutes=minutes)).isoformat(), "revoked_at": None, "uses": 0,
           "first_used_at": None, "last_used_at": None, "minutes": minutes}
    _exec("INSERT INTO qa_links (id, token_hash, created_at, expires_at, revoked_at, uses, first_used_at, last_used_at, minutes) "
          "VALUES (?,?,?,?,?,?,?,?,?)", tuple(row[k] for k in ("id", "token_hash", "created_at", "expires_at", "revoked_at", "uses",
                                                                  "first_used_at", "last_used_at", "minutes")))
    _notice(f"QA link created ({minutes} min, read-only)")
    return row, token


def state(row, now=None):
    now = now or now_utc()
    if row.get("revoked_at"):
        return "revoked"
    if datetime.fromisoformat(row["expires_at"]) <= now:
        return "expired"
    return "active"


def find_by_token(token):
    rows = _rows("SELECT * FROM qa_links WHERE token_hash = ?", (token_hash(token),))
    return rows[0] if rows else None


def get(link_id):
    rows = _rows("SELECT * FROM qa_links WHERE id = ?", (link_id,))
    return rows[0] if rows else None


def revoke(link_id):
    row = get(link_id)
    if not row or row.get("revoked_at"):
        return False
    _exec("UPDATE qa_links SET revoked_at = ? WHERE id = ?", (now_utc().isoformat(), link_id))
    _cache.pop(link_id, None)
    _notice("QA link revoked")
    return True


def revoke_all():
    n = 0
    for r in _rows("SELECT id FROM qa_links WHERE revoked_at IS NULL"):
        n += 1 if revoke(r["id"]) else 0
    return n


def list_links():
    now = now_utc()
    out = []
    for r in _rows("SELECT * FROM qa_links ORDER BY created_at DESC LIMIT 50"):
        st = state(r, now)
        left = max(0, int((datetime.fromisoformat(r["expires_at"]) - now).total_seconds())) if st == "active" else 0
        out.append({"id": r["id"], "status": st, "seconds_left": left, "uses": int(r.get("uses") or 0), "minutes": r.get("minutes"),
                    "created_at": r["created_at"], "expires_at": r["expires_at"], "first_used_at": r.get("first_used_at"),
                    "last_used_at": r.get("last_used_at")})
    return out


def recent_uses(limit=40):
    return _rows("SELECT link_id, at, method, path, status FROM qa_uses ORDER BY at DESC LIMIT ?", (int(limit),))


def _notice(text):
    """Telegram to the owner (private chat) when configured; never contains the token."""
    import os
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return

    def _send():
        try:
            from paper_trading import telegram_bot
            telegram_bot.send_private_message("SINDHU: " + text)
        except Exception:
            pass
    threading.Thread(target=_send, daemon=True, name="qa-notice").start()


def open_link(row):
    """Token accepted: count the use, notify on the first one."""
    first = not row.get("first_used_at")
    now = now_utc().isoformat()
    _exec("UPDATE qa_links SET uses = COALESCE(uses, 0) + 1, first_used_at = COALESCE(first_used_at, ?), last_used_at = ? WHERE id = ?",
          (now, now, row["id"]))
    _cache.pop(row["id"], None)
    if first:
        _notice("QA link opened for the first time")


def cookie_for(row, make_cookie):
    left = max(1, int((datetime.fromisoformat(row["expires_at"]) - now_utc()).total_seconds()))
    return make_cookie("qa", left, extra=row["id"]), left


def from_request(request, read_cookie):
    """The ACTIVE qa link row for this request's cookie, else None (DB re-checked, cached 3 s so a revoke bites fast)."""
    raw = request.cookies.get(QA_COOKIE)
    if not raw:
        return None
    link_id = read_cookie("qa", raw)
    if not link_id:
        return None
    now = time.time()
    hit = _cache.get(link_id)
    if hit and now - hit[0] < 3:
        row = hit[1]
    else:
        try:
            row = get(link_id)
        except Exception:
            row = None
        _cache[link_id] = (now, row)
    if row is None or state(row) != "active":
        return None
    return row


def denied(method, path):
    if method not in ("GET", "HEAD"):
        return True
    if path == "/api/auth/status":
        return False
    return path.startswith(DENY_PREFIXES)


def log_use(link_id, method, path, status):
    if path.startswith(("/static", "/assets")):
        return
    try:
        _exec("INSERT INTO qa_uses (id, link_id, at, method, path, status) VALUES (?,?,?,?,?,?)",
              (uuid.uuid4().hex, link_id, now_utc().isoformat(), method, path[:80], int(status)))
    except Exception:
        pass


# ------------------------------------------------------------------ masking
def _mask_str(s):
    for rx in _SECRET_VALUE:
        s = rx.sub("***", s)
    return s


def mask(obj):
    """Deep copy with secret-looking keys and values replaced by '***'."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if isinstance(k, str) and _SECRET_KEY.search(k):
                if isinstance(v, (dict, list)):
                    out[k] = "***" if k.lower() in ("env", "env_vars", "secrets", "credentials") else mask(v)
                else:
                    out[k] = v if v in (None, "", False, True, 0) else "***"
            else:
                out[k] = mask(v)
        return out
    if isinstance(obj, list):
        return [mask(x) for x in obj]
    if isinstance(obj, str):
        return _mask_str(obj)
    return obj


def mask_body(body: bytes) -> bytes:
    try:
        return json.dumps(mask(json.loads(body)), separators=(",", ":")).encode()
    except Exception:
        return _mask_str(body.decode("utf-8", "ignore")).encode()
