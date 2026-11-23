"""Mobile P3 Part B: minimal, safe owner controls from the phone. PAPER ONLY.

Allow-list (server side; anything else -> 403 and audited):
    lab_pause / lab_resume   target LAB-1..LAB-5 only (MAIN_WALLET or any other id -> 403 "main_forbidden" / "bad_target")
    lab_strategy_pause / lab_strategy_resume   target "<LAB wallet id>:<strategy id>" (LAB-1..5 or a custom LAB-xxxxxxxx; MAIN -> 403).
                             Resuming a strategy the decay monitor paused also needs "confirm_decay": true (else 409).
    lab_custom_create        GGM M1: target = the new custom LAB wallet name; body "params": {start_balance, strategies, exit_profile}.
                             Same validation as the web form (paper_trading/lab_web.validate_create); field errors -> 400 with field + hi + en.
    device_revoke            target = a paired device id
    health_check             no target: runs the m1_watch checks and clears the phone snapshot cache (data refresh)
Flow: POST /control/session (device token + owner device + the app's fresh PIN / biometric re-check) -> short-lived control token
(10 min, bound to that one device, only its SHA-256 hash is stored). Action: device token + X-Control-Token + Idempotency-Key.
Rate limit 5 actions / 10 min / device (429). Every action (ok, rejected, rate-limited) -> mobile_audit row + short Telegram note
(no token, no secret, no balance). An Idempotency-Key replay returns the first answer and runs nothing again."""
import hashlib
import hmac
import json
import re
import secrets
import threading
import uuid
from datetime import datetime, timedelta, timezone

from sindhu_web import mobile_auth as MA

CONTROL_TTL_S = 600
RATE_MAX = 5
RATE_WINDOW_S = 600
IDEM_TTL_S = 24 * 3600
ALLOWED = ("lab_pause", "lab_resume", "lab_strategy_pause", "lab_strategy_resume", "lab_custom_create", "device_revoke", "health_check")
REAUTH_METHODS = ("pin", "biometric")
REAUTH_MAX_AGE_S = 120
_PEPPER = "sindhu-mobile-control-v1"
_LAB_RE = re.compile(r"^LAB-[1-5]$")
_DEV_RE = re.compile(r"^[0-9a-f]{12}$")
_STRAT_RE = re.compile(r"^(LAB-[1-5]|LAB-[0-9a-f]{8}):[A-Za-z0-9_-]{2,40}$")
_lock = threading.RLock()
_hits = {}
_ready = [None]
TABLES = ("mobile_control_tokens", "mobile_idempotency")


def _now():
    return datetime.now(timezone.utc)


def _conn():
    from data_engine import storage
    return storage.get_conn()


def ensure():
    ident = MA._ident()
    if _ready[0] == ident:
        return
    from data_engine import db_backend
    with _conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS mobile_control_tokens (id TEXT PRIMARY KEY, device_id TEXT, token_hash TEXT, created_at TEXT, "
                  "expires_at TEXT, reauth TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS mobile_idempotency (key_hash TEXT PRIMARY KEY, device_id TEXT, action TEXT, status INTEGER, "
                  "body TEXT, created_at TEXT)")
        if db_backend.IS_POSTGRES:
            for t in TABLES:
                c.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
                c.execute(f"REVOKE ALL ON {t} FROM anon, authenticated")
    _ready[0] = ident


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


def _hash(v):
    return hashlib.sha256(f"{_PEPPER}|{v}".encode()).hexdigest()


def is_owner(dev):
    """Owner role = a device paired with the owner's one-time code (scope 'read'), never a demo device and never revoked."""
    scopes = (dev.get("scopes") or "").split(",")
    return bool(dev) and MA.SCOPE_DEMO not in scopes and MA.SCOPES_READ in scopes and not int(dev.get("revoked") or 0)


def _note(text):
    MA._alert(text)


def audit(dev_id, what, status):
    MA.audit(dev_id, ("control:" + what)[:80], status)


# ------------------------------------------------------------------ control session
def open_session(dev, reauth, now=None):
    """-> (status, body). Needs the owner device and a fresh app-side re-check {"method": "pin"|"biometric", "at": iso, "ok": true}."""
    now = now or _now()
    if not is_owner(dev):
        audit(dev.get("id"), "session", 403)
        _note("SINDHU control: session refused (not the owner device).")
        return 403, {"error": "not_owner"}
    r = reauth if isinstance(reauth, dict) else {}
    at = None
    try:
        at = datetime.fromisoformat(str(r.get("at"))) if r.get("at") else None
        if at is not None and at.tzinfo is None:
            at = at.replace(tzinfo=timezone.utc)
    except Exception:
        at = None
    if r.get("ok") is not True or r.get("method") not in REAUTH_METHODS or at is None or abs((now - at).total_seconds()) > REAUTH_MAX_AGE_S:
        audit(dev["id"], "session", 403)
        return 403, {"error": "reauth_required"}
    token = secrets.token_urlsafe(32)
    exp = now + timedelta(seconds=CONTROL_TTL_S)
    with _lock:
        _exec("DELETE FROM mobile_control_tokens WHERE device_id = ?", (dev["id"],))       # one live control token per device
        _exec("INSERT INTO mobile_control_tokens (id, device_id, token_hash, created_at, expires_at, reauth) VALUES (?,?,?,?,?,?)",
              (uuid.uuid4().hex, dev["id"], _hash(token), now.isoformat(), exp.isoformat(), r.get("method")))
    audit(dev["id"], "session", 200)
    return 200, {"control_token": token, "expires_in": CONTROL_TTL_S, "expires_at": exp.isoformat(), "allowed_actions": list(ALLOWED)}


def _token_ok(dev, token, now):
    if not token or len(token) > 200:
        return False
    rows = _rows("SELECT * FROM mobile_control_tokens WHERE token_hash = ?", (_hash(token),))
    if not rows:
        return False
    t = rows[0]
    return hmac.compare_digest(t["token_hash"], _hash(token)) and t["device_id"] == dev["id"] and datetime.fromisoformat(t["expires_at"]) > now


def _rate_ok(dev_id, now_s):
    with _lock:
        lst = [t for t in _hits.get(dev_id, []) if now_s - t < RATE_WINDOW_S]
        if len(lst) >= RATE_MAX:
            _hits[dev_id] = lst
            return False
        lst.append(now_s)
        _hits[dev_id] = lst
        return True


def _reset_for_tests():
    with _lock:
        _hits.clear()
        _ready[0] = None


def _execute(action, target, dev, body=None):
    if action == "lab_custom_create":
        from paper_trading import lab_web
        p = (body or {}).get("params") or {}
        p = p if isinstance(p, dict) else {}
        w = lab_web.create_custom({"name": target, "start_balance": p.get("start_balance"), "strategies": p.get("strategies") or [],
                                   "exit_profile": p.get("exit_profile") or "none"}, actor="phone:" + dev["id"])
        try:
            from sindhu_web.api import mobile_v1
            mobile_v1.clear_snapshots()
        except Exception:
            pass
        return {"done": action, "wallet_id": w["id"], "name": w["name"], "paper_only": True}
    if action in ("lab_strategy_pause", "lab_strategy_resume"):
        from paper_trading import lab_web
        wid, sid = target.split(":", 1)
        res = lab_web.set_strategy_paused(wid, sid, action == "lab_strategy_pause", actor="phone:" + dev["id"],
                                          confirm_decay=bool((body or {}).get("confirm_decay")))
        try:
            from sindhu_web.api import mobile_v1
            mobile_v1.clear_snapshots()
        except Exception:
            pass
        return {"done": action, "wallet_id": wid, "strategy_id": sid, "status": res["status"], "decay_cleared": res["decay_cleared"]}
    if action in ("lab_pause", "lab_resume"):
        from paper_trading import lab_buckets
        res = lab_buckets.set_paused(target, action == "lab_pause", actor="phone:" + dev["id"])
        try:
            from sindhu_web.api import mobile_v1
            mobile_v1.clear_snapshots()
        except Exception:
            pass
        return {"done": action, "wallet_id": target, "paused": res["paused"]}
    if action == "device_revoke":
        ok = MA.revoke(target, reason="owner from the phone")
        return {"done": action, "device_id": target, "revoked": bool(ok), "note": None if ok else "already revoked or unknown"}
    if action == "health_check":
        from paper_trading import m1_watch
        results = m1_watch.run_checks()
        try:
            from sindhu_web.api import mobile_v1
            mobile_v1.clear_snapshots()
        except Exception:
            pass
        bad = [r.get("code") for r in results if not r.get("ok")]
        return {"done": action, "checks": len(results), "failing": bad, "refreshed": True}
    raise PermissionError("not_allowed")


def run_action(dev, control_token, idem_key, body, now=None):
    """-> (status, body). Order: control token -> idempotency key -> replay -> rate limit -> allow-list / target -> run."""
    now = now or _now()
    b = body if isinstance(body, dict) else {}
    action = str(b.get("action") or "")[:40]
    target = str(b.get("target") or "")[:64]
    label = re.sub(r"[^a-z_]", "", action.lower())[:20] or "unknown"
    if not _token_ok(dev, control_token, now):
        audit(dev["id"], label, 403)
        _note(f"SINDHU control: '{label}' refused (control token missing, expired or for another device).")
        return 403, {"error": "control_token_invalid"}
    key = str(idem_key or "").strip()
    if not (8 <= len(key) <= 100) or not re.fullmatch(r"[A-Za-z0-9_\-:.]+", key):
        audit(dev["id"], label, 400)
        return 400, {"error": "idempotency_key_required"}
    kh = _hash(dev["id"] + "|" + key)
    prev = _rows("SELECT * FROM mobile_idempotency WHERE key_hash = ?", (kh,))
    if prev and (now - datetime.fromisoformat(prev[0]["created_at"])).total_seconds() < IDEM_TTL_S:
        out = json.loads(prev[0]["body"])
        out["replayed"] = True
        return int(prev[0]["status"]), out
    if not _rate_ok(dev["id"], now.timestamp()):
        audit(dev["id"], label, 429)
        _note(f"SINDHU control: '{label}' rate-limited (max {RATE_MAX} actions per 10 min).")
        return 429, {"error": "rate_limited"}
    status, out = 200, None
    if action not in ALLOWED:
        status, out = 403, {"error": "action_not_allowed"}
    elif action in ("lab_pause", "lab_resume") and not _LAB_RE.match(target):
        status, out = 403, {"error": "main_forbidden" if "MAIN" in target.upper() else "bad_target"}
    elif action in ("lab_strategy_pause", "lab_strategy_resume") and not _STRAT_RE.match(target):
        status, out = 403, {"error": "main_forbidden" if "MAIN" in target.upper() else "bad_target"}
    elif action == "device_revoke" and not _DEV_RE.match(target):
        status, out = 403, {"error": "bad_target"}
    else:
        try:
            out = _execute(action, target, dev, b)
        except PermissionError as e:
            if str(e) == "decay_confirm_required":
                status, out = 409, {"error": "decay_confirm_required"}
            else:
                status, out = 403, {"error": "action_not_allowed"}
        except KeyError:
            status, out = 404, {"error": "unknown_wallet_or_strategy"}
        except ValueError as e:                          # lab_web.LabInputError (a ValueError) carries field + hi + en
            status, out = 400, {"error": "invalid_input:" + str(getattr(e, "field", None) or "value")[:20]}
        except Exception as e:
            status, out = 500, {"error": "failed:" + type(e).__name__}
    shown = target if (_LAB_RE.match(target) or _STRAT_RE.match(target) or _DEV_RE.match(target) or target.upper().startswith("MAIN")) else "-"
    audit(dev["id"], f"{label}:{shown}", status)
    _note(f"SINDHU control: {label} {shown} -> {'OK' if status == 200 else out.get('error')} (phone {dev['id']}).")
    _exec("DELETE FROM mobile_idempotency WHERE key_hash = ?", (kh,))
    _exec("INSERT INTO mobile_idempotency (key_hash, device_id, action, status, body, created_at) VALUES (?,?,?,?,?,?)",
          (kh, dev["id"], label, status, json.dumps(out, default=str), now.isoformat()))
    return status, out


def cleanup(now=None):
    now = now or _now()
    _exec("DELETE FROM mobile_control_tokens WHERE expires_at < ?", (now.isoformat(),))
    _exec("DELETE FROM mobile_idempotency WHERE created_at < ?", ((now - timedelta(seconds=IDEM_TTL_S)).isoformat(),))
