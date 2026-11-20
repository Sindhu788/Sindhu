"""Grand plan D5 (Plan B, offline demo): signed, time-limited guest codes for the separate "SINDHU Intelligence" demo app.

The demo app is fully offline (bundled synthetic data, no server, no network permission), so a guest code is checked on the phone:
    code = base32( slot (1 byte) | expiry in minutes since 2026-01-01 UTC (3 bytes) | HMAC-SHA256(KEY, first 4 bytes)[:6] )
    -> 16 characters, shown as XXXX-XXXX-XXXX-XXXX.
KEY is PUBLIC BY DESIGN: it is compiled into the demo app (anyone can extract it from the APK). That is acceptable only because the
demo holds nothing real: a forged code unlocks the same synthetic sample data that is shipped inside the app. It is not a production
secret and protects no production data, token or account.
Limits (documented in docs/DEMO.md): an offline code cannot be revoked early (the phone never asks a server); /guest_revoke only
marks the slot as revoked in the owner's list and frees the slot. The phone's clock decides expiry, so a guest who winds the clock back
can stretch a code (again: only synthetic data). 5 slots G1..G5; default 1 hour, maximum 72 hours."""
import base64
import hashlib
import hmac
from datetime import datetime, timedelta, timezone

KEY = b"sindhu-intelligence-demo-guest-v1"     # public by design (see above); the Dart demo app has the same constant
EPOCH = datetime(2026, 1, 1, tzinfo=timezone.utc)
SLOTS = ("G1", "G2", "G3", "G4", "G5")
DEFAULT_HOURS, MAX_HOURS = 1, 72
STATE_KEY = "demo_guests"


def _mac(payload):
    return hmac.new(KEY, payload, hashlib.sha256).digest()[:6]


def make_code(slot_index, expires_at):
    minutes = int((expires_at - EPOCH).total_seconds() // 60)
    if not 0 <= slot_index < len(SLOTS) or not 0 < minutes < 2 ** 24:
        raise ValueError("bad slot or expiry")
    payload = bytes([slot_index]) + minutes.to_bytes(3, "big")
    raw = base64.b32encode(payload + _mac(payload)).decode().rstrip("=")
    return "-".join(raw[i:i + 4] for i in range(0, 16, 4))


def verify(code, now=None):
    """-> (slot, expires_at) for a valid, unexpired code; raises ValueError otherwise. Same rules as the demo app."""
    now = now or datetime.now(timezone.utc)
    s = "".join(ch for ch in str(code).upper() if ch.isalnum())
    if len(s) != 16:
        raise ValueError("format")
    try:
        raw = base64.b32decode(s)
    except Exception:
        raise ValueError("format")
    payload, mac = raw[:4], raw[4:]
    if not hmac.compare_digest(mac, _mac(payload)):
        raise ValueError("signature")
    slot = payload[0]
    if slot >= len(SLOTS):
        raise ValueError("slot")
    exp = EPOCH + timedelta(minutes=int.from_bytes(payload[1:], "big"))
    if exp <= now:
        raise ValueError("expired")
    if exp - now > timedelta(hours=MAX_HOURS, minutes=1):
        raise ValueError("too_long")
    return SLOTS[slot], exp


def _state():
    from paper_trading import grand_risk
    return grand_risk.state_get(STATE_KEY, {}) or {}


def _save(st, now):
    from paper_trading import grand_risk
    grand_risk.state_set(STATE_KEY, st, now)


def active(st, now):
    out = {}
    for s, v in st.items():
        try:
            if not v.get("revoked") and datetime.fromisoformat(v["expires_at"]) > now:
                out[s] = v
        except Exception:
            continue
    return out


def issue(hours=DEFAULT_HOURS, now=None, slot=None):
    now = now or datetime.now(timezone.utc)
    hours = max(1, min(int(hours), MAX_HOURS))
    st = _state()
    act = active(st, now)
    if slot is None:
        free = [s for s in SLOTS if s not in act]
        if not free:
            raise PermissionError("all 5 guest slots are in use")
        slot = free[0]
    if slot not in SLOTS:
        raise ValueError("bad slot")
    exp = (now + timedelta(hours=hours)).replace(second=0, microsecond=0) + timedelta(minutes=1)
    code = make_code(SLOTS.index(slot), exp)
    st[slot] = {"issued_at": now.isoformat(), "expires_at": exp.isoformat(), "revoked": False, "hours": hours}
    _save(st, now)
    return slot, code, exp


def revoke(slot, now=None):
    now = now or datetime.now(timezone.utc)
    st = _state()
    if slot not in st:
        return False
    st[slot]["revoked"] = True
    st[slot]["revoked_at"] = now.isoformat()
    _save(st, now)
    return True


def listing(now=None):
    now = now or datetime.now(timezone.utc)
    st = _state()
    act = active(st, now)
    rows = []
    for s in SLOTS:
        v = st.get(s)
        if not v:
            rows.append((s, "free"))
        elif s in act:
            mins = int((datetime.fromisoformat(v["expires_at"]) - now).total_seconds() // 60)
            rows.append((s, f"active, {mins} min left"))
        else:
            rows.append((s, "revoked (offline code may still open until it expires)" if v.get("revoked") else "expired"))
    return rows
