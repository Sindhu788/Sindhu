# Backtest vs live drift report (master plan V3 X16) - 8 Nov 2026

Paper trading and backtests only; these numbers do not predict future results.

## Verdict
**TOO EARLY / NOT VERIFIED for the V3 live system.** There are no closed V3 live (Cloud MAIN_WALLET) trades available to this report: the Cloud database was fresh on 7 Nov 2026 (Supabase), the engine was OFF until 8 Nov, and the forward test does not conclude before 2027-01-05 (docs/FORWARD_TEST_PROTOCOL.md). The Cloud database was not queried for this document (docs only, no login). Trade-level slippage and fee columns are not stored in the rows used, so those drift checks are NOT VERIFIED.

## What was run
`paper_trading.drift_report.compare_strategy` (the module behind `/api/drift-report`) was run read-only against the only local trade data that exists: the closed rows of `paper_positions` in the laptop database `D:\sindhu\data\database\sindhu.db`, opened in read-only mode, compared with each strategy's `backtest_snapshot` (win rate and trade count from `strategies/library/*/meta.json`, via `sindhu_web.api.reports_v3._expectations`). The database was not modified and not copied.

Local data facts:
- 1,132 closed paper positions (plus 65 open), closed 2026-08-29 to 2026-09-16 (about 18 days; I used 18 days as the period). These are old local lab trades, not the V3 Cloud wallet and not a forward test.
- 154 strategies have a backtest expectation; 58 of them have local trades; **13 have at least 30 trades** (fewer than 30 = TOO EARLY by the module's own rule).

## Result for the 13 strategies with at least 30 trades
All 13 are flagged on win rate (the module flags a live win rate outside the Wilson 95 % interval of the backtest win rate). Because the backtest samples are large (2,445 to 98,556 trades), the interval is very narrow, so almost any live difference is flagged. Read the flag as "backtest and local lab behaviour differ", not as a precise measurement. Trade frequency, average win/loss, slippage and fees have no backtest expectation in the library metadata (NOT VERIFIED). Cause checks (closed-candle differences, data degradation, rejected candidates, execution timing) were not supplied: NOT VERIFIED.

| Strategy id | Live trades | Backtest win rate (n) | Live win rate | Flag |
|---|---|---|---|---|
| 1be394d92302 | 44 | 0.312 (3,755) | 0.477 | win rate outside interval |
| 2f6ff7755c8f | 34 | 0.335 (24,911) | 0.324 | win rate outside interval |
| 3fef95339b15 | 30 | 0.365 (7,921) | 0.533 | win rate outside interval |
| 45040c58cf5a | 35 | 0.263 (2,798) | 0.486 | win rate outside interval |
| 45a238de1868 | 47 | 0.293 (9,082) | 0.489 | win rate outside interval |
| 62e44ad0fa92 | 51 | 0.397 (18,925) | 0.373 | win rate outside interval |
| 7c8a8f40ce2a | 33 | 0.345 (10,226) | 0.485 | win rate outside interval |
| 872544b77a57 | 44 | 0.586 (14,993) | 0.477 | win rate outside interval |
| 87c0c79ac0cb | 37 | 0.221 (2,445) | 0.324 | win rate outside interval |
| b36687e8401a | 38 | 0.461 (48,947) | 0.342 | win rate outside interval |
| b9884b3e5e5d | 53 | 0.333 (98,556) | 0.302 | win rate outside interval |
| bddde91aee6d | 42 | 0.396 (14,761) | 0.429 | win rate outside interval |
| e636f066f17e | 34 | 0.445 (14,369) | 0.471 | win rate outside interval |

The other 45 strategies with local trades have fewer than 30 trades: TOO EARLY (55 of 58 strategies show a win-rate flag in total, same caveat).

## What this means
- No conclusion about live performance can be drawn. Backtest win rates also come from the library metadata, whose data window and costs differ from the V3 protocol (NOT VERIFIED as comparable).
- The report path works end to end (module, read-only DB access, expectations from the library). Re-run it on Cloud data after real V3 trades exist: `GET /api/drift-report?period_days=30` after login, or `paper_trading.drift_report.run_from_db`.
- Honest status of X16: module and endpoint exist; this document was the missing deliverable; there is still no dashboard page for it.
