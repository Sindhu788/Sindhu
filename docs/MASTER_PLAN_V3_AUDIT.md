# Master plan V3 F3 - read-only audit (7 Nov 2026)

No code was changed for this audit. References are `file:line` on commit 3593855. "NOT FOUND" means the search did not find it.

## 1. Where a scan starts and its loop order
- `paper_trading/engine.py:538` `_loop()` -> every `tick_interval_seconds` (default 60, `pt_config`) -> `_tick()` -> `_run_scan()` (`engine.py:569`: refuses in SINDHU_SAFE_START, one scan at a time via `_scan_lock`, kill-switch check, receipt + heartbeat at the end) -> `_tick_impl()` (`engine.py:618`).
- Order inside `_tick_impl`: settings + config self-check (invalid config = no new entries) -> working exchange + top symbols (`pick_top_symbols`, Cloud skips blocked exchanges) -> blacklist / demoted filter -> `coin_filter.shortlist` (default top 20, mode "activity") -> `_prefetch_candles` (`engine.py:440`) -> **loop over coins** (`engine.py:681`): `market_state.classify` -> wallet mark -> `position_manager.monitor_and_close` -> `event_tracker.check` (no new market event = skip) -> `_process_coin` (`engine.py:1013`).
- Inside `_process_coin`: **loop over strategies** in `signal_generator.generate_candidates` (`signal_generator.py:176`, `strategy_candidates` loops `for s in strategies`, `:64`) and lessons (`lesson_candidates`); for each strategy **all its timeframe roles are fetched** (`MultiTimeframeContext.__init__`, `mtf_context.py:24`). So the order is coins -> strategies -> timeframes, and every (coin, strategy) evaluates every timeframe on every scan. **No tiering exists** (basis for S1).

## 2. How live candles are fetched per timeframe
- Every timeframe is fetched **directly from the exchange in that timeframe** (`resample.get_ohlcv` dispatches to `data_engine/live_candles.py` in LIVE_CANDLES_ONLY mode); 15m/1h are not derived from 1m live.
- Lookback: **one value for all timeframes**: `settings["lookback_days"]`, default **20 days** (`signal_generator.py:31-38`), so a 1m entry role asks for 20 x 1,440 = 28,800 rows. The higher-timeframe confluence filter asks for 30 d of 15m, 90 d of 1h, 180 d of 4h, 365 d of 1d (`live_candles.py:232-244` comment).
- Cache: per (exchange, symbol, interval), retention 25 days widened up to 400 days (`live_candles.py:53,65`); incremental "resume from last candle" with re-fetch of the last forming row (`live_candles.py:314-322`); backfill of only the missing older segment (`:300-313`); full downloads limited by the per-scan budget (`_HEAVY_ROWS=1000`, `set_refetch_budget`, `:115-156`). Basis for S9: the lookback is not derived from strategy needs.

## 3. Multi-timeframe context and look-ahead
- `backtest_engine/mtf_context.py`: each role's frame is shifted by one bar (`df.shift(1)`, `:56`) and joined with `merge_asof` (`:58`), so a higher-timeframe bar becomes visible only from the bar after it closes.
- The live path uses **the same class** (`signal_generator.py:24,69`), after dropping forming candles per role with `closed_recent_frame` (`signal_generator.py:76`), and evaluates the last row (`:91`). The backtest uses the same class without the live guard (stored data are all closed).

## 4. Gates and their order
1. Safe-start / one-scan lock / kill switch (`engine.py:571-582`, `:619`).
2. Config self-check: invalid saved settings -> no new entries (`engine.py:624-632`, used at `_process_coin` start).
3. Freshness / closed candles: `paper_trading/market_data_guard.py:48` `closed_recent_frame` (future timestamps, duplicates, no closed candle, missing fields, staleness) inside `market_state.classify` (`market_state.py:34`) and per strategy role.
4. Per candidate (`_process_coin`): strategy veto -> duplicate fingerprint (`_guards.is_duplicate`) -> conflicting directions -> per-book pick.
5. `_open_if_allowed` (`engine.py:1107` onwards): reservation guard -> cooling -> avoid list -> optional HTF confluence filter -> position lock -> cooldown -> same-coin cap -> `risk_manager.evaluate` (daily loss limit, sizing, max open) -> open research position -> **offer to MAIN_WALLET** (`wallet.offer`), decided at scan end in `wallet.settle()` (`engine.py:749`).

## 5. Confluence / regime
- Confluence: `paper_trading/confluence.py` `score_confluence()`, logged for every opened position (`engine.py:1196` comment); HTF confluence filter `htf_confluence_filter.check` only when the strategy enables it.
- Regime: `market_state.classify` (state timeframe `_STATE_TIMEFRAME`) and `evolution_engine/market_regime.py`. Inputs: closed candles of the state timeframe (trend / volatility). Exact field list NOT VERIFIED in this audit.

## 6. Trade journal
- Every decision is logged through `_log_decision(exchange, symbol, candidate, decision, reason, snapshot)` and flushed per scan (`_flush_decisions`, `engine.py:599`): decision (`opened` / `rejected` / `no_trade`), reason text, candidate fields (strategy, direction, confidence, timeframe) and the market snapshot. Exact table/column list NOT VERIFIED here.

## 7. Lessons, near-miss, auto-lessons
- Tables `lessons` (`storage.py:112`) and `near_miss_log` (`storage.py:532`). Writers/readers: `paper_trading/lesson_auto_apply.py` (`promote_candidates`, `get_influence`), `pattern_sharing.py`, `strategy_profile.py`, weekly/monthly reports, `sindhu_web/api/paper_trading.py`. Lessons are applied in live evaluation through `signal_generator._apply_lessons` (`:41`) and `lesson_candidates` (`:129`). L2 must check whether `promote_candidates` can affect live entries without owner approval (NOT VERIFIED here).

## 8. False-discovery-rate correction
- `data_platform/rigor.py:43` `bh_fdr(pvalues, q=0.05)` (Benjamini-Hochberg), called from `data_platform/protocol_rigor.py:100` over the strategies in that run (`ids`); the docstring says "across the 42 strategies". A second implementation: `data_platform/benchmark_v2.py:305` `benjamini_hochberg(pvals, q=0.05)` used by `benchmark_v2_run.py:118` (the V1 run with 44 tests). **Contradiction with the plan:** two BH functions and two counts (42 vs 44); the count is per run, not a project-wide register. Basis for V3.

## 9. Cloud vs local
- Cloud (`cloud_runtime/app.py` lifespan, `:174` onwards): paper engine (resumes only if it was on: `resume_engine_on_startup`), Telegram sending + command polling, cloud sync scheduler, self-check thread, challenge schedulers, status ping, daily report, auto-downgrade, restart log, group sync, cache warm-up; keep-alive pinger if configured. No backtest/evolution routers are mounted there (V2 finding; re-check in S8).
- Local (`sindhu_web/server.py`): the full app; in SAFE_START (how the laptop runs) only pages and manual backtests: no engine, no schedulers, no Telegram (`server.py:147`).
- **Live finding 7 Nov:** Cloud engine is OFF since the move to Supabase ("Staying OFF -- it was off when the server last stopped", 13:32:41 UTC): the fresh database has no saved "on" state. Owner step written.

## 10. Background / scheduled work and resource governor
- Scheduled threads: see 9 (Cloud). Locally: pipeline/evolution/submission queue resume only outside SAFE_START (`server.py:147-180`).
- Worker limits exist per module (`backtest_engine/runner.py`, `automation_pipeline/optimizer.py`, `evolution_engine/config.py` / `engine.py` mention max workers / cpu count). A single **resource governor: NOT FOUND** under that name. Cloud memory: `paper_trading/memory_guard.py` (`optional_work_allowed`), `memory_trim.release_memory` per coin.

## Facts that change the plan
- D1's single closed-candle function already exists (`market_data_guard.closed_recent_frame`) and is used by `market_state` and every live strategy role; D1 becomes "test and enforce", not "build". It decides "closed" from the wall clock (`now_ms`), which matters for X04.
- S1 needs a new layer: today every role of every strategy is fetched and evaluated each scan.
- S9: the 20-day lookback for every role (including 1m) is the source of the large 1m downloads.
