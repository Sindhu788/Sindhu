"""Decision Engine: produces trade candidates from two independent paths,
exactly as specified -- "a trade may execute if a valid Strategy matches
OR a valid Lesson matches" -- strategies and lessons never depend on each
other.

Strategy path: reuses backtest_engine.configured_strategy.ConfiguredStrategy
and backtest_engine.mtf_context.MultiTimeframeContext verbatim (the same
code the Backtesting Engine runs), evaluated at the latest closed bar
instead of walked bar-by-bar over history. Active lessons are checked
against that same prepared dataframe purely for tracking/logging (same as
KnowledgeEngine.check() in backtesting) -- a Lesson can never block or
modify a Strategy's own validated signal; Strategies and Lessons are
independent.

Lesson path: a lesson with rule_type="require_if_true" and a direction is
a complete, standalone signal on its own -- it gets its own indicator
frame (paper_trading.frame_builder) since no strategy is present to have
already computed one.
"""

import time

from backtest_engine.configured_strategy import ConfiguredStrategy
from backtest_engine.mtf_context import MultiTimeframeContext
from knowledge_engine.condition_eval import evaluate_condition

from paper_trading import frame_builder
from paper_trading.market_data_guard import closed_recent_frame


def _lookback_start_ms(settings):
    """A fixed calendar window rather than a candle count, since roles in
    a multi-timeframe strategy can each be a different granularity --
    enough for indicator warmup (EMA/RSI/ATR/BOS/CHoCH) without reading
    more 1m rows than necessary from a database with tens of millions of
    them."""
    days = settings.get("lookback_days", 20)
    # Master plan V3 S1: aligned DOWN to UTC midnight (so 20-21 days). Before, the start moved with every scan, so two scans inside
    # the same candle could warm indicators up from different first rows; aligned, every scan within a candle sees identical inputs.
    day = 86400 * 1000
    return ((int(time.time() * 1000) - days * day) // day) * day


FAST_TIMEFRAMES = {"1m", "5m", "15m"}


def role_lookback_days(settings, timeframe):
    """Master plan V3 S9: history per timeframe role. Fast roles (1m/5m/15m) use `fast_lookback_days` (default 7) instead of the full
    `lookback_days` (default 20): tools/lookback_equivalence.py found identical signals for all 35 enabled strategies with a fast role
    (30 evaluation points each, 8 Nov 2026), and it cuts their downloads by about 65 %. Never longer than lookback_days."""
    days = settings.get("lookback_days", 20)
    if str(timeframe) in FAST_TIMEFRAMES:
        return min(days, settings.get("fast_lookback_days", 7))
    return days


def role_start_ms(settings, timeframe):
    day = 86400 * 1000
    return ((int(time.time() * 1000) - int(role_lookback_days(settings, timeframe) * day)) // day) * day


def _apply_lessons(df, i, direction, lessons):
    """Tracking only -- returns which lesson (if any) would have matched a
    block_if_true rule, purely for logging/display. Does NOT gate whether
    the strategy's candidate is approved; same recording semantics as
    KnowledgeEngine.check() but with no veto power, highest priority first,
    first matching lesson reported."""
    applied_ids = []
    for lesson in lessons:
        if lesson.direction and lesson.direction != direction:
            continue
        condition_true = all(evaluate_condition(df, i, c) for c in lesson.conditions)
        triggered = condition_true if lesson.rule_type == "block_if_true" else not condition_true
        applied_ids.append(lesson.id)
        if triggered:
            return f"{lesson.title} ({lesson.category})", applied_ids
    return None, applied_ids


def _cached_fetch(exchange, symbol, tf, start_ms=None, end_ms=None):
    """Master plan V3 S3: in-memory resampled-candle cache in front of mtf_context.get_ohlcv (resolved at call time)."""
    import backtest_engine.mtf_context as _mtf
    from paper_trading import resample_cache
    return resample_cache.get_ohlcv(exchange, symbol, tf, start_ms, end_ms, base=_mtf.get_ohlcv)


def strategy_candidates(exchange, symbol, strategies, lessons, settings):
    candidates = []
    start_ms = _lookback_start_ms(settings)
    from paper_trading import research_only
    from data_engine import candle_fingerprint
    from paper_trading import candle_memo
    from paper_trading import resample_cache
    fetch = _cached_fetch if resample_cache.enabled() else None
    memo_on = candle_memo.enabled()            # master plan V3 S1: reuse the result while no candle of any role has closed
    from paper_trading import tier_gate
    tier_on = tier_gate.enabled()              # master plan V4 V3-S1: skip coins not armed by their higher-timeframe condition
    for s in strategies:
        cfg = s["config"]
        if research_only.is_research_only(cfg.timeframes.get("entry")):      # Day 6: OFF unless SINDHU_RESEARCH_ONLY_TIMEFRAMES is set
            continue
        if memo_on:
            hit, cached = candle_memo.lookup(exchange, symbol, s, cfg.timeframes, lessons)
            if hit:
                if cached is not None:
                    candidates.append(cached)
                continue
        if tier_on and tier_gate.lookup(exchange, symbol, s, settings):
            continue
        if tier_on:
            tier_gate.note_evaluated()
        try:
            ctx = MultiTimeframeContext(exchange, symbol, cfg.timeframes,
                                        start_ms={role: role_start_ms(settings, tf) for role, tf in cfg.timeframes.items()},
                                        ohlcv_fn=fetch)
        except ValueError:
            continue
        if ctx.is_empty():
            continue
        try:
            for role,tf in ctx.roles.items():
                ctx.frames[role],_=closed_recent_frame(ctx.frames[role],tf,label=f"{exchange}:{symbol}:{role}")
                candle_fingerprint.note(exchange, symbol, tf, ctx.frames[role])      # Day 6: OFF unless SINDHU_CANDLE_FINGERPRINT=1
        except ValueError as exc:
            settings.get('_scan_diagnostics',[]).append(str(exc))
            continue

        strat = ConfiguredStrategy(cfg)
        try:
            merged = strat.prepare_context(ctx)
            merged = strat.prepare(merged)
        except Exception:
            continue
        if merged.empty:
            continue

        i = len(merged) - 1
        try:
            signal = strat.on_bar(merged, i, position=None)
        except Exception:
            continue
        if signal is None or signal.action not in ("buy", "sell"):
            if memo_on:
                candle_memo.store(exchange, symbol, s, ctx.frames, lessons, None)
            if tier_on:
                tier_gate.store_if_disarmed(exchange, symbol, s, strat, merged, i, ctx, settings)
            continue

        direction = "bullish" if signal.action == "buy" else "bearish"
        # veto_reason is recorded for tracking/display only (e.g. Reports
        # page visibility into which lessons matched) -- it never affects
        # "approved" below, since a Lesson must never block a Strategy's
        # own validated signal.
        veto_reason, applied_ids = _apply_lessons(merged, i, direction, lessons)

        candidates.append({
            "source": "strategy",
            "strategy_id": s["strategy_id"], "strategy_name": s["strategy_name"],
            "strategy_version": s.get("strategy_version"),
            "direction": direction, "action": signal.action,
            "entry_price": float(merged["close"].iloc[i]),
            "stop_loss": signal.stop_loss, "take_profit": signal.take_profit,
            # Position Manager (open_position) re-validates stop_loss against
            # the real, slippage-adjusted fill price the same way the
            # backtest engine does -- it needs to know whether this strategy
            # actually configured a real stop-loss mechanism (vs. relying on
            # exit_conditions instead) to decide whether a missing stop_loss
            # here is expected or a genuine "zone search found nothing" gap
            # that needs the emergency fallback.
            "stop_loss_type": getattr(getattr(cfg, "stop_loss", None), "type", None),
            "entry_reason": signal.reason,
            "timeframe": cfg.timeframes.get("entry"),
            "approved": True, "veto_reason": veto_reason,
            "lesson_ids": applied_ids,
            # master plan V3 X14: what this decision was computed from (strategy spec + last closed candle of every role)
            "spec_hash": candle_memo.config_fingerprint(s)[:12],
            "candles": {role: int(f.index[-1].timestamp() * 1000) for role, f in ctx.frames.items() if f is not None and len(f)},
        })
        if memo_on:
            candle_memo.store(exchange, symbol, s, ctx.frames, lessons, candidates[-1])
    return candidates


def lesson_candidates(exchange, symbol, lessons, settings):
    require_lessons = [l for l in lessons if l.rule_type == "require_if_true" and l.direction]
    if not require_lessons:
        return []

    timeframe = settings.get("lesson_default_timeframe", "1h")
    start_ms = _lookback_start_ms(settings)
    try:
        df = frame_builder.build_entry_frame(exchange, symbol, timeframe, require_lessons, start_ms=start_ms)
    except ValueError as exc:
        settings.get('_scan_diagnostics',[]).append(str(exc))
        return []
    if df is None:
        return []
    i = len(df) - 1

    candidates = []
    sl_pct = settings.get("lesson_default_sl_pct", 2.0) / 100.0
    rr = settings.get("lesson_default_rr", 2.0)
    price = float(df["close"].iloc[i])

    for lesson in require_lessons:
        try:
            condition_true = all(evaluate_condition(df, i, c) for c in lesson.conditions)
        except Exception:
            continue
        if not condition_true:
            continue

        direction = lesson.direction
        sl = price * (1 - sl_pct) if direction == "bullish" else price * (1 + sl_pct)
        risk_distance = abs(price - sl)
        tp = price + risk_distance * rr if direction == "bullish" else price - risk_distance * rr

        candidates.append({
            "source": "lesson",
            "strategy_id": None, "strategy_name": None, "strategy_version": None,
            "direction": direction, "action": "buy" if direction == "bullish" else "sell",
            "entry_price": price, "stop_loss": sl, "take_profit": tp,
            "entry_reason": f"Lesson: {lesson.title}",
            "timeframe": timeframe,
            "approved": True, "veto_reason": None,
            "lesson_ids": [lesson.id], "lesson_title": lesson.title,
        })
    return candidates


def generate_candidates(exchange, symbol, strategies, lessons, settings):
    return strategy_candidates(exchange, symbol, strategies, lessons, settings) + \
        lesson_candidates(exchange, symbol, lessons, settings)
