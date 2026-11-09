# X7 fixed 1:2 exit pre-registration (owner question: "50 %+ win rate with 1:2, signals every day")

Written 2026-11-09 UTC **before any backtest of this exit**. Committed before the first run. Code: `research/r1/exits.py` (kind `fixed`), `research/r1/x7.py`.
Nothing below may change after results.

## Question
Can a fixed 1:2 stop/target on the best base rule give win rate >= 50 % AND positive expectancy after costs, with a signal most days?

## Base and exit
- Base: R1-TSM-F (TSMOM 1d vol-scaled + BTC 200-day filter), its 6-point grid, rules unchanged (PREREG.md).
- Exit `fixed` (decided at the close of day t, filled at the open of t+1, ATR = 14-day simple ATR at the entry close):
  stop = entry reference - k x ATR(entry); target = entry reference + 2 k x ATR(entry); exit when close <= stop or close >= target. Base exit also applies.
  k in {1.5, 2, 3}. Re-entry only after the base level went back to 0 (same rule as X1). Close-based, so the realised ratio can differ from 1:2.
- 6 base points x 3 k = **18 tests**, family `X7-TSMF-RR2`, ids `v4:X7-TSMF-RR2:<k>`.

## Pre-registered success bar (reported for every grid point, not only the best)
Target met only if OOS: win rate >= 50 %, realised average win / average loss >= 1.5, expectancy after fees and slippage > 0. Otherwise the answer is
"not achievable with this rule". Report also: trades per day, share of days with at least one entry signal, expectancy in R, random-entry percentile.

## Protocol and labels
Identical to R1/X1: evaluation 2019-01-01..2026-07-07, lockbox 2026-07-08..2026-11-04 NOT OPENED, costs 0.10 % + tiered slippage per side,
walk-forward 2y train / 1y test, BH FDR over the whole register, ROBUST impossible without the lockbox. Nothing is promoted or enabled.
Survivorship caveat of the 20-coin universe applies to every number.
