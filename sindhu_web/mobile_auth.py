"""Mobile P1 Part E: owner-only device pairing and bearer tokens for the SINDHU app. PAPER ONLY, read scope only in this prompt.

Flow: the owner (signed in on the web) asks for a 6-digit pairing code -> valid 5 minutes, single use, max 5 wrong tries -> the app
sends code + device name -> it receives an access token (256-bit random, 1 hour) and a refresh token (256-bit random, 30 days,
rotated on every use; re-using an old refresh token revokes the device). Only SHA-256 hashes are stored (mobile_devices); the
pairing code is stored as a salted SHA-256 too. Tokens are never logged. Every API call is audited (device, endpoint, time,
status; no payloads). Rate limits per device and per IP; repeated bad tokens lock the IP out for 15 minutes and alert the owner.
Demo mode (env SINDHU_MOBILE_DEMO=on + SINDHU_MOBILE_DEMO_CODE) issues a "demo" device that only ever sees synthetic data.
UTC everywhere."""
import hashlib
import hmac
import os
import secrets
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone

CODE_TTL_S = 5 * 60
CODE_MAX_TRIES = 5
ACCESS_TTL_S = 3600
REFRESH_TTL_S = 30 * 86400
SCOPES_READ = "read"
SCOPE_DEMO = "demo"
RATE_DEVICE_PER_MIN = 120
RATE_IP_PER_MIN = 240
BAD_AUTH_LIMIT = 10           # bad tokens / codes per IP within BAD_AUTH_WINDOW_S -> lockout
BAD_AUTH_WINDOW_S = 600
LOCKOUT_S = 900
_PEPPER = "sindhu-mobile-v1"
_lock = threading.RLock()
_ready = [None]
_hits = {}        # key -> [timestamps]
_bad = {}         # ip -> [timestamps]
_locked = {}      # ip -> until


def now_utc():
    return datetime.now(timezone.utc)


def _conn():
    from data_engine import storage
    return storage.get_conn()


def _ident():
    try:
        from data_engine import db_backend, storage
        return "pg" if db_backend.IS_POSTGRES else str(storage.DB_PATH)
    except Exception:
        return "?"


def ensure():
    if _ready[0] == _ident():
        return
    with _conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS mobile_devices (id TEXT PRIMARY KEY, name TEXT, created_at TEXT, last_seen TEXT, revoked INTEGER, "
                  "revoked_at TEXT, scopes TEXT, access_hash TEXT, access_exp TEXT, refresh_hash TEXT, refresh_exp TEXT, prev_refresh_hash TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS mobile_pairing (id TEXT PRIMARY KEY, salt TEXT, code_hash TEXT, created_at TEXT, expires_at TEXT, "
                  "tries INTEGER, used_at TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS mobile_audit (id TEXT PRIMARY KEY, device_id TEXT, endpoint TEXT, at TEXT, status INTEGER)")
    _ready[0] = _ident()


def _rows(sql, params=()):
    ensure()
    with _conn() as c:
        cur = c.execute(sql, params)
        cols = [d[0] for d in cur.description] if cur.description else []
        return [dict(zip(cols, r)) for r in cur.fetchall()]


def _exec(sql, params=()):
    ensure()
    with _conn() as c:
        c.execute(sql, params)


def token_hash(token):
    return hashlib.sha256(f"{_PEPPER}|{token}".encode()).hexdigest()


def _code_hash(salt, code):
    return hashlib.sha256(f"{_PEPPER}|code|{salt}|{code}".encode()).hexdigest()


def _iso(dt):
    return dt.isoformat()


def _parse(s):
    return datetime.fromisoformat(s) if s else None


# ------------------------------------------------------------------ pairing codes (owner, from the web)
def new_pairing_code(now=None):
    """Returns (code, expires_at_iso). Any older unused code is cancelled: only one code is valid at a time."""
    now = now or now_utc()
    code = f"{secrets.randbelow(10 ** 6):06d}"
    salt = secrets.token_hex(16)
    _exec("UPDATE mobile_pairing SET used_at = ? WHERE used_at IS NULL", (_iso(now),))
    _exec("INSERT INTO mobile_pairing (id, salt, code_hash, created_at, expires_at, tries, used_at) VALUES (?,?,?,?,?,?,NULL)",
          (uuid.uuid4().hex, salt, _code_hash(salt, code), _iso(now), _iso(now + timedelta(seconds=CODE_TTL_S)), 0))
    return code, _iso(now + timedelta(seconds=CODE_TTL_S))


def _issue(device_id, now):
    access, refresh = secrets.token_urlsafe(32), secrets.token_urlsafe(32)        # 256 bits each
    return access, refresh, {"access_hash": token_hash(access), "access_exp": _iso(now + timedelta(seconds=ACCESS_TTL_S)),
                             "refresh_hash": token_hash(refresh), "refresh_exp": _iso(now + timedelta(seconds=REFRESH_TTL_S))}


def _bundle(device_id, access, refresh, now, scopes):
    return {"device_id": device_id, "access_token": access, "refresh_token": refresh, "token_type": "Bearer",
            "expires_in": ACCESS_TTL_S, "refresh_expires_in": REFRESH_TTL_S, "scopes": scopes.split(","), "issued_at": _iso(now)}


def redeem_pairing_code(code, device_name, now=None):
    """-> token bundle, or raises PermissionError('invalid') (same error for wrong / expired / used / too many tries)."""
    now = now or now_utc()
    code = str(code or "").strip()
    rows = _rows("SELECT * FROM mobile_pairing WHERE used_at IS NULL ORDER BY created_at DESC LIMIT 1")
    row = rows[0] if rows else None
    if row is None or _parse(row["expires_at"]) <= now or int(row["tries"] or 0) >= CODE_MAX_TRIES:
        raise PermissionError("invalid")
    if not (len(code) == 6 and code.isdigit() and hmac.compare_digest(_code_hash(row["salt"], code), row["code_hash"])):
        tries = int(row["tries"] or 0) + 1
        _exec("UPDATE mobile_pairing SET tries = ?" + (", used_at = ?" if tries >= CODE_MAX_TRIES else "") + " WHERE id = ?",
              (tries, _iso(now), row["id"]) if tries >= CODE_MAX_TRIES else (tries, row["id"]))
        raise PermissionError("invalid")
    _exec("UPDATE mobile_pairing SET used_at = ? WHERE id = ? AND used_at IS NULL", (_iso(now), row["id"]))
    return _create_device(device_name, SCOPES_READ, now)


def _create_device(device_name, scopes, now):
    did = uuid.uuid4().hex[:12]
    access, refresh, h = _issue(did, now)
    name = "".join(ch for ch in str(device_name or "phone") if ch.isprintable())[:40] or "phone"
    _exec("INSERT INTO mobile_devices (id, name, created_at, last_seen, revoked, revoked_at, scopes, access_hash, access_exp, refresh_hash, "
          "refresh_exp, prev_refresh_hash) VALUES (?,?,?,?,0,NULL,?,?,?,?,?,NULL)",
          (did, name, _iso(now), _iso(now), scopes, h["access_hash"], h["access_exp"], h["refresh_hash"], h["refresh_exp"]))
    _alert(f"SINDHU: new mobile device paired: {name} ({did}, scope {scopes}).")
    return _bundle(did, access, refresh, now, scopes)


# ------------------------------------------------------------------ demo mode (Play review)
def demo_enabled():
    return (os.environ.get("SINDHU_MOBILE_DEMO") or "off").strip().lower() == "on" and len((os.environ.get("SINDHU_MOBILE_DEMO_CODE") or "").strip()) >= 8


def demo_login(code, now=None):
    now = now or now_utc()
    if not demo_enabled() or not hmac.compare_digest(hashlib.sha256(str(code or "").encode()).digest(),
                                                     hashlib.sha256(os.environ["SINDHU_MOBILE_DEMO_CODE"].strip().encode()).digest()):
        raise PermissionError("invalid")
    return _create_device("Play review demo", SCOPE_DEMO, now)


# ------------------------------------------------------------------ tokens
def refresh(refresh_token, now=None):
    """Rotate: new access + refresh. An already-used (previous) refresh token revokes the device (stolen-token signal)."""
    now = now or now_utc()
    h = token_hash(str(refresh_token or ""))
    rows = _rows("SELECT * FROM mobile_devices WHERE refresh_hash = ? OR prev_refresh_hash = ?", (h, h))
    if not rows:
        raise PermissionError("invalid")
    d = rows[0]
    if int(d["revoked"] or 0):
        raise PermissionError("invalid")
    if d["prev_refresh_hash"] == h and d["refresh_hash"] != h:
        revoke(d["id"], reason="old refresh token re-used (possible theft)")
        raise PermissionError("invalid")
    if _parse(d["refresh_exp"]) <= now:
        raise PermissionError("invalid")
    access, new_refresh, nh = _issue(d["id"], now)
    _exec("UPDATE mobile_devices SET access_hash = ?, access_exp = ?, prev_refresh_hash = refresh_hash, refresh_hash = ?, refresh_exp = ?, "
          "last_seen = ? WHERE id = ?", (nh["access_hash"], nh["access_exp"], nh["refresh_hash"], nh["refresh_exp"], _iso(now), d["id"]))
    return _bundle(d["id"], access, new_refresh, now, d["scopes"])


def device_for_access_token(token, now=None):
    """The device row for a valid, unexpired, unrevoked access token, else None. The lookup is by hash (constant-time compare after)."""
    now = now or now_utc()
    if not token or len(token) > 200:
        return None
    h = token_hash(token)
    rows = _rows("SELECT * FROM mobile_devices WHERE access_hash = ?", (h,))
    if not rows:
        return None
    d = rows[0]
    if not hmac.compare_digest(d["access_hash"], h) or int(d["revoked"] or 0) or _parse(d["access_exp"]) <= now:
        return None
    return d


def touch(device_id, now=None):
    _exec("UPDATE mobile_devices SET last_seen = ? WHERE id = ?", (_iso(now or now_utc()), device_id))


def revoke(device_id, reason="owner"):
    rows = _rows("SELECT id, name, revoked FROM mobile_devices WHERE id = ?", (str(device_id),))
    if not rows or int(rows[0]["revoked"] or 0):
        return False
    _exec("UPDATE mobile_devices SET revoked = 1, revoked_at = ?, access_hash = ?, refresh_hash = ? WHERE id = ?",
          (_iso(now_utc()), "revoked:" + uuid.uuid4().hex, "revoked:" + uuid.uuid4().hex, str(device_id)))
    _alert(f"SINDHU: mobile device revoked: {rows[0]['name']} ({device_id}). Reason: {reason}.")
    return True


def list_devices():
    """Owner view: never a hash or token."""
    out = []
    for r in _rows("SELECT id, name, created_at, last_seen, revoked, revoked_at, scopes FROM mobile_devices ORDER BY created_at DESC LIMIT 100"):
        out.append({"id": r["id"], "name": r["name"], "created_at": r["created_at"], "last_seen": r["last_seen"], "revoked": bool(r["revoked"]),
                    "revoked_at": r["revoked_at"], "scopes": (r["scopes"] or "").split(",")})
    return out


# ------------------------------------------------------------------ audit + rate limits + lockout
def audit(device_id, endpoint, status, now=None):
    try:
        _exec("INSERT INTO mobile_audit (id, device_id, endpoint, at, status) VALUES (?,?,?,?,?)",
              (uuid.uuid4().hex, device_id or "-", str(endpoint)[:80], _iso(now or now_utc()), int(status)))
    except Exception:
        pass


def audit_tail(limit=50):
    return _rows("SELECT device_id, endpoint, at, status FROM mobile_audit ORDER BY at DESC LIMIT ?", (int(limit),))


def rate_ok(key, per_min, now=None):
    now = time.time() if now is None else now
    with _lock:
        lst = [t for t in _hits.get(key, []) if now - t < 60]
        if len(lst) >= per_min:
            _hits[key] = lst
            return False
        lst.append(now)
        _hits[key] = lst
        return True


def ip_locked(ip, now=None):
    now = time.time() if now is None else now
    with _lock:
        return _locked.get(ip, 0) > now


def note_bad_auth(ip, now=None):
    now = time.time() if now is None else now
    with _lock:
        lst = [t for t in _bad.get(ip, []) if now - t < BAD_AUTH_WINDOW_S] + [now]
        _bad[ip] = lst
        if len(lst) >= BAD_AUTH_LIMIT and _locked.get(ip, 0) <= now:
            _locked[ip] = now + LOCKOUT_S
            _bad[ip] = []
            tag = "ip#" + hashlib.sha256(ip.encode()).hexdigest()[:10]
            _alert(f"SINDHU: mobile API lockout for {tag} after {BAD_AUTH_LIMIT} bad tokens/codes in 10 min (15 min lock).")
            return True
    return False


def _reset_for_tests():
    with _lock:
        _hits.clear(); _bad.clear(); _locked.clear()
        _ready[0] = None


def _alert(text):
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return
    def go():
        try:
            from paper_trading import telegram_bot
            telegram_bot.send_private_message(text)
        except Exception:
            pass
    threading.Thread(target=go, daemon=True, name="mobile-alert").start()
