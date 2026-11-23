# R1 btc_regime: result (development window; lockbox NOT opened)

Run 2026-11-09 06:32 | code 6600a5384b4a62da637285ad5e4724abc139b854 | config 0eab54ab66978484+e249f9657b6bb494+37df6ce8c5ec25b2+94645c88dced7fbf | data 47d7150b0da72ecb | prereg f275173

## R1-REG - BTC moving-average regime, alone (long BTC while on)

**Label (R3): TOO EARLY**

Register ids: v4:R1-REG:0, v4:R1-REG:1, v4:R1-REG:2, v4:R1-REG:3. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 274.53 % | 118.42 % |
| Sharpe | 0.79 | 0.53 |
| Max drawdown | -43.51 % | -76.63 % |
| Exposure | 54.1 % | 100.0 % |

- OOS trades 17 (coins 1), profit factor 2.29, win rate 35.3 %, trades/day 0.008, avg hold 56.2 d, costs share of gross P&L 3.1 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 91.7, percentile return 83.8
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 33.62 %
- In-sample (train) Sharpe mean 1.33; overfit flag False

| Check | Pass |
|---|---|
| OOS net return > 0 | yes |
| walk-forward not overfit | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | yes |
| beats random entry (> 95th pct for PF and return) | no |
| FDR pass (every chosen setting) | no |
| >= 100 OOS trades | no |
| lockbox passed | no |

| Test year | Chosen | Train Sharpe | Test return % | Test Sharpe |
|---|---|---|---|---|
| 2021 | `{"n": 150, "band": 0.02}` | 1.945 | 43.64 | 0.874 |
| 2022 | `{"n": 150, "band": 0.02}` | 1.525 | 0.0 | 0.0 |
| 2023 | `{"n": 150, "band": 0.02}` | 0.618 | 86.41 | 1.714 |
| 2024 | `{"n": 200, "band": 0.02}` | 1.292 | 68.14 | 1.328 |
| 2025 | `{"n": 150, "band": 0.0}` | 1.707 | -10.62 | -0.242 |
| 2026 | `{"n": 150, "band": 0.0}` | 0.908 | -6.93 | -1.518 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:R1-REG:0 | `{"n": 150, "band": 0.0}` | 2203.67 | 1.158 | -45.04 | 31 | 2.77 | 0.0509 | no |
| v4:R1-REG:1 | `{"n": 150, "band": 0.02}` | 2371.5 | 1.176 | -43.51 | 14 | 3.78 | 0.0789 | no |
| v4:R1-REG:2 | `{"n": 200, "band": 0.0}` | 867.69 | 0.896 | -64.37 | 30 | 2.80 | 0.2637 | no |
| v4:R1-REG:3 | `{"n": 200, "band": 0.02}` | 1286.9 | 1.001 | -53.76 | 15 | 5.03 | 0.2118 | no |

Notes: BTC 200-day average warm from 2018-08-27 (data loaded from 2018-01-01, trading from 2019-01-01); regime first on 2019-04-02; share of evaluation days with the regime on: 57.8 %.

Hinglish: R1-REG ka nateeja **TOO EARLY** - abhi data/trades kam hain. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

## R1-DON-F - Donchian breakout 1d + BTC 200-day filter

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:R1-DON-F:0, v4:R1-DON-F:1, v4:R1-DON-F:2, v4:R1-DON-F:3, v4:R1-DON-F:4, v4:R1-DON-F:5. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 2484.39 % | 118.42 % |
| Sharpe | 1.24 | 0.53 |
| Max drawdown | -64.00 % | -76.63 % |
| Exposure | 40.3 % | 100.0 % |

- OOS trades 275 (coins 20), profit factor 1.33, win rate 32.4 %, trades/day 0.137, avg hold 24.1 d, costs share of gross P&L 2.3 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 90.3, percentile return 95.0
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 31.05 %
- In-sample (train) Sharpe mean 1.50; overfit flag False

| Check | Pass |
|---|---|
| OOS net return > 0 | yes |
| walk-forward not overfit | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | yes |
| beats random entry (> 95th pct for PF and return) | no |
| FDR pass (every chosen setting) | no |
| >= 100 OOS trades | yes |
| lockbox passed | no |

| Test year | Chosen | Train Sharpe | Test return % | Test Sharpe |
|---|---|---|---|---|
| 2021 | `{"n": 55, "m": 20}` | 1.326 | 1046.19 | 2.571 |
| 2022 | `{"n": 20, "m": 20}` | 2.261 | -0.5 | -1.0 |
| 2023 | `{"n": 20, "m": 10}` | 1.893 | 79.84 | 1.475 |
| 2024 | `{"n": 20, "m": 20}` | 1.152 | 14.11 | 0.513 |
| 2025 | `{"n": 100, "m": 20}` | 1.383 | 10.98 | 0.467 |
| 2026 | `{"n": 100, "m": 10}` | 1.011 | -0.5 | -1.393 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:R1-DON-F:0 | `{"n": 20, "m": 10}` | 2915.84 | 1.215 | -48.37 | 448 | 1.71 | 0.0020 | yes |
| v4:R1-DON-F:1 | `{"n": 20, "m": 20}` | 7655.76 | 1.261 | -60.81 | 377 | 1.80 | 0.0020 | yes |
| v4:R1-DON-F:2 | `{"n": 55, "m": 10}` | 3361.72 | 1.267 | -51.5 | 315 | 2.19 | 0.0020 | yes |
| v4:R1-DON-F:3 | `{"n": 55, "m": 20}` | 9921.26 | 1.314 | -59.94 | 280 | 2.14 | 0.0050 | yes |
| v4:R1-DON-F:4 | `{"n": 100, "m": 10}` | 1493.06 | 1.132 | -54.97 | 234 | 2.29 | 0.0080 | yes |
| v4:R1-DON-F:5 | `{"n": 100, "m": 20}` | 5702.88 | 1.243 | -67.4 | 204 | 2.62 | 0.0140 | no |

Notes: BTC 200-day average warm from 2018-08-27 (data loaded from 2018-01-01, trading from 2019-01-01); regime first on 2019-04-02; share of evaluation days with the regime on: 57.8 %.

Hinglish: R1-DON-F ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

## R1-TSM-F - TSMOM 1d + BTC 200-day filter

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:R1-TSM-F:0, v4:R1-TSM-F:1, v4:R1-TSM-F:2, v4:R1-TSM-F:3, v4:R1-TSM-F:4, v4:R1-TSM-F:5. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 5428.07 % | 118.42 % |
| Sharpe | 1.58 | 0.53 |
| Max drawdown | -43.45 % | -76.63 % |
| Exposure | 40.7 % | 100.0 % |

- OOS trades 746 (coins 20), profit factor 2.07, win rate 33.1 %, trades/day 0.370, avg hold 12.3 d, costs share of gross P&L 3.3 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 99.9, percentile return 99.9
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 19.60 %
- In-sample (train) Sharpe mean 1.69; overfit flag False

| Check | Pass |
|---|---|
| OOS net return > 0 | yes |
| walk-forward not overfit | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | yes |
| beats random entry (> 95th pct for PF and return) | yes |
| FDR pass (every chosen setting) | yes |
| >= 100 OOS trades | yes |
| lockbox passed | no |

| Test year | Chosen | Train Sharpe | Test return % | Test Sharpe |
|---|---|---|---|---|
| 2021 | `{"lookback": 30, "target_vol": 1.0}` | 1.416 | 859.98 | 2.708 |
| 2022 | `{"lookback": 30, "target_vol": 1.0}` | 2.34 | 0.0 | 0.0 |
| 2023 | `{"lookback": 30, "target_vol": 1.0}` | 1.906 | 160.56 | 2.119 |
| 2024 | `{"lookback": 30, "target_vol": 0.5}` | 1.536 | 88.16 | 1.494 |
| 2025 | `{"lookback": 30, "target_vol": 0.5}` | 1.814 | 17.45 | 0.62 |
| 2026 | `{"lookback": 30, "target_vol": 0.5}` | 1.118 | 0.0 | 0.0 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:R1-TSM-F:0 | `{"lookback": 30, "target_vol": 0.5}` | 9848.15 | 1.45 | -38.28 | 1026 | 2.10 | 0.0020 | yes |
| v4:R1-TSM-F:1 | `{"lookback": 30, "target_vol": 1.0}` | 18525.84 | 1.524 | -43.45 | 838 | 2.04 | 0.0050 | yes |
| v4:R1-TSM-F:2 | `{"lookback": 60, "target_vol": 0.5}` | 4528.05 | 1.207 | -47.62 | 784 | 2.10 | 0.0120 | no |
| v4:R1-TSM-F:3 | `{"lookback": 60, "target_vol": 1.0}` | 5368.87 | 1.184 | -51.57 | 651 | 2.11 | 0.0230 | no |
| v4:R1-TSM-F:4 | `{"lookback": 90, "target_vol": 0.5}` | 3877.77 | 1.187 | -57.52 | 631 | 2.13 | 0.0060 | yes |
| v4:R1-TSM-F:5 | `{"lookback": 90, "target_vol": 1.0}` | 7517.11 | 1.213 | -55.35 | 510 | 1.97 | 0.0070 | yes |

Notes: BTC 200-day average warm from 2018-08-27 (data loaded from 2018-01-01, trading from 2019-01-01); regime first on 2019-04-02; share of evaluation days with the regime on: 57.8 %.

Hinglish: R1-TSM-F ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

## R1-XSM-F - Cross-sectional momentum + BTC 200-day filter

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:R1-XSM-F:0, v4:R1-XSM-F:1, v4:R1-XSM-F:2, v4:R1-XSM-F:3, v4:R1-XSM-F:4, v4:R1-XSM-F:5. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 1160.56 % | 118.42 % |
| Sharpe | 0.98 | 0.53 |
| Max drawdown | -61.31 % | -76.63 % |
| Exposure | 52.3 % | 100.0 % |

- OOS trades 177 (coins 20), profit factor 1.56, win rate 41.8 %, trades/day 0.088, avg hold 21.6 d, costs share of gross P&L 2.6 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 88.9, percentile return 87.6
- Monte Carlo (10000 reshuffles): risk of ruin 12.15 %, 95 % worst drawdown 55.05 %
- In-sample (train) Sharpe mean 1.56; overfit flag False

| Check | Pass |
|---|---|
| OOS net return > 0 | yes |
| walk-forward not overfit | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | yes |
| beats random entry (> 95th pct for PF and return) | no |
| FDR pass (every chosen setting) | no |
| >= 100 OOS trades | yes |
| lockbox passed | no |

| Test year | Chosen | Train Sharpe | Test return % | Test Sharpe |
|---|---|---|---|---|
| 2021 | `{"lookback": 28, "hold": 3}` | 1.659 | 155.97 | 1.393 |
| 2022 | `{"lookback": 28, "hold": 5}` | 2.212 | -0.5 | -1.0 |
| 2023 | `{"lookback": 84, "hold": 5}` | 1.558 | 177.99 | 1.715 |
| 2024 | `{"lookback": 84, "hold": 3}` | 1.392 | 121.56 | 1.317 |
| 2025 | `{"lookback": 84, "hold": 3}` | 1.648 | -19.24 | 0.007 |
| 2026 | `{"lookback": 28, "hold": 3}` | 0.921 | -0.5 | -1.393 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:R1-XSM-F:0 | `{"lookback": 28, "hold": 3}` | 8908.59 | 1.183 | -62.43 | 285 | 1.44 | 0.0290 | no |
| v4:R1-XSM-F:1 | `{"lookback": 28, "hold": 5}` | 7082.96 | 1.204 | -63.76 | 407 | 1.35 | 0.0120 | no |
| v4:R1-XSM-F:2 | `{"lookback": 56, "hold": 3}` | 7876.7 | 1.149 | -61.44 | 219 | 1.50 | 0.1009 | no |
| v4:R1-XSM-F:3 | `{"lookback": 56, "hold": 5}` | 12211.12 | 1.248 | -58.38 | 306 | 1.49 | 0.0230 | no |
| v4:R1-XSM-F:4 | `{"lookback": 84, "hold": 3}` | 7851.09 | 1.129 | -59.01 | 200 | 1.60 | 0.1638 | no |
| v4:R1-XSM-F:5 | `{"lookback": 84, "hold": 5}` | 12132.07 | 1.222 | -60.93 | 264 | 1.59 | 0.0400 | no |

Notes: BTC 200-day average warm from 2018-08-27 (data loaded from 2018-01-01, trading from 2019-01-01); regime first on 2019-04-02; share of evaluation days with the regime on: 57.8 %.

Hinglish: R1-XSM-F ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

Nothing here is promoted or enabled. Paper trading only; shadow mode (>= 2 weeks signals only) would come before any paper trade.
