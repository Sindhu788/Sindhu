"""Master plan V3 S1: candle-close memo for live strategy evaluation ("tiered scan", step 1).

A live strategy is evaluated on the LAST CLOSED bar of its entry timeframe, with every other role (bias / trend / analysis /
confirmation) visible only up to its own last closed bar. So between two candle closes the inputs do not change and neither can the
result. This module remembers, per (exchange, symbol, strategy), the result and the key it was computed from:

    key = (config fingerprint, lessons fingerprint, ((role, last closed candle open ms), ...))

On the next scan the key is predicted from the period boundaries (no download). If no role can have closed a new candle, the stored
result is reused and NOTHING is fetched or evaluated. The stored key always comes from the candles actually used (their timestamps),
never from the clock alone; a result is stored only when the data really reached the expected last closed candle, so an exchange that
lags simply means "evaluate again next scan".

Effect: a 1h-entry strategy is evaluated about once per hour instead of on every scan; 15m about four times an hour; 1m strategies still
every minute. ON by default since the equivalence test passed (tests/test_tiered_scan_equivalence.py, 8 Nov 2026: identical
candidates in every one of 160 replayed scans, 83 % of evaluations reused); SINDHU_TIERED_SCAN=0 switches it off (the old path).
Memory: one small dict per (coin, strategy); no candles are kept here. Thread-safe."""
import hashlib
import os
import re
import threading
import time

_LOCK = threading.Lock()
_MEMO = {}            # (exchange, symbol, strategy_id) -> (key, candidate_or_None)
_STATS = {"hits": 0, "misses": 0, "stored": 0}
_UNIT_MS = {"m": 60_000, "h": 3_600_000, "d": 86_400_000, "w": 604_800_000}


def enabled(env=None):
    return (env if env is not None else os.environ).get("SINDHU_TIERED_SCAN", "1") != "0"


def period_ms(timeframe):
    m = re.fullmatch(r"([1-9][0-9]*)([mhdw])", str(timeframe or "").strip())
    return int(m[1]) * _UNIT_MS[m[2]] if m else None


def expected_last_closed_open_ms(timeframe, now_ms):
    """Open time (ms, UTC) of the newest candle that has CLOSED at now_ms, from the period grid (exchanges align m/h/d candles to
    UTC epoch multiples). Weekly candles open on Monday, so they and monthly ones are not predicted (None = always evaluate)."""
    p = period_ms(timeframe)
    if p is None or timeframe.endswith("w"):
        return None
    return (now_ms // p) * p - p


def config_fingerprint(strategy):
    cfg = strategy.get("config")
    raw = f"{strategy.get('strategy_id')}|{strategy.get('strategy_version')}|{cfg!r}"
    return hashlib.sha1(raw.encode("utf-8", "replace")).hexdigest()


def lessons_fingerprint(lessons):
    raw = "|".join(f"{getattr(l, 'id', '')}:{getattr(l, 'direction', '')}:{getattr(l, 'rule_type', '')}:{getattr(l, 'conditions', '')!r}"
                   for l in (lessons or []))
    return hashlib.sha1(raw.encode("utf-8", "replace")).hexdigest()


def predicted_key(strategy, timeframes, lessons, now_ms=None):
    now_ms = int(time.time() * 1000) if now_ms is None else now_ms
    roles = []
    for role, tf in sorted(timeframes.items()):
        t = expected_last_closed_open_ms(tf, now_ms)
        if t is None:
            return None
        roles.append((role, t))
    return (config_fingerprint(strategy), lessons_fingerprint(lessons), tuple(roles))


def actual_key(strategy, frames, lessons):
    """The key of the candles really used: last row open time per role (frames already cut to closed candles)."""
    roles = []
    for role in sorted(frames):
        df = frames[role]
        if df is None or df.empty:
            return None
        roles.append((role, int(df.index[-1].timestamp() * 1000)))
    return (config_fingerprint(strategy), lessons_fingerprint(lessons), tuple(roles))


def lookup(exchange, symbol, strategy, timeframes, lessons, now_ms=None):
    """(hit, candidate). hit=False means: evaluate normally."""
    key = predicted_key(strategy, timeframes, lessons, now_ms)
    if key is None:
        return False, None
    with _LOCK:
        got = _MEMO.get((exchange, symbol, strategy.get("strategy_id")))
        if got is not None and got[0] == key:
            _STATS["hits"] += 1
            cand = got[1]
            return True, (dict(cand) if cand is not None else None)
        _STATS["misses"] += 1
    return False, None


def store(exchange, symbol, strategy, frames, lessons, candidate, now_ms=None):
    """Remember a fresh result, but only when the data reached the predicted last closed candle for every role."""
    key = actual_key(strategy, frames, lessons)
    if key is None:
        return False
    pred = predicted_key(strategy, {r: tf for r, tf in strategy["config"].timeframes.items()}, lessons, now_ms)
    if pred is None or pred != key:
        return False
    with _LOCK:
        _MEMO[(exchange, symbol, strategy.get("strategy_id"))] = (key, dict(candidate) if candidate is not None else None)
        _STATS["stored"] += 1
    return True


def stats():
    with _LOCK:
        return dict(_STATS, entries=len(_MEMO))


def clear():
    with _LOCK:
        _MEMO.clear()
        for k in _STATS:
            _STATS[k] = 0
