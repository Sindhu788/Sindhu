"""Master plan V4 O1: the Cloud engine comes back by itself after a restart / redeploy / free-plan wake, if it was running before.

The owner's desired state lives in the paper-trading settings blob (pt_config: Postgres cloud_settings on the Cloud, the JSON file
locally), so it survives Render's ephemeral filesystem:
    engine_enabled      True/False  -- last deliberate Start/Stop (already used by paper_trading.engine.resume_engine_on_startup)
    engine_enabled_at   ISO UTC     -- when that choice was made (new; lets resume see a kill switch cleared AFTER the choice)
    engine_enabled_by   short label -- who made it ("dashboard", "telegram", ...)

Rules (safest first):
  * A deliberate Stop stays stopped across restarts (engine_enabled False -> nothing starts).
  * The kill switch always wins: active -> stay OFF. A kill switch that was cleared AFTER the last Start also keeps the engine OFF
    (kill_switch.deactivate() never restarts trading; a human presses Start again). A Start saved before this module existed has
    no timestamp: then the old behaviour (resume) is kept, since the kill switch is not active.
  * Maintenance Mode active -> stay OFF. SINDHU_SAFE_START=1 -> stay OFF.
  * Database not reachable yet (cold Supabase) -> nothing is started; retried in the background with growing waits. A read error is
    never treated as "it was off" or "kill switch is off".
Paper trading only. Nothing here touches a gate, a risk limit or an order.
"""
import os
import threading
import time
from datetime import datetime, timezone

RETRY_DELAYS_S = (5, 15, 30, 60, 120, 300, 600)
_state = {"last_result": None, "last_reason": None, "attempts": 0, "at": None}
_retry_lock = threading.Lock()
_retry_thread = {"t": None}


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _default_log(msg):
    try:
        from data_engine.logging_setup import log
        log(msg)
    except Exception:
        print(msg, flush=True)


def record_desired(running, by="dashboard"):
    """Persist the owner's deliberate Start (True) or Stop (False) with a timestamp. Raises if the save fails (callers decide)."""
    from paper_trading import config as pt_config
    return pt_config.update(engine_enabled=bool(running), engine_enabled_at=_now_iso(), engine_enabled_by=str(by)[:40])


def status():
    """Last resume decision, for /health/details. In memory only."""
    return dict(_state)


def _parse(ts):
    if not ts:
        return None
    try:
        dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def decide(settings, kill_state, maintenance_active=False, safe_start=False):
    """Pure decision: (start: bool, reason: str). Never starts on doubt."""
    if safe_start:
        return False, "safe startup is enabled"
    if not settings.get("engine_enabled", False):
        return False, "it was stopped deliberately (or never started)"
    if kill_state.get("active"):
        return False, "kill switch is active"
    if maintenance_active:
        return False, "maintenance mode is active"
    deact = kill_state.get("deactivated_at")
    if deact:
        chosen = _parse(settings.get("engine_enabled_at"))
        cleared = _parse(deact)
        # chosen is None: a Start saved before this module existed (no timestamp). Same behaviour as before (resume): the
        # kill switch is not active, so no gate is overridden; the next Start/Stop records the time and the strict rule applies.
        if chosen is not None and cleared is not None and cleared >= chosen:
            return False, "kill switch was cleared after the last Start: press Start again"
    return True, "it was running before the restart"


def _maintenance_active():
    try:
        from paper_trading import maintenance_mode
        return bool(maintenance_mode.get_state().get("active"))
    except Exception:
        return False


def try_resume_once(log=None, engine_obj=None):
    """One attempt. Returns 'started' | 'already_running' | 'stay_off' | 'retry' (database/read problem)."""
    log = log or _default_log
    _state["attempts"] += 1
    _state["at"] = _now_iso()
    try:
        from paper_trading import config as pt_config, kill_switch
        if engine_obj is None:
            from paper_trading.engine import engine as engine_obj
        settings = pt_config.load()
        kill_state = kill_switch.status()
    except Exception as exc:
        _state.update(last_result="retry", last_reason=f"settings or kill switch unreadable ({type(exc).__name__})")
        log(f"[paper-trading] Auto-resume: settings/kill switch not readable yet ({type(exc).__name__}); will retry.")
        return "retry"
    start, reason = decide(settings, kill_state, _maintenance_active(), os.environ.get("SINDHU_SAFE_START") == "1")
    if not start:
        _state.update(last_result="stay_off", last_reason=reason)
        log(f"[paper-trading] Staying OFF -- {reason}.")
        return "stay_off"
    if engine_obj.is_running():
        _state.update(last_result="already_running", last_reason=reason)
        return "already_running"
    try:
        engine_obj.start(log=log)
    except RuntimeError as exc:          # kill switch turned on in between / safe start: never forced
        _state.update(last_result="stay_off", last_reason=str(exc)[:160])
        log(f"[paper-trading] Staying OFF -- {exc}")
        return "stay_off"
    except Exception as exc:
        _state.update(last_result="retry", last_reason=f"start failed ({type(exc).__name__})")
        log(f"[paper-trading] Auto-resume: start failed ({type(exc).__name__}); will retry.")
        return "retry"
    _state.update(last_result="started", last_reason=reason)
    log(f"[paper-trading] Restoring to ON -- {reason}.")
    return "started"


def resume_on_startup(log=None, engine_obj=None, delays=RETRY_DELAYS_S, sleep=time.sleep, background=True):
    """Called once from the app lifespan. First attempt inline (same order as before); on a read/start problem the remaining
    attempts run on one daemon thread so app startup is never blocked or crashed by a slow database. Never raises."""
    try:
        res = try_resume_once(log, engine_obj)
    except Exception:
        res = "retry"
    if res != "retry" or not delays:
        return res

    def _retry_loop():
        for d in delays:
            sleep(d)
            try:
                r = try_resume_once(log, engine_obj)
            except Exception:
                r = "retry"
            if r != "retry":
                return
        (log or _default_log)("[paper-trading] Auto-resume gave up after all retries; press Start on the dashboard.")

    if not background:
        _retry_loop()
        return _state["last_result"]
    with _retry_lock:
        t = _retry_thread["t"]
        if t is None or not t.is_alive():
            t = threading.Thread(target=_retry_loop, daemon=True, name="engine-autoresume")
            _retry_thread["t"] = t
            t.start()
    return "retry"
