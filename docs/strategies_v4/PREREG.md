# R1 pre-registration (master plan V4, section 8)

Written 2026-11-09 UTC, **before any backtest of these rules was run** (only the data loader was checked: date range and lockbox cut).
Committed to git before the first run; the commit hash is recorded in every result file (`prereg_commit`) and in each
test-register row (`source`). After this commit nothing below may change; a changed rule is a NEW test with a new id.
Code mirror: `research/r1/prereg.py` (grids, protocol), `research/r1/strategies.py` (rules), `research/r1/engine.py` (simulator).

## Data, windows, lockbox
- Native Binance spot daily candles, `D:/sindhu_data/daily`, universe = the 20 coins in `universe_v2.json` (frozen V2 rule; survivorship
  bias: chosen by the Nov-2026 rank). Partial candles dropped.
- Warm-up: data loaded from **2018-01-01**; no trade before **2019-01-01**. Reason (V3-ST0 lesson): the V3 runs started on 2025-11-01, so the
  200-day average was not warm until 2026-05-19 and ST02/06/09 made 0 trades. Here the BTC 200-day average is warm from ~2018-07-19,
  months before the first trade. Until an average is warm the filter is OFF (never trades on an unwarmed filter).
- Evaluation (development) window: 2019-01-01 .. 2026-07-07.
- **Lockbox = 2026-07-08 .. 2026-11-04 (last 120 days), NOT OPENED.** The loader filters `open_time < 2026-07-08` inside the parquet
  reader and calls `lockbox_v3.check_window`. Because R3 ROBUST needs a passed lockbox, **ROBUST is impossible in this run**.
- Honesty note: V2 (BENCHMARK_PREREGISTRATION_V2) already looked at Donchian/TSMOM-type daily rules on data up to 2026-10-31, which
  overlaps this lockbox. The lockbox is therefore not perfectly clean for those two families.

## Execution and costs (R2)
- Closed candles only: decision at the close of day t, fill at the **open of day t+1**.
- Per side: fee 0.10 % + slippage by the trailing 30-day median daily quote volume known at close t: >= 100 M USDT 0.05 %,
  20-100 M 0.10 %, < 20 M (or unknown) 0.20 %.
- Long-only spot, no leverage: sells first, buys capped by cash; a new buy below 1 % of equity is skipped. A coin whose series ends is
  sold at its last close. Everything open at the end is sold at the final close.
- A coin can be traded only after 90 days of candles.

## Strategies and grids (43 tests, ids `v4:<family>:<k>`, k = grid index in this order)
Per-coin strategies use 10 slots: position = 1/10 of equity (x vol scalar where stated). Vol scalar = min(1, target_vol / annualised
30-day realised vol), set at entry, units held (no resizing) until exit.
1. **R1-DON Donchian breakout 1d** (new version of the V2 rule): enter when close > max(high of previous N days); exit when close <
   min(low of previous M days). Grid N in {20, 55, 100} x M in {10, 20} (6). Size 1/10.
2. **R1-TSM TSMOM 1d, vol-scaled**: long while close/close(L days ago) - 1 > 0, evaluated daily. Grid L in {30, 60, 90} x target_vol in
   {0.5, 1.0} (6).
3. **R1-REG BTC moving-average regime, alone**: 100 % BTC while on; on after close > SMA_n x (1+b), off after close < SMA_n x (1-b).
   Grid n in {150, 200} x b in {0, 0.02} (4).
   **As filter (R1-DON-F, R1-TSM-F, R1-XSM-F)**: BTC SMA200, b = 0; positions may only be held while the regime is on (off -> exit,
   no entries). Applied to every grid point of DON, TSM, XSM (6 + 6 + 6 = 18).
4. **R1-XSM cross-sectional momentum weekly**: on the Sunday close rank coins (top-20 by 30-day median quote volume, >= L+30 days of
   history) by L-day return, hold the top H at 1/H each, rebalance at the Monday open. Grid L in {28, 56, 84} x H in {3, 5} (6).
5. **R1-ENS trend ensemble**: votes = Donchian(55/20) state + TSMOM(90) > 0 + close above the Ichimoku(9/26/52) cloud (cloud shifted 26);
   long while votes >= 2; vol-targeted size. Grid target_vol in {0.5, 0.75, 1.0} (3).

## Evaluation
- Walk-forward: train = 2 calendar years, test = next year (2021, 2022, 2023, 2024, 2025, 2026-01-01..07-07), step 1 year. Choice =
  highest train Sharpe (daily, sqrt 365), ties -> lower k. OOS = stitched test years; when the choice changes, 0.5 % of equity is charged.
  Overfit flag: OOS Sharpe < 0 while mean train Sharpe >= 1, or OOS Sharpe < 0.5 x mean train Sharpe (when > 0).
- Benchmarks (both required, V3-VAL gate): BTC buy-and-hold over the same OOS period with the same costs; 1,000 random-entry runs
  (seed 7, `benchmarks_v3.random_entry_benchmark`) with the same trades per coin and holding times (same exposure in time).
- p-value per test: one-sided random-entry p on the total net return over 2019-01-01..2026-07-07, (#runs >= strategy + 1)/1001.
  FDR: Benjamini-Hochberg q = 0.05 over every test in docs/TEST_REGISTER.json with a p-value.
- Monte Carlo (D3): 10,000 reshuffles (seed 20261108) of the OOS trade contributions; risk of ruin (drawdown >= 50 %) and 95 % worst drawdown.
- Reproducibility (D4): config hash + data version (manifest sha256s) + code commit in every result file.

## Labels (R3), fixed now
- TOO EARLY: < 30 OOS trades, or evidence (benchmarks / register entry) missing.
- NO EDGE DEMONSTRATED: OOS net return <= 0, or beats neither BTC buy-and-hold nor random entry.
- ROBUST: ALL of OOS return > 0; not overfit; beats BTC buy-and-hold (higher OOS return AND smaller max drawdown); beats random entry
  (> 95th percentile for PF and return); every chosen setting passes FDR; >= 100 OOS trades; lockbox passed.
- PROMISING BUT FRAGILE: otherwise (positive, beats at least one benchmark, fails at least one ROBUST check).
Nothing is promoted or enabled. Any survivor would still need the single lockbox evaluation, then >= 2 weeks shadow mode.
