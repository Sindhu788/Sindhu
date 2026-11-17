# GRAND PREFLIGHT (2026-11-17)

## P0.1 What exists (read, not changed)
- Prompt 4: ST-PB4H and ST-BR4H (4h, shadow) both FAILED their lockbox (2026-08-01..2026-11-04): PF 0.91 and 1.05, 390/271 trades. Reused in Phase 1, not repeated.
- Rules: docs/BACKTEST_RULES.md (frozen config + data version, design ~9 months, lockbox ~3 months, once per config, max 2 attempts, costs, benchmarks).
- Forward test epoch 2 (docs/FORWARD_TEST_EPOCH2.md): MAIN_WALLET $100, gates F1-F8 live; only validation classes ROBUST/FRAGILE on 4h/1d may trade; today exactly 1 such strategy (Ichimoku 1d, FRAGILE). Verdict not before 60 days AND 50 trades.
- Strategy list: `paper_trading/validation_classes.json` = 42 library strategies (FAILED 36, INSUFFICIENT_DATA 5, FRAGILE 1; entry TF 1m x1, 5m x10, 15m x14, 1h x13, 4h x2, 1d x2) + 2 shadow 4h strategies (ST-PB4H, ST-BR4H) = 44 ids, ST1..ST44 short names (`paper_trading/strategy_short_names.json`). The library folder holds 154 strategy folders in total; only the 42 are in the validation protocol (the rest are archived variants/duplicates, see Phase 1 inventory).
- Other concept families already tested on DAILY data in earlier plans (dev window only, lockbox 2026-07-08.. not opened): V3 ST01-ST10 (docs/STRATEGIES_V3_SUMMARY.md), V4 R1 five daily portfolio strategies (docs/strategies_v4), concept detectors (research/concepts_v4).

## P0.2 Data and the parallel job
- Local data: `D:\sindhu_data\candles\binance\<SYMBOL>\1m` (monthly parquet, epoch ms UTC) and `1m_daily`; 49 coin folders (+ daily files D:\sindhu_data\daily, BTC from 2018). Range 2025-11-01 00:00 .. 2026-11-04 23:59 UTC for the long coins (531,360 rows each, 0 gaps, 0 duplicates). New listings (e.g. HYPE, PUMP, ASTER, XPL) have shorter history. Audit: docs/p4_data_audit.json (VERIFIED in Prompt 4). Three coins contain one 1-minute spike each (kept as is).
- The strategy engine (`backtest_engine`) resamples 5m/15m/1h/4h/1d from the 1m frames (closed candles only). So 1m/5m strategies ARE testable here (no 1h/4h-only limitation).
- Parallel job: NO python/data process is running now (process list checked 2026-11-17 ~12:50 UTC). Its last outputs are dated 2026-11-05: `experiments/trades` (42 strategies x 47 coins, development window 2025-11-01..2026-09-01, holdout sealed), `protocol_results.json`, `protocol_rigor.json`. They are read-only references. They stop at 2026-09-01, so Phase 1 re-runs the unchanged engine over the full year in OUR OWN folder (D:\sindhu_g1_run) on OUR OWN copy of the candles (1.0 GB); nothing of the other job was written, moved or deleted.
- Old safeguard: the data loader has a "sealed holdout" (2026-09..10). The grand prompt defines the lockbox as the last ~3 months (2026-08-01..2026-11-04), which contains it; the audited final-exam switch was used, and the access is logged in OUR manifest copy (D:\sindhu_g1_run\dataroot\manifest\holdout_access.log), not in the original.

## P0.3 Test baseline
- Prompt 4 tip (4fda315): 3,374 passed, 4 skipped, 0 failed (VERIFIED in Prompt 4). A fresh full run happens before each deploy.

## P0.4 Home brain panel "could not be computed (TypeError)"
- Not reproducible: `wallet.idle_state()` and `brain_v4.build()` give a normal state on an empty DB and on the dev DB. Hardening instead: any failure now logs only the exception type and the panel shows the calm "no data yet" state; tests in tests/test_g1_home_nodata.py (3 pass). Live Home panel to be verified after deploy.
