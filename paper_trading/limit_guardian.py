"""Master plan V3 X19: limit guardian for the free tiers (hitting a limit silently is how the Neon outage happened).

- Database size (Supabase free: 500 MB): measured with data_engine.db_size_guard.database_usage(); one point per UTC day is kept in
  the cloud setting "limit_guardian_history" (max 90 points); a straight-line fit over the last 14 days projects the date the limit
  would be reached. WARN at 70 %, CRITICAL at 90 %.
- Egress (Supabase free: 5 GB / month): the app cannot see the provider's counter. NOT estimated here (an estimate from rows read
  would be guesswork); the owner checks the Supabase usage page weekly (OWNER_TODO).
- Render memory: WARN when the process RSS is >= 430 MB (free plan 512 MB; rollback rule at 450 MB).
- Instance restarts in the last 24 h from server_restart_log.
No purge happens here: retention/purge waits for the weekly export (X18) so nothing is deleted without an archive.
Pure-ish: measure() reads; status() is a pure function of the numbers, so it is testable."""
import time
from datetime import datetime, timedelta, timezone

DB_WARN_PCT, DB_CRIT_PCT = 70.0, 90.0
MEM_WARN_MB = 430.0
_HISTORY_KEY = "limit_guardian_history"


def project_full_date(history, limit_bytes, days=14):
    """history: [(iso_date, bytes)] oldest first. Returns ISO date when the fit reaches limit_bytes, or None (flat/shrinking/too few)."""
    pts = [(datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp() / 86400.0, float(b)) for d, b in history[-days:] if b is not None]
    if len(pts) < 3 or not limit_bytes:
        return None
    n = len(pts)
    mx, my = sum(x for x, _ in pts) / n, sum(y for _, y in pts) / n
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    slope = sum((x - mx) * (y - my) for x, y in pts) / sxx if sxx else 0.0
    if slope <= 0:
        return None
    last_x, last_y = pts[-1]
    days_left = (limit_bytes - last_y) / slope
    if days_left < 0:
        return datetime.fromtimestamp(last_x * 86400.0, timezone.utc).date().isoformat()
    return (datetime.fromtimestamp(last_x * 86400.0, timezone.utc) + timedelta(days=days_left)).date().isoformat()


def status(db_pct=None, rss_mb=None, restarts_24h=None):
    """Worst level over the limits: 'OK' | 'WARN' | 'CRITICAL' plus the reasons."""
    reasons, level = [], "OK"
    if db_pct is not None:
        if db_pct >= DB_CRIT_PCT:
            level = "CRITICAL"
            reasons.append(f"database {db_pct:.0f} % of the free limit")
        elif db_pct >= DB_WARN_PCT:
            level = "WARN"
            reasons.append(f"database {db_pct:.0f} % of the free limit")
    if rss_mb is not None and rss_mb >= MEM_WARN_MB:
        level = "CRITICAL" if level == "CRITICAL" else "WARN"
        reasons.append(f"memory {rss_mb:.0f} MB (free plan 512 MB)")
    if restarts_24h is not None and restarts_24h >= 3:
        level = "CRITICAL" if level == "CRITICAL" else "WARN"
        reasons.append(f"{restarts_24h} restarts in 24 h")
    return level, reasons


def measure(record=True):
    from data_engine import db_size_guard, storage
    usage = db_size_guard.database_usage()
    try:
        from paper_trading import memory_guard
        rss = memory_guard.rss_mb()
    except Exception:
        rss = None
    restarts = None
    try:
        since = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
        restarts = sum(1 for r in storage.list_server_restarts(limit=50) if (r.get("started_at") or "") >= since)
    except Exception:
        pass
    hist = []
    try:
        hist = list(storage.get_cloud_setting(_HISTORY_KEY) or [])
        today = datetime.now(timezone.utc).date().isoformat()
        if record and usage.get("size_bytes") is not None and (not hist or hist[-1][0] != today):
            hist = (hist + [[today, usage["size_bytes"]]])[-90:]
            storage.save_cloud_setting(_HISTORY_KEY, hist, datetime.now(timezone.utc).isoformat())
    except Exception:
        pass
    level, reasons = status(usage.get("pct"), rss, restarts)
    return {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "level": level, "reasons": reasons,
            "db": {"size_mb": None if usage.get("size_bytes") is None else round(usage["size_bytes"] / 1048576, 1),
                   "limit_mb": None if not usage.get("limit_bytes") else round(usage["limit_bytes"] / 1048576),
                   "pct": usage.get("pct"), "top_tables": usage.get("top_tables"),
                   "projected_full": project_full_date([tuple(h) for h in hist], usage.get("limit_bytes"))},
            "memory_rss_mb": None if rss is None else round(rss), "restarts_24h": restarts,
            "egress": "not measured by the app - check the Supabase usage page weekly"}


_last = {}


def last():
    return dict(_last)


def run_once(log=None):
    r = measure()
    prev = _last.get("level")
    _last.clear()
    _last.update(r)
    if log and r["level"] != prev and (r["level"] != "OK" or prev is not None):
        log(f"[limits] {r['level']}: {'; '.join(r['reasons']) or 'all limits OK'}")
    return r
