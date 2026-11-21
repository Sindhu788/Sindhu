"""NX N5: reliability helpers. PAPER ONLY; MAIN wallet / tracker are never touched.

  slot_id / trigger_scan   an external scheduler (Cloudflare Workers Cron, Supabase pg_cron, ...) calls /internal/nx/scan-trigger every ~5 min.
                           The HTTP call itself wakes a sleeping free server. Idempotent per 5-minute slot: the same slot twice = no second scan.
                           It never starts a stopped engine, never bypasses the kill switch / safe start / feed guard / data-quality gates:
                           it only asks the already-running engine for one normal tick, and the engine's scan lock refuses overlaps.
  late_tag                 marks a scan that started after a gap longer than SCAN_GAP_MIN (server slept) so reports can label it LATE.
  heartbeat_maybe          one short Hinglish "system theek hai / yeh dikkat hai" Telegram line per UTC day (flag nx_heartbeat).
Flags: nx_scan_trigger (default OFF, behaviour-changing), nx_heartbeat (default ON, read-only message)."""
import os
import threading
from datetime import datetime, timedelta, timezone

SLOT_MIN = 5
RECENT_SCAN_S = 4 * 60            # a scan that started less than this ago already covers the slot
HEARTBEAT_HOUR_UTC = 3            # 08:00 PKT


def _G():
    from paper_trading import grand_risk
    return grand_risk


def slot_id(now=None, minutes=SLOT_MIN):
    now = now or datetime.now(timezone.utc)
    m = (now.minute // minutes) * minutes
    return now.replace(minute=m, second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M")


def last_scan_start(now=None):
    """Newest scan start (datetime UTC) from paper_scan_log, or None."""
    try:
        from paper_trading.ggm import _ts
        rows = _G()._rows("SELECT started_at FROM paper_scan_log ORDER BY started_at DESC LIMIT 1")
        return _ts(rows[0]["started_at"]) if rows else None
    except Exception:
        return None


def late_tag(prev_start, now, gap_min=None):
    """Return {'late': bool, 'minutes': float} for a scan starting at `now` after the previous one at `prev_start`."""
    if gap_min is None:
        from paper_trading.ggm_jobs import SCAN_GAP_MIN as gap_min
    if prev_start is None:
        return {"late": False, "minutes": 0.0}
    mins = (now - prev_start).total_seconds() / 60
    return {"late": mins > gap_min, "minutes": round(mins, 1)}


def trigger_scan(now=None, eng=None, runner=None, last_scan=None):
    """One call from the external scheduler. Returns a small dict; `status` is one of
    disabled | duplicate_slot | engine_not_running | scan_in_progress | recent_scan | started."""
    G = _G()
    now = now or datetime.now(timezone.utc)
    if not G.flag("nx_scan_trigger"):
        return {"ok": False, "status": "disabled"}
    slot = slot_id(now)
    if G.state_get("nx_trigger_slot") == slot:
        return {"ok": True, "status": "duplicate_slot", "slot": slot}
    G.state_set("nx_trigger_slot", slot)                       # claim the slot before doing anything (idempotency)
    if eng is None:
        from paper_trading.engine import engine as eng
    if not eng.is_running():
        return {"ok": False, "status": "engine_not_running", "slot": slot}
    lock = getattr(eng, "_scan_lock", None)
    if lock is not None and lock.locked():
        return {"ok": True, "status": "scan_in_progress", "slot": slot}
    prev = last_scan if last_scan is not None else last_scan_start(now)
    if prev is not None and (now - prev).total_seconds() < RECENT_SCAN_S:
        return {"ok": True, "status": "recent_scan", "slot": slot}
    tag = late_tag(prev, now)
    if tag["late"]:
        try:
            from paper_trading import ggm_jobs
            ggm_jobs._log({"kind": "late_scan", "slot": slot, "gap_minutes": tag["minutes"], "logged_at": now.isoformat(),
                           "action": "scan started by the external trigger after a gap; entries still pass every normal gate (fresh data, feed guard, kill switch)"})
        except Exception:
            pass

    def _go():
        try:
            eng.run_single_tick_now()
        except Exception:
            pass                                              # the engine records the failure itself (receipt + ops_watch streak)
    (runner or (lambda f: threading.Thread(target=f, daemon=True, name="nx-scan-trigger").start()))(_go)
    return {"ok": True, "status": "started", "slot": slot, "late": tag["late"], "gap_minutes": tag["minutes"]}


# ------------------------------------------------------------------ daily heartbeat
def heartbeat_text(now=None):
    G = _G()
    now = now or datetime.now(timezone.utc)
    parts, problems = [], []
    prev = last_scan_start(now)
    if prev is None:
        problems.append("koi scan record nahi mila")
    else:
        age = (now - prev).total_seconds() / 60
        parts.append(f"aakhri scan {age:.0f} min pehle")
        if age > 60:
            problems.append(f"scan {age / 60:.1f} ghante se nahi hua")
    try:
        n24 = G._rows("SELECT count(*) AS n FROM paper_scan_log WHERE started_at >= ?",
                      ((now - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S"),))[0]["n"]
        parts.append(f"24h mein {n24} scans")
    except Exception:
        pass
    try:
        from paper_trading.feed_guard import GUARD
        if GUARD.paused:
            problems.append("data feed ruka hua (naye entries band)")
    except Exception:
        pass
    try:
        from paper_trading import ggm_daily_fwd
        newest, age_d, stale = ggm_daily_fwd.staleness(now)
        parts.append(f"research daily data {newest}")
        if stale:
            problems.append(f"research daily data {age_d} din purana")
    except Exception:
        pass
    head = "SINDHU roz ki khabar: " + ("sab theek hai" if not problems else "dhyan do: " + "; ".join(problems))
    return head + (" (" + ", ".join(parts) + ")" if parts else "") + ". Paper only."


def heartbeat_maybe(now=None, send=None):
    G = _G()
    if not G.flag("nx_heartbeat"):
        return None
    now = now or datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    if now.hour < HEARTBEAT_HOUR_UTC or G.state_get("nx_heartbeat_day") == day:
        return None
    G.state_set("nx_heartbeat_day", day)
    G._send(heartbeat_text(now), send)
    return "sent"
