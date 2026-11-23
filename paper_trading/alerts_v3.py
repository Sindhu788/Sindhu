"""Master plan V3 X15: alert priority levels and a daily digest.

CRITICAL: sent to the owner's PRIVATE chat at once (kill-switch, daily loss limit, data feed down, system failure).
WARN:     sent at once to the private chat; repeats of the same title are suppressed for 30 minutes.
INFO:     never sent one by one; queued and sent as one digest per UTC day.
Everything goes through the sender callable (telegram_bot.send_private_message), never the public channel, so
public signals stay OFF by default. Text is redacted before it is queued or sent. Fail-soft throughout.
"""
import re
import time
from datetime import datetime, timezone

CRITICAL, WARN, INFO = "CRITICAL", "WARN", "INFO"
LEVELS = (CRITICAL, WARN, INFO)
QUEUE_KEY = "alert_digest_queue_v3"
MAX_QUEUE = 200
WARN_DEDUPE_S = 30 * 60
DIGEST_HOUR_UTC = 18


def _v4(key, default):
    """Master plan V4 D5: value from config/sindhu_v4.json (validated; risk values stricter-only); `default` when absent/invalid."""
    try:
        from paper_trading import config_v4
        return config_v4.get(key)
    except Exception:
        return default
_CRIT_WORDS = ("kill", "daily loss", "loss limit", "drawdown pause", "unreachable", "crash", "data feed down", "critical")
_WARN_WORDS = ("stale", "delayed", "fail", "error", "abandon", "drift", "decay", "warning", "paused")
_last_warn = {}
_SECRETS = [
    (re.compile(r"\b\d{6,}:[A-Za-z0-9_-]{20,}"), "[REDACTED]"),
    (re.compile(r"(?i)\b(?:postgres(?:ql)?|mysql|redis)://\S+"), "[REDACTED]"),
    (re.compile(r"/bot[^/\s]+"), "/bot[REDACTED]"),
    (re.compile(r"(?i)\b(token|password|secret|api[_-]?key)\s*[=:]\s*\S+"), r"\1=[REDACTED]"),
]


def redact_text(text):
    s = str(text or "")
    for pat, rep in _SECRETS:
        s = pat.sub(rep, s)
    return s


def classify_level(title, body="", level=None):
    if level and str(level).upper() in LEVELS:
        return str(level).upper()
    low = (str(title) + " " + str(body)).lower()
    if any(w in low for w in _CRIT_WORDS):
        return CRITICAL
    if any(w in low for w in _WARN_WORDS):
        return WARN
    return INFO


def _now():
    return datetime.now(timezone.utc)


_FILE = "alert_digest_v3.json"
_DEFAULT_STATE = {"items": [], "last_digest_date": None}


def _load_state():
    """Same persistence pattern as telegram_bot.load_settings: Postgres cloud_settings on the cloud, a config file locally."""
    from data_engine import config as base_config, db_backend, storage
    try:
        if db_backend.IS_POSTGRES:
            st = dict(storage.get_cloud_setting(QUEUE_KEY) or {})
        else:
            st = dict(base_config.load_or_seed(_FILE, _DEFAULT_STATE))
    except Exception:
        st = {}
    st.setdefault("items", [])
    st.setdefault("last_digest_date", None)
    return st


def _save_state(st):
    from data_engine import config as base_config, db_backend, storage
    if db_backend.IS_POSTGRES:
        storage.save_cloud_setting(QUEUE_KEY, st, _now().isoformat())
    else:
        base_config.save_config(_FILE, st)


def queue_info(title, body="", now=None):
    now = now or _now()
    st = _load_state()
    st["items"].append({"t": now.isoformat(), "title": redact_text(title)[:120], "body": redact_text(body)[:300]})
    st["items"] = st["items"][-MAX_QUEUE:]
    _save_state(st)


def build_digest(items, date_label=""):
    if not items:
        return ""
    groups = {}
    for it in items:
        g = groups.setdefault(it["title"], {"n": 0, "last": ""})
        g["n"] += 1
        g["last"] = it.get("body", "")
    lines = [f"Daily digest {date_label}".strip(), f"{len(items)} routine notices, {len(groups)} kinds:"]
    for title, g in sorted(groups.items(), key=lambda kv: -kv[1]["n"]):
        line = f"- {title}" + (f" x{g['n']}" if g["n"] > 1 else "")
        if g["last"]:
            line += f": {g['last']}"
        lines.append(line)
    return redact_text("\n".join(lines))[:3500]


def _ok(res):
    return bool(res.get("ok")) if isinstance(res, dict) else bool(res)


def route_alert(sender, title, body="", level=None, now_ts=None):
    """Returns {level, action: sent|queued|suppressed|failed}."""
    try:
        lvl = classify_level(title, body, level)
        if lvl == INFO:
            queue_info(title, body)
            return {"level": lvl, "action": "queued"}
        ts = time.time() if now_ts is None else now_ts
        if lvl == WARN:
            last = _last_warn.get(title)
            if last is not None and ts - last < WARN_DEDUPE_S:
                return {"level": lvl, "action": "suppressed"}
        text = redact_text(f"[{lvl}] {title}" + (f"\n{body}" if body else ""))
        ok = _ok(sender(text))
        if ok and lvl == WARN:
            _last_warn[title] = ts
        return {"level": lvl, "action": "sent" if ok else "failed"}
    except Exception:
        return {"level": level, "action": "failed"}


def send_digest_if_due(sender, now=None, force=False):
    """At most one digest per UTC date, at or after DIGEST_HOUR_UTC. Idempotent; keeps the queue if sending fails."""
    try:
        now = now or _now()
        today = now.strftime("%Y-%m-%d")
        st = _load_state()
        if not st["items"] or st.get("last_digest_date") == today:
            return {"sent": False, "reason": "nothing due"}
        if not force and now.hour < DIGEST_HOUR_UTC:
            return {"sent": False, "reason": "not yet"}
        if not _ok(sender(build_digest(st["items"], today))):
            return {"sent": False, "reason": "send failed; kept for next try"}
        st["items"] = []
        st["last_digest_date"] = today
        _save_state(st)
        return {"sent": True, "reason": "ok"}
    except Exception:
        return {"sent": False, "reason": "error"}


def send_weekly_if_due(sender, builder, now=None, force=False):
    """O2: weekly scorecard to the owner's private chat only. Sunday (UTC) at or after DIGEST_HOUR_UTC, at most once per
    ISO week; the week is marked only after a successful send. Fail-soft."""
    try:
        now = now or _now()
        iso = now.isocalendar()
        week = f"{iso[0]}-W{iso[1]:02d}"
        st = _load_state()
        if st.get("last_weekly") == week:
            return {"sent": False, "reason": "nothing due"}
        if not force and (now.weekday() != _v4("weekly_report_weekday_utc", 6) or now.hour < _v4("weekly_report_hour_utc", DIGEST_HOUR_UTC)):
            return {"sent": False, "reason": "not yet"}
        text = redact_text(builder())
        if not text or not _ok(sender(text)):
            return {"sent": False, "reason": "send failed; kept for next try"}
        st["last_weekly"] = week
        _save_state(st)
        return {"sent": True, "reason": "ok"}
    except Exception:
        return {"sent": False, "reason": "error"}
