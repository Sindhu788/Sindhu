"""Guest accounts for the demo: guest1..guest5, passwords stored ONLY as bcrypt hashes.

Environment (names only):
  DEMO_GUEST_HASHES    "guest1=<bcrypt hash>;guest2=<bcrypt hash>;..."   (hashes, never plaintext)
  DEMO_GUEST_DISABLED  "guest3,guest4"                                     (optional per-guest switch)
  DEMO_SESSION_SECRET  random string; session tokens are stored HMAC-hashed with it
Plaintext passwords exist only in the owner's local master env file (section DEMO_GUESTS), written by scripts/demo/guests_cli.py."""
import hashlib
import hmac
import os
import secrets
import threading
import time

import bcrypt

GUEST_NAMES = tuple(f"guest{i}" for i in range(1, 6))
SESSION_SECONDS = 3600                     # server-side hard expiry (the cookie max-age is only a hint)
MAX_TRIES = 5                              # failed tries per IP ...
WINDOW_SECONDS = 15 * 60                   # ... in 15 minutes; the 6th attempt is locked out
_DUMMY = bcrypt.hashpw(b"x", bcrypt.gensalt(rounds=4))      # equalises timing for unknown / disabled users


def now():
    return time.time()


def parse_hashes(raw):
    out = {}
    for part in (raw or "").split(";"):
        if "=" in part:
            name, h = part.split("=", 1)
            name, h = name.strip().lower(), h.strip()
            if name in GUEST_NAMES and h.startswith("$2"):
                out[name] = h.encode()
    return out


class GuestStore:
    def __init__(self, environ=None, clock=now):
        env = os.environ if environ is None else environ
        self.hashes = parse_hashes(env.get("DEMO_GUEST_HASHES", ""))
        self.disabled = {x.strip().lower() for x in env.get("DEMO_GUEST_DISABLED", "").split(",") if x.strip()}
        self._key = (env.get("DEMO_SESSION_SECRET") or secrets.token_hex(32)).encode()
        self.clock = clock
        self._lock = threading.Lock()
        self._sessions = {}                # hmac(token) -> (username, expires_at)
        self._fails = {}                   # ip -> [timestamps]
        self._ufails = {}                  # username -> [timestamps]

    # ------------------------------------------------------------------ throttling (5 failures / 15 min / IP)
    def _recent(self, book, key):
        t = self.clock()
        lst = [x for x in book.get(key, []) if t - x < WINDOW_SECONDS]
        book[key] = lst
        return lst

    def locked(self, ip, username=""):
        with self._lock:
            if len(self._recent(self._fails, ip)) >= MAX_TRIES:
                return True
            return bool(username) and len(self._recent(self._ufails, username)) >= MAX_TRIES * 2

    def _failed(self, ip, username):
        with self._lock:
            self._recent(self._fails, ip).append(self.clock())
            self._recent(self._ufails, username).append(self.clock())

    # ------------------------------------------------------------------ login / sessions
    def login(self, username, password, ip):
        """-> session token (str) or None. The caller must check locked() first."""
        user = (username or "").strip().lower()[:20]
        pw = (password or "")[:200].encode("utf-8", "ignore")
        h = self.hashes.get(user)
        usable = bool(h) and user not in self.disabled
        try:
            ok = bcrypt.checkpw(pw, h if usable else _DUMMY) and usable
        except ValueError:
            ok = False
        if not ok:
            self._failed(ip, user)
            return None
        with self._lock:
            self._fails.pop(ip, None)
        token = secrets.token_urlsafe(32)
        with self._lock:
            self._sessions[self._digest(token)] = (user, self.clock() + SESSION_SECONDS)
        return token

    def _digest(self, token):
        return hmac.new(self._key, token.encode(), hashlib.sha256).hexdigest()

    def session(self, token):
        """-> (username, expires_at) while valid, else None (expired / disabled / unknown sessions are deleted)."""
        if not token:
            return None
        d = self._digest(token)
        with self._lock:
            s = self._sessions.get(d)
            if not s:
                return None
            if self.clock() >= s[1] or s[0] in self.disabled:
                self._sessions.pop(d, None)
                return None
            return s

    def logout(self, token):
        if token:
            with self._lock:
                self._sessions.pop(self._digest(token), None)
