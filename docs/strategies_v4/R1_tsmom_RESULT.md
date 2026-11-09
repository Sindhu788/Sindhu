# R1 tsmom: result (development window; lockbox NOT opened)

Run 2026-11-09 06:32 | code 6600a5384b4a62da637285ad5e4724abc139b854 | config b73bf76a4848a0bc | data 47d7150b0da72ecb | prereg f275173

## R1-TSM - TSMOM 1d, vol-scaled

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:R1-TSM:0, v4:R1-TSM:1, v4:R1-TSM:2, v4:R1-TSM:3, v4:R1-TSM:4, v4:R1-TSM:5. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 7129.92 % | 118.42 % |
| Sharpe | 1.53 | 0.53 |
| Max drawdown | -64.14 % | -76.63 % |
| Exposure | 61.1 % | 100.0 % |

- OOS trades 1141 (coins 20), profit factor 1.76, win rate 31.6 %, trades/day 0.567, avg hold 11.8 d, costs share of gross P&L 3.6 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 99.8, percentile return 99.8
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 26.79 %
- In-sample (train) Sharpe mean 1.79; overfit flag False

| Check | Pass |
|---|---|
| OOS net return > 0 | yes |
| walk-forward not overfit | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | yes |
| beats random entry (> 95th pct for PF and return) | yes |
| FDR pass (every chosen setting) | no |
| >= 100 OOS trades | yes |
| lockbox passed | no |

| Test year | Chosen | Train Sharpe | Test return % | Test Sharpe |
|---|---|---|---|---|
| 2021 | `{"lookback": 30, "target_vol": 1.0}` | 1.937 | 1903.41 | 3.329 |
| 2022 | `{"lookback": 30, "target_vol": 1.0}` | 2.856 | -53.31 | -1.445 |
| 2023 | `{"lookback": 30, "target_vol": 1.0}` | 1.753 | 234.8 | 2.541 |
| 2024 | `{"lookback": 30, "target_vol": 0.5}` | 0.908 | 108.03 | 1.631 |
| 2025 | `{"lookback": 30, "target_vol": 0.5}` | 2.049 | 19.4 | 0.614 |
| 2026 | `{"lookback": 60, "target_vol": 1.0}` | 1.243 | -7.05 | -0.198 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:R1-TSM:0 | `{"lookback": 30, "target_vol": 0.5}` | 16875.29 | 1.484 | -49.94 | 1606 | 1.50 | 0.0010 | yes |
| v4:R1-TSM:1 | `{"lookback": 30, "target_vol": 1.0}` | 37008.74 | 1.554 | -64.14 | 1336 | 1.42 | 0.0010 | yes |
| v4:R1-TSM:2 | `{"lookback": 60, "target_vol": 0.5}` | 5272.78 | 1.175 | -60.34 | 1080 | 1.82 | 0.0110 | no |
| v4:R1-TSM:3 | `{"lookback": 60, "target_vol": 1.0}` | 5585.24 | 1.12 | -70.51 | 895 | 1.82 | 0.0160 | no |
| v4:R1-TSM:4 | `{"lookback": 90, "target_vol": 0.5}` | 1828.89 | 0.955 | -78.96 | 866 | 1.77 | 0.0639 | no |
| v4:R1-TSM:5 | `{"lookback": 90, "target_vol": 1.0}` | 2994.58 | 0.991 | -81.99 | 698 | 1.68 | 0.0519 | no |

Notes: BTC 200-day average warm from 2018-08-27 (data loaded from 2018-01-01, trading from 2019-01-01); regime first on 2019-04-02; share of evaluation days with the regime on: 57.8 %.

Hinglish: R1-TSM ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

Nothing here is promoted or enabled. Paper trading only; shadow mode (>= 2 weeks signals only) would come before any paper trade.
