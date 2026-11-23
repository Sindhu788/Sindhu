# R1 summary (master plan V4, development window 2019-01-01..2026-07-07; lockbox NOT opened)

Run 2026-11-09 06:32 UTC | code 6600a5384b4a62da637285ad5e4724abc139b854 | prereg f275173 | data 47d7150b0da72ecb

**No strategy is ROBUST.** ROBUST also needs the lockbox, which was not opened in this run, so ROBUST was impossible by design.

| Family | Name | Label | OOS return % | BTC B&H % | OOS max DD % | BTC max DD % | OOS Sharpe | OOS trades | Random pct (PF/ret) | MC ruin % | MC 95% DD % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1-DON | Donchian breakout 1d | **PROMISING BUT FRAGILE** | 5638.08 | 118.42 | -65.83 | -76.63 | 1.407 | 240 | 100.0/100.0 | 0.00 | 28.18 |
| R1-TSM | TSMOM 1d, vol-scaled | **PROMISING BUT FRAGILE** | 7129.92 | 118.42 | -64.14 | -76.63 | 1.533 | 1141 | 99.8/99.8 | 0.00 | 26.79 |
| R1-REG | BTC moving-average regime, alone (long BTC while on) | **TOO EARLY** | 274.53 | 118.42 | -43.51 | -76.63 | 0.787 | 17 | 91.7/83.8 | 0.00 | 33.62 |
| R1-DON-F | Donchian breakout 1d + BTC 200-day filter | **PROMISING BUT FRAGILE** | 2484.39 | 118.42 | -64.0 | -76.63 | 1.243 | 275 | 90.3/95.0 | 0.00 | 31.05 |
| R1-TSM-F | TSMOM 1d + BTC 200-day filter | **PROMISING BUT FRAGILE** | 5428.07 | 118.42 | -43.45 | -76.63 | 1.576 | 746 | 99.9/99.9 | 0.00 | 19.60 |
| R1-XSM-F | Cross-sectional momentum + BTC 200-day filter | **PROMISING BUT FRAGILE** | 1160.56 | 118.42 | -61.31 | -76.63 | 0.982 | 177 | 88.9/87.6 | 12.15 | 55.05 |
| R1-XSM | Cross-sectional momentum weekly (top-20 liquid, hold top 3-5) | **NO EDGE DEMONSTRATED** | 803.14 | 118.42 | -77.69 | -76.63 | 0.891 | 370 | 64.6/67.7 | 63.00 | 69.79 |
| R1-ENS | Trend ensemble (Donchian 55/20 + TSMOM 90 + Ichimoku 9/26/52, >= 2 of 3, vol-targeted) | **NO EDGE DEMONSTRATED** | 2087.17 | 118.42 | -76.83 | -76.63 | 1.138 | 479 | 78.8/81.3 | 0.00 | 29.31 |

Multiple testing: 131 tests in docs/TEST_REGISTER.json, 111 with a p-value; 21 pass Benjamini-Hochberg q = 0.05 over all of them.

Warm-up: BTC 200-day average warm from 2018-08-27 (data loaded from 2018-01-01, trading from 2019-01-01); regime first on 2019-04-02; share of evaluation days with the regime on: 57.8 %.

OOS = stitched walk-forward test years 2021..2026-07-07 (train = the 2 years before each test year, choice by train Sharpe).
Benchmarks: BTC buy-and-hold over the same OOS period with the same costs; 1,000 random-entry runs with the same trades per coin and holding times.
Limitations: universe = 20 coins chosen by their Nov-2026 rank (survivorship bias, optimistic for every long strategy); trade-level random entry ignores position size; Monte Carlo treats overlapping trades as sequential; Donchian and TSMOM daily were already tested in V2 on data that overlaps this window (counted again in the register).

## Hinglish

Seedhi baat: in 5 strategies me se koi bhi ROBUST nahi hai. Har strategy ko pehle register kiya gaya (rules + parameter grid), phir purane data (2019 se July 2026) par fees aur slippage ke saath test kiya gaya, aur BTC buy-and-hold aur 1,000 random-entry runs se compare kiya gaya. Aakhri 120 din ka lockbox khola hi nahi gaya, isliye ROBUST abhi mumkin nahi tha. Jo 'PROMISING BUT FRAGILE' hai woh sirf agla test (lockbox, phir 2 hafte shadow mode) deserve karta hai - paisa lagane ka signal nahi. Live engine me kuch bhi on ya promote nahi kiya gaya.

## Read this before the numbers

- The OOS returns (thousands of %) are inflated: the 20 coins were picked by their Nov-2026 rank, i.e. knowing they survived and grew
  (FET, SOL, ZEC, RNDR...). Treat them as relative to the benchmarks, never as an expected return. Drawdowns of -43 % to -78 % are real
  even in this optimistic universe.
- Closest to the bar: **R1-TSM-F (TSMOM + BTC 200-day filter)** fails only the lockbox check (OOS Sharpe 1.58 vs BTC 0.92 over
  the same period, max drawdown -43 % vs -77 %, beats random entry at the 99.9th percentile, chosen settings pass FDR). It is still
  PROMISING BUT FRAGILE, not ROBUST: it needs the single lockbox evaluation and then >= 2 weeks of shadow mode before any paper trade.
- R1-REG (BTC regime alone) made only 17 OOS trades -> TOO EARLY by the pre-registered rule.
- Run history: a first run was stopped after 9 tests because every random-entry p-value was None (tz bug in the window bounds); no
  result file was written or read. Fixed in 59655c9 without changing any rule or parameter; the full run above is the second run.
- The BTC 200-day average was warm from 2018-08-27 (PREREG estimated ~2018-07-19; the 2018-02-08 exchange-outage gap delays the strict
  200-candle window). Either way it was warm months before the first trade on 2019-01-01, unlike V3 ST02/06/09.

## R5: trades per day and fee share (walk-forward OOS 2021-01-01..2026-07-07)

Fee share = fees + slippage paid / gross P&L before costs (sum of |P&L + costs| over the OOS positions).

| Family | OOS trades | Trades/day | Avg hold (days) | Fee share of gross P&L % | Exposure % |
|---|---|---|---|---|---|
| R1-REG | 17 | 0.0084 | 56.2 | 3.1 | 54.1 |
| R1-DON-F | 275 | 0.1365 | 24.1 | 2.3 | 40.3 |
| R1-TSM-F | 746 | 0.3704 | 12.3 | 3.3 | 40.7 |
| R1-XSM-F | 177 | 0.0879 | 21.6 | 2.6 | 52.3 |
| R1-DON | 240 | 0.1192 | 34.1 | 1.4 | 51.3 |
| R1-ENS | 479 | 0.2378 | 21.9 | 2.8 | 52.3 |
| R1-TSM | 1141 | 0.5665 | 11.8 | 3.6 | 61.1 |
| R1-XSM | 370 | 0.1837 | 21.9 | 2.4 | 100.0 |

