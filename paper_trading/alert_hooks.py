"""Master plan V3 X15 call-site helper: fire a priority alert from a safety event, never blocking and never raising.

fire() sends through telegram_bot.send_priority_alert (owner's PRIVATE chat only) on a short daemon thread so a slow
network call can never stall the trading tick. Under pytest it does nothing unless FORCE_IN_TESTS is set, so the
test suite can never message a real chat. Paper only; nothing here touches orders.
"""
import os
import threading

FORCE_IN_TESTS = False
RUN_SYNC = False        # tests set this to run the send inline


def _send(title, body, level):
    try:
        from paper_trading import telegram_bot
        return telegram_bot.send_priority_alert(title, body, level)
    except Exception:
        return None


def fire(title, body="", level=None):
    """Fail-soft. Returns True when a send was started (or done), False when skipped."""
    try:
        if os.environ.get("PYTEST_CURRENT_TEST") and not FORCE_IN_TESTS:
            return False
        if RUN_SYNC:
            _send(title, body, level)
            return True
        threading.Thread(target=_send, args=(title, body, level), daemon=True, name="alert-hook").start()
        return True
    except Exception:
        return False


# ----------------------------------------------------------------------------- master plan V4 O1/A3: operations alerts
# One alert per error type (code) at most every OPS_DEDUPE_S, persisted (cloud_settings on Postgres, a config json locally) so a
# free-plan restart does not re-send. Sent to the owner's PRIVATE chat (telegram_bot.send_private_message) only when a bot token
# AND an owner chat id are configured; otherwise the alert is only recorded. Never raises, never touches trading.
import collections as _collections
import time as _time

OPS_DEDUPE_S = 30 * 60
_OPS_STATE_KEY = "ops_alert_state_v4"
_ops_recent = _collections.deque(maxlen=50)
_ops_limiter = {"l": None}


def _limiter():
    if _ops_limiter["l"] is None:
        from datetime import datetime, timezone
        from paper_trading import monitoring

        def get():
            from data_engine import db_backend, storage, config as base_config
            if db_backend.IS_POSTGRES:
                return storage.get_cloud_setting(_OPS_STATE_KEY) or {}
            return base_config.load_or_seed("ops_alert_state_v4.json", {})

        def put(d):
            from data_engine import db_backend, storage, config as base_config
            if db_backend.IS_POSTGRES:
                storage.save_cloud_setting(_OPS_STATE_KEY, d, datetime.now(timezone.utc).isoformat())
            else:
                base_config.save_config("ops_alert_state_v4.json", d)
        _ops_limiter["l"] = monitoring.Limiter(get, put)
    return _ops_limiter["l"]


def owner_chat_configured():
    try:
        from paper_trading import telegram_bot
        s = telegram_bot.load_settings()
        chat = (os.environ.get("OWNER_CHAT_ID") or "").strip() or s.get("personal_chat_id")
        return bool(s.get("bot_token")) and bool(chat)
    except Exception:
        return False


def recent_ops_alerts():
    return list(_ops_recent)


def ops_alert(code, title, body="", limiter=None, send=None, configured=None):
    """Returns 'sent' | 'recorded' (no owner chat / under pytest) | 'suppressed' (same code within 30 min) | 'failed'."""
    try:
        from paper_trading import alerts_v3
        lim = limiter or _limiter()
        rec = {"t": _time.strftime("%Y-%m-%dT%H:%M:%SZ", _time.gmtime()), "code": str(code),
               "title": alerts_v3.redact_text(title)[:120], "body": alerts_v3.redact_text(body)[:300]}
        if not lim.allow(code, OPS_DEDUPE_S / 60.0):
            rec["action"] = "suppressed"
            _ops_recent.append(rec)
            return "suppressed"
        if configured is None:
            configured = owner_chat_configured() and not (os.environ.get("PYTEST_CURRENT_TEST") and not FORCE_IN_TESTS)
        if not configured:
            lim.mark(code)                 # recorded once per 30 min too, so the record list stays readable
            rec["action"] = "recorded"
            _ops_recent.append(rec)
            return "recorded"
        if send is None:
            from paper_trading import telegram_bot
            send = telegram_bot.send_private_message
        res = send(alerts_v3.redact_text(f"[WARN] {title}" + (f"\n{body}" if body else "")))
        ok = bool(res.get("ok")) if isinstance(res, dict) else bool(res)
        if ok:
            lim.mark(code)
        rec["action"] = "sent" if ok else "failed"
        _ops_recent.append(rec)
        return rec["action"]
    except Exception:
        return "failed"
