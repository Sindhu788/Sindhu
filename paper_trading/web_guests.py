"""Web demo guests (SINDHU Intelligence website). Guest identity lives in the REAL database; the demo website never sees this
database: it asks the narrow bridge (sindhu_web/api/demo_bridge.py) "is this username/password valid?" and "is this session still
valid?" and gets back only {valid, expires_at}.

Tables (RLS on, no anon / authenticated rights): demo_guests, demo_guest_events. Migration sql/web_demo.sql, rollback sql/web_demo_rollback.sql.
Passwords: owner-issued, random (3 words + 3 digits), stored only as bcrypt hashes (cost 12). Max 5 active guests, default 1 h, max 72 h.
Nothing here touches MAIN, LAB, the forward test or any research table."""
import hashlib
import os
import secrets
import threading
from datetime import datetime, timedelta, timezone

import bcrypt

BCRYPT_COST = 12
MAX_ACTIVE = 5
DEFAULT_HOURS, MAX_HOURS = 1, 72
TABLES = ("demo_guests", "demo_guest_events")
_DDL = [
    "CREATE TABLE IF NOT EXISTS demo_guests (username TEXT PRIMARY KEY, password_hash TEXT, created_at TEXT, expires_at TEXT, revoked_at TEXT, "
    "created_by TEXT, last_login_at TEXT, login_count INTEGER DEFAULT 0)",
    "CREATE TABLE IF NOT EXISTS demo_guest_events (id TEXT PRIMARY KEY, username TEXT, event TEXT, at TEXT, ip_hash TEXT)",
]
_ready = [None]
_lock = threading.Lock()
# neutral word list for usernames / passwords (no finance words)
WORDS = ("amber anchor apple arch aspen atlas aurora autumn badge bamboo banjo basil beacon berry birch blossom breeze brick bridge brook "
         "cactus camel canyon cedar chalk cherry cinder cliff clover cobalt comet coral cosmos cotton crane crystal daisy delta desert dolphin "
         "dove dragon dune eagle echo ember fable falcon feather fern fiddle field flint forest fossil fox galaxy garden garnet glacier "
         "glade glow granite grape harbor hazel heron hill holly honey horizon iris island ivory jade jasmine jungle kite koala lagoon "
         "lantern lark lava lemon lily lime linen lotus lunar maple marble meadow melody meteor mint mist moon moss nectar nest noble "
         "nova oak ocean olive onyx opal orbit orchid otter owl palm panda pearl pebble pepper petal piano pine planet plum polar "
         "pond poppy prism quartz quill rain raven reef ridge river robin rocket rose ruby saffron sage sail sand sapphire shell "
         "silver sky slate snow solar sparrow spring spruce star stone storm sun swan thistle thunder tide tiger topaz tulip tundra "
         "valley velvet violet wave willow wind winter wolf wren yarrow zebra zephyr").split()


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
    from data_engine import db_backend
    with _conn() as c:
        for q in _DDL:
            c.execute(q)
        if db_backend.IS_POSTGRES:
            for t in TABLES:
                c.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
                c.execute(f"REVOKE ALL ON {t} FROM anon, authenticated")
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


def now_utc():
    return datetime.now(timezone.utc)


def _dt(s):
    try:
        d = datetime.fromisoformat(str(s))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def pkt(d):
    return (d + timedelta(hours=5)).strftime("%H:%M") + " PKT"


def event(username, kind, ip=None, now=None):
    ih = hashlib.sha256(("sindhu-demo|" + ip).encode()).hexdigest()[:16] if ip else None
    _exec("INSERT INTO demo_guest_events (id, username, event, at, ip_hash) VALUES (?,?,?,?,?)",
          (secrets.token_hex(8), str(username)[:40], kind, (now or now_utc()).isoformat(), ih))


def make_password():
    return "-".join(secrets.choice(WORDS) for _ in range(3)) + "-" + f"{secrets.randbelow(1000):03d}"


def _hash(pw):
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt(BCRYPT_COST)).decode()


_DUMMY = [None]


def _dummy_hash():
    if _DUMMY[0] is None:
        _DUMMY[0] = _hash(secrets.token_hex(12))
    return _DUMMY[0]


def active(now=None):
    now = now or now_utc()
    return [g for g in _rows("SELECT * FROM demo_guests WHERE revoked_at IS NULL") if (_dt(g["expires_at"]) or now) > now]


def create(hours=DEFAULT_HOURS, created_by="owner (Telegram)", now=None):
    """-> (username, password, expires_at). Raises PermissionError when 5 guests are active."""
    now = now or now_utc()
    hours = max(1, min(int(hours), MAX_HOURS))
    with _lock:
        if len(active(now)) >= MAX_ACTIVE:
            raise PermissionError(f"{MAX_ACTIVE} web guests are already active")
        for _ in range(20):
            username = f"guest-{secrets.choice(WORDS)}{secrets.randbelow(100):02d}"
            if not _rows("SELECT username FROM demo_guests WHERE username = ?", (username,)):
                break
        password = make_password()
        exp = now + timedelta(hours=hours)
        _exec("INSERT INTO demo_guests (username, password_hash, created_at, expires_at, revoked_at, created_by, last_login_at, login_count) "
              "VALUES (?,?,?,?,NULL,?,NULL,0)", (username, _hash(password), now.isoformat(), exp.isoformat(), created_by))
        event(username, "created", now=now)
    return username, password, exp


def extend(username, hours, now=None):
    now = now or now_utc()
    hours = max(1, min(int(hours), MAX_HOURS))
    g = _rows("SELECT * FROM demo_guests WHERE username = ? AND revoked_at IS NULL", (username,))
    if not g:
        return None
    exp = now + timedelta(hours=hours)
    _exec("UPDATE demo_guests SET expires_at = ? WHERE username = ?", (exp.isoformat(), username))
    event(username, "extended", now=now)
    return exp


def revoke(username, now=None):
    now = now or now_utc()
    g = _rows("SELECT username FROM demo_guests WHERE username = ? AND revoked_at IS NULL", (username,))
    if not g:
        return False
    _exec("UPDATE demo_guests SET revoked_at = ? WHERE username = ?", (now.isoformat(), username))
    event(username, "revoked", now=now)
    return True


def revoke_all(now=None):
    return [g["username"] for g in active(now) if revoke(g["username"], now)]


def listing(now=None, limit=10):
    now = now or now_utc()
    out = []
    for g in _rows("SELECT * FROM demo_guests ORDER BY created_at DESC LIMIT ?", (limit,)):
        exp = _dt(g["expires_at"])
        state = "revoked" if g["revoked_at"] else ("active" if exp and exp > now else "expired")
        out.append({"username": g["username"], "state": state, "expires_at": g["expires_at"], "last_login_at": g["last_login_at"],
                    "login_count": int(g["login_count"] or 0)})
    return out


def _valid_row(g, now):
    exp = _dt(g["expires_at"]) if g else None
    return bool(g) and not g["revoked_at"] and exp is not None and exp > now


def verify(username, password, ip=None, now=None, notify=None):
    """-> {valid, expires_at}. Same work (one bcrypt check) whether or not the username exists."""
    now = now or now_utc()
    u = str(username or "")[:40]
    g = _rows("SELECT * FROM demo_guests WHERE username = ?", (u,)) if u else []
    g = g[0] if g else None
    h = (g["password_hash"] if g else None) or _dummy_hash()
    try:
        ok_pw = bcrypt.checkpw(str(password or "")[:200].encode(), h.encode())
    except Exception:
        ok_pw = False
    ok = ok_pw and _valid_row(g, now)
    if ok:
        _exec("UPDATE demo_guests SET last_login_at = ?, login_count = COALESCE(login_count, 0) + 1 WHERE username = ?", (now.isoformat(), u))
        event(u, "login_ok", ip, now)
        exp = _dt(g["expires_at"])
        msg = f"SINDHU demo: guest {u} logged in (expires {pkt(exp)})."
        try:
            (notify or _notify)(msg)
        except Exception:
            pass
        return {"valid": True, "expires_at": exp.isoformat()}
    event(u or "-", "login_fail", ip, now)
    return {"valid": False, "expires_at": None}


def session_check(username, ev=None, now=None):
    now = now or now_utc()
    u = str(username or "")[:40]
    g = _rows("SELECT * FROM demo_guests WHERE username = ?", (u,)) if u else []
    g = g[0] if g else None
    if ev == "logout" and g:
        event(u, "logout", now=now)
    if _valid_row(g, now):
        return {"valid": True, "expires_at": _dt(g["expires_at"]).isoformat()}
    return {"valid": False, "expires_at": None}


def _notify(text):
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return
    from paper_trading import telegram_bot
    telegram_bot.send_private_message(text)


def demo_url():
    return os.environ.get("DEMO_WEB_URL", "").strip() or "(demo link not set yet: see docs/WEB_DEMO.md)"
