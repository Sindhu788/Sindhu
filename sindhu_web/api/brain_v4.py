"""Prompt 3 Part E: ONE owner-only, READ-ONLY aggregated endpoint for the "Sindhu Brain" Home panel. Cached 10 s, no writes, no trading
logic. Guests cannot reach it (Prompt 2 allowlist in private_access.middleware, re-checked here). Paper trading only.

GET /api/v4/brain -> mood (blue / amber / red), one Hinglish status sentence built by FIXED RULES (no AI model), market light,
the last 10 decisions from the wallet journal, vitals, wallet card and strategy counts. Every block degrades to None on error."""
import threading
import time
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, Request

router = APIRouter()
_TTL_S = 10
_cache = {"at": 0.0, "data": None}
_lock = threading.Lock()
PKT = timezone(timedelta(hours=5))

# state -> (mood, light, Hinglish sentence). Fixed rules only.
RULES = {
    "ACTIVE": ("blue", "green", "Sab theek hai: Sindhu tayyar hai aur achhe signal ka intezaar kar raha hai."),
    "REGIME_DOWN": ("amber", "red", "Bazaar neeche hai, isliye Sindhu cash mein hai."),
    "VOLATILE": ("amber", "amber", "Bazaar bohat hil raha hai, isliye Sindhu abhi naya trade nahi le raha."),
    "NO_ELIGIBLE_STRATEGY": ("amber", "amber", "Abhi koi strategy pass nahi hui, isliye Sindhu sirf dekh raha hai (shadow mode)."),
    "DAILY_LOSS_LIMIT": ("red", "red", "Aaj ki loss limit lag gayi hai, isliye Sindhu kal tak ruka hua hai."),
    "PAUSED": ("red", "red", "Wallet ruka hua hai. Dobara chalane ke liye aap ki ijazat chahiye."),
    "ENGINE_STOPPED": ("amber", "amber", "Engine abhi band hai, isliye koi scan nahi ho raha."),
    "UNKNOWN": ("amber", "amber", "Halat abhi maloom nahi ho saki. Thori der mein dobara dekhein."),
}
EVENT_TEXT = {"opened": "Trade khola", "closed": "Trade band kiya", "rejected": "Signal chhor diya", "shadow": "Sirf dekha (shadow)",
              "paused": "Rok diya", "unpause": "Dobara chalu", "daily_limit": "Daily limit lagi"}


def both(ts):
    """'2026-11-16 12:00 UTC (17:00 PKT)' from an ISO text or epoch seconds; None stays None."""
    if ts in (None, ""):
        return None
    try:
        if isinstance(ts, (int, float)):
            d = datetime.fromtimestamp(float(ts), timezone.utc)
        else:
            d = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
            d = d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d.astimezone(timezone.utc)
        return f"{d:%Y-%m-%d %H:%M} UTC ({d.astimezone(PKT):%H:%M} PKT)"
    except Exception:
        return str(ts)[:19]


def reason_code(reason):
    """First token of a journal reason when it is a CODE (e.g. 'REGIME_DOWN: ...'); else None."""
    head = str(reason or "").split(":", 1)[0].strip()
    return head if head and head.replace("_", "").isalnum() and head.upper() == head and len(head) <= 32 and " " not in head else None


def feed_item(row):
    ev = str(row.get("event") or "")
    reason = str(row.get("reason") or "")
    code = reason_code(reason)
    name = str(row.get("strategy_id") or "")
    short = name if name.startswith("ST-") else (str(row.get("strategy_name") or "")[:28])
    bits = [EVENT_TEXT.get(ev, ev or "Event")]
    if row.get("symbol"):
        bits.append(str(row["symbol"]))
    if short:
        bits.append(short)
    text = " · ".join(bits)
    detail = reason.split(":", 1)[1].strip() if code and ":" in reason else reason
    return {"event": ev, "text": text, "code": code, "detail": detail[:140], "at": both(row.get("created_at"))}


def _safe(fn, default=None):
    try:
        return fn()
    except Exception:
        return default


def _last_scan():
    from data_engine import storage
    with storage.get_conn() as conn:
        cur = conn.execute("SELECT started_at, completed_at, outcome, coins_scanned, errors FROM paper_scan_log ORDER BY completed_at DESC LIMIT 1")
        r = cur.fetchone()
    if not r:
        return None
    dur = None
    try:
        a, b = (datetime.fromisoformat(str(x).replace("Z", "+00:00")) for x in (r[0], r[1]))
        dur = round((b - a).total_seconds(), 1)
    except Exception:
        pass
    return {"completed_at": both(r[1]), "completed_raw": str(r[1]), "outcome": r[2], "duration_s": dur, "coins_scanned": r[3], "errors": r[4]}


def _strategy_counts():
    import json
    import os
    from paper_trading import p1_gates, wallet
    path = os.path.join(os.path.dirname(wallet.__file__), "validation_classes.json")
    classes = json.load(open(path, encoding="utf-8")).get("classes", {})
    cls_ok, tf_ok, pz = set(p1_gates._cfg("main_wallet_allowed_validation_classes")), set(p1_gates._cfg("main_wallet_allowed_timeframes")), set(wallet.paused())
    active = sum(1 for sid, v in classes.items() if v.get("class") in cls_ok and v.get("entry_tf") in tf_ok and sid not in pz)
    paused = sum(1 for sid in classes if sid in pz)
    from paper_trading import shadow_st4h
    return {"active": active, "shadow": len(classes) - active - paused + len(shadow_st4h.STRATEGIES), "paused": paused,
            "shadow_new": sorted(shadow_st4h.STRATEGIES)}


def build():
    from paper_trading import ops_watch, wallet
    idle = _safe(wallet.idle_state, {"state": "UNKNOWN", "reason": "not available", "idle": True})
    state = idle.get("state") if idle.get("state") in RULES else "UNKNOWN"
    s = _safe(wallet.summary, {}) or {}
    hf = _safe(ops_watch.health_fields, {}) or {}
    if state == "ACTIVE" and hf.get("engine_running") is False:      # ready on paper, but nothing is scanning
        state, idle = "ENGINE_STOPPED", dict(idle, reason="engine is not running: no scans, no new trades")
    mood, light, sentence = RULES[state]
    st = _safe(ops_watch.status, {}) or {}
    scan = _safe(_last_scan)
    return {
        "mood": mood, "state": state, "sentence": sentence,
        "light": {"color": light, "reason": idle.get("reason")},
        "feed": [feed_item(r) for r in (_safe(lambda: wallet.journal(10), []) or [])],
        "vitals": {"last_scan": (scan or {}).get("completed_at") or (f"{hf.get('last_scan_utc')} ({hf.get('last_scan_pkt')})" if hf.get("last_scan_utc") else None),
                   "last_scan_raw": (scan or {}).get("completed_raw"), "scan_duration_s": (scan or {}).get("duration_s"),
                   "coins_scanned": (scan or {}).get("coins_scanned"), "scan_errors": (scan or {}).get("errors"),
                   "engine_running": hf.get("engine_running"), "build": hf.get("build"), "memory_mb": hf.get("memory_mb"),
                   "db_size_mb": st.get("db_size_mb")},
        "wallet": {"equity": s.get("equity"), "cash": s.get("cash"), "open_positions": s.get("open_positions"), "day_pnl": s.get("day_pnl"),
                   "epoch": s.get("epoch"), "epoch_started": both(s.get("epoch_started_at")), "state_reason": idle.get("reason")},
        "strategies": _safe(_strategy_counts),
        "as_of": both(time.time()), "paper_only": True,
    }


@router.get("/api/v4/brain")
def brain(request: Request):
    from sindhu_web import private_access as pa
    if pa.guest_from_request(request) is not None:            # belt and braces: the guest allowlist already answers 403
        raise HTTPException(403, "forbidden")
    now = time.time()
    with _lock:
        if _cache["data"] is not None and now - _cache["at"] < _TTL_S:
            return {**_cache["data"], "cached": True}
    data = build()
    with _lock:
        _cache.update(at=now, data=data)
    return {**data, "cached": False}
