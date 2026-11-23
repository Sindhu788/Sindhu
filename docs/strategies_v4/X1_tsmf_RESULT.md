# X1 tsmf: result (development window; lockbox NOT opened)

Run 2026-11-09 07:24 | code 32e68fe9d13d725f43c156acf504282807261c9d | config cf953cc00dc2896c | data 47d7150b0da72ecb | prereg 5df745e

## X1-TSMF-TRAIL - TSMOM 1d + BTC 200-day filter + ATR trailing stop: exit when close < highest close since entry - k x ATR14 (k)

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:X1-TSMF-TRAIL:0, v4:X1-TSMF-TRAIL:1, v4:X1-TSMF-TRAIL:2, v4:X1-TSMF-TRAIL:3, v4:X1-TSMF-TRAIL:4, v4:X1-TSMF-TRAIL:5, v4:X1-TSMF-TRAIL:6, v4:X1-TSMF-TRAIL:7, v4:X1-TSMF-TRAIL:8, v4:X1-TSMF-TRAIL:9, v4:X1-TSMF-TRAIL:10, v4:X1-TSMF-TRAIL:11, v4:X1-TSMF-TRAIL:12, v4:X1-TSMF-TRAIL:13, v4:X1-TSMF-TRAIL:14, v4:X1-TSMF-TRAIL:15, v4:X1-TSMF-TRAIL:16, v4:X1-TSMF-TRAIL:17. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 1830.94 % | 118.42 % |
| Sharpe | 1.50 | 0.53 |
| Max drawdown | -38.36 % | -76.63 % |
| Exposure | 33.6 % | 100.0 % |

- OOS trades 853 (coins 20), profit factor 1.96, win rate 34.7 %, trades/day 0.423, avg hold 9.5 d, costs share of gross P&L 3.9 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 100.0, percentile return 100.0
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 18.97 %
- In-sample (train) Sharpe mean 1.93; overfit flag False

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
| 2021 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "trail", "param": 3.0}` | 1.632 | 274.94 | 2.358 |
| 2022 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "trail", "param": 3.0}` | 2.528 | -0.5 | -1.0 |
| 2023 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "trail", "param": 2.0}` | 2.317 | 152.7 | 2.444 |
| 2024 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "trail", "param": 2.0}` | 1.74 | 101.4 | 1.649 |
| 2025 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "trail", "param": 2.0}` | 2.081 | 2.21 | 0.223 |
| 2026 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "trail", "param": 2.0}` | 1.251 | -0.5 | -1.393 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:X1-TSMF-TRAIL:0 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "trail", "param": 2.0}` | 4682.05 | 1.597 | -35.04 | 1098 | 1.99 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:1 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "trail", "param": 3.0}` | 7078.64 | 1.54 | -37.16 | 1069 | 2.06 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:2 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "trail", "param": 4.0}` | 6063.71 | 1.482 | -38.42 | 1038 | 2.04 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:3 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "trail", "param": 2.0}` | 9569.96 | 1.583 | -39.61 | 959 | 1.88 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:4 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "trail", "param": 3.0}` | 16837.07 | 1.597 | -45.54 | 875 | 1.97 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:5 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "trail", "param": 4.0}` | 12200.47 | 1.502 | -45.85 | 852 | 2.01 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:6 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "trail", "param": 2.0}` | 3121.42 | 1.536 | -36.47 | 885 | 2.25 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:7 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "trail", "param": 3.0}` | 3856.1 | 1.385 | -38.44 | 871 | 1.99 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:8 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "trail", "param": 4.0}` | 3870.25 | 1.337 | -46.96 | 841 | 2.10 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:9 | `{"base_k": 3, "lookback": 60, "target_vol": 1.0, "exit": "trail", "param": 2.0}` | 6342.85 | 1.516 | -41.1 | 819 | 1.98 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:10 | `{"base_k": 3, "lookback": 60, "target_vol": 1.0, "exit": "trail", "param": 3.0}` | 6906.43 | 1.38 | -46.96 | 779 | 1.72 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:11 | `{"base_k": 3, "lookback": 60, "target_vol": 1.0, "exit": "trail", "param": 4.0}` | 6644.86 | 1.353 | -53.69 | 730 | 1.93 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:12 | `{"base_k": 4, "lookback": 90, "target_vol": 0.5, "exit": "trail", "param": 2.0}` | 988.5 | 1.223 | -35.51 | 738 | 2.12 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:13 | `{"base_k": 4, "lookback": 90, "target_vol": 0.5, "exit": "trail", "param": 3.0}` | 1457.19 | 1.181 | -36.35 | 725 | 1.94 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:14 | `{"base_k": 4, "lookback": 90, "target_vol": 0.5, "exit": "trail", "param": 4.0}` | 1375.85 | 1.085 | -43.1 | 716 | 1.85 | 0.0020 | yes |
| v4:X1-TSMF-TRAIL:15 | `{"base_k": 5, "lookback": 90, "target_vol": 1.0, "exit": "trail", "param": 2.0}` | 1825.05 | 1.236 | -43.89 | 686 | 1.88 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:16 | `{"base_k": 5, "lookback": 90, "target_vol": 1.0, "exit": "trail", "param": 3.0}` | 2093.35 | 1.142 | -43.89 | 656 | 1.62 | 0.0010 | yes |
| v4:X1-TSMF-TRAIL:17 | `{"base_k": 5, "lookback": 90, "target_vol": 1.0, "exit": "trail", "param": 4.0}` | 2224.43 | 1.068 | -45.01 | 628 | 1.72 | 0.0020 | yes |

Notes: X1 exit overlay; base rule unchanged

Hinglish: X1-TSMF-TRAIL ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

## X1-TSMF-TIME - TSMOM 1d + BTC 200-day filter + time stop: exit after N candles if close <= entry (N)

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:X1-TSMF-TIME:0, v4:X1-TSMF-TIME:1, v4:X1-TSMF-TIME:2, v4:X1-TSMF-TIME:3, v4:X1-TSMF-TIME:4, v4:X1-TSMF-TIME:5, v4:X1-TSMF-TIME:6, v4:X1-TSMF-TIME:7, v4:X1-TSMF-TIME:8, v4:X1-TSMF-TIME:9, v4:X1-TSMF-TIME:10, v4:X1-TSMF-TIME:11, v4:X1-TSMF-TIME:12, v4:X1-TSMF-TIME:13, v4:X1-TSMF-TIME:14, v4:X1-TSMF-TIME:15, v4:X1-TSMF-TIME:16, v4:X1-TSMF-TIME:17. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 4084.28 % | 118.42 % |
| Sharpe | 1.50 | 0.53 |
| Max drawdown | -43.45 % | -76.63 % |
| Exposure | 39.2 % | 100.0 % |

- OOS trades 788 (coins 20), profit factor 1.83, win rate 31.2 %, trades/day 0.391, avg hold 10.9 d, costs share of gross P&L 3.6 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 100.0, percentile return 100.0
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 19.64 %
- In-sample (train) Sharpe mean 1.72; overfit flag False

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
| 2021 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "time", "param": 40}` | 1.416 | 859.98 | 2.708 |
| 2022 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "time", "param": 40}` | 2.34 | 0.0 | 0.0 |
| 2023 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "time", "param": 10}` | 1.954 | 167.3 | 2.22 |
| 2024 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "time", "param": 10}` | 1.614 | 86.9 | 1.499 |
| 2025 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "time", "param": 10}` | 1.869 | -12.31 | -0.254 |
| 2026 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "time", "param": 40}` | 1.118 | -0.5 | -1.393 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:X1-TSMF-TIME:0 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "time", "param": 10}` | 5118.04 | 1.315 | -36.65 | 1068 | 1.85 | 0.0030 | yes |
| v4:X1-TSMF-TIME:1 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "time", "param": 20}` | 6937.37 | 1.377 | -37.32 | 1038 | 2.05 | 0.0010 | yes |
| v4:X1-TSMF-TIME:2 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "time", "param": 40}` | 9848.15 | 1.45 | -38.28 | 1026 | 2.10 | 0.0020 | yes |
| v4:X1-TSMF-TIME:3 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "time", "param": 10}` | 8660.17 | 1.386 | -42.75 | 910 | 1.78 | 0.0030 | yes |
| v4:X1-TSMF-TIME:4 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "time", "param": 20}` | 11893.85 | 1.447 | -43.33 | 859 | 2.08 | 0.0030 | yes |
| v4:X1-TSMF-TIME:5 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "time", "param": 40}` | 18525.84 | 1.524 | -43.45 | 838 | 2.04 | 0.0050 | yes |
| v4:X1-TSMF-TIME:6 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "time", "param": 10}` | 5405.45 | 1.266 | -44.46 | 842 | 2.27 | 0.0130 | yes |
| v4:X1-TSMF-TIME:7 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "time", "param": 20}` | 5348.83 | 1.264 | -45.79 | 827 | 2.26 | 0.0110 | yes |
| v4:X1-TSMF-TIME:8 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "time", "param": 40}` | 4421.99 | 1.205 | -49.36 | 802 | 2.11 | 0.0170 | yes |
| v4:X1-TSMF-TIME:9 | `{"base_k": 3, "lookback": 60, "target_vol": 1.0, "exit": "time", "param": 10}` | 7756.46 | 1.264 | -61.27 | 719 | 2.15 | 0.0170 | yes |
| v4:X1-TSMF-TIME:10 | `{"base_k": 3, "lookback": 60, "target_vol": 1.0, "exit": "time", "param": 20}` | 4381.99 | 1.169 | -56.06 | 703 | 1.90 | 0.0170 | yes |
| v4:X1-TSMF-TIME:11 | `{"base_k": 3, "lookback": 60, "target_vol": 1.0, "exit": "time", "param": 40}` | 5026.45 | 1.171 | -54.46 | 675 | 2.08 | 0.0110 | yes |
| v4:X1-TSMF-TIME:12 | `{"base_k": 4, "lookback": 90, "target_vol": 0.5, "exit": "time", "param": 10}` | 1790.05 | 1.091 | -46.43 | 690 | 2.25 | 0.0100 | yes |
| v4:X1-TSMF-TIME:13 | `{"base_k": 4, "lookback": 90, "target_vol": 0.5, "exit": "time", "param": 20}` | 3938.18 | 1.222 | -54.57 | 670 | 2.23 | 0.0030 | yes |
| v4:X1-TSMF-TIME:14 | `{"base_k": 4, "lookback": 90, "target_vol": 0.5, "exit": "time", "param": 40}` | 4240.0 | 1.219 | -56.84 | 649 | 2.33 | 0.0040 | yes |
| v4:X1-TSMF-TIME:15 | `{"base_k": 5, "lookback": 90, "target_vol": 1.0, "exit": "time", "param": 10}` | 2777.73 | 1.132 | -51.28 | 582 | 2.19 | 0.0200 | yes |
| v4:X1-TSMF-TIME:16 | `{"base_k": 5, "lookback": 90, "target_vol": 1.0, "exit": "time", "param": 20}` | 5987.64 | 1.187 | -55.49 | 556 | 1.95 | 0.0090 | yes |
| v4:X1-TSMF-TIME:17 | `{"base_k": 5, "lookback": 90, "target_vol": 1.0, "exit": "time", "param": 40}` | 8421.65 | 1.241 | -54.33 | 534 | 2.13 | 0.0100 | yes |

Notes: X1 exit overlay; base rule unchanged

Hinglish: X1-TSMF-TIME ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

## X1-TSMF-PTP - TSMOM 1d + BTC 200-day filter + initial stop entry - k x ATR14; 50 % off at +1R, stop to break-even (k)

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:X1-TSMF-PTP:0, v4:X1-TSMF-PTP:1, v4:X1-TSMF-PTP:2, v4:X1-TSMF-PTP:3, v4:X1-TSMF-PTP:4, v4:X1-TSMF-PTP:5, v4:X1-TSMF-PTP:6, v4:X1-TSMF-PTP:7, v4:X1-TSMF-PTP:8, v4:X1-TSMF-PTP:9, v4:X1-TSMF-PTP:10, v4:X1-TSMF-PTP:11, v4:X1-TSMF-PTP:12, v4:X1-TSMF-PTP:13, v4:X1-TSMF-PTP:14, v4:X1-TSMF-PTP:15, v4:X1-TSMF-PTP:16, v4:X1-TSMF-PTP:17. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 1815.39 % | 118.42 % |
| Sharpe | 1.40 | 0.53 |
| Max drawdown | -47.96 % | -76.63 % |
| Exposure | 34.8 % | 100.0 % |

- OOS trades 897 (coins 20), profit factor 1.67, win rate 37.7 %, trades/day 0.445, avg hold 12.3 d, costs share of gross P&L 4.0 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 100.0, percentile return 100.0
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 18.05 %
- In-sample (train) Sharpe mean 1.56; overfit flag False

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
| 2021 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "partial", "param": 3.0}` | 1.206 | 518.61 | 2.592 |
| 2022 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "partial", "param": 3.0}` | 2.192 | 0.0 | 0.0 |
| 2023 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "partial", "param": 3.0}` | 1.826 | 100.5 | 1.823 |
| 2024 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "partial", "param": 2.0}` | 1.558 | 59.09 | 1.331 |
| 2025 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "partial", "param": 2.0}` | 1.743 | -2.44 | 0.043 |
| 2026 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "partial", "param": 2.0}` | 0.868 | -0.5 | -1.393 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:X1-TSMF-PTP:0 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "partial", "param": 1.5}` | 1705.84 | 1.27 | -33.35 | 1152 | 1.75 | 0.0010 | yes |
| v4:X1-TSMF-PTP:1 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "partial", "param": 2.0}` | 2148.76 | 1.337 | -32.95 | 1150 | 1.77 | 0.0020 | yes |
| v4:X1-TSMF-PTP:2 | `{"base_k": 0, "lookback": 30, "target_vol": 0.5, "exit": "partial", "param": 3.0}` | 2347.8 | 1.333 | -34.53 | 1140 | 1.73 | 0.0020 | yes |
| v4:X1-TSMF-PTP:3 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "partial", "param": 1.5}` | 2721.07 | 1.241 | -49.75 | 1084 | 1.57 | 0.0020 | yes |
| v4:X1-TSMF-PTP:4 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "partial", "param": 2.0}` | 3907.87 | 1.329 | -46.14 | 1067 | 1.60 | 0.0020 | yes |
| v4:X1-TSMF-PTP:5 | `{"base_k": 1, "lookback": 30, "target_vol": 1.0, "exit": "partial", "param": 3.0}` | 4398.73 | 1.342 | -47.96 | 1029 | 1.58 | 0.0020 | yes |
| v4:X1-TSMF-PTP:6 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "partial", "param": 1.5}` | 1518.47 | 1.186 | -40.41 | 909 | 1.87 | 0.0110 | yes |
| v4:X1-TSMF-PTP:7 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "partial", "param": 2.0}` | 1697.82 | 1.194 | -43.1 | 908 | 1.88 | 0.0130 | yes |
| v4:X1-TSMF-PTP:8 | `{"base_k": 2, "lookback": 60, "target_vol": 0.5, "exit": "partial", "param": 3.0}` | 1789.61 | 1.168 | -44.95 | 900 | 1.78 | 0.0080 | yes |
| v4:X1-TSMF-PTP:9 | `{"base_k": 3, "lookback": 60, "target_vol": 1.0, "exit": "partial", "param": 1.5}` | 2419.27 | 1.176 | -47.66 | 864 | 1.61 | 0.0070 | yes |
| v4:X1-TSMF-PTP:10 | `{"base_k": 3, "lookback": 60, "target_vol": 1.0, "exit": "partial", "param": 2.0}` | 2765.71 | 1.18 | -50.04 | 855 | 1.60 | 0.0120 | yes |
| v4:X1-TSMF-PTP:11 | `{"base_k": 3, "lookback": 60, "target_vol": 1.0, "exit": "partial", "param": 3.0}` | 2685.86 | 1.16 | -50.54 | 820 | 1.54 | 0.0110 | yes |
| v4:X1-TSMF-PTP:12 | `{"base_k": 4, "lookback": 90, "target_vol": 0.5, "exit": "partial", "param": 1.5}` | 1063.61 | 1.042 | -54.63 | 749 | 1.83 | 0.0100 | yes |
| v4:X1-TSMF-PTP:13 | `{"base_k": 4, "lookback": 90, "target_vol": 0.5, "exit": "partial", "param": 2.0}` | 1182.63 | 1.056 | -55.41 | 745 | 1.80 | 0.0050 | yes |
| v4:X1-TSMF-PTP:14 | `{"base_k": 4, "lookback": 90, "target_vol": 0.5, "exit": "partial", "param": 3.0}` | 1575.95 | 1.118 | -54.65 | 732 | 1.89 | 0.0050 | yes |
| v4:X1-TSMF-PTP:15 | `{"base_k": 5, "lookback": 90, "target_vol": 1.0, "exit": "partial", "param": 1.5}` | 1872.28 | 1.069 | -58.5 | 713 | 1.60 | 0.0040 | yes |
| v4:X1-TSMF-PTP:16 | `{"base_k": 5, "lookback": 90, "target_vol": 1.0, "exit": "partial", "param": 2.0}` | 2164.86 | 1.091 | -58.93 | 703 | 1.58 | 0.0050 | yes |
| v4:X1-TSMF-PTP:17 | `{"base_k": 5, "lookback": 90, "target_vol": 1.0, "exit": "partial", "param": 3.0}` | 2722.5 | 1.136 | -55.67 | 680 | 1.62 | 0.0040 | yes |

Notes: X1 exit overlay; base rule unchanged

Hinglish: X1-TSMF-PTP ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

Nothing here is promoted or enabled. Paper trading only; shadow mode (>= 2 weeks signals only) would come before any paper trade.
