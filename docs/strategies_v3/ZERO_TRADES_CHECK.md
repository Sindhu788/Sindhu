# ST02 / ST06 / ST09: is "0 trades" legitimate? (checked 8 Nov 2026, worktree masterplan/partA)

**Verdict: LEGITIMATE for all three. No implementation fault found. No code changed, no thresholds changed, lockbox not touched, TEST_REGISTER not edited, nothing re-run into `st_v3_jobs_fix` (nothing to fix).**

## Cause
All three specs gate every entry on the ST01 regime flag **BTC daily close > SMA(200)**.
- The stored dataset (and so the development window) starts at the first stored candle, 2025-11-01 (`data_platform/lockbox_v3.DEV_START_MS`). There is **no warm-up data before it**; `universe_v3.load` also clips to the window.
- The window has 249 daily bars (2025-11-01 .. 2026-07-07). SMA(200) is undefined until bar 200 = **2026-05-19**. Before that date the flag is False by construction (`NaN -> False`).
- From 2026-05-19 to the end of the window BTC closed **below** its SMA(200) on every day (e.g. 2026-05-25 close 77,322 vs SMA 80,439; 2026-07-06 close 64,042 vs SMA 74,652). Measured: **0 of 249 days** have the flag True (loading extra history is not possible, the loader returned the same 249 bars).
- So the flag is never True, and ST02 (cash when flag False), ST06 (weight f = 0 when flag False) and ST09 (entry needs the flag) cannot open a trade. Same result for every grid point, because the gate does not depend on any grid parameter.

## Evidence (read-only script, real dev data, registered parameters)
| Strategy | Real run (as registered) | DIAGNOSTIC ONLY: regime flag forced True |
|---|---|---|
| ST02 (lookback 30, K 4; 46 symbols) | 0 trades | 53 trades |
| ST06 (v_target 0.30; BTC+ETH) | 0 trades | 62 trades |
| ST09 (breakout 20, exit 10; 46 symbols) | 0 trades | 158 trades |

The forced-flag numbers prove the ranking, allocation and breakout logic executes and produces trades; they are a code-path check, **not a result**, are not registered and must not be quoted as performance. Existing synthetic tests (`tests/test_strategies_v3_st06_10.py`) already cover the trading paths.

## Consequences / recommendations (owner decisions, nothing done)
1. These three stay **INSUFFICIENT_DATA**: that is the honest label, not a bug and not an edge signal. The development window cannot say anything about them, because BTC was in a bear regime for the whole part of it where the filter is defined.
2. A secondary spec/data mismatch: ST02 and ST09 say "at least 365 days of history at the test start", which a dataset starting at the test start can never satisfy (46 symbols were used). Not changed; it is only worth noting.
3. Going further needs more data, which is a decision, not an in-place change: older daily candles (2024-2025, ideally 2020+) would give the 200-day warm-up and bull phases. Changing the SMA length or dropping the filter would be a new test in the register (new pre-registration), never a silent change.
4. The lockbox (from 2026-07-08) must not be used to "see if they trade": its evaluation is single-use per strategy.
