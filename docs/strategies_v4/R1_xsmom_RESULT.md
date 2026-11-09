# R1 xsmom: result (development window; lockbox NOT opened)

Run 2026-11-09 06:32 | code 6600a5384b4a62da637285ad5e4724abc139b854 | config 970ad34643a06435 | data 47d7150b0da72ecb | prereg f275173

## R1-XSM - Cross-sectional momentum weekly (top-20 liquid, hold top 3-5)

**Label (R3): NO EDGE DEMONSTRATED**

Register ids: v4:R1-XSM:0, v4:R1-XSM:1, v4:R1-XSM:2, v4:R1-XSM:3, v4:R1-XSM:4, v4:R1-XSM:5. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 803.14 % | 118.42 % |
| Sharpe | 0.89 | 0.53 |
| Max drawdown | -77.69 % | -76.63 % |
| Exposure | 100.0 % | 100.0 % |

- OOS trades 370 (coins 20), profit factor 1.20, win rate 44.1 %, trades/day 0.184, avg hold 21.9 d, costs share of gross P&L 2.4 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 64.6, percentile return 67.7
- Monte Carlo (10000 reshuffles): risk of ruin 63.00 %, 95 % worst drawdown 69.79 %
- In-sample (train) Sharpe mean 1.57; overfit flag False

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
| 2021 | `{"lookback": 28, "hold": 3}` | 1.991 | 475.18 | 1.99 |
| 2022 | `{"lookback": 28, "hold": 5}` | 2.389 | -70.85 | -0.995 |
| 2023 | `{"lookback": 84, "hold": 5}` | 1.211 | 378.29 | 2.365 |
| 2024 | `{"lookback": 28, "hold": 5}` | 0.729 | 57.04 | 0.971 |
| 2025 | `{"lookback": 84, "hold": 3}` | 2.07 | -9.2 | 0.25 |
| 2026 | `{"lookback": 56, "hold": 3}` | 1.049 | -21.02 | -0.279 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:R1-XSM:0 | `{"lookback": 28, "hold": 3}` | 22782.07 | 1.242 | -81.93 | 433 | 1.15 | 0.0350 | no |
| v4:R1-XSM:1 | `{"lookback": 28, "hold": 5}` | 15873.43 | 1.226 | -78.4 | 616 | 1.16 | 0.0649 | no |
| v4:R1-XSM:2 | `{"lookback": 56, "hold": 3}` | 10803.67 | 1.135 | -90.02 | 312 | 1.24 | 0.2208 | no |
| v4:R1-XSM:3 | `{"lookback": 56, "hold": 5}` | 16148.79 | 1.2 | -88.79 | 424 | 1.23 | 0.0789 | no |
| v4:R1-XSM:4 | `{"lookback": 84, "hold": 3}` | 18806.72 | 1.201 | -84.94 | 275 | 1.41 | 0.3027 | no |
| v4:R1-XSM:5 | `{"lookback": 84, "hold": 5}` | 27242.83 | 1.266 | -81.87 | 333 | 1.35 | 0.1399 | no |

Notes: BTC 200-day average warm from 2018-08-27 (data loaded from 2018-01-01, trading from 2019-01-01); regime first on 2019-04-02; share of evaluation days with the regime on: 57.8 %.

Hinglish: R1-XSM ka nateeja **NO EDGE DEMONSTRATED** - benchmark se behtar saabit nahi hua. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

Nothing here is promoted or enabled. Paper trading only; shadow mode (>= 2 weeks signals only) would come before any paper trade.
