# Master plan V3 - state (resume file)

Resume: read the three plan files (docs/MASTER_PLAN_V3_PART1-3.md), this file, `git log --oneline -30`, `git status`. Never redo DONE steps.
Full suite runs: f5d9575 2,695 passed / 0 failed; 848e033 2,757 passed / 0 failed / 5 skipped (8 Nov). Research runs use D:/sindhu_venv_bt (has pyarrow; the stable venv does not).
Plan files: PART1 and PART2 copied from Downloads on 2026-11-07; **PART3 NOT RECEIVED yet** (deploy gates, operations, final report steps).

| step | status | commit | evidence file or note | updated (UTC) |
|---|---|---|---|---|
| 1 F1 Close previous tasks cleanly | DONE | 98d27b1 | Login V3 closed: final suite 2,683 passed / 0 failed on 3593855, deploy-ready 99d8d95 (local branch). Login V3: final full suite re-running on 3593855 (previous run cut off by a session end). Local app restarted: /health ok, safe_start true. Cloud /health 200 (0.95-1.86 s) on Supabase, live commit 2989fcb, engine_running FALSE: log 13:32:41 UTC 'Staying OFF -- it was off when the server last stopped' (fresh database -> saved engine state is off). Deploy branch 2989fcb; local HEAD 3593855. PART3 file missing in Downloads. | 2026-11-07 |
| 2 F2 Baseline measurements | PARTIAL | (baseline commit) | docs/MASTER_PLAN_V3_BASELINE.md: Cloud /health p50 0.51 s; Supabase SELECT 1 p50 ~20 ms (Neon 47 ms); idle memory 164 MB; 1,240 strategy evals + 1,980 timeframe frames per scan. Cloud scan timings NOT AVAILABLE (engine OFF, owner must press Start); local has no scanner (safe mode) | 2026-11-07 |
| 3 F3 Read-only audit of current code paths | TODO | |  | 2026-11-07 |
| 4 SEC1 Finish Login V3 and deploy-readiness | PARTIAL | 99d8d95 | deploy-ready commit exists, full suite green locally; push + Cloud checks wait for a Part 3 deploy gate (PART3 not received) | 2026-11-07 |
| 5 S2 Per-stage profiling (local and Cloud) | PARTIAL | (S2 commits) | counters + rolling p50/p95 (80c0cda); docs/PROFILE_LOCAL.md: cold 3-coin scan 283 s, candle downloads 51-65 %, before_coins 61 %, evaluate 29 %. Cloud side NOT AVAILABLE: engine OFF and 0 enabled strategies on Supabase -> restored 8 Nov 05:57 UTC with owner approval (62 enabled, 42 active, archive/20261108T055529Z) | 2026-11-08 |
| 6 S1 Tiered multi-timeframe scan | PARTIAL | 5c5d132 | Step 1 DONE: candle-close memo (paper_trading/candle_memo.py) + lookback aligned to UTC midnight; tests/test_tiered_scan_equivalence.py: 5 real strategies (entry 5m/15m/1h/4h/1d, multi-role), 160 replayed scans, candidates identical ON vs OFF, 83 % evaluations reused; ON by default, SINDHU_TIERED_SCAN=0 = old path. TODO: bias->armed->entry gating; 7-day replay on stored data (tools/tiered_equivalence.py) | 2026-11-08 |
| 7 S9 Shrink 1m window, incremental everywhere | PARTIAL | (S9 commit) | Fast roles (1m/5m/15m) now 7 days instead of 20 (signal_generator.role_lookback_days, used by the live path and the prefetch): tools/lookback_equivalence.py -> docs/S9_LOOKBACK_EQUIVALENCE.json: 35/35 enabled strategies with a fast role SAFE (identical at 30 points each, synthetic data), 27 have no fast role. Rows per fast series -65 % (1m 28,800 -> 10,080). Incremental fetch + refetch budget already existed (V2). NOT DONE: background (non-blocking) backfill after long gaps; Cloud rows/pages per scan before/after (needs H1) | 2026-11-08 |
| 8 D1 Closed-candle guard and test | DONE | (D1 commit) | guard already existed (paper_trading/market_data_guard.closed_recent_frame, used by market_state and every live strategy role). tests/test_closed_candle_guard.py: forming candle dropped, close-time boundary, future timestamps refused; replay 345 checks (5 real strategies, every 7 min for 8 h, feed includes forming candles) live == backtest, 111 with a signal. Note: "closed" is decided from the wall clock (X04 will watch drift) | 2026-11-08 |
| 9 S3 Resampled-candle cache | TODO | |  | 2026-11-07 |
| 10 S4 Live vs backtest candle parity test | PARTIAL | (S4 commit) | tools/parity_candles.py -> docs/PARITY_CANDLES.md: aggregation + UTC alignment PASS on Binance (10 coins x 48 h; 1h/4h/1d built from 1m identical, 0 mismatches). OKX (the live Cloud source) NOT REACHABLE from the laptop -> OKX aggregation and OKX-vs-Binance spread NOT VERIFIED; to run on Cloud after H1 | 2026-11-08 |
| 11 S6 Database latency on Supabase, batching | PARTIAL | (S6 commit) | docs/DB_LATENCY_SUPABASE.md: VERIFIED BETTER (SELECT 1 p50 19-21 ms vs 47; warm scan 33-76 s vs 1,808-2,179 s; DB share 20-39 % vs 56-62 %). Fixes: strategy-config list cache (cleared by all 7 writers), skip no-op excursion UPDATEs; cloud_settings cache from V2. One-transaction-per-scan NOT done. Effect to measure after H1 | 2026-11-08 |
| 12 S5 Memory headroom | PARTIAL | (S5 commit) | Cloud 8 Nov: steady 352-376 MB, cold first scan peak 411 MB (50 coins). memory_release (gc + malloc_trim, ~1.2 s) now only after a coin that evaluated strategies or at RSS >= 380 MB (was every coin: 11-12 s of a 33 s scan); test_memory_release_policy. tracemalloc profile + before/after on Cloud: after H1 | 2026-11-08 |
| 13 S7 Local speed and hygiene | DONE | (S7 commit) | WAL on; klines_1m PK (exchange,symbol,open_time) used by all real queries (no new index needed); 18 stuck backtest_batches + 1 evolution job archived (archive/20261108T080855Z) and marked failed (tools/clean_stuck_jobs.py, idempotent); web_main refuses a 2nd copy on a used port (test_single_instance); Hinglish laptop note in OWNER_TODO. Heavy-job priority: O1. Note: during this step a quick manual check started the app for 60 s on the worktree dev data (no Telegram configured there, ok=False, nothing sent, engine not started) - test now guarded | 2026-11-08 |
| 14 S8 Workload split (heavy local, live on Cloud) | DONE | (S8 commit) | importing cloud_runtime.app loads no heavy module (runner/optimizer/evolution engine/automation_pipeline/data_platform) and exposes no backtest/evolution/pipeline/research routes; split + sync mechanisms + gap (no auto-promotion, by design) in RUNBOOK section 11 | 2026-11-08 |
| 15 D2 Data-quality monitor | DONE | (D2 commit) | paper_trading/data_quality.py (sub-agent, 16 tests): gaps/spikes (unconfirmed)/stale/duplicates/out-of-order/zero-volume -> OK/DEGRADED/BLOCKED per coin; BOARD logs one line per status change. Wired: market_state.classify grades every coin; engine._open_if_allowed rejects NEW entries for BLOCKED coins (test_entry_gates_v3); /health/details "data_quality". Repair-by-refetch and System tile: TODO (UI1). Spike cross-check with a 2nd exchange: D4 | 2026-11-08 |
| 16 X03 Feed-down auto-pause | DONE | (D2 commit) | paper_trading/feed_guard.py (7 tests): pause after max(180 s, one candle) without fresh closed data or on exchange failures, auto-resume after 2 fresh checks, message "Data delayed, entries paused."; wired in market_state (observe) and the engine classify-error path (observe_failure); NEW entries rejected while paused, stops still managed; /health/details "feed_guard". WARN alert routing: X15 | 2026-11-08 |
| 17 X04 Clock drift check | DONE | (D2 commit) | data_engine/clock_drift.py (11 tests) + self_check clock thread every 5 min, one log line per status change, /health/details "clock"; wall_clock_trustworthy() available. Laptop sample +0.7..+3 s with rtt 1.4-5.7 s (network asymmetry). Cloud value after H1 | 2026-11-08 |
| 18 D3 Free context data: funding, open interest, sentiment | TODO | |  | 2026-11-07 |
| 19 D4 Two-exchange cross-check | TODO | |  | 2026-11-07 |
| 20 ST0 Research and pre-registration | DONE | 238a87c (prereg commit) | docs/strategies_v3/: RESEARCH.md (sources labelled OPENED / SEARCH ONLY, EVIDENCE / IDEA; ST4 and ST7 SOURCES NOT VERIFIED; no source tests the exact rules), ST01-ST10.md frozen specs, DECISIONS.md (11 open points resolved before results), README index (41 combinations). Spec hash = this commit | 2026-11-08 |
| 21 V1 Benchmarks (buy-and-hold, random entry) | PARTIAL | (S7 commit) | backtest_engine/benchmarks_v3.py (sub-agent, 20 tests): costs never below 0.1 %+0.05 %/side, equal-weight buy-and-hold (+rebalance costs), trade stats, >=1,000 random-entry runs preserving per-coin counts + holding times (non-overlapping), percentiles, verdict BEATS BOTH / FAILS BUY-AND-HOLD / NO EDGE VS RANDOM / INSUFFICIENT_DATA (<100 trades); 1,000 runs x 300 trades < 1 s. TODO: plug into the validator as an extra (stricter) ROBUST requirement + whole-library vs BTC | 2026-11-08 |
| 22 V2 Walk-forward framework | PARTIAL | (V2 commit) | research/walk_forward_v3.py (3 tests): windows fixed before results (DECISIONS #11): train 4 m / test 2 m / step 2 m inside the dev window -> 2 test windows (Mar-Apr, May-Jun 2026); purge = max holding time; choice on train only; overfit flag (OOS PF<1 with IS>=1.3, or OOS<0.6xIS). docs/WALK_FORWARD_RESULTS.md after the ST runs | 2026-11-08 |
| 23 X13 Lockbox | DONE | (X13 commit) | docs/LOCKBOX.md + data_platform/lockbox_v3.py (3 tests): lockbox 2026-07-08..2026-11-05 (120 d), dev window 2025-11-01..2026-07-08; dev runs touching it raise; lockbox use logged, once per strategy. Contains the older sealed Sep-Oct holdout (never accessed). Contradictions recorded: 365-day universe rule and 12m/3m walk-forward do not fit 12 months of data | 2026-11-08 |
| 24 V3 Multiple-testing accounting | PARTIAL | (X13 commit) | data_platform/test_register.py (2 tests) + docs/TEST_REGISTER.json/.md: 47 earlier tests seeded (42 library, 2 V2, 3 candidate checks); BH q=0.05 (rigor.bh_fdr, unchanged) over ALL: 7 raw-significant -> 2 after correction. Note: two BH implementations existed (rigor, benchmark_v2) - register uses rigor.bh_fdr. TODO: ST1-ST10 rows appended before their results; validator to read the register total | 2026-11-08 |
| 25 ST1-ST10 Ten new strategies (parallel background) | TODO | |  | 2026-11-07 |
| 26 ST11 Library pruning | TODO | |  | 2026-11-07 |
| 27 R1 Correlation clusters | TODO | |  | 2026-11-07 |
| 28 X08 Strategy correlation matrix | TODO | |  | 2026-11-07 |
| 29 R2 Volatility-based sizing | TODO | |  | 2026-11-07 |
| 30 R3 Portfolio heat | TODO | |  | 2026-11-07 |
| 31 X12 Drawdown risk throttle | TODO | |  | 2026-11-07 |
| 32 X02 Liquidity-based slippage | TODO | |  | 2026-11-07 |
| 33 X01 Signal expiry and drift check | TODO | |  | 2026-11-07 |
| 34 X05 Market-wide shock breaker | TODO | |  | 2026-11-07 |
| 35 X06 Macro event-day filter | TODO | |  | 2026-11-07 |
| 36 X07 Stablecoin depeg guard | TODO | |  | 2026-11-07 |
| 37 X09 Capacity check | TODO | |  | 2026-11-07 |
| 38 L1 Mistake tags | PARTIAL | (learning commit) | paper_trading/learning_v3.py mistake_tags + loss_share_by_tag (deterministic, NORMAL_LOSS default, plain-language texts); tests per tag + combined. TODO: store tags on closed trades + Trades page + edge report shares | 2026-11-08 |
| 39 L2 Sample-size gate for lessons | PARTIAL | (learning commit) | lesson_gate: <30 trades INSUFFICIENT_EVIDENCE, else SUGGESTION only if outside the 95 % bootstrap CI of the baseline; apply_lesson refuses without owner approval; tests 29 vs 30. TODO: wire into lesson_auto_apply (currently promotes candidates itself - to check) + rollback after 30 further trades | 2026-11-08 |
| 40 X10 Decay detection | PARTIAL | (learning commit) | DecayMonitor: rolling 30-trade PF/expectancy vs long-run (2 weak checks) + one-sided CUSUM -> DECAY_WARNING; tests stable vs degrading. TODO: hourly run on Cloud strategies + Strategies page chip + WARN alert | 2026-11-08 |
| 41 X11 Champion vs challenger | TODO | |  | 2026-11-07 |
| 42 X16 Backtest-vs-live drift report | TODO | |  | 2026-11-07 |
| 43 X20 Honest edge report | TODO | |  | 2026-11-07 |
| 44 V4 Forward-test discipline | TODO | |  | 2026-11-07 |
| 45 O1 Background job queue (parallel backtests) | PARTIAL | (O1 commit) | research/job_queue.py (sub-agent, 9 tests): deterministic job ids, atomic result files with spec + content hash, skip finished, re-run corrupt/changed-spec, retry once then FAILED_JOB, request_stop/resume without duplicates, backpressure pause, 1 worker on battery, below-normal priority (psutil), progress + ETA. Not done: per-worker memory cap; System page progress tile; the ST1-ST10 job runner itself | 2026-11-08 |
| 46 X14 Reproducibility hashes | TODO | |  | 2026-11-07 |
| 47 X15 Alert priority and daily digest | TODO | |  | 2026-11-07 |
| 48 X17 Config change log and confirm | TODO | |  | 2026-11-07 |
| 49 X18 Backup plan on free Supabase | TODO | |  | 2026-11-07 |
| 50 X19 Limit guardian | TODO | |  | 2026-11-07 |
| 51 O2 Daily/weekly reports verified | TODO | |  | 2026-11-07 |
| 52 O3 Local autostart verified | TODO | |  | 2026-11-07 |
| 53 SEC2-SEC5 Security and secrecy checks | TODO | |  | 2026-11-07 |
| 54 UI1 Small UI additions | PARTIAL | (engine card commit) | Engine card with Start/Stop (confirm dialog) on the v2 System page (owner could not find Start; only /legacy had it). Screenshots docs/ui/v3b/system_engine_card_*.png, 0 console errors, no h-scroll. Rest of UI1 (edge report, chips, tiles) TODO | 2026-11-08 |
| 55 O4 Handover pack for any AI assistant | TODO | |  | 2026-11-07 |
| 56 O5 RUNBOOK and owner docs | TODO | |  | 2026-11-07 |
| 57 T1 Portfolio and CV story | TODO | |  | 2026-11-07 |
| 58 Z1 Full verification and freeze | TODO | |  | 2026-11-07 |
| 59 Z2 Final report | TODO | |  | 2026-11-07 |
