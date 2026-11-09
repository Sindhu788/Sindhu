# R1 donchian: result (development window; lockbox NOT opened)

Run 2026-11-09 06:32 | code 6600a5384b4a62da637285ad5e4724abc139b854 | config b212962a48dc6599 | data 47d7150b0da72ecb | prereg f275173

## R1-DON - Donchian breakout 1d

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:R1-DON:0, v4:R1-DON:1, v4:R1-DON:2, v4:R1-DON:3, v4:R1-DON:4, v4:R1-DON:5. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 5638.08 % | 118.42 % |
| Sharpe | 1.41 | 0.53 |
| Max drawdown | -65.83 % | -76.63 % |
| Exposure | 51.3 % | 100.0 % |

- OOS trades 240 (coins 20), profit factor 2.19, win rate 40.8 %, trades/day 0.119, avg hold 34.1 d, costs share of gross P&L 1.4 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 100.0, percentile return 100.0
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 28.18 %
- In-sample (train) Sharpe mean 1.65; overfit flag False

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
| 2021 | `{"n": 20, "m": 20}` | 1.723 | 1519.45 | 2.824 |
| 2022 | `{"n": 20, "m": 10}` | 2.754 | -38.89 | -1.009 |
| 2023 | `{"n": 20, "m": 10}` | 1.698 | 146.09 | 2.004 |
| 2024 | `{"n": 100, "m": 20}` | 0.829 | 95.62 | 1.523 |
| 2025 | `{"n": 100, "m": 20}` | 1.626 | 18.47 | 0.589 |
| 2026 | `{"n": 100, "m": 10}` | 1.238 | 1.66 | 0.266 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:R1-DON:0 | `{"n": 20, "m": 10}` | 9295.18 | 1.386 | -54.16 | 521 | 1.62 | 0.0010 | yes |
| v4:R1-DON:1 | `{"n": 20, "m": 20}` | 15355.16 | 1.298 | -66.05 | 380 | 1.47 | 0.0140 | no |
| v4:R1-DON:2 | `{"n": 55, "m": 10}` | 4787.62 | 1.288 | -64.46 | 320 | 2.01 | 0.0020 | yes |
| v4:R1-DON:3 | `{"n": 55, "m": 20}` | 7735.58 | 1.19 | -77.58 | 252 | 1.77 | 0.0320 | no |
| v4:R1-DON:4 | `{"n": 100, "m": 10}` | 2416.7 | 1.231 | -55.2 | 223 | 2.51 | 0.0040 | yes |
| v4:R1-DON:5 | `{"n": 100, "m": 20}` | 5865.56 | 1.195 | -72.46 | 169 | 2.66 | 0.0260 | no |

Notes: BTC 200-day average warm from 2018-08-27 (data loaded from 2018-01-01, trading from 2019-01-01); regime first on 2019-04-02; share of evaluation days with the regime on: 57.8 %.

Hinglish: R1-DON ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

Nothing here is promoted or enabled. Paper trading only; shadow mode (>= 2 weeks signals only) would come before any paper trade.
