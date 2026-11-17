# Prompt 4 backtest results: ST-PB4H and ST-BR4H on 1 year of 1m data (49 coins)
Data: `D:/sindhu_data/candles/binance`, 1m, UTC, 2025-11-01 00:00 .. 2026-11-04 23:59, resampled to closed 4h/1d candles. Quality: 0 duplicates, 0 gaps (docs/PROMPT4_PREFLIGHT.md).
Design = 2025-11-03..2026-07-31 (BTC DOWN: -41.0 %, max DD -45.0 %, 0 % of days above its 200-day average). Lockbox = 2026-08-01..2026-11-04
(BTC UP: +28.1 %, 81 % of days above the 200-day average, BTC buy and hold +27.6 %, equal-weight buy and hold of 48 coins +46.7 % mean / +27.1 % median).
Frozen configs and results: `docs/backtests/frozen`, `docs/backtests/results`, register `docs/backtests/LOCKBOX_REGISTER.json`. Rules: docs/BACKTEST_RULES.md.

## Why Prompt 3 saw 0 trades (D1 check)
The explanation "stored 4h history was too short" is NOT confirmed. With a full year of data the pre-registered rule (daily bias + BTC >= 200-day average) still has
**0 design trades**, because BTC was below its 200-day average on every one of the 271 design days. Raw signals exist (e.g. BTC alone: 151 pullback, 34 breakout signals
over the year); the BTC filter blocks all of them in a falling market. Trades only appear in the lockbox, where BTC rose.

## Lockbox results (attempt 1, config A = pre-registered rule, opened once)
| Strategy | Lockbox trades | Win % | Profit factor | Expectancy R | Avg RR realised | Max DD (rough) | Beats random entry | Verdict |
|---|---|---|---|---|---|---|---|---|
| ST-PB4H (4h trend pullback) | 390 | 32.3 | 0.91 | -0.119 | 1.71 | -58.9 % | 3.3 % of random runs (worse than random) | **FAIL** |
| ST-BR4H (4h breakout + retest) | 271 | 35.8 | 1.049 | +0.032 | 1.89 | -36.2 % | 77.7 % of random runs (random mean PF 1.043) | **FAIL** |

Both samples are large enough (>= 50 trades) to conclude. ST-PB4H lost money after costs in a rising market. ST-BR4H is break-even: its small edge is
indistinguishable from random entries and October lost heavily (61 trades, 11.5 % win, -39.9 R). Both stay in SHADOW. Nothing was promoted.

## Design-only diagnostic (config B = same rules WITHOUT the BTC >= 200-day filter; lockbox NOT opened, attempt 2 kept in reserve)
Created only after the design period showed 0 trades for A. Design (BTC falling): ST-PB4H 232 trades, PF 0.91, win 34.9 %, expectancy -0.06 R; ST-BR4H 163 trades, PF 0.84, win 28.8 %,
expectancy -0.146 R. All 8 grid points had PF < 1 (best 0.91). No reason to open the lockbox for B; it is not a candidate.
Grid points were chosen by the frozen rule (best design PF, >= 30 design trades; none qualified for A so grid[0] was used).
