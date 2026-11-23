# NX-1 results (P1-P6) - run exactly as pre-registered

Pre-registration: commit `9b6382947f`, SHA-256 `ad0782ebdb9b6ddc3b1ce6d74479fcfea1ee75aa2125fbc6eb8af7754a17899e`. Window 2020-01-01 .. 2026-10-31; after fees (0.15 %/side). DSR N = 87; PBO (CSCV 16 splits, 15 series) = **0.63**.
Paper / research only. Backtest numbers are not a promise; nothing here changes MAIN or any official verdict.

| variant | total | CAGR | Sharpe | maxDD | trips | gross/trip | DSR | CPCV +paths | random-timing pctile (Sharpe) | 2x-cost total | lockbox total | criteria passed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 143.6 % | 13.9 % | 0.66 | -35.6 % | 1976 | 4.10 % | 0.230 | 71 % | 34 | 101.2 % | -7.4 % | 5/10 |
| P2 | 196.0 % | 17.2 % | 0.90 | -26.8 % | 1181 | 7.15 % | 0.449 | 78 % | 74 | 170.0 % | -1.2 % | 6/10 |
| P3 | 275.0 % | 21.3 % | 0.86 | -40.6 % | 1 | 975.28 % | 0.407 | 69 % | 62 | 271.4 % | 12.6 % | 6/10 |
| P4 | 2108.2 % | 57.3 % | 0.97 | -74.2 % | 582 | 5.03 % | 0.522 | 64 % | 83 | 1440.1 % | -37.5 % | 6/10 |
| P5 | 124.9 % | 12.6 % | 0.62 | -35.1 % | 1990 | 3.15 % | 0.197 | 69 % | 29 | 85.5 % | -7.4 % | 5/10 |
| P6 | 155.1 % | 14.7 % | 0.81 | -28.0 % | 1295 | 5.32 % | 0.358 | 69 % | 76 | 130.7 % | 18.3 % | 6/10 |

Benchmarks (same window, after fees): BTC buy-and-hold total 973.7 %, Sharpe 0.89, maxDD -76.6 %; BTC/cash 50-50 monthly total 347.9 %, Sharpe 0.88, maxDD -48.7 %; monthly DCA into BTC: 171.6 % on money invested (82 months)

Lockbox (2017-08-17 .. 2019-12-31, 11 coins, opened once): P1 -7.4 %; P2 -1.2 %; P3 12.6 %; P4 -37.5 %; P5 -7.4 %; P6 18.3 %; BTC buy-and-hold 0.0 %.

## Criteria (every one must hold)
- **P1** (no pass, 5/10): FAIL 1 net>0 and Sharpe>BTC, FAIL 2 DSR>=0.95 (N=87), FAIL 3 PBO<0.5, OK 4 CPCV>=60% paths positive, OK 5 >=30 trades (or rebalances), OK 6 maxDD no worse than BTC, OK 7 gross edge/trip>=0.60% (n/a for continuous P3), FAIL 8 Sharpe>95th pct random timing, OK 9 net>0 at 2x costs, FAIL 10 lockbox net>0
- **P2** (no pass, 6/10): OK 1 net>0 and Sharpe>BTC, FAIL 2 DSR>=0.95 (N=87), FAIL 3 PBO<0.5, OK 4 CPCV>=60% paths positive, OK 5 >=30 trades (or rebalances), OK 6 maxDD no worse than BTC, OK 7 gross edge/trip>=0.60% (n/a for continuous P3), FAIL 8 Sharpe>95th pct random timing, OK 9 net>0 at 2x costs, FAIL 10 lockbox net>0
- **P3** (no pass, 6/10): FAIL 1 net>0 and Sharpe>BTC, FAIL 2 DSR>=0.95 (N=87), FAIL 3 PBO<0.5, OK 4 CPCV>=60% paths positive, OK 5 >=30 trades (or rebalances), OK 6 maxDD no worse than BTC, OK 7 gross edge/trip>=0.60% (n/a for continuous P3), FAIL 8 Sharpe>95th pct random timing, OK 9 net>0 at 2x costs, OK 10 lockbox net>0
- **P4** (no pass, 6/10): OK 1 net>0 and Sharpe>BTC, FAIL 2 DSR>=0.95 (N=87), FAIL 3 PBO<0.5, OK 4 CPCV>=60% paths positive, OK 5 >=30 trades (or rebalances), OK 6 maxDD no worse than BTC, OK 7 gross edge/trip>=0.60% (n/a for continuous P3), FAIL 8 Sharpe>95th pct random timing, OK 9 net>0 at 2x costs, FAIL 10 lockbox net>0
- **P5** (no pass, 5/10): FAIL 1 net>0 and Sharpe>BTC, FAIL 2 DSR>=0.95 (N=87), FAIL 3 PBO<0.5, OK 4 CPCV>=60% paths positive, OK 5 >=30 trades (or rebalances), OK 6 maxDD no worse than BTC, OK 7 gross edge/trip>=0.60% (n/a for continuous P3), FAIL 8 Sharpe>95th pct random timing, OK 9 net>0 at 2x costs, FAIL 10 lockbox net>0
- **P6** (no pass, 6/10): FAIL 1 net>0 and Sharpe>BTC, FAIL 2 DSR>=0.95 (N=87), FAIL 3 PBO<0.5, OK 4 CPCV>=60% paths positive, OK 5 >=30 trades (or rebalances), OK 6 maxDD no worse than BTC, OK 7 gross edge/trip>=0.60% (n/a for continuous P3), FAIL 8 Sharpe>95th pct random timing, OK 9 net>0 at 2x costs, OK 10 lockbox net>0

## P1 members (appendix, each counted as a trial)
| look-back | total | Sharpe | maxDD | trips |
|---|---|---|---|---|
| 5 | 107.6 % | 0.57 | -46.4 % | 3751 |
| 10 | 69.8 % | 0.44 | -55.9 % | 1984 |
| 20 | 306.8 % | 0.98 | -34.4 % | 1023 |
| 30 | 284.1 % | 0.95 | -28.8 % | 733 |
| 60 | 96.3 % | 0.54 | -41.5 % | 462 |
| 90 | 105.6 % | 0.57 | -50.7 % | 329 |
| 150 | 147.6 % | 0.68 | -41.7 % | 236 |
| 250 | 145.7 % | 0.69 | -37.3 % | 155 |
| 360 | 107.3 % | 0.59 | -41.3 % | 115 |

## Per calendar year (net, after fees)
| variant | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| P1 | 34.7 % | 72.8 % | -27.7 % | 35.0 % | 24.7 % | -9.8 % | -4.8 % |
| P2 | 29.5 % | 54.1 % | 0.0 % | 26.8 % | 12.0 % | -8.6 % | 14.3 % |
| P3 | 76.4 % | 25.4 % | -30.6 % | 83.8 % | 54.5 % | -8.5 % | -5.9 % |
| P4 | 194.2 % | 865.1 % | -53.3 % | 66.9 % | 81.2 % | -41.6 % | -5.7 % |
| P5 | 27.0 % | 66.2 % | -27.4 % | 34.9 % | 26.2 % | -9.4 % | -4.8 % |
| P6 | 5.0 % | 59.8 % | -16.4 % | 26.7 % | 19.5 % | -4.4 % | 25.6 % |
