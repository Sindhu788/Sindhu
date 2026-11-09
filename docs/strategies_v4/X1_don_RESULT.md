# X1 don: result (development window; lockbox NOT opened)

Run 2026-11-09 07:24 | code 32e68fe9d13d725f43c156acf504282807261c9d | config 6d74c8be15acedf0 | data 47d7150b0da72ecb | prereg 5df745e

## X1-DON-TRAIL - Donchian breakout 1d + ATR trailing stop: exit when close < highest close since entry - k x ATR14 (k)

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:X1-DON-TRAIL:0, v4:X1-DON-TRAIL:1, v4:X1-DON-TRAIL:2, v4:X1-DON-TRAIL:3, v4:X1-DON-TRAIL:4, v4:X1-DON-TRAIL:5, v4:X1-DON-TRAIL:6, v4:X1-DON-TRAIL:7, v4:X1-DON-TRAIL:8, v4:X1-DON-TRAIL:9, v4:X1-DON-TRAIL:10, v4:X1-DON-TRAIL:11, v4:X1-DON-TRAIL:12, v4:X1-DON-TRAIL:13, v4:X1-DON-TRAIL:14, v4:X1-DON-TRAIL:15, v4:X1-DON-TRAIL:16, v4:X1-DON-TRAIL:17. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 5336.42 % | 118.42 % |
| Sharpe | 1.69 | 0.53 |
| Max drawdown | -39.60 % | -76.63 % |
| Exposure | 38.3 % | 100.0 % |

- OOS trades 308 (coins 20), profit factor 2.35, win rate 41.9 %, trades/day 0.153, avg hold 22.0 d, costs share of gross P&L 1.8 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 100.0, percentile return 100.0
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 22.50 %
- In-sample (train) Sharpe mean 2.00; overfit flag False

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
| 2021 | `{"base_k": 1, "n": 20, "m": 20, "exit": "trail", "param": 3.0}` | 1.907 | 818.17 | 3.258 |
| 2022 | `{"base_k": 0, "n": 20, "m": 10, "exit": "trail", "param": 2.0}` | 3.106 | -19.16 | -0.356 |
| 2023 | `{"base_k": 0, "n": 20, "m": 10, "exit": "trail", "param": 2.0}` | 2.325 | 116.87 | 2.033 |
| 2024 | `{"base_k": 4, "n": 100, "m": 10, "exit": "trail", "param": 2.0}` | 1.223 | 77.96 | 1.576 |
| 2025 | `{"base_k": 1, "n": 20, "m": 20, "exit": "trail", "param": 2.0}` | 1.897 | 85.65 | 1.425 |
| 2026 | `{"base_k": 5, "n": 100, "m": 20, "exit": "trail", "param": 2.0}` | 1.517 | 2.22 | 0.34 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:X1-DON-TRAIL:0 | `{"base_k": 0, "n": 20, "m": 10, "exit": "trail", "param": 2.0}` | 14862.25 | 1.647 | -40.66 | 540 | 1.87 | 0.0010 | yes |
| v4:X1-DON-TRAIL:1 | `{"base_k": 0, "n": 20, "m": 10, "exit": "trail", "param": 3.0}` | 14347.02 | 1.509 | -52.09 | 525 | 1.69 | 0.0010 | yes |
| v4:X1-DON-TRAIL:2 | `{"base_k": 0, "n": 20, "m": 10, "exit": "trail", "param": 4.0}` | 10251.57 | 1.42 | -53.49 | 524 | 1.64 | 0.0010 | yes |
| v4:X1-DON-TRAIL:3 | `{"base_k": 1, "n": 20, "m": 20, "exit": "trail", "param": 2.0}` | 6359.09 | 1.469 | -43.58 | 433 | 2.01 | 0.0010 | yes |
| v4:X1-DON-TRAIL:4 | `{"base_k": 1, "n": 20, "m": 20, "exit": "trail", "param": 3.0}` | 16329.41 | 1.491 | -58.94 | 420 | 1.72 | 0.0010 | yes |
| v4:X1-DON-TRAIL:5 | `{"base_k": 1, "n": 20, "m": 20, "exit": "trail", "param": 4.0}` | 17332.54 | 1.442 | -62.32 | 400 | 1.65 | 0.0010 | yes |
| v4:X1-DON-TRAIL:6 | `{"base_k": 2, "n": 55, "m": 10, "exit": "trail", "param": 2.0}` | 9834.64 | 1.653 | -45.96 | 332 | 2.56 | 0.0010 | yes |
| v4:X1-DON-TRAIL:7 | `{"base_k": 2, "n": 55, "m": 10, "exit": "trail", "param": 3.0}` | 6311.52 | 1.408 | -59.95 | 320 | 2.16 | 0.0010 | yes |
| v4:X1-DON-TRAIL:8 | `{"base_k": 2, "n": 55, "m": 10, "exit": "trail", "param": 4.0}` | 4104.01 | 1.272 | -63.74 | 324 | 1.95 | 0.0020 | yes |
| v4:X1-DON-TRAIL:9 | `{"base_k": 3, "n": 55, "m": 20, "exit": "trail", "param": 2.0}` | 3483.69 | 1.407 | -47.76 | 273 | 2.62 | 0.0010 | yes |
| v4:X1-DON-TRAIL:10 | `{"base_k": 3, "n": 55, "m": 20, "exit": "trail", "param": 3.0}` | 5073.49 | 1.31 | -63.48 | 267 | 2.10 | 0.0020 | yes |
| v4:X1-DON-TRAIL:11 | `{"base_k": 3, "n": 55, "m": 20, "exit": "trail", "param": 4.0}` | 5087.58 | 1.261 | -63.31 | 263 | 2.02 | 0.0050 | yes |
| v4:X1-DON-TRAIL:12 | `{"base_k": 4, "n": 100, "m": 10, "exit": "trail", "param": 2.0}` | 4556.01 | 1.566 | -34.58 | 231 | 3.31 | 0.0010 | yes |
| v4:X1-DON-TRAIL:13 | `{"base_k": 4, "n": 100, "m": 10, "exit": "trail", "param": 3.0}` | 3851.41 | 1.387 | -49.33 | 221 | 2.72 | 0.0010 | yes |
| v4:X1-DON-TRAIL:14 | `{"base_k": 4, "n": 100, "m": 10, "exit": "trail", "param": 4.0}` | 2263.06 | 1.224 | -53.8 | 223 | 2.43 | 0.0040 | yes |
| v4:X1-DON-TRAIL:15 | `{"base_k": 5, "n": 100, "m": 20, "exit": "trail", "param": 2.0}` | 3201.96 | 1.528 | -41.45 | 183 | 3.80 | 0.0010 | yes |
| v4:X1-DON-TRAIL:16 | `{"base_k": 5, "n": 100, "m": 20, "exit": "trail", "param": 3.0}` | 3217.31 | 1.306 | -50.26 | 180 | 2.80 | 0.0020 | yes |
| v4:X1-DON-TRAIL:17 | `{"base_k": 5, "n": 100, "m": 20, "exit": "trail", "param": 4.0}` | 3456.11 | 1.266 | -46.46 | 177 | 2.88 | 0.0060 | yes |

Notes: X1 exit overlay; base rule unchanged

Hinglish: X1-DON-TRAIL ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

## X1-DON-TIME - Donchian breakout 1d + time stop: exit after N candles if close <= entry (N)

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:X1-DON-TIME:0, v4:X1-DON-TIME:1, v4:X1-DON-TIME:2, v4:X1-DON-TIME:3, v4:X1-DON-TIME:4, v4:X1-DON-TIME:5, v4:X1-DON-TIME:6, v4:X1-DON-TIME:7, v4:X1-DON-TIME:8, v4:X1-DON-TIME:9, v4:X1-DON-TIME:10, v4:X1-DON-TIME:11, v4:X1-DON-TIME:12, v4:X1-DON-TIME:13, v4:X1-DON-TIME:14, v4:X1-DON-TIME:15, v4:X1-DON-TIME:16, v4:X1-DON-TIME:17. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 4718.97 % | 118.42 % |
| Sharpe | 1.39 | 0.53 |
| Max drawdown | -65.90 % | -76.63 % |
| Exposure | 43.9 % | 100.0 % |

- OOS trades 254 (coins 20), profit factor 1.84, win rate 33.1 %, trades/day 0.126, avg hold 27.1 d, costs share of gross P&L 1.6 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 99.7, percentile return 99.8
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 30.38 %
- In-sample (train) Sharpe mean 1.71; overfit flag False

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
| 2021 | `{"base_k": 1, "n": 20, "m": 20, "exit": "time", "param": 40}` | 1.75 | 1531.72 | 2.831 |
| 2022 | `{"base_k": 0, "n": 20, "m": 10, "exit": "time", "param": 40}` | 2.781 | -38.19 | -0.987 |
| 2023 | `{"base_k": 1, "n": 20, "m": 20, "exit": "time", "param": 10}` | 1.771 | 74.89 | 1.387 |
| 2024 | `{"base_k": 4, "n": 100, "m": 10, "exit": "time", "param": 10}` | 0.965 | 87.0 | 1.532 |
| 2025 | `{"base_k": 4, "n": 100, "m": 10, "exit": "time", "param": 10}` | 1.661 | 44.52 | 1.148 |
| 2026 | `{"base_k": 4, "n": 100, "m": 10, "exit": "time", "param": 10}` | 1.359 | 1.09 | 0.209 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:X1-DON-TIME:0 | `{"base_k": 0, "n": 20, "m": 10, "exit": "time", "param": 10}` | 1673.67 | 1.046 | -54.91 | 551 | 1.34 | 0.0020 | yes |
| v4:X1-DON-TIME:1 | `{"base_k": 0, "n": 20, "m": 10, "exit": "time", "param": 20}` | 8205.29 | 1.362 | -51.86 | 532 | 1.58 | 0.0020 | yes |
| v4:X1-DON-TIME:2 | `{"base_k": 0, "n": 20, "m": 10, "exit": "time", "param": 40}` | 9676.54 | 1.397 | -53.63 | 521 | 1.62 | 0.0010 | yes |
| v4:X1-DON-TIME:3 | `{"base_k": 1, "n": 20, "m": 20, "exit": "time", "param": 10}` | 1182.58 | 0.928 | -49.85 | 432 | 1.43 | 0.0300 | yes |
| v4:X1-DON-TIME:4 | `{"base_k": 1, "n": 20, "m": 20, "exit": "time", "param": 20}` | 6657.12 | 1.236 | -59.39 | 416 | 1.52 | 0.0060 | yes |
| v4:X1-DON-TIME:5 | `{"base_k": 1, "n": 20, "m": 20, "exit": "time", "param": 40}` | 14349.61 | 1.288 | -65.9 | 391 | 1.46 | 0.0130 | yes |
| v4:X1-DON-TIME:6 | `{"base_k": 2, "n": 55, "m": 10, "exit": "time", "param": 10}` | 4730.83 | 1.33 | -57.16 | 327 | 2.35 | 0.0010 | yes |
| v4:X1-DON-TIME:7 | `{"base_k": 2, "n": 55, "m": 10, "exit": "time", "param": 20}` | 5405.39 | 1.324 | -62.78 | 325 | 2.12 | 0.0010 | yes |
| v4:X1-DON-TIME:8 | `{"base_k": 2, "n": 55, "m": 10, "exit": "time", "param": 40}` | 4817.17 | 1.291 | -64.48 | 321 | 2.02 | 0.0020 | yes |
| v4:X1-DON-TIME:9 | `{"base_k": 3, "n": 55, "m": 20, "exit": "time", "param": 10}` | 2717.62 | 1.144 | -58.08 | 263 | 2.27 | 0.0010 | yes |
| v4:X1-DON-TIME:10 | `{"base_k": 3, "n": 55, "m": 20, "exit": "time", "param": 20}` | 3318.22 | 1.153 | -62.71 | 254 | 1.99 | 0.0020 | yes |
| v4:X1-DON-TIME:11 | `{"base_k": 3, "n": 55, "m": 20, "exit": "time", "param": 40}` | 8240.91 | 1.205 | -76.63 | 252 | 1.83 | 0.0300 | yes |
| v4:X1-DON-TIME:12 | `{"base_k": 4, "n": 100, "m": 10, "exit": "time", "param": 10}` | 3299.93 | 1.338 | -45.47 | 225 | 3.21 | 0.0010 | yes |
| v4:X1-DON-TIME:13 | `{"base_k": 4, "n": 100, "m": 10, "exit": "time", "param": 20}` | 3257.91 | 1.313 | -56.66 | 220 | 2.83 | 0.0020 | yes |
| v4:X1-DON-TIME:14 | `{"base_k": 4, "n": 100, "m": 10, "exit": "time", "param": 40}` | 2372.63 | 1.232 | -54.12 | 223 | 2.50 | 0.0010 | yes |
| v4:X1-DON-TIME:15 | `{"base_k": 5, "n": 100, "m": 20, "exit": "time", "param": 10}` | 1297.1 | 1.034 | -50.77 | 179 | 3.07 | 0.0300 | yes |
| v4:X1-DON-TIME:16 | `{"base_k": 5, "n": 100, "m": 20, "exit": "time", "param": 20}` | 2213.05 | 1.145 | -52.74 | 173 | 2.81 | 0.0080 | yes |
| v4:X1-DON-TIME:17 | `{"base_k": 5, "n": 100, "m": 20, "exit": "time", "param": 40}` | 5908.87 | 1.198 | -71.85 | 167 | 2.75 | 0.0230 | yes |

Notes: X1 exit overlay; base rule unchanged

Hinglish: X1-DON-TIME ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

## X1-DON-PTP - Donchian breakout 1d + initial stop entry - k x ATR14; 50 % off at +1R, stop to break-even (k)

**Label (R3): PROMISING BUT FRAGILE**

Register ids: v4:X1-DON-PTP:0, v4:X1-DON-PTP:1, v4:X1-DON-PTP:2, v4:X1-DON-PTP:3, v4:X1-DON-PTP:4, v4:X1-DON-PTP:5, v4:X1-DON-PTP:6, v4:X1-DON-PTP:7, v4:X1-DON-PTP:8, v4:X1-DON-PTP:9, v4:X1-DON-PTP:10, v4:X1-DON-PTP:11, v4:X1-DON-PTP:12, v4:X1-DON-PTP:13, v4:X1-DON-PTP:14, v4:X1-DON-PTP:15, v4:X1-DON-PTP:16, v4:X1-DON-PTP:17. Lockbox: not opened (2026-07-08..2026-11-04 untouched; ROBUST impossible until the single final lockbox evaluation).

| Walk-forward OOS 2021-01-01..2026-07-07 | Strategy | BTC buy-and-hold |
|---|---|---|
| Net return | 1915.54 % | 118.42 % |
| Sharpe | 1.46 | 0.53 |
| Max drawdown | -40.47 % | -76.63 % |
| Exposure | 37.2 % | 100.0 % |

- OOS trades 311 (coins 20), profit factor 1.96, win rate 50.8 %, trades/day 0.154, avg hold 30.0 d, costs share of gross P&L 2.0 %
- Random entry (1000 runs, same trades per coin + holding times): percentile PF 99.9, percentile return 99.9
- Monte Carlo (10000 reshuffles): risk of ruin 0.00 %, 95 % worst drawdown 20.65 %
- In-sample (train) Sharpe mean 1.66; overfit flag False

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
| 2021 | `{"base_k": 1, "n": 20, "m": 20, "exit": "partial", "param": 3.0}` | 1.623 | 672.44 | 3.219 |
| 2022 | `{"base_k": 0, "n": 20, "m": 10, "exit": "partial", "param": 3.0}` | 2.888 | -24.71 | -0.603 |
| 2023 | `{"base_k": 0, "n": 20, "m": 10, "exit": "partial", "param": 3.0}` | 1.887 | 95.67 | 1.755 |
| 2024 | `{"base_k": 4, "n": 100, "m": 10, "exit": "partial", "param": 2.0}` | 0.919 | 50.54 | 1.288 |
| 2025 | `{"base_k": 4, "n": 100, "m": 10, "exit": "partial", "param": 3.0}` | 1.524 | 15.44 | 0.672 |
| 2026 | `{"base_k": 4, "n": 100, "m": 10, "exit": "partial", "param": 2.0}` | 1.139 | 1.93 | 0.423 |

| id | params | 2019-2026 return % | Sharpe | max DD % | trades | PF | random p | FDR |
|---|---|---|---|---|---|---|---|---|
| v4:X1-DON-PTP:0 | `{"base_k": 0, "n": 20, "m": 10, "exit": "partial", "param": 1.5}` | 2170.95 | 1.283 | -41.81 | 590 | 1.61 | 0.0010 | yes |
| v4:X1-DON-PTP:1 | `{"base_k": 0, "n": 20, "m": 10, "exit": "partial", "param": 2.0}` | 2716.38 | 1.279 | -37.78 | 589 | 1.55 | 0.0010 | yes |
| v4:X1-DON-PTP:2 | `{"base_k": 0, "n": 20, "m": 10, "exit": "partial", "param": 3.0}` | 4778.44 | 1.376 | -42.56 | 590 | 1.48 | 0.0010 | yes |
| v4:X1-DON-PTP:3 | `{"base_k": 1, "n": 20, "m": 20, "exit": "partial", "param": 1.5}` | 2719.77 | 1.3 | -42.23 | 461 | 1.72 | 0.0030 | yes |
| v4:X1-DON-PTP:4 | `{"base_k": 1, "n": 20, "m": 20, "exit": "partial", "param": 2.0}` | 2718.32 | 1.224 | -46.86 | 461 | 1.55 | 0.0020 | yes |
| v4:X1-DON-PTP:5 | `{"base_k": 1, "n": 20, "m": 20, "exit": "partial", "param": 3.0}` | 2918.09 | 1.178 | -56.18 | 458 | 1.38 | 0.0020 | yes |
| v4:X1-DON-PTP:6 | `{"base_k": 2, "n": 55, "m": 10, "exit": "partial", "param": 1.5}` | 1354.01 | 1.242 | -41.34 | 356 | 2.05 | 0.0020 | yes |
| v4:X1-DON-PTP:7 | `{"base_k": 2, "n": 55, "m": 10, "exit": "partial", "param": 2.0}` | 2193.82 | 1.35 | -41.33 | 354 | 2.01 | 0.0010 | yes |
| v4:X1-DON-PTP:8 | `{"base_k": 2, "n": 55, "m": 10, "exit": "partial", "param": 3.0}` | 2732.04 | 1.353 | -51.47 | 355 | 1.87 | 0.0010 | yes |
| v4:X1-DON-PTP:9 | `{"base_k": 3, "n": 55, "m": 20, "exit": "partial", "param": 1.5}` | 1066.7 | 1.078 | -45.5 | 292 | 1.99 | 0.0010 | yes |
| v4:X1-DON-PTP:10 | `{"base_k": 3, "n": 55, "m": 20, "exit": "partial", "param": 2.0}` | 1627.55 | 1.172 | -40.85 | 290 | 1.92 | 0.0010 | yes |
| v4:X1-DON-PTP:11 | `{"base_k": 3, "n": 55, "m": 20, "exit": "partial", "param": 3.0}` | 1811.84 | 1.144 | -56.92 | 289 | 1.76 | 0.0030 | yes |
| v4:X1-DON-PTP:12 | `{"base_k": 4, "n": 100, "m": 10, "exit": "partial", "param": 1.5}` | 1126.91 | 1.327 | -33.92 | 242 | 2.65 | 0.0010 | yes |
| v4:X1-DON-PTP:13 | `{"base_k": 4, "n": 100, "m": 10, "exit": "partial", "param": 2.0}` | 1396.74 | 1.341 | -41.03 | 241 | 2.47 | 0.0010 | yes |
| v4:X1-DON-PTP:14 | `{"base_k": 4, "n": 100, "m": 10, "exit": "partial", "param": 3.0}` | 1648.16 | 1.335 | -47.81 | 242 | 2.27 | 0.0010 | yes |
| v4:X1-DON-PTP:15 | `{"base_k": 5, "n": 100, "m": 20, "exit": "partial", "param": 1.5}` | 667.53 | 1.081 | -39.24 | 193 | 2.60 | 0.0040 | yes |
| v4:X1-DON-PTP:16 | `{"base_k": 5, "n": 100, "m": 20, "exit": "partial", "param": 2.0}` | 742.84 | 1.08 | -46.31 | 193 | 2.31 | 0.0070 | yes |
| v4:X1-DON-PTP:17 | `{"base_k": 5, "n": 100, "m": 20, "exit": "partial", "param": 3.0}` | 1172.57 | 1.155 | -48.72 | 193 | 2.24 | 0.0100 | yes |

Notes: X1 exit overlay; base rule unchanged

Hinglish: X1-DON-PTP ka nateeja **PROMISING BUT FRAGILE** - kuch achha dikha lekin sab shartein paas nahi. Lockbox abhi khola nahi gaya, isliye ROBUST abhi mumkin hi nahi. Kuch bhi live engine me on nahi kiya gaya.

Nothing here is promoted or enabled. Paper trading only; shadow mode (>= 2 weeks signals only) would come before any paper trade.
