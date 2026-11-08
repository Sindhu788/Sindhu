# Master plan V3 - results (plan Part S / Z2 tables)

Written 8 Nov 2026 (docs only). Sources: docs/MASTER_PLAN_V3_STATE.md (audited statuses, header "25 DONE / 34 PARTIAL / 0 TODO"), docs/CARRY_OVER_AUDIT.md, docs/MASTER_PLAN_V3_BASELINE.md, docs/DB_LATENCY_SUPABASE.md, docs/PROFILE_LOCAL.md, docs/STRATEGIES_V3_SUMMARY.md, docs/strategies_v3/ST*_RESULT.md, paper_trading/risk_v3.py, paper_trading/wallet.py, paper_trading/engine.py. Nothing was re-run on Cloud for this document. Any number without a repo source is **NOT VERIFIED**. Paper trading only; no profitability claim.

Honest headline: 59 steps = **25 DONE / 34 PARTIAL**. Counting a PARTIAL as half, progress is about 70 %. No strategy is ROBUST. Edge abhi saabit nahi hua; asli faisla forward test ke baad.

## 1. Result per plan ID (59 steps from the state file)
Status is the audited one from the state file. "Note" is the audit remark (shortened); the full text is in the state file row. Some notes (results file "never created", O4 folder missing, DRIFT_REPORT missing, SECRETS_ROTATION naming Neon, TASK_LOGIN_V3_REPORT saying Neon blocks deploy) were true at audit time; docs-only fixes were written afterwards (docs/HANDOVER/, this file, docs/DRIFT_REPORT.md, docs/SECRETS_ROTATION.md, docs/TASK_LOGIN_V3_REPORT.md addendum). The statuses below are NOT changed by that; they stay as audited until the state file is updated.

| Step | Status | Commit | Note (audit 8 Nov) |
|---|---|---|---|
| 1 F1 Close previous tasks cleanly | DONE | 98d27b1 | Login V3 closed: final suite 2,683 passed / 0 failed on 3593855, deploy-ready 99d8d95 (local branch). Login V3: final full suite re-running on 3593855 (previous run cut off by a session end). Local app restarted: /health ok, safe_... |
| 2 F2 Baseline measurements | PARTIAL | (baseline commit) | docs/MASTER_PLAN_V3_BASELINE.md: Cloud /health p50 0.51 s; Supabase SELECT 1 p50 ~20 ms (Neon 47 ms); idle memory 164 MB; 1,240 strategy evals + 1,980 timeframe frames per scan. Cloud scan timings NOT AVAILABLE (engine OFF, owner ... |
| 3 F3 Read-only audit of current code paths | DONE | 7b02fc3 | docs/MASTER_PLAN_V3_AUDIT.md answers items 1-10; item 11 (carry-over C1-C7) is recorded in docs/CARRY_OVER_AUDIT.md |
| 4 SEC1 Finish Login V3 and deploy-readiness | PARTIAL | 99d8d95 / H1 259a29f | deployed at H1, /health ok. NOT DONE: docs/TASK_LOGIN_V3_REPORT.md still says Neon blocks deploy (plan SEC1.3); owner login on Cloud not confirmed; comparison with the approved design not possible (reference file never found) |
| 5 S2 Per-stage profiling (local and Cloud) | PARTIAL | 80c0cda | Cloud stage timers live since H1 (scan 24 s warm); docs/MASTER_PLAN_V3_RESULTS.md (before/after rows) was never created |
| 6 S1 Tiered multi-timeframe scan | PARTIAL | 5c5d132 | Step 1 DONE: candle-close memo (paper_trading/candle_memo.py) + lookback aligned to UTC midnight; tests/test_tiered_scan_equivalence.py: 5 real strategies (entry 5m/15m/1h/4h/1d, multi-role), 160 replayed scans, candidates identic... |
| 7 S9 Shrink 1m window, incremental everywhere | PARTIAL | (S9 commit) | Fast roles (1m/5m/15m) now 7 days instead of 20 (signal_generator.role_lookback_days, used by the live path and the prefetch): tools/lookback_equivalence.py -> docs/S9_LOOKBACK_EQUIVALENCE.json: 35/35 enabled strategies with a fas... |
| 8 D1 Closed-candle guard and test | DONE | (D1 commit) | guard already existed (paper_trading/market_data_guard.closed_recent_frame, used by market_state and every live strategy role). tests/test_closed_candle_guard.py: forming candle dropped, close-time boundary, future timestamps refu... |
| 9 S3 Resampled-candle cache | DONE | b862271 | paper_trading/resample_cache.py + data_engine/resample_cache.py, tests/test_resample_cache.py; speed gain NOT measured (plan S3.5) |
| 10 S4 Live vs backtest candle parity test | PARTIAL | (S4 commit) | tools/parity_candles.py -> docs/PARITY_CANDLES.md: aggregation + UTC alignment PASS on Binance (10 coins x 48 h; 1h/4h/1d built from 1m identical, 0 mismatches). OKX (the live Cloud source) NOT REACHABLE from the laptop -> OKX agg... |
| 11 S6 Database latency on Supabase, batching | PARTIAL | (S6 commit) | docs/DB_LATENCY_SUPABASE.md: VERIFIED BETTER (SELECT 1 p50 19-21 ms vs 47; warm scan 33-76 s vs 1,808-2,179 s; DB share 20-39 % vs 56-62 %). Fixes: strategy-config list cache (cleared by all 7 writers), skip no-op excursion UPDATE... |
| 12 S5 Memory headroom | PARTIAL | (S5 commit) | Cloud 8 Nov: steady 352-376 MB, cold first scan peak 411 MB (50 coins). memory_release (gc + malloc_trim, ~1.2 s) now only after a coin that evaluated strategies or at RSS >= 380 MB (was every coin: 11-12 s of a 33 s scan); test_m... |
| 13 S7 Local speed and hygiene | DONE | (S7 commit) | WAL on; klines_1m PK (exchange,symbol,open_time) used by all real queries (no new index needed); 18 stuck backtest_batches + 1 evolution job archived (archive/20261108T080855Z) and marked failed (tools/clean_stuck_jobs.py, idempot... |
| 14 S8 Workload split (heavy local, live on Cloud) | DONE | (S8 commit) | importing cloud_runtime.app loads no heavy module (runner/optimizer/evolution engine/automation_pipeline/data_platform) and exposes no backtest/evolution/pipeline/research routes; split + sync mechanisms + gap (no auto-promotion, ... |
| 15 D2 Data-quality monitor | DONE | (D2 commit) | paper_trading/data_quality.py (sub-agent, 16 tests): gaps/spikes (unconfirmed)/stale/duplicates/out-of-order/zero-volume -> OK/DEGRADED/BLOCKED per coin; BOARD logs one line per status change. Wired: market_state.classify grades e... |
| 16 X03 Feed-down auto-pause | DONE | (D2 commit) | paper_trading/feed_guard.py (7 tests): pause after max(180 s, one candle) without fresh closed data or on exchange failures, auto-resume after 2 fresh checks, message "Data delayed, entries paused."; wired in market_state (observe... |
| 17 X04 Clock drift check | DONE | (D2 commit) | data_engine/clock_drift.py (11 tests) + self_check clock thread every 5 min, one log line per status change, /health/details "clock"; wall_clock_trustworthy() available. Laptop sample +0.7..+3 s with rtt 1.4-5.7 s (network asymmet... |
| 18 D3 Free context data: funding, open interest, sentiment | PARTIAL | a2bb742 | paper_trading/context_data.py + tests/test_context_data.py; per-environment reachability labels exist; Cloud reachability and logging into every journal row NOT VERIFIED |
| 19 D4 Two-exchange cross-check | PARTIAL | a2bb742 | paper_trading/cross_check.py + gate in engine; live second-exchange fetch NOT VERIFIED (OKX/Bybit unreachable from laptop; Cloud not checked) |
| 20 ST0 Research and pre-registration | DONE | 238a87c (prereg commit) | docs/strategies_v3/: RESEARCH.md (sources labelled OPENED / SEARCH ONLY, EVIDENCE / IDEA; ST4 and ST7 SOURCES NOT VERIFIED; no source tests the exact rules), ST01-ST10.md frozen specs, DECISIONS.md (11 open points resolved before ... |
| 21 V1 Benchmarks (buy-and-hold, random entry) | PARTIAL | 848e033 | module + tests only; NOT plugged into the validator as an extra ROBUST requirement; whole-library vs BTC not computed |
| 22 V2 Walk-forward framework | DONE | 9a9c610 | research/walk_forward_v3.py + docs/WALK_FORWARD_RESULTS.md exist; windows differ from plan (data is 12 months), recorded in docs/strategies_v3/DECISIONS.md |
| 23 X13 Lockbox | DONE | (X13 commit) | docs/LOCKBOX.md + data_platform/lockbox_v3.py (3 tests): lockbox 2026-07-08..2026-11-05 (120 d), dev window 2025-11-01..2026-07-08; dev runs touching it raise; lockbox use logged, once per strategy. Contains the older sealed Sep-O... |
| 24 V3 Multiple-testing accounting | PARTIAL | da12d36 | TEST_REGISTER.md/.json, ST rows appended by research/run_st.py; validator (data_platform/rigor.py) does not read the register total |
| 25 ST1-ST10 Ten new strategies (parallel background) | DONE | c2b1c94, 903a520, e87a440 | 41 jobs, 0 failed; docs/strategies_v3/ST01-ST10_RESULT.md, docs/STRATEGIES_V3_SUMMARY.md: 0 ROBUST. NOTE ST02/ST06/ST09 show 0 trades, not yet confirmed as legitimate (see CARRY_OVER_AUDIT gaps) |
| 26 ST11 Library pruning | PARTIAL | 2768743 | docs/ST11_PRUNING_PROPOSAL.md + tools/prune_proposal.py; PROPOSAL only, owner said not yet; ARCHIVED_RESEARCH marking not applied (by design) |
| 27 R1 Correlation clusters | PARTIAL | 44921aa, e87a440 | risk_v3.py + wallet cluster cap 2 % (tests/test_risk_v3.py, test_wallet_risk_v3.py); cluster assignment in every journal row and cluster map on System page NOT VERIFIED |
| 28 X08 Strategy correlation matrix | DONE | cb62283 | strategy_corr_runtime + API + Strategies table + wallet same-bet cap |
| 29 R2 Volatility-based sizing | PARTIAL | 44921aa | risk_v3 ATR stop distance / high-volatility factor exist and are tested, but NOT wired into wallet sizing (no call found in paper_trading/wallet.py) |
| 30 R3 Portfolio heat | PARTIAL | e87a440 | heat cap 4 % enforced in the wallet; heat on Home page / daily digest NOT VERIFIED |
| 31 X12 Drawdown risk throttle | DONE | 43710e6 | wallet throttle state + tests/test_wallet_x12_x01.py; /api/wallet/drawdown/acknowledge (9ed6da8) |
| 32 X02 Liquidity-based slippage | PARTIAL | 43710e6 | liquidity slippage wired in wallet (iterated sizing); the $100/$1k/$10k/$100k scaling table in the edge report (plan X02.3) is NOT built |
| 33 X01 Signal expiry and drift check | DONE | 43710e6 | risk_v3.check_signal wired in wallet; tests/test_wallet_x12_x01.py. Telegram expiry text NOT VERIFIED |
| 34 X05 Market-wide shock breaker | DONE | 43710e6 | paper_trading/shock_watch.py + tests/test_shock_wiring.py |
| 35 X06 Macro event-day filter | DONE | a2bb742 | paper_trading/event_calendar.py; inactive until the owner lists events (by design, docs/macro_events_EXAMPLE.json) |
| 36 X07 Stablecoin depeg guard | DONE | a2bb742 | paper_trading/depeg_watch.py + tests; live call NOT VERIFIED |
| 37 X09 Capacity check | DONE | cb62283 | tools/capacity_check.py + docs/CAPACITY.md: all ST1-ST10 with trades = none; backtests not re-run |
| 38 L1 Mistake tags | PARTIAL | 774c84f | module only: tags NOT stored on closed trades, no Trades page / edge report share (nothing outside learning_v3.py calls it) |
| 39 L2 Sample-size gate for lessons | PARTIAL | 774c84f | module only: not wired into lesson_auto_apply (no caller found) |
| 40 X10 Decay detection | PARTIAL | 774c84f | module only: no hourly run, no Strategies chip, no WARN alert (no caller found) |
| 41 X11 Champion vs challenger | DONE | 5cc3c6a | paper_trading/champion_v3.py + /api/champion (9ed6da8); never promotes (plan allows data structure + report for Tier 3) |
| 42 X16 Backtest-vs-live drift report | PARTIAL | 5cc3c6a | paper_trading/drift_report.py + /api/drift-report; docs/DRIFT_REPORT.md was not produced |
| 43 X20 Honest edge report | PARTIAL | 5cc3c6a | paper_trading/edge_report.py + /api/edge-report (9ed6da8); no dashboard page (UI1); scaling table missing |
| 44 V4 Forward-test discipline | DONE | 2768743 | research/forward_discipline.py, docs/FORWARD_TEST_PROTOCOL.md, tests |
| 45 O1 Background job queue (parallel backtests) | PARTIAL | (O1 commit) | research/job_queue.py (sub-agent, 9 tests): deterministic job ids, atomic result files with spec + content hash, skip finished, re-run corrupt/changed-spec, retry once then FAILED_JOB, request_stop/resume without duplicates, backp... |
| 46 X14 Reproducibility hashes | PARTIAL | (X14 commit) | Every strategy decision row stores _repro {commit, spec_hash, settings hash, last closed candle per role} inside market_snapshot_json (no schema change on Supabase); tools/explain_decision.py prints it and says whether the candles... |
| 47 X15 Alert priority and daily digest | DONE | b27baf5 | paper_trading/alerts_v3.py (routing, dedup, digest) wired in telegram_bot; real Telegram send NOT run |
| 48 X17 Config change log and confirm | DONE | b27baf5 | paper_trading/config_log.py + sindhu_web/api/guarded_save.py (9ed6da8); audit log visibility on System page / monthly export NOT VERIFIED |
| 49 X18 Backup plan on free Supabase | PARTIAL | (X18 commit) | VERIFIED: free Supabase has no automatic backups (docs). /api/backup/export (login, allow-list, no secrets) on Cloud + local; tools/backup_cloud.py (weekly, keeps 8, verifies); tools/restore_test.py (throwaway SQLite, counts match... |
| 50 X19 Limit guardian | PARTIAL | (X19 commit) | paper_trading/limit_guardian.py (3 tests): hourly in the self-check thread; DB size vs 500 MB with daily history + linear projection, WARN 70 % / CRITICAL 90 %, memory WARN >= 430 MB, restarts in 24 h, one log line per level chang... |
| 51 O2 Daily/weekly reports verified | PARTIAL | e597af5 | commit message is wrong (it contains the O2/O3 files): paper_trading/scorecard.py, docs/samples/*_SAMPLE.txt, tests/test_reports_o2.py; real Cloud send NOT run |
| 52 O3 Local autostart verified | PARTIAL | e597af5 | docs/SLEEP_GUIDE_HINGLISH.md, tests/test_resume_after_gap.py; Windows installer not run (owner), real sleep/wake not run |
| 53 SEC2-SEC5 Security and secrecy checks | PARTIAL | 32b3bdc | docs/SECURITY_CHECKS_V3.md (read-only; SEC2 and SEC3 NOT VERIFIED, owner actions open). Plan names docs/SECURITY_PUBLIC_SURFACE.md, not created under that name; live Cloud route list NOT VERIFIED |
| 54 UI1 Small UI additions | PARTIAL | 9ed6da8 | System page safety tiles and Strategies correlation table added; edge report page, strategy status chips, queue/tier/limit gauges and their screenshots missing (docs/ui/v3b has only the engine card) |
| 55 O4 Handover pack for any AI assistant | PARTIAL | 32b3bdc | single docs/HANDOVER_PACK.md; plan asks for docs/HANDOVER/ with README, RULES_FOR_ANY_AI, PROMPT_TEMPLATES (5 prompts), MAP, CHECKLIST_WEEKLY: folder does not exist, no prompt templates |
| 56 O5 RUNBOOK and owner docs | PARTIAL | 32b3bdc | RUNBOOK + OWNER_TODO updated; SECURITY_REVIEW, PARITY, FORWARD_TEST_LOG, ROLLBACK not updated in V3 commits |
| 57 T1 Portfolio and CV story | DONE | 32b3bdc | docs/PORTFOLIO_STORY.md updated; three-screenshots requirement NOT VERIFIED |
| 58 Z1 Full verification and freeze | PARTIAL | (no Z1 commit) | no separate Z1 evidence: full suite on 9ed6da8 = 3,008 passed / 3 failed (2 fixed, 1 flaky); H2 live checks done. NOT DONE: re-measure of every F2 metric, gate-values script, final secret scan, S1/S4 reruns on the final commit, wa... |
| 59 Z2 Final report | PARTIAL | be60edd | docs/MASTER_PLAN_V3_FINAL_REPORT.md exists (about 55/59 stated) but lacks the per-ID table (59 steps + registry + C1-C7), before/after table, strategies table and risk-layer table required by plan section 22 |

Registry IDs that are not separate rows in the state file (state row 25 "ST1-ST10" and row 53 "SEC2-SEC5" cover their group; the other registry IDs are the 59 rows above):

| ID | Name | Status | Evidence |
|---|---|---|---|
| D5 | WebSocket 1m feed (Tier 3) | NOT DONE (in progress, uncommitted) | `data_engine/ws_feed.py` and `tests/test_ws_feed.py` untracked, off by default, real transport NOT VERIFIED; not a row of the 59 |
| C1 | List and decide the 7 unfinished V1 steps | DONE | docs/CARRY_OVER_AUDIT.md section 1 |
| C2 | WebSocket feed (= D5) | NOT DONE | see D5 |
| C3 | Settings 50-cycle test on non-production Postgres | BLOCKED | no psql/docker on the laptop; SQLite 50/50 only (docs/SETTINGS_TEST_REPORT.md); owner decision needed |
| C4 | 48 h soak on Supabase-backed Cloud | IN PROGRESS | docs/SOAK_V3.md; started 8 Nov ~15:23 UTC, ends ~10 Nov; stops if the laptop sleeps; no report yet |
| C5 | TOTP two-factor | NOT DONE (by plan) | not built; optional |
| C6 | Verify V2 G2 deploy checks | DONE | G2 2989fcb live; H1/H2 /health re-verified; login/pages on Cloud NOT VERIFIED (owner login unconfirmed) |
| C7 | Old owner tasks merged into V3 list | DONE (docs); owner actions OPEN | docs/OWNER_TODO.md |

## 2. Before / after (F2 metrics)
Rule: a number appears only with its repo source. "After" values marked NOT VERIFIED were not measured on the final commit (Z1 re-measure never ran).

| Metric | Before (source) | After (source) | Verdict |
|---|---|---|---|
| Warm scan time, Cloud | 1,808-2,179 s on Neon, 10 coins (DB_LATENCY_SUPABASE.md, G1 6 Nov) | 33-76 s on Supabase before H1 (DB_LATENCY_SUPABASE.md, 8 Nov 07:50-07:58 UTC); about 24 s after H1 (state file header H1); after H2: first scan after restart 346 s (cold), then 126 s, then 24 s (header H2) | Much faster, mainly the closer, faster database. How much comes from V3 code vs the Supabase move is NOT VERIFIED (no Neon run with V3 code) |
| DB round trip (SELECT 1 x20) | Neon p50 47.2 ms (BASELINE.md) | Supabase p50 19.2-21.1 ms, p95 39-42 ms (DB_LATENCY_SUPABASE.md) | About 2.3x faster per round trip |
| DB share of scan thread | 56-62 % (Neon, G1) | 20-39 % (Supabase, 8 Nov) | Better |
| Statements per warm scan | not comparable (DB_LATENCY_SUPABASE.md) | 104-351 statements, 103-348 commits (before H1 code) | After-H1 count NOT VERIFIED (expected 100-350 fewer; not claimed) |
| Cloud memory (RSS) | engine ON on Neon 359-392 MB (BASELINE.md); idle 164 MB | 352-376 MB steady, cold peak 411 MB (S5 row, before H1); 216-245 MB after H1; 205-240 MB after H2 (state header) | Lower after H1/H2; limit 512 MB |
| Evaluations per scan | 1,240 strategy evaluations and 1,980 timeframe frames (20-coin shortlist, BASELINE.md) | 83 % of evaluations reused in the 160-scan replay test (S1 row; local test, not Cloud) | Cloud evaluation count after V3 NOT VERIFIED |
| Rows per 1m series (fast roles) | 28,800 (20 days) | 10,080 (7 days), -65 % (S9 row; equivalence on synthetic data, 35/35 strategies SAFE) | Rows per scan on Cloud NOT VERIFIED |
| `memory_release` cost | 11-12 s of a 33 s scan (DB_LATENCY_SUPABASE.md, S5) | policy changed (only after a coin that evaluated strategies or RSS >= 380 MB) | Time saved NOT VERIFIED |
| Cloud `/health` latency | p50 0.51 s, max 1.36 s, n=10 from the laptop (BASELINE.md); 0.95-1.86 s in an earlier sample | H1/H2: 200 on GET and HEAD, latency not recorded in the repo | NOT VERIFIED |
| Log lines per hour | about 33 per hour with the engine ON (G1), 4-6 idle (BASELINE.md) | not measured | NOT VERIFIED |
| Local cold 3-coin scan | 283 s under cProfile (PROFILE_LOCAL.md; candle downloads 51-65 %, before_coins 61 %, evaluate 29 %) | not re-measured after S1/S9 | NOT VERIFIED |
| Cloud clock drift | - | 117 ms at H1 (state header) | single sample |

## 3. Strategies ST1-ST10 (development window 2025-11-01..2026-07-08; costs 0.1 % + 0.05 % per side)
Source: docs/STRATEGIES_V3_SUMMARY.md and docs/strategies_v3/ST*_RESULT.md. **0 ROBUST.** Profit-factor confidence intervals are not printed in the summary or result files, so the PF interval column is NOT VERIFIED. Walk-forward windows: train 4 m / test 2 m (2 test windows), see docs/WALK_FORWARD_RESULTS.md. Lockbox (2026-07-08..2026-11-05) untouched for every strategy.

| ID | Strategy | Class | Trades | PF | PF interval | Random-entry percentile (PF) | Walk-forward OOS PF | FDR pass | Lockbox | Recommendation |
|---|---|---|---|---|---|---|---|---|---|---|
| ST1 | BTC 200-day MA regime filter | INSUFFICIENT_DATA | 3 | 0.00 | NOT VERIFIED | n/a | 0.00 | no | untouched | Keep as research; too few trades in 8 months |
| ST2 | Cross-sectional momentum, weekly | INSUFFICIENT_DATA | 0 | n/a | NOT VERIFIED | n/a | n/a | no | untouched | 0 trades not yet confirmed as legitimate (audit gap 15); check before dropping |
| ST3 | RSI(2) mean reversion in uptrend | FAILED | 1273 | 0.62 | NOT VERIFIED | 90.2 | 0.56 | no | untouched | Do not use |
| ST4 | Volatility squeeze breakout 4h | FAILED | 247 | 0.94 | NOT VERIFIED | 89.6 | 0.69 (overfit flag true) | no | untouched | Do not use |
| ST5 | Supertrend / ATR trailing 4h | INSUFFICIENT_DATA | 44 | 1.05 | NOT VERIFIED | 73.5 | 1.24 | no | untouched | Only candidate with PF above 1, but 44 trades and FDR fail: no claim; forward test only |
| ST6 | BTC/ETH volatility-targeted allocation | INSUFFICIENT_DATA | 0 | n/a | NOT VERIFIED | n/a | n/a | no | untouched | 0 trades not confirmed legitimate (audit gap 15) |
| ST7 | Trend pullback, 1h/15m/1m | FAILED | 391 | 0.41 | NOT VERIFIED | 62.5 | 0.35 | no | untouched | Do not use |
| ST8 | Session open-range breakout 15m | FRAGILE | 1036 | 0.52 | NOT VERIFIED | 100.0 | 0.40 | yes (random entries are even worse after costs; not an edge) | untouched | Do not use; loses money after costs |
| ST9 | Relative strength vs BTC | INSUFFICIENT_DATA | 0 | n/a | NOT VERIFIED | n/a | n/a | no | untouched | 0 trades not confirmed legitimate (audit gap 15) |
| ST10 | VWAP reversion 15m | FAILED | 415 | 0.52 | NOT VERIFIED | 89.1 | 0.48 | no | untouched | Do not use |

Capacity (X09, docs/CAPACITY.md): every strategy with trades has negative expectancy after costs, so capacity is "none". Library pruning (ST11, docs/ST11_PRUNING_PROPOSAL.md) is a proposal only; the owner said not yet.

## 4. Risk layer (stricter only; nothing loosened)
"Wired" = a call exists in the live path (grep of paper_trading/wallet.py and engine.py on this branch). "Live on Cloud" = deployed at H1/H2 as code; whether each rule has fired on Cloud is NOT VERIFIED.

| Rule | Threshold | Wired where | Tests | Status |
|---|---|---|---|---|
| Risk per trade | max 1 % of equity (hard ceiling, clamped) | `risk_v3` constants, wallet sizing | tests/test_risk_v3.py, test_wallet.py | Wired |
| Position size cap | 15 % of equity | wallet sizing | test_wallet.py | Wired (V2 R4, live 6 Nov) |
| Minimum notional / open positions / daily loss | $5 / 4 / -5 % | wallet (existing rules) | test_wallet.py | Wired, untouched |
| Portfolio heat (R3) | 4 % of equity | `wallet.py` calls `risk_v3.heat_ok` | tests/test_wallet_risk_v3.py | Wired; heat on Home page / digest NOT VERIFIED |
| Cluster risk cap (R1) | 2 % of equity per correlation cluster | `wallet.py` calls `risk_v3.cluster_cap_ok` | test_risk_v3.py, test_wallet_risk_v3.py | Wired; cluster in journal rows and cluster map NOT VERIFIED |
| Same-bet cap (X08) | strategies grouped by return correlation share the cluster cap | `wallet.py` (strategy-level cluster_cap_ok call) | test_wallet_risk_v3.py | Wired |
| Volatility sizing (R2) | ATR stop distance / high-volatility factor | functions in `risk_v3.py` only | test_risk_v3.py | **NOT wired** into wallet sizing |
| Drawdown throttle (X12) | 5 % -> risk x0.5; 8 % -> no entries until next UTC day; 12 % -> no entries until owner acknowledges | `wallet.py` DrawdownThrottle, `/api/wallet/drawdown/acknowledge` | tests/test_wallet_x12_x01.py | Wired |
| Signal expiry / drift (X01) | expiry min(timeframe, 3600 s), max drift 0.3 % (settings, stricter only) | `wallet.py` calls `risk_v3.check_signal` | test_wallet_x12_x01.py | Wired; Telegram expiry text NOT VERIFIED |
| Liquidity slippage (X02) | base 0.05 % per side, grows with size/liquidity, sizing iterated | `wallet.py` | test_risk_v3.py | Wired; scaling table ($100..$100k) NOT built |
| Market shock breaker (X05) | BTC 1h move 4 %, or 70 % of coins moving 5 %; cooldown 120 min | `wallet.py` and `engine.py` via `shock_watch` | tests/test_shock_wiring.py | Wired |
| Stablecoin depeg pause (X07) | see `paper_trading/depeg_watch.py` | `engine.py` | tests/test_depeg_watch.py | Wired; live call NOT VERIFIED |
| Macro event window (X06) | owner-listed events only | `engine.py` via `event_calendar` | tests/test_event_calendar.py | Wired but inactive until the owner lists events |
| Data-quality block (D2) | BLOCKED coin = no new entry | `engine.py` | tests/test_entry_gates_v3.py | Wired |
| Feed-down pause (X03) | no fresh closed data for max(180 s, one candle) | `engine.py` via `feed_guard` | test_entry_gates_v3.py | Wired |
| Two-exchange cross-check (D4) | price mismatch blocks the coin for one candle | `engine.py` via `cross_check` | test_entry_gates_v3.py | Wired; live second-exchange fetch NOT VERIFIED |
| Lockbox (X13) | dev runs touching 2026-07-08..2026-11-05 raise | `data_platform/lockbox_v3.py` | 3 tests | Wired in research |

## 5. Not verified / still open
See docs/CARRY_OVER_AUDIT.md section 4 (18 gaps) and docs/MASTER_PLAN_V3_FINAL_REPORT.md section 3. Main ones: Z1 never ran as a step; UI1 mostly missing; L1/L2/X10 and R2 have no live caller; S1 only step 1; owner login on Cloud unconfirmed; real Telegram sends, Windows tasks, sleep/wake, OKX parity not run.
