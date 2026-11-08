"""Master plan V3 X17: configuration change log and confirmation.

guarded_change() is the single gate for a settings change:
- A change that LOOSENS a limit is applied only with an explicit confirm=True, and is then logged.
- A change that goes past a hard safety floor (Section 2.1 of the plan: daily loss -5 %, position cap 15 %,
  max open positions 4, minimum notional $5, fees 0.1 %, slippage 0.05 %, freshness 15 min / 0.5 %)
  is REJECTED even with confirm. Gates can only be made stricter.
- A stricter or neutral change is applied and logged without a confirm.
Values are redacted before they are stored, so a secret can never land in the log. Fail-soft: a logging error
never raises into the caller (the result says logged=False).
"""
import re
from datetime import datetime, timezone

from data_engine import storage

LOOSER, STRICTER, UNCHANGED, NEUTRAL = "looser", "stricter", "unchanged", "neutral"

# key -> higher_is ('looser'|'stricter') plus an optional hard bound that may never be passed in the loose
# direction. Booleans use loosen_when (the looser boolean value).
LIMITS = {
    "daily_loss_limit_pct": {"higher_is": LOOSER, "hard": 5.0},
    "position_cap_pct": {"higher_is": LOOSER, "hard": 15.0},
    "max_open_positions": {"higher_is": LOOSER, "hard": 4},
    "min_notional_usd": {"higher_is": STRICTER, "hard": 5.0},
    "fee_pct_per_side": {"higher_is": STRICTER, "hard": 0.1},
    "slippage_pct": {"higher_is": STRICTER, "hard": 0.05},
    "signal_freshness_minutes": {"higher_is": LOOSER, "hard": 15.0},
    "signal_price_drift_pct": {"higher_is": LOOSER, "hard": 0.5},
    "rate_limit_per_hour": {"higher_is": LOOSER},
    "min_confidence_pct_to_send": {"higher_is": STRICTER},
    "auto_send_min_confluence_ratio": {"higher_is": STRICTER},
    "auto_send_min_confluence_count": {"higher_is": STRICTER},
    # paper-trading and wallet settings saved from the dashboard (higher = more risk unless noted)
    "risk_pct_default": {"higher_is": LOOSER},
    "risk_per_trade_pct": {"higher_is": LOOSER},
    "max_open_trades": {"higher_is": LOOSER},
    "max_portfolio_risk_pct_per_coin": {"higher_is": LOOSER},
    "cooldown_minutes": {"higher_is": STRICTER},
    "cooling_off_loss_streak": {"higher_is": LOOSER},
    "cooling_off_hours": {"higher_is": STRICTER},
    "ensemble_voting_min_agreeing_strategies": {"higher_is": STRICTER},
    "time_filter_enabled": {"loosen_when": False},
    "profit_lock_enabled": {"loosen_when": False},
    "kill_switch_enabled": {"loosen_when": False, "hard_bool": True},
    "auto_send_enabled": {"loosen_when": True},
    "master_send_enabled": {"loosen_when": True},
    "public_signals_enabled": {"loosen_when": True},
}

_SECRET_KEY = re.compile(r"token|password|passwd|secret|api[_-]?key|dsn|cookie|database_url|conn", re.I)
_SECRET_VALUE = [
    (re.compile(r"\b\d{6,}:[A-Za-z0-9_-]{20,}"), "[REDACTED]"),
    (re.compile(r"(?i)\b(?:postgres(?:ql)?|mysql|redis)://\S+"), "[REDACTED]"),
    (re.compile(r"/bot[^/\s]+"), "/bot[REDACTED]"),
]


def redact(key, value):
    if value is None:
        return None
    if _SECRET_KEY.search(str(key)):
        return "[REDACTED]"
    s = str(value)
    for pat, rep in _SECRET_VALUE:
        s = pat.sub(rep, s)
    return s[:500]


def _num(v):
    if isinstance(v, bool):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def classify_change(key, old, new):
    """looser / stricter / unchanged / neutral (key is not a known limit). An unreadable value for a known
    limit counts as looser, so it needs a confirm."""
    if old == new:
        return UNCHANGED
    rule = LIMITS.get(key)
    if rule is None:
        return NEUTRAL
    if "loosen_when" in rule:
        if not isinstance(new, bool):
            return LOOSER
        return LOOSER if new == rule["loosen_when"] else STRICTER
    o, n = _num(old), _num(new)
    if n is None:
        return LOOSER
    if o is None:
        return LOOSER
    if o == n:
        return UNCHANGED
    return LOOSER if ((n > o) == (rule["higher_is"] == LOOSER)) else STRICTER


def violates_hard_floor(key, new):
    """True when `new` is past a never-loosen safety floor."""
    rule = LIMITS.get(key) or {}
    if rule.get("hard_bool") and new is not True:
        return True
    if "hard" not in rule:
        return False
    n = _num(new)
    if n is None:
        return True
    return n > rule["hard"] if rule["higher_is"] == LOOSER else n < rule["hard"]


def _log(key, old, new, direction, confirmed, actor, reason):
    try:
        storage.record_config_change(
            key, redact(key, old), redact(key, new), direction, confirmed,
            redact("actor", actor) if actor else None, (reason or "")[:300] or None,
            datetime.now(timezone.utc).isoformat(),
        )
        return True
    except Exception:
        return False


def guarded_change(key, old, new, setter, actor="owner", confirm=False, reason=None):
    """Apply setter(new) only if allowed. Returns {status, direction, logged, message}.
    status: applied | noop | needs_confirm | rejected | error."""
    direction = classify_change(key, old, new)
    if direction == UNCHANGED:
        return {"status": "noop", "direction": direction, "logged": False, "message": "Value unchanged."}
    if direction == LOOSER and violates_hard_floor(key, new):
        logged = _log(key, old, new, "looser_rejected", False, actor, reason)
        return {"status": "rejected", "direction": direction, "logged": logged,
                "message": "Blocked: this would loosen a safety gate past its fixed limit. Gates can only be made stricter."}
    if direction == LOOSER and not confirm:
        return {"status": "needs_confirm", "direction": direction, "logged": False,
                "message": "This loosens a limit. Repeat with confirm=true to apply it; it will be logged."}
    try:
        setter(new)
    except Exception as exc:
        return {"status": "error", "direction": direction, "logged": False,
                "message": "Setting could not be saved: " + type(exc).__name__}
    logged = _log(key, old, new, direction, direction == LOOSER and bool(confirm), actor, reason)
    return {"status": "applied", "direction": direction, "logged": logged, "message": "Applied."}


def recent_changes(limit=100, key=None):
    try:
        return storage.list_config_changes(limit, key)
    except Exception:
        return []
