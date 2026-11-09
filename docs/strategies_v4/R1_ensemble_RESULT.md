# R1 ensemble: result (development window; lockbox NOT opened)

Run 2026-11-09 06:32 | code 6600a5384b4a62da637285ad5e4724abc139b854 | config efcf5d84f2b55613 | data 47d7150b0da72ecb | prereg f275173

## R1-ENS - Trend ensemble (Donchian 55/20 + TSMOM 90 + Ichimoku 9/26/52, >= 2 of 3, vol-targeted)

**Label (R3): NO EDGE DEMONSTRATED**

Register ids: v4:R1-ENS:0, v4:R1-ENS:1, v4:R1-ENS:2. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 2087.17 % | 118.42 % |
| Sharpe | 1.14 | 0.53 |
| Max drawdown | -76.83 % | -76.63 % |
| Exposure | 52.3 % | 100.0 % |

- OOS trades 479 (coins 20), profit factor 1.51, win rate 24.0 %, trades/day 0.238, avg hold 21.9 d, costs share of gross P&L 2.8 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 78.8, percentile return 81.3
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 29.31 %
- In-sample (train) Sharpe mean 1.35; overfit flag False

| Check | Pass |
|---|---|
| OOS net return > 0 | yes |
| walk-forward not overfit | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | no |
| beats random entry (> 95th pct for PF and return) | no |
| FDR pass (every chosen setting) | no |
| >= 100 OOS trades | yes |
| lockbox passed | no |

| Test year | Chosen | Train Sharpe | Test return % | Test Sharpe |
|---|---|---|---|---|
| 2021 | `{"target_vol": 1.0}` | 1.555 | 1223.54 | 2.544 |
| 2022 | `{"target_vol": 1.0}` | 2.102 | -57.15 | -2.278 |
| 2023 | `{"target_vol": 0.5}` | 1.454 | 113.56 | 1.946 |
| 2024 | `{"target_vol": 0.5}` | 0.552 | 57.75 | 1.143 |
| 2025 | `{"target_vol": 0.5}` | 1.515 | 17.12 | 0.583 |
| 2026 | `{"target_vol": 0.75}` | 0.924 | -2.27 | -0.035 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:R1-ENS:0 | `{"target_vol": 0.5}` | 6173.2 | 1.232 | -70.23 | 621 | 2.04 | 0.0220 | no |
| v4:R1-ENS:1 | `{"target_vol": 0.75}` | 8982.56 | 1.23 | -74.57 | 563 | 1.94 | 0.0280 | no |
| v4:R1-ENS:2 | `{"target_vol": 1.0}` | 9528.1 | 1.227 | -75.32 | 527 | 1.88 | 0.0300 | no |

Notes: BTC 200-day average warm from 2018-08-27 (data loaded from 2018-01-01, trading from 2019-01-01); regime first on 2019-04-02; share of evaluation days with the regime on: 57.8 %.

Hinglish: R1-ENS ka nateeja **NO EDGE DEMONSTRATED** - benchmark se behtar saabit nahi hua. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

Nothing here is promoted or enabled. Paper trading only; shadow mode (>= 2 weeks signals only) would come before any paper trade.
