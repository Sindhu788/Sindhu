"""Master plan V4 O1/A3: small operations watcher for the 24/7 Cloud runner.

Every CHECK_EVERY_S (60 s) on one daemon thread it measures, in this order and never raising:
  * database round trip (`SELECT 1`, both backends) -> db_latency_ms (cached for /health, so /health itself never touches the DB)
  * database size every DB_SIZE_EVERY_S (Postgres pg_database_size, SQLite file size) against DB_LIMIT_MB (500)
  * process memory (RSS) against MEM_LIMIT_MB (450, the memory guard's hard limit)
and raises an owner alert (paper_trading.alert_hooks.ops_alert: once per 30 min per type, owner private chat only when configured,
otherwise recorded) when:
  scan_failed   SCAN_FAIL_STREAK (3) scans in a row failed (exception, or no exchange symbols at all)
  memory_high   RSS > 80 % of MEM_LIMIT_MB
  db_size_high  DB size > 80 % of DB_LIMIT_MB
  data_stale    the engine is running but no scan finished successfully for DATA_STALE_MIN (30) minutes (outside wake grace)
Read-only: nothing here changes a gate, a limit, a position or the engine state.
"""
import os
import threading
import time
from datetime import datetime, timedelta, timezone

CHECK_EVERY_S = 60
DB_SIZE_EVERY_S = 15 * 60
SCAN_FAIL_STREAK = 3
ALERT_PCT = 80.0


def _v4(key, default):
    """Master plan V4 D5: value from config/sindhu_v4.json (validated; risk values stricter-only); `default` when absent/invalid."""
    try:
        from paper_trading import config_v4
        return config_v4.get(key)
    except Exception:
        return default


def _f_env(name, default):
    try:
        return float(os.environ.get(name, default))
    except (TypeError, ValueError):
        return float(default)


MEM_LIMIT_MB = _f_env("SINDHU_MEM_HARD_MB", 450)
DB_LIMIT_MB = _f_env("SINDHU_DB_SIZE_LIMIT_MB", 500)
DATA_STALE_MIN = _f_env("SINDHU_DATA_STALE_MIN", 30)

_lock = threading.Lock()
_st = {"consecutive_failures": 0, "last_scan_utc": None, "last_outcome": None, "last_success_utc": None,
       "db_latency_ms": None, "db_ok": None, "db_size_mb": None, "db_size_pct": None, "db_size_at": 0.0,
       "memory_mb": None, "checked_at": None}
_thread = {"t": None}
_PKT = timezone(timedelta(hours=5))


def _now():
    return datetime.now(timezone.utc)


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ") if dt else None


def utc_pkt(dt_or_iso):
    """('2026-11-09 14:05 UTC', '2026-11-09 19:05 PKT') or (None, None)."""
    dt = dt_or_iso
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        except ValueError:
            return None, None
    if not isinstance(dt, datetime):
        return None, None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    u = dt.astimezone(timezone.utc)
    return f"{u:%Y-%m-%d %H:%M} UTC", f"{u.astimezone(_PKT):%Y-%m-%d %H:%M} PKT"


# ----------------------------------------------------------------------------- scan outcome (called by the engine)
def is_failure(outcome, reason=""):
    if outcome == "error":
        return True
    return outcome == "blocked" and "No exchange symbols" in str(reason or "")


def record_scan(outcome, reason="", now=None):
    """Called once at the end of every scan. Kill-switch 'blocked' scans are neutral (neither success nor failure)."""
    now = now or _now()
    with _lock:
        _st["last_scan_utc"] = _iso(now)
        _st["last_outcome"] = outcome
        if is_failure(outcome, reason):
            _st["consecutive_failures"] += 1
        elif outcome in ("complete", "partial"):
            _st["consecutive_failures"] = 0
            _st["last_success_utc"] = _iso(now)
        streak = _st["consecutive_failures"]
    if streak >= SCAN_FAIL_STREAK:            # sent on a short daemon thread: a slow Telegram call never delays the scan thread
        from paper_trading import alert_hooks
        args = ("scan_failed", f"Scan failed {streak} times in a row",
                f"Last outcome: {outcome} ({str(reason or '')[:120]}). New entries wait; open positions keep their stops.")
        if alert_hooks.RUN_SYNC:
            alert_hooks.ops_alert(*args)
        else:
            threading.Thread(target=alert_hooks.ops_alert, args=args, daemon=True, name="ops-alert").start()


# ----------------------------------------------------------------------------- measurements
def measure_db_latency():
    from data_engine import storage
    t0 = time.perf_counter()
    try:
        with storage.get_conn() as c:
            c.execute("SELECT 1").fetchone()
        return round((time.perf_counter() - t0) * 1000, 1), True
    except Exception:
        return None, False


def measure_db_size():
    from data_engine import db_size_guard
    u = db_size_guard.database_usage(top_n=1)
    if u.get("size_bytes") is None:
        return None, None
    mb = u["size_bytes"] / (1024 * 1024)
    return round(mb, 1), round(100.0 * mb / DB_LIMIT_MB, 1) if DB_LIMIT_MB > 0 else None


def check_once(engine_obj=None, now=None, rss=None, latency_fn=None, size_fn=None, in_grace=None):
    """One pass. Returns the list of alert codes raised this pass. Never raises."""
    raised = []
    try:
        from paper_trading import alert_hooks, memory_guard
        now = now or _now()
        lat, ok = (latency_fn or measure_db_latency)()
        mono = time.monotonic()
        with _lock:
            _st.update(db_latency_ms=lat, db_ok=ok, checked_at=_iso(now))
            size_due = mono - _st["db_size_at"] >= DB_SIZE_EVERY_S or _st["db_size_at"] == 0.0
        if size_due and ok:
            mb, pct = (size_fn or measure_db_size)()
            with _lock:
                _st.update(db_size_mb=mb, db_size_pct=pct, db_size_at=mono)
        rss = memory_guard.rss_mb() if rss is None else rss
        with _lock:
            _st["memory_mb"] = round(rss, 1) if rss else None
            pct = _st["db_size_pct"]
            last_ok = _st["last_success_utc"]
        mem_pct = float(_v4("ops_mem_alert_pct", ALERT_PCT))
        if rss and rss > MEM_LIMIT_MB * mem_pct / 100:
            alert_hooks.ops_alert("memory_high", f"Cloud memory high: {rss:.0f} MB",
                                  f"Over {mem_pct:.0f}% of the {MEM_LIMIT_MB:.0f} MB limit (plan 512 MB).")
            raised.append("memory_high")
        if pct is not None and pct > float(_v4("ops_db_alert_pct", ALERT_PCT)):
            alert_hooks.ops_alert("db_size_high", f"Database {pct:.0f}% full",
                                  f"{_st['db_size_mb']} MB of {DB_LIMIT_MB:.0f} MB. Writes fail at 100%: free space or raise the plan.")
            raised.append("db_size_high")
        running = bool(getattr(engine_obj, "_running", False)) if engine_obj is not None else False
        if in_grace is None:
            try:
                from paper_trading import instance_state
                in_grace = instance_state.in_wake_grace()
            except Exception:
                in_grace = False
        if running and not in_grace:
            ref = last_ok or getattr(engine_obj, "_started_at", None)
            try:
                ref_dt = datetime.fromisoformat(str(ref).replace("Z", "+00:00")) if ref else None
                if ref_dt is not None and ref_dt.tzinfo is None:
                    ref_dt = ref_dt.replace(tzinfo=timezone.utc)
            except ValueError:
                ref_dt = None
            if ref_dt is not None and (now - ref_dt).total_seconds() > DATA_STALE_MIN * 60:
                mins = int((now - ref_dt).total_seconds() // 60)
                alert_hooks.ops_alert("data_stale", f"Data stale: no successful scan for {mins} min",
                                      f"Limit {DATA_STALE_MIN:.0f} min. Stale data is already blocked by the freshness gate.")
                raised.append("data_stale")
    except Exception:
        pass
    return raised


# ----------------------------------------------------------------------------- health fields (no DB, no network)
def build_id():
    c = (os.environ.get("RENDER_GIT_COMMIT") or os.environ.get("SINDHU_BUILD_ID") or "").strip()
    return c[:7] if c else "local"


def health_fields(engine_obj=None):
    if engine_obj is None:
        try:
            from paper_trading.engine import engine as engine_obj
        except Exception:
            engine_obj = None
    with _lock:
        st = dict(_st)
    last = (getattr(engine_obj, "_last_tick_at", None) if engine_obj is not None else None) or st["last_success_utc"]
    utc_s, pkt_s = utc_pkt(last) if last else (None, None)
    mem = st["memory_mb"]
    if mem is None:
        try:
            from paper_trading import memory_guard
            mem = round(memory_guard.rss_mb(), 1) or None
        except Exception:
            mem = None
    return {
        "status": "ok",
        "engine_running": bool(getattr(engine_obj, "_running", False)) if engine_obj is not None else None,
        "last_scan_utc": utc_s, "last_scan_pkt": pkt_s,
        "memory_mb": mem, "db_latency_ms": st["db_latency_ms"], "build": build_id(),
    }


def status():
    with _lock:
        return dict(_st, consecutive_failure_alert_at=SCAN_FAIL_STREAK)


def _loop(engine_obj_getter, every):
    while True:
        try:
            check_once(engine_obj_getter())
        except Exception:
            pass
        try:                                     # Prompt 2: guest-link "5 minutes left" / "expired" notices (never raises)
            from sindhu_web import private_access
            private_access.tick()
        except Exception:
            pass
        try:                                     # Prompt 3: ST-PB4H / ST-BR4H shadow signals, one coin per loop (journal only, never a trade)
            from paper_trading import shadow_st4h
            shadow_st4h.tick()
        except Exception:
            pass
        time.sleep(every)


def start_thread(every=CHECK_EVERY_S):
    """Idempotent. Called once from the Cloud lifespan."""
    t = _thread["t"]
    if t is not None and t.is_alive():
        return False

    def _get():
        from paper_trading.engine import engine
        return engine
    t = threading.Thread(target=_loop, args=(_get, every), daemon=True, name="ops-watch")
    _thread["t"] = t
    t.start()
    return True
