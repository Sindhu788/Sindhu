# P9-1 results (14 new trials) - run exactly as pre-registered

Pre-registration: commit `8faa0158d9`, SHA-256 `1ed27ad20280e44cb0c3913d83173424ccca2e0b26119070742a670972030a47`. Window 2020-01-01 .. 2026-10-31; after fees (0.15 %/side). DSR N = 101; PBO (CSCV 16 splits, 29 series) = **0.53**. Paper / research only; backtests are not a promise; nothing here changes MAIN or any official verdict.

| candidate | verdict | total | CAGR | Sharpe | maxDD | trips | gross/trip | DSR | CPCV +paths | random pctile | 0.075% | 0.30% | BTC-denominated | lockbox | checks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1_30 | FAIL | 1549.5 % | 50.7 % | 1.22 | -47.0 % | 103 | 5.07 % | 0.743 | 84 % | 100 | 1825.4 % | 1110.2 % | 53.6 % | 109.4 % | 8/10 |
| A1_90 | FAIL | 312.1 % | 23.0 % | 0.70 | -57.9 % | 43 | 11.58 % | 0.245 | 60 % | 62 | 339.3 % | 262.7 % | -61.6 % | 149.1 % | 6/10 |
| A1_180 | FAIL (too few trades) | 745.5 % | 36.7 % | 0.92 | -64.9 % | 26 | 17.00 % | 0.445 | 71 % | 81 | 779.2 % | 682.0 % | -21.2 % | 0.0 % | 6/10 |
| A1_ENS | FAIL | 860.7 % | 39.2 % | 1.05 | -49.0 % | 56 | 9.08 % | 0.586 | 73 % | 94 | 943.6 % | 714.1 % | -10.5 % | 100.7 % | 7/10 |
| A2 | FAIL (too few trades) | 587.3 % | 32.6 % | 0.87 | -64.4 % | 29 | 14.40 % | 0.400 | 76 % | 80 | 617.4 % | 530.9 % | -36.0 % | 1.9 % | 5/10 |
| A3 | FAIL (too few trades) | 226.7 % | 18.9 % | 0.97 | -26.0 % | 29 | 14.40 % | 0.498 | 78 % | 89 | 234.5 % | 211.8 % | -69.6 % | 22.9 % | 6/10 |
| B_15 | FAIL | 130.8 % | 13.0 % | 0.67 | -38.5 % | 1553 | 2.86 % | 0.220 | 62 % | 31 | 153.0 % | 92.0 % | -78.5 % | -18.4 % | 5/10 |
| B_25 | FAIL | 166.5 % | 15.4 % | 0.72 | -37.8 % | 924 | 5.92 % | 0.262 | 71 % | 21 | 180.3 % | 140.8 % | -75.2 % | -25.2 % | 5/10 |
| B_35 | FAIL | 179.1 % | 16.2 % | 0.74 | -34.8 % | 642 | 12.99 % | 0.276 | 71 % | 17 | 186.9 % | 164.1 % | -74.0 % | -21.8 % | 5/10 |
| B_ENS | FAIL | 190.2 % | 16.9 % | 0.79 | -37.3 % | 581 | 13.97 % | 0.318 | 69 % | 25 | 197.7 % | 176.0 % | -73.0 % | -20.2 % | 5/10 |
| C1 | FAIL | 77.5 % | 8.8 % | 0.57 | -42.8 % | 880 | 7.07 % | 0.152 | 49 % | 59 | 86.2 % | 61.3 % | -83.5 % | -11.0 % | 4/10 |
| C2 | FAIL | 85.6 % | 9.5 % | 0.53 | -34.0 % | 1653 | 4.25 % | 0.126 | 56 % | 35 | 101.1 % | 58.0 % | -82.7 % | -7.4 % | 4/10 |
| D1 | FAIL | 66.0 % | 7.7 % | 0.46 | -35.4 % | 2153 | 1.12 % | 0.094 | 67 % | 18 | 83.2 % | 36.1 % | -84.5 % | UNVERIFIED | 5/10 |
| E1 | FAIL | 84.4 % | 9.4 % | 0.43 | -79.3 % | 155 | 10.47 % | 0.081 | 51 % | 20 | 93.9 % | 66.9 % | -82.8 % | 22.5 % | 4/10 |

Benchmarks (same window, after fees): BTC buy-and-hold total 973.7 %, Sharpe 0.89, maxDD -76.6 %; BTC/cash 50-50 monthly total 347.9 %, Sharpe 0.88; monthly DCA into BTC 171.6 % on money invested.
Lockbox benchmark BTC buy-and-hold: 0.0 %. NX baselines P1..P6 and M5..M360 reproduced exactly: 15/15.

## Failed checks per candidate
- **A1_30** FAIL (8/10), failed: 2 DSR>=0.95 (N=101); 3 PBO<0.5
- **A1_90** FAIL (6/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 8 Sharpe>95th pct random timing
- **A1_180** FAIL (6/10), failed: 2 DSR>=0.95 (N=101); 3 PBO<0.5; 5 >=30 round trips; 8 Sharpe>95th pct random timing
- **A1_ENS** FAIL (7/10), failed: 2 DSR>=0.95 (N=101); 3 PBO<0.5; 8 Sharpe>95th pct random timing
- **A2** FAIL (5/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 5 >=30 round trips; 8 Sharpe>95th pct random timing
- **A3** FAIL (6/10), failed: 2 DSR>=0.95 (N=101); 3 PBO<0.5; 5 >=30 round trips; 8 Sharpe>95th pct random timing
- **B_15** FAIL (5/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 8 Sharpe>95th pct random timing; 10 lockbox net>0
- **B_25** FAIL (5/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 8 Sharpe>95th pct random timing; 10 lockbox net>0
- **B_35** FAIL (5/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 8 Sharpe>95th pct random timing; 10 lockbox net>0
- **B_ENS** FAIL (5/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 8 Sharpe>95th pct random timing; 10 lockbox net>0
- **C1** FAIL (4/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 4 CPCV>=60% paths positive; 8 Sharpe>95th pct random timing; 10 lockbox net>0
- **C2** FAIL (4/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 4 CPCV>=60% paths positive; 8 Sharpe>95th pct random timing; 10 lockbox net>0
- **D1** FAIL (5/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 8 Sharpe>95th pct random timing; 10 lockbox net>0
- **E1** FAIL (4/10), failed: 1 net>0 and Sharpe>BTC; 2 DSR>=0.95 (N=101); 3 PBO<0.5; 4 CPCV>=60% paths positive; 6 maxDD no worse than BTC; 8 Sharpe>95th pct random timing

## Per calendar year (net, after fees)
| candidate | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| A1_30 | 332.6 % | 88.2 % | -40.2 % | 160.1 % | 36.0 % | -2.7 % | -1.6 % |
| A1_90 | 45.6 % | 46.3 % | -34.5 % | 60.0 % | 98.8 % | 13.5 % | -18.2 % |
| A1_180 | 183.3 % | 13.9 % | -17.9 % | 45.6 % | 90.9 % | 1.7 % | 12.8 % |
| A1_ENS | 175.9 % | 51.6 % | -30.1 % | 84.5 % | 74.7 % | 4.6 % | -2.5 % |
| A2 | 173.3 % | -21.7 % | 0.0 % | 93.7 % | 80.8 % | -17.7 % | 11.4 % |
| A3 | 61.9 % | -2.0 % | 0.0 % | 51.0 % | 41.1 % | -11.1 % | 8.6 % |
| B_15 | 49.9 % | 62.7 % | -27.2 % | 32.1 % | 15.5 % | -7.1 % | -8.4 % |
| B_25 | 42.3 % | 69.9 % | -27.1 % | 44.5 % | 27.0 % | -10.4 % | -8.1 % |
| B_35 | 35.3 % | 72.2 % | -30.8 % | 47.5 % | 22.7 % | -5.6 % | 1.3 % |
| B_ENS | 48.1 % | 74.0 % | -30.4 % | 41.3 % | 21.9 % | -7.5 % | 1.7 % |
| C1 | 48.8 % | 72.8 % | -23.5 % | -9.7 % | 0.0 % | 0.0 % | 0.0 % |
| C2 | 34.7 % | 72.8 % | -27.7 % | 9.8 % | 16.9 % | -9.8 % | -4.8 % |
| D1 | 31.5 % | 19.5 % | -27.6 % | 40.5 % | 20.9 % | -9.8 % | -4.8 % |
| E1 | 54.0 % | 51.7 % | -42.8 % | 35.7 % | 23.8 % | -14.8 % | -3.4 % |

## Regime breakdown (daily Sharpe by BTC regime: bull > +5 % over SMA200, bear < -5 %)
| candidate | bull | sideways | bear |
|---|---|---|---|
| A1_30 | 2.32 | 0.52 | -1.50 |
| A1_90 | 2.12 | -2.51 | -1.95 |
| A1_180 | 1.96 | -0.33 | -1.37 |
| A1_ENS | 2.24 | -1.00 | -2.68 |
| A2 | 2.32 | -6.94 | -1.32 |
| A3 | 2.42 | -6.67 | -1.33 |
| B_15 | 2.22 | -0.36 | -2.28 |
| B_25 | 2.26 | 0.09 | -1.89 |
| B_35 | 2.18 | 0.83 | -1.91 |
| B_ENS | 2.22 | 0.38 | -2.09 |
| C1 | 2.12 | 2.22 | -2.33 |
| C2 | 2.06 | 1.59 | -2.25 |
| D1 | 1.88 | 1.61 | -2.14 |
| E1 | 1.60 | -1.65 | -2.28 |

Equity curves: `docs/research/p9/equity_*.svg`, data `docs/research/p9/equity_curves.csv`.

Macro snapshots (SHA-256): {"WALCL.csv": "9a42ddb135197ec68e31323adf54f348f17b9a1257047bde2c875c7977f3341a", "M2SL.csv": "626dcc3e6eb180613a0e7ac648de289c10fa2a73a42f674e98296a58430d5a84"}
