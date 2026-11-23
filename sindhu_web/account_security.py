"""Master plan V4 U4 / SEC-C: password policy, strength score, wrong-current-password lockout and the account activity log
(audit entries + recent logins) behind the Settings page.

Never stored or logged here: a password, a hash, a username value or a raw IP. IPs are kept only as a keyed hash (HMAC-SHA256 with a
random per-install salt, first 12 hex chars), so the short value cannot be reversed by trying all IPv4 addresses.

Storage follows auth.py: a small JSON file under data/config/ on the laptop, the cloud_settings table on Postgres (survives Render
restarts). The lockout counter is in memory (like the login throttle); a restart clears it, which can only help the owner."""
import hashlib
import hmac
import re
import secrets
import threading
import time
from datetime import datetime, timezone

from data_engine import config as base_config
from data_engine import db_backend, storage

MIN_LENGTH = 12
MAX_LENGTH = 256
MIN_SCORE = 2                      # 0..4; below this the new password is refused as weak
USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]{3,32}$")

_ACTIVITY_FILE = "auth_activity.json"
_ACTIVITY_KEY = "auth_activity"
_AUDIT_KEEP = 100
_LOGINS_KEEP = 10

# ---------------------------------------------------------------- password policy
# A small built-in list (the most common leaked passwords plus project words). Checked case-insensitively on the whole password and on
# its letters-only core, so "Password123!" and "Sindhu2026!!" are refused too.
COMMON_PASSWORDS = frozenset("""
123456 123456789 12345678 1234567890 12345 1234567 111111 000000 123123 654321 666666 121212 112233 123321 159753 987654321
password passw0rd password1 password123 p@ssword p@ssw0rd qwerty qwertyuiop qwerty123 asdfgh asdfghjkl zxcvbnm 1q2w3e4r 1qaz2wsx
abc123 abcdef abcdefgh iloveyou admin administrator root welcome welcome1 letmein login master monkey dragon football baseball
sunshine princess shadow superman batman trustno1 freedom whatever starwars hello hello123 secret secret123 changeme default
pakistan karachi lahore islamabad bismillah allah786 pakistan123 cricket ilovepakistan sindhu sindhupass owner dashboard trading
crypto bitcoin
""".split())
_COMMON_WORDS = tuple(sorted(w for w in COMMON_PASSWORDS if w.isalpha() and len(w) >= 5))
_SEQUENCES = ("abcdefghijklmnopqrstuvwxyz", "0123456789", "qwertyuiopasdfghjklzxcvbnm", "1qaz2wsx3edc4rfv5tgb6yhn7ujm8ik9ol0p")


def _is_sequence(s):
    """True for a run along the alphabet, the digits or a keyboard row (wrapping around, either direction)."""
    s = s.lower()
    if len(s) < 4:
        return False
    for seq in _SEQUENCES:
        loop = seq * (len(s) // len(seq) + 2)
        if s in loop or s in loop[::-1]:
            return True
    return False


def is_common(password, username=""):
    p = (password or "").strip().lower()
    core = re.sub(r"[^a-z]", "", p)
    if p in COMMON_PASSWORDS or (len(core) >= 4 and core in COMMON_PASSWORDS):
        return True
    for w in _COMMON_WORDS:                                # "Sindhu2026!!xx": a common word plus a few extra letters
        if w in core and len(core) - len(w) <= 3:
            return True
    if len(set(p)) <= 2:                                   # "aaaaaaaaaaaa", "abababababab"
        return True
    if _is_sequence(re.sub(r"[^a-z0-9]", "", p)):          # "123456789012", "abcdefghijkl", "qwertyuiopas"
        return True
    u = (username or "").strip().lower()
    if len(u) >= 3 and (p == u or core == re.sub(r"[^a-z]", "", u)):
        return True
    return False


def strength(password, username=""):
    """{score 0..4, label} -- the same rules as the meter in pages_settings.js."""
    p = password or ""
    if not p:
        return {"score": 0, "label": "bahut kamzor"}
    classes = sum(bool(re.search(rx, p)) for rx in (r"[a-z]", r"[A-Z]", r"[0-9]", r"[^A-Za-z0-9]"))
    score = 0
    if len(p) >= MIN_LENGTH:
        score += 1
    if len(p) >= 16:
        score += 1
    if len(p) >= 20:
        score += 1
    if classes >= 3:
        score += 1
    if classes == 4 and len(p) >= MIN_LENGTH:
        score += 1
    if re.search(r"(.)\1\1", p):                           # three of the same character in a row
        score -= 1
    if len(set(p)) < len(p) / 3:
        score -= 1
    if len(p) < MIN_LENGTH or is_common(p, username):
        score = 0
    score = max(0, min(4, score))
    return {"score": score, "label": ["bahut kamzor", "kamzor", "theek", "mazboot", "bahut mazboot"][score]}


def password_problem(password, username=""):
    """None when the new password is acceptable, else a short Hinglish reason (never echoes the password)."""
    p = password or ""
    if len(p) < MIN_LENGTH:
        return f"Password kam se kam {MIN_LENGTH} characters ka hona chahiye."
    if len(p) > MAX_LENGTH:
        return f"Password {MAX_LENGTH} characters se lamba nahi ho sakta."
    if p != p.strip():
        return "Password ke shuru ya aakhir mein space nahi hona chahiye."
    if is_common(p, username):
        return "Ye password bahut aam hai (common list mein hai ya username jaisa hai). Koi aur chuno."
    if strength(p, username)["score"] < MIN_SCORE:
        return "Password kamzor hai. Lamba karo ya bare/chhote letters, number aur symbol milao."
    return None


def username_problem(username):
    u = (username or "").strip()
    if not USERNAME_RE.match(u):
        return "Username 3-32 characters: sirf letters, numbers, . _ -"
    return None


# ---------------------------------------------------------------- wrong current password: lockout with cool-down
MAX_WRONG = 5
WRONG_WINDOW_S = 15 * 60
LOCKOUT_S = 15 * 60

_lock = threading.Lock()
_wrong = []                  # timestamps of recent wrong current-password tries (single-owner app: one global counter)
_locked_until = [0.0]


def lockout_state(now=None):
    now = time.time() if now is None else now
    with _lock:
        _wrong[:] = [t for t in _wrong if now - t < WRONG_WINDOW_S]
        wait = max(0, int(_locked_until[0] - now + 0.999))
        return {"locked": wait > 0, "wait_s": wait, "tries_left": 0 if wait else max(0, MAX_WRONG - len(_wrong))}


def note_wrong(now=None):
    """Record one wrong current password; returns True when this try started a lockout."""
    now = time.time() if now is None else now
    with _lock:
        _wrong[:] = [t for t in _wrong if now - t < WRONG_WINDOW_S]
        _wrong.append(now)
        if len(_wrong) >= MAX_WRONG:
            _locked_until[0] = now + LOCKOUT_S
            _wrong.clear()
            return True
    return False


def note_right():
    with _lock:
        _wrong.clear()


def reset_for_tests():
    with _lock:
        _wrong.clear()
        _locked_until[0] = 0.0


# ---------------------------------------------------------------- activity log (audit + recent logins)
def _load():
    if db_backend.IS_POSTGRES:
        data = storage.get_cloud_setting(_ACTIVITY_KEY) or {}
    else:
        data = base_config.load_or_seed(_ACTIVITY_FILE, {})
    data.setdefault("audit", [])
    data.setdefault("logins", [])
    return data


def _save(data):
    if db_backend.IS_POSTGRES:
        storage.save_cloud_setting(_ACTIVITY_KEY, data, _now_iso())
    else:
        base_config.save_config(_ACTIVITY_FILE, data)


_save_lock = threading.Lock()


def _now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def ip_hash(ip):
    with _save_lock:
        data = _load()
        salt = data.get("ip_salt")
        if not salt:
            salt = secrets.token_hex(16)
            data["ip_salt"] = salt
            _save(data)
    return hmac.new(bytes.fromhex(salt), str(ip or "?").encode("utf-8"), hashlib.sha256).hexdigest()[:12]


def audit(event, ip, **extra):
    """Append one audit row: UTC time, IP hash, what happened. `extra` must hold only counts/flags, never a value."""
    h = ip_hash(ip)
    row = {"at_utc": _now_iso(), "ip_hash": h, "event": str(event)}
    for k, v in extra.items():
        if isinstance(v, (bool, int)) or v is None:
            row[k] = v
    with _save_lock:
        data = _load()
        data["audit"] = ([row] + data["audit"])[:_AUDIT_KEEP]
        _save(data)
    return row


def record_login(ip, method):
    """One successful sign-in (method 'account' or 'env'). Best effort: a failure here never blocks a login."""
    h = ip_hash(ip)
    row = {"at_utc": _now_iso(), "ip_hash": h, "method": "env" if method == "env" else "account"}
    with _save_lock:
        data = _load()
        data["logins"] = ([row] + data["logins"])[:_LOGINS_KEEP]
        _save(data)
    return row


def recent(audit_n=10, logins_n=5):
    data = _load()
    return {"audit": data["audit"][:audit_n], "logins": data["logins"][:logins_n]}
