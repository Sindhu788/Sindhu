# PHASE 1 REPORT: full local backtest of the strategy library

Branch `grand/phase1`. PAPER ONLY. Nothing is promoted to MAIN_WALLET: PASS would only mean "candidate", and there is no PASS.

## What was run (VERIFIED from the result files)
- 42 library strategies (the Prompt 4 validation protocol set), frozen BEFORE any result: config hash + data version `443112b191d05d52` in `docs/backtests/frozen/g1_<id>_<hash>.json`.
- Data: 1-minute Binance spot candles, UTC, 2025-11-01 .. 2026-11-04, own copy of the data (the parallel data job's folder was only read).
- Design = entries 2025-11-01 .. 2026-07-31. Lockbox = 2026-08-01 .. 2026-11-04, opened ONCE per strategy and config (`docs/backtests/LOCKBOX_REGISTER.json`).
- Costs: the engine cost model (0.10 % commission + spread + slippage per side, at least 0.14 % per side), which is at least as strict as the required 0.1 % fee + 0.05 % slippage per side. Next-candle entry, closed candles only.
- Verdict rule: fewer than 50 lockbox trades = INCONCLUSIVE; PASS needs PF >= 1.2, expectancy > 0 and a better result than 90 % of random entries (same coin, side, holding time, 1000 runs).

## PARTIAL (important)
The run had a hard cap of 90 minutes of compute (rule R6). Coins are processed most liquid first, so each strategy finished **25 to 49 of the 49 coins that have data** (1,144 of 2,100 strategy-coin jobs; 42 jobs were "no data" coins). All verdicts are therefore marked PARTIAL. More coins would add trades but is very unlikely to turn 38 FAILs (median lockbox PF 0.71) into PASSes.

## Results
**PASS 0 | FAIL 38 | INCONCLUSIVE 4 | NOT TESTABLE/NOT RUN: see docs/BACKTEST_ALL_RESULTS.md ("What was NOT run").**

- Best by lockbox PF (50+ trades): ST23 Ichimoku 1d Indicator-Exit 1.17 (97 trades, FAIL: below 1.2), ST40 0.99, ST28 0.98, ST20 0.94, ST42 0.89.
- Worst: ST27 0.28, ST21 0.50, ST43 0.50, ST16 0.53, ST33 0.53.
- Only 1 of the 38 sized strategies had lockbox PF of 1.0 or more after costs; the median was 0.71.
- INCONCLUSIVE (under 50 lockbox trades): 4 strategies (the Ichimoku trailing-SL variants and SAR+SMC). Their high PF comes from 18 to 44 trades and says nothing.

## What we learned
- BTC regime: the design period was a bear market (BTC -42.9 %, only 0.7 % of days above its 200-day average) and the lockbox period was up (+28.1 %, 81 % of days above). Even in the lockbox up-period, none of the strategies passed, so "BTC below 200-day average" does NOT by itself explain the empty or weak results. Per strategy, 21 of 39 did better with BTC above its average than below, almost a coin flip.
- The library strategies have no BTC filter, so none of them is empty because of a regime gate. (ST-PB4H / ST-BR4H had empty design results because of their own BTC >= 200-day gate.)
- Costs matter a lot: the high-frequency variants (5m / 15m) are the worst, which fits a 0.28 % round-trip cost eating small edges.

## Overfitting warning
Same one year of data was used for design and lockbox, 42 strategies were tested at once (some pass by luck when many are tried), and several had already been looked at on the older development window. A PASS would have been a candidate only, never proof. With zero PASS the warning is moot, but a future fresh-data lockbox (after more months of data) is the proper test.

## Where to look
- Table, top/bottom 5, learned lines: `docs/BACKTEST_ALL_RESULTS.md`, `docs/backtests/results/g1_summary.json`.
- DB: additive table `backtest_runs` (imported idempotently on the first Results request; rollback = `DROP TABLE backtest_runs`).
- Results page (owner only): ST names, status, reason, verdict, lockbox date, config hash, PARTIAL coverage, candidate badge (none), Best/Worst 5, "Humne kya seekha".
- Tests: `tests/test_g1_backtest.py` (5), `tests/test_g1_home_nodata.py` (3).
