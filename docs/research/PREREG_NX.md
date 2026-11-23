# PRE-REGISTRATION NX-1: daily trend candidates P1-P6 (written BEFORE any data run, 21 Nov 2026)

PAPER / research only. Committed to git with its SHA-256 in `docs/research/PREREG_NX.sha256` BEFORE `research/nx/run_nx.py` was ever executed (the runner refuses to run if this file's hash differs from the recorded one or the record is not yet committed).
Follows `docs/research/PROTOCOL_V2.md`. Changing anything here = a new pre-registration that names this one. P1 parameters come from a **secondary summary** of a published paper and are **UNVERIFIED** against the paper itself.

## Common setup (all variants)
- Data: Binance spot daily bars (UTC, closed) from the archive folders `D:\sindhu_p12_data\kl` (2019-01-01 .. 2026-10-31, 75 coins incl. delisted LUNA/FTT) and `D:\sindhu_p13_data\kl` (2017-08-17 .. 2019-12-31, 11 coins). Funding: `D:\sindhu_p12_data\fr` (18 coins). Never `market_candles_fresh`, never data after 2026-11-04.
- Timing: signal uses closes up to day t; fill at the **open of day t+1** (`research/p12/engine.simulate`). Cash earns 0. Long-only, no leverage (exposure <= 100 %; the published version allows up to 200 %: recorded **deviation**).
- Costs: 0.10 % fee + 0.05 % slippage per side (0.15 %/side, 0.30 % round trip); stress test 2x.
- Universe (point-in-time, no survivorship): each day, coins ranked by trailing 90-day mean quote volume (`research/p12/strategies.universe_mask`: top 20, >= 90 bars of history, BTC/ETH always eligible) **and** 90-day mean quote volume >= 20 million USD. A coin that is delisted drops out and stays in the history until then.
- Buffer: resize a held position only if |target - current| > 0.01 of portfolio weight (0.05 for single-asset BTC rules); opening/closing always trades.
- Windows: **main** 2020-01-01 .. 2026-10-31, reported walk-forward by calendar year (rules fixed, nothing fitted). **Lockbox** 2017-08-17 .. 2019-12-31 (11-coin universe), opened **once**, after the main result is written in the report. Forward data after the seal is the real out-of-sample (not used here).
- Benchmarks (computed here, no sourced numbers): BTC buy-and-hold; monthly DCA into BTC (equal USD on the first of each month); BTC/cash 50/50 rebalanced monthly (cash earns 0).

## P1 Donchian ensemble (daily, long-or-cash)
For each coin and each look-back L in {5, 10, 20, 30, 60, 90, 150, 250, 360}:
- **Enter** (at next open) when the close exceeds the highest close of the previous L days.
- **Hold** while close >= the midpoint of (highest close, lowest close) over the last L days (trailing stop at the midpoint); exit at next open when close falls below it.
- position_L in {0, 1}. Coin signal = mean over the 9 look-backs (0 .. 1).
Portfolio: coins with signal > 0 inside the universe; raw weight_i = signal_i / (number of open coins), up to 20 coins; scale = min(1, 0.25 / sigma_p) where sigma_p = annualised volatility of the raw-weighted portfolio estimated from the trailing 90 daily returns of its coins (current weights); final weight = raw x scale (sum <= 1).
Deviation record: published rules allow 200 % exposure; here capped at 100 %.

## P2 P1 + ONE trend filter
Filter chosen: **BTC close > its 200-day simple moving average** (market-wide on/off). If false, all P1 weights are 0 (cash) at the next open. Justification: a single market-level variable with one conventional parameter; per-coin time-series momentum is already inside the Donchian signals, so adding it would double-count. Time-series momentum is NOT tested as a second filter.

## P3 Volatility-targeted BTC exposure
Weight in BTC = min(1, 0.25 / sigma_BTC) with sigma_BTC = annualised volatility of BTC daily returns over the trailing 90 days; always invested (no trend rule); decided on Sunday close, traded at Monday open; buffer 0.05.

## P4 Long-only 3-week cross-sectional momentum (labelled WEAK: published evidence is thin, mostly long-short and pre-2022)
Each Sunday: rank universe coins by 21-day return; hold the top 5 equal-weight (20 % each), only coins with positive 21-day return (otherwise that slot is cash); trade at Monday open.

## P5 P1 + crypto-context filter (funding)
For coins that have a funding series: **block new entries** (not exits) while the trailing 7-day mean funding is above 0.06 % per day (about 2x the usual 0.03 % per day; crowded-long signal). One parameter, not tuned. Coins without a funding series (57 of 75) are unaffected: the filter only covers the 18 funding coins. BTC dominance is NOT tested (no clean free history here).

## P6 P1 + regime filter (market breadth)
All P1 weights are 0 unless **at least 50 % of the eligible universe closes above its own 100-day SMA**. One parameter, not tuned.

## Trial counter (before the first run)
Baseline 72 (`docs/research/TRIAL_COUNTER.json`) + 9 P1 look-back members (reported alone in an appendix) + P1, P2, P3, P4, P5, P6 = **+15 -> N = 87** for every DSR in this study. (P1, P2, P5, P6 and S-A-vt are one correlated trend bet and are reported as one.)

## Tests (all after costs; exact order)
1. Main window result per variant: total return, CAGR, Sharpe, max drawdown, turnover, cost drag, trades/rebalances, gross edge per round trip (before fees), per calendar year; vs the three benchmarks; 2x-cost stress.
2. 1,000 random-timing comparisons: the variant's daily exposure series is circularly shifted by a random offset (>= 60 days) against the same assets' returns (keeps exposure level and turnover, destroys timing); report the percentile of the real Sharpe and total return.
3. DSR with N = 87 (variance of the Sharpe estimator under the null, as amendment A1 of the earlier studies: V = 1/(T-1)); PSR vs 0.
4. PBO by CSCV (16 partitions) over the matrix of the 15 counted return series.
5. CPCV (10 groups, 2 test groups, purge = longest look-back of the variant capped at 60 days, embargo 5 days): share of paths net positive, median and 5th percentile Sharpe.
6. Lockbox 2017-08-17 .. 2019-12-31, once: sign and size of net return, Sharpe, drawdown.

## Pass criteria (per variant, ALL must hold; otherwise "no edge at retail costs")
1) net return > 0 after costs and Sharpe > BTC buy-and-hold Sharpe on the main window; 2) DSR >= 0.95 with N = 87; 3) PBO < 0.5; 4) >= 60 % of CPCV paths net positive; 5) >= 30 round-trip trades; 6) max drawdown no worse than BTC buy-and-hold; 7) gross edge per round trip >= 0.60 %; 8) real Sharpe above the 95th percentile of the random-timing runs; 9) net return > 0 also at 2x costs; 10) lockbox net return > 0. A pass is only a CANDIDATE: a 90-day paper forward test and the owner's decision come before any MAIN eligibility. Nothing here changes MAIN, the tracker, or any official verdict.
