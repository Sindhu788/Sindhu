"""Master plan V4 V3-S1: tiered scan, step 2 -- "armed" coins (1h bias -> 15m analysis -> 1m entry only for armed coins).

Step 1 (paper_trading/candle_memo.py) already skips a strategy while NONE of its roles closed a candle. That still re-evaluates every
fast-entry strategy (1m/5m entry with a 15m/1h/4h bias or analysis role) on every scan, although most of the time its higher-timeframe
condition is false and the entry candle cannot change that. This module skips exactly that work and nothing else.

A (coin, strategy) is DISARMED after a full evaluation that produced no signal when EVERY way the strategy can enter contains a
"killer": a condition that
  1. is tagged with a non-entry role R (bias / trend / analysis / h1 / ...) whose timeframe differs from the entry timeframe,
  2. reads ONLY columns of role R that came from R's own candle frame (traced: every column ConfiguredStrategy._eval reads goes
     through _array(); a single entry_* / close / other-role column makes the condition ineligible),
  3. is false now, and
  4. had a constant input over its whole lookback window: the last (lookback + 2) entry rows all map to R's last closed candle.
Why that is exact: MultiTimeframeContext.build() gives every entry row the values of R's last candle at or before it (merge_asof
backward), and ConfiguredStrategy.prepare() only writes entry_* and plain OHLCV columns, so R's columns are a pure function of R's
frame. Until R's frame gains a new closed candle, every new entry row carries the same R values, the condition's window sees the
same constant input, and it stays false; since it is AND-ed into every entry path (all entry_conditions / every long and every
short set / every rule group / any confirmation condition), on_bar() cannot return a signal. A strategy whose entry does not depend
on a higher-timeframe condition is never disarmed.
The disarm ends at the first of: R's next closed candle (candle-open timestamps, candle_memo.expected_last_closed_open_ms), a change
of R's history window start (UTC midnight, role_start_ms), a strategy config change (fingerprint), or SINDHU_TIER_ARMING=0.
Residual risk (shared with the candle memo): a stored candle of R that is REVISED later by the exchange/backfill before R's next close.
Paper only; no gate, limit or order is touched. Memory: one small dict per disarmed (coin, strategy).
"""
import os
import threading
import time

_LOCK = threading.Lock()
_DISARM = {}       # (exchange, symbol, strategy_id) -> {"fp", "until": [(role, tf, last_open_ms, start_ms)], "reason"}
_STATS = {"skipped": 0, "disarmed": 0, "expired": 0, "evaluated": 0}
_SKIP_TF_UNITS = ("w", "M")


def enabled(env=None):
    """Default OFF until the 7-day replay is identical (docs/S1_TIERED_REPLAY.md). SINDHU_TIER_ARMING=1 turns it on."""
    env = os.environ if env is None else env
    return str(env.get("SINDHU_TIER_ARMING", "0")).strip().lower() in ("1", "true", "on", "yes")


def stats():
    with _LOCK:
        return dict(_STATS, disarmed_now=len(_DISARM))


def clear():
    with _LOCK:
        _DISARM.clear()
        for k in _STATS:
            _STATS[k] = 0


def note_evaluated():
    with _LOCK:
        _STATS["evaluated"] += 1


def _now_ms():
    return int(time.time() * 1000)


def lookup(exchange, symbol, strategy, settings, now_ms=None):
    """Reason string when this (coin, strategy) is still disarmed (skip it: no fetch, no evaluation), else None."""
    from paper_trading import candle_memo, signal_generator
    key = (exchange, symbol, strategy["strategy_id"])
    with _LOCK:
        d = _DISARM.get(key)
    if d is None:
        return None
    now_ms = _now_ms() if now_ms is None else now_ms
    ok = d["fp"] == candle_memo.config_fingerprint(strategy)
    if ok:
        for role, tf, last_ms, start_ms in d["until"]:
            if candle_memo.expected_last_closed_open_ms(tf, now_ms) != last_ms or signal_generator.role_start_ms(settings, tf) != start_ms:
                ok = False
                break
    with _LOCK:
        if not ok:
            _DISARM.pop(key, None)
            _STATS["expired"] += 1
            return None
        _STATS["skipped"] += 1
    return d["reason"]


def _ms(ts):
    return int(ts.timestamp() * 1000)


class _Tracer(dict):
    """Stands in for ConfiguredStrategy._arr_cache during one _eval call and records every column name read."""

    def __init__(self, base, seen):
        super().__init__()
        self._base, self._seen = base, seen

    def get(self, key, default=None):
        self._seen.add(key)
        if dict.__contains__(self, key):
            return dict.get(self, key)
        return self._base.get(key, default)


def _killer_role(strat, cond, merged, i, ctx, entry_tf):
    """Role name when `cond` is a stable, false, single-higher-role condition at row i (see module docstring), else None."""
    role = getattr(cond, "role", None)
    if not role or role == "entry" or role not in ctx.frames or role not in ctx.roles:
        return None
    tf = ctx.roles[role]
    if tf == entry_tf or str(tf)[-1:] in _SKIP_TF_UNITS:
        return None
    rframe = ctx.frames[role]
    if rframe is None or len(rframe) == 0:
        return None
    seen = set()
    base = strat._arr_cache
    strat._arr_cache = _Tracer(base, seen)
    try:
        val = strat._eval(cond, merged, i)
    except Exception:
        return None
    finally:
        strat._arr_cache = base
    if val or not seen:
        return None
    pref = role + "_"
    rcols = set(map(str, rframe.columns))
    for col in seen:
        col = str(col)
        if not col.startswith(pref):
            return None
        if col in merged.columns and col[len(pref):] not in rcols:
            return None
    lb = getattr(cond, "lookback_bars", None)
    window = (lb if lb is not None else 10) if cond.type == "concept" else 1
    first = i - int(window) - 2
    if first < 0 or merged.index[first] < rframe.index[-1]:
        return None
    return role


def find_killers(strat, merged, i, ctx):
    """[(role, condition)] that together make every entry path impossible until a role candle closes, or None."""
    cfg = strat.config
    entry_tf = ctx.roles.get("entry")

    def killer_in(conds):
        for c in conds or []:
            r = _killer_role(strat, c, merged, i, ctx, entry_tf)
            if r:
                return (r, c)
        return None

    k = killer_in(cfg.confirmation_conditions)
    if k:
        return [k]
    if cfg.entry_rule_groups:
        groups = [g.get("conditions") or [] for g in cfg.entry_rule_groups]
        groups = [g for g in groups if g]
        if not groups:
            return None
        ks = [killer_in(g) for g in groups]
        return ks if all(ks) else None
    if cfg.long_entry_conditions or cfg.short_entry_conditions:
        ks = []
        for conds in (cfg.long_entry_conditions, cfg.short_entry_conditions):
            if conds:
                k = killer_in(conds)
                if not k:
                    return None
                ks.append(k)
        return ks or None
    if not cfg.entry_conditions:
        return None
    k = killer_in(cfg.entry_conditions)
    return [k] if k else None


def store_if_disarmed(exchange, symbol, strategy, strat, merged, i, ctx, settings, now_ms=None):
    """Called right after a full evaluation returned NO signal. Records the disarm when it is provably safe. Never raises."""
    try:
        from paper_trading import candle_memo, signal_generator
        killers = find_killers(strat, merged, i, ctx)
        if not killers:
            return False
        now_ms = _now_ms() if now_ms is None else now_ms
        until, names = [], []
        for role, cond in killers:
            tf = ctx.roles[role]
            last_ms = _ms(ctx.frames[role].index[-1])
            if candle_memo.expected_last_closed_open_ms(tf, now_ms) != last_ms:
                return False                          # role data not up to date: evaluate again next scan
            until.append((role, tf, last_ms, signal_generator.role_start_ms(settings, tf)))
            names.append(f"{role}({tf}) {getattr(cond, 'name', None) or cond.type}")
        rec = {"fp": candle_memo.config_fingerprint(strategy), "until": until,
               "reason": "Not armed: higher-timeframe condition false until the next candle close (" + ", ".join(names) + ")."}
        with _LOCK:
            _DISARM[(exchange, symbol, strategy["strategy_id"])] = rec
            _STATS["disarmed"] += 1
        return True
    except Exception:
        return False
