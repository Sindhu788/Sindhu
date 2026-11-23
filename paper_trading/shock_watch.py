"""MASTER PLAN V3 X05 runtime wiring: market-wide shock breaker fed by data the engine already has.

market_state.classify() reports, per coin, the 1h change of the 15m closes it already loads (`record`). `evaluate` turns BTC's
1h move plus the share of the top-20 coins (by quote volume) moving the same way into risk_v3.ShockBreaker. While paused, NEW
entries are refused with reason ``shock_pause`` (engine._open_if_allowed and wallet._decide); stops and targets are untouched.
Thresholds come from the wallet settings, are validated, and can only be made STRICTER than the defaults (never disabled).
Fail-soft: missing data / any error -> no pause decision change, never raises.
"""
from __future__ import annotations

import threading
import time
from datetime import datetime, timezone

from paper_trading import risk_v3

STALE_S = 30 * 60               # a coin's reading older than this is ignored
MIN_COINS_FOR_BREADTH = 10      # fewer fresh coins than this -> breadth is not judged (data missing)
TOP_N = 20
MIN_INTERVAL_S = 20.0           # re-evaluate at most this often
# strictest-only ranges: defaults are the loosest allowed values
LIMITS = {"btc_move_pct": (0.0, 4.0), "breadth_share": (0.0, 0.7), "breadth_move_pct": (0.0, 5.0), "cooldown_min": (120.0, 1440.0)}
DEFAULT_THRESHOLDS = {"btc_move_pct": 4.0, "breadth_share": 0.7, "breadth_move_pct": 5.0, "cooldown_min": 120.0}

_lock = threading.Lock()
_readings = {}                  # normalized symbol -> (ts, change_1h_pct, quote_volume_usd)
_state = {"breaker": None, "key": None, "last_eval": 0.0, "status": {"paused": False, "reason": "", "until": None}}


def norm(symbol):
    return str(symbol or "").replace("/", "").replace("-", "").upper()


def record(symbol, change_1h_pct, quote_volume_usd=None, now=None):
    """Called from market_state.classify for every coin it classified. Never raises."""
    try:
        if change_1h_pct is None or change_1h_pct != change_1h_pct:
            return
        with _lock:
            _readings[norm(symbol)] = (now if now is not None else time.time(), float(change_1h_pct),
                                       float(quote_volume_usd) if quote_volume_usd else 0.0)
    except Exception:
        pass


def validated_thresholds(raw):
    """Merge raw settings onto the defaults. Anything invalid, non-numeric or LOOSER than the default falls back to the default."""
    out = dict(DEFAULT_THRESHOLDS)
    raw = raw or {}
    for k, (lo, hi) in LIMITS.items():
        v = raw.get(k)
        try:
            v = float(v)
        except (TypeError, ValueError):
            continue
        if v != v or not (lo < v <= hi):
            continue
        out[k] = v
    if risk_v3.ShockBreaker.validate_thresholds(**out):
        return dict(DEFAULT_THRESHOLDS)
    return out


def _thresholds():
    try:
        from paper_trading import wallet
        s = wallet.settings()
        return validated_thresholds({k: s.get("shock_" + k) for k in DEFAULT_THRESHOLDS})
    except Exception:
        return dict(DEFAULT_THRESHOLDS)


def _inputs(now):
    with _lock:
        fresh = [(sym, ch, vol) for sym, (ts, ch, vol) in _readings.items() if now - ts <= STALE_S]
    btc = next((ch for sym, ch, _ in fresh if sym in ("BTCUSDT", "BTCUSD", "BTCUSDC")), None)
    top = sorted(fresh, key=lambda r: r[2], reverse=True)[:TOP_N]
    changes = [ch for _, ch, _ in top] if len(top) >= MIN_COINS_FOR_BREADTH else None
    return btc, changes


def evaluate(now=None, force=False, thresholds=None):
    """Feed the breaker. Returns {paused, reason, until, alert}. Rate-limited unless ``force``."""
    try:
        t = now if now is not None else time.time()
        if not force and t - _state["last_eval"] < MIN_INTERVAL_S and thresholds is None:
            return dict(_state["status"], alert=None)
        _state["last_eval"] = t
        th = thresholds or _thresholds()
        key = tuple(sorted(th.items()))
        if _state["breaker"] is None or _state["key"] != key:
            old = _state["breaker"]
            _state["breaker"] = risk_v3.ShockBreaker(**th)
            _state["key"] = key
            if old is not None:                      # a settings change must not shorten a running pause
                _state["breaker"].until, _state["breaker"].reason = old.until, old.reason
        btc, changes = _inputs(t)
        dt = datetime.fromtimestamp(t, timezone.utc)
        res = _state["breaker"].update(dt, btc, changes)
        _state["status"] = {"paused": bool(res["paused"]), "reason": res["reason"],
                            "until": res["until"].isoformat() if res.get("until") else None}
        if res.get("alert") == "WARN":
            _alert("WARN: market shock breaker -- new paper entries paused. " + str(res.get("reason") or ""))
        return dict(_state["status"], alert=res.get("alert"))
    except Exception:
        return dict(_state["status"], alert=None)


def _alert(text):
    try:
        from paper_trading import telegram_bot
        telegram_bot.send_private_message(text)
    except Exception:
        pass


def is_paused(now=None):
    """(paused, reason). Never raises; unknown -> not paused (no data = no new restriction, existing gates stay)."""
    st = evaluate(now)
    return bool(st.get("paused")), str(st.get("reason") or "")


def status():
    return dict(_state["status"])


def _reset_for_tests():
    with _lock:
        _readings.clear()
    _state.update({"breaker": None, "key": None, "last_eval": 0.0, "status": {"paused": False, "reason": "", "until": None}})
