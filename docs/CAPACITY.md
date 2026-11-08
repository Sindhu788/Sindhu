# Capacity check (master plan V3 X09)

Reporting only. It has no effect on live or wallet behaviour.

Run: `D:/sindhu_venv_bt/Scripts/python.exe tools/capacity_check.py [--out file.json]`

## What was measured
- Input: the ST1-ST10 job records in `D:/sindhu_runtime/st_v3_jobs` (status DONE, trades with entry and exit price). Records held
  trades for ST01, ST03, ST04, ST05, ST07, ST08, ST10. ST02, ST06 and ST09 had zero trades, so they are not reported.
- Per-trade return = exit / entry - 1, minus an **assumed** base round-trip cost of 0.30 % (0.1 % fee + 0.05 % slippage per side).
  The records contain no costs, so this is an assumption, not a measurement.
- Liquidity = median over the last 90 daily bars of `quote_volume / 1440` (an average 1-minute dollar volume) from
  `D:/sindhu_data/daily`. A strategy uses the median over the symbols it traded.
- Capacity = largest size in (10, 50, 100, 500, 1k, 5k, 10k, 50k, 100k, 500k, 1M USD) whose expectancy stays above zero after the
  extra X02 slippage cost (`risk_v3.capacity`, linear model, k = 10).

## Result (run of 2026-11-08)
| Strategy | Trades | Net expectancy per trade | Median 1m $ volume | Capacity |
|---|---|---|---|---|
| ST01 | 4 | -2.96 % | 777,960 | none |
| ST03 | 6666 | -0.28 % | 47,687 | none |
| ST04 | 421 | -0.34 % | 47,687 | none |
| ST05 | 295 | -0.44 % | 47,687 | none |
| ST07 | 14599 | -0.32 % | 116,674 | none |
| ST08 | 5076 | -0.29 % | 152,370 | none |
| ST10 | 1634 | -0.31 % | 60,644 | none |

"none" means the average trade is already below zero after the base costs, so no order size keeps expected value above zero. A
capacity number is only meaningful for a strategy that has an edge at small size; none of these does in this data (dev window).

## What was NOT measured
- The backtests were **not re-run** at different order sizes; recorded trades were re-priced. The backtest engine has no market-impact
  model, so repeating it would give the same trades. Re-pricing is equivalent for the cost model used.
- Real order-book depth, spread and intraday volume patterns (the 1-minute volume is a daily average, not the volume at the trade time).
- Only the `dev` window records were available; no out-of-sample window.
- Fee and slippage base values are assumptions; the X02 slope k = 10 is conservative, not calibrated.
