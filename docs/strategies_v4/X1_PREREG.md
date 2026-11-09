# X1 exits pre-registration (master plan V4, section 9 "X1 Exits")

Written 2026-11-09 UTC **before any backtest of these exit variants**. Committed before the first run; the commit is recorded in
each result file and register row. Code: `research/r1/exits.py`, `research/r1/x1.py`. Nothing below may change after results.

Honesty note: the two bases (R1-DON and R1-TSM-F) were picked by the coordinator AFTER the R1 results were seen (the two closest to
the bar). That selection is itself data snooping; it is counted in the register by the 108 new tests and stated in the summary.

## Bases (rules unchanged from docs/strategies_v4/PREREG.md)
- R1-DON Donchian breakout 1d, its 6-point grid.
- R1-TSM-F TSMOM 1d vol-scaled + BTC 200-day filter, its 6-point grid.

## Exit overlays (decided at the close of day t, filled at the open of t+1; ATR = 14-day simple average true range)
| Variant | Rule | Grid |
|---|---|---|
| TRAIL | exit when close < highest close since entry - k x ATR(t) | k in {2, 3, 4} |
| TIME | exit when >= N candles since entry and close <= entry reference (no progress) | N in {10, 20, 40} |
| PTP | initial stop = entry - k x ATR(entry); at close >= entry + 1R (R = k x ATR(entry)) sell 50 % and move the stop to break-even; rest exits on close < stop | k in {1.5, 2, 3} |
- Entry reference = close of the decision day. The base rule's own exit always applies too.
- After an overlay exit, re-entry needs the base level to go back to 0 and then above 0 again.
- If the ATR is not known yet, the overlay does nothing for that position.
- Each X1 family grid = 6 base points x 3 exit values = 18 tests; 6 families = **108 tests**, ids `v4:X1-<DON|TSMF>-<TRAIL|TIME|PTP>:<k>`
  (k order = base index major, exit value minor).

## Protocol and labels
Identical to R1 (PREREG.md): data 2018-01-01 warm-up, evaluation 2019-01-01..2026-07-07, lockbox 2026-07-08..2026-11-04 NOT OPENED,
costs 0.10 % + tiered slippage per side, walk-forward 2y train / 1y test with joint choice over the 18 points by train Sharpe,
BTC buy-and-hold + 1,000 random-entry runs, BH FDR over the whole register, Monte Carlo 10,000, R3 labels (ROBUST impossible
without the lockbox). Nothing is promoted or enabled.
