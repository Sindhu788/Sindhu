# M2 chart-concept hypotheses: pre-registration (master plan V4, section 6, COULD)

Written 2026-11-09 UTC **before any backtest of these concepts**; committed before the first run (commit recorded in each result file
and register row). Code: `research/concepts_v4/detectors.py` (pure, closed-candle-only detectors with unit tests on synthetic
candles) and `research/concepts_v4/run_m2.py`. Nothing below may change after results. **SHADOW ONLY:** nothing is wired into the
live engine, no trade is ever opened, no "concept seen" table is written (the chart agent may call `detect_all` itself).

## Data and window
- Binance spot candles from the stored dataset via `research.universe_v3.load` (lockbox guard): 15m, 1h, 4h, development window
  2025-11-01 .. 2026-07-08. Lockbox 2026-07-08 .. 2026-11-04 **NOT OPENED**. Only ~8 months of intraday data exist.
- Universe: top 10 of docs/strategies_v3/UNIVERSE_RANKING.json (dev-window dollar volume). Costs per side: fee 0.10 % + slippage
  0.05 % (>= 100 M USDT average daily volume) or 0.10 % (below).
- Entry timeframe is **15m, not 1m/5m**: 1m/5m for 10 coins x 10 concepts is too heavy for the laptop run.

## One hypothesis per concept (10 tests, ids `v4:M2-<CONCEPT>:0`, no parameter grid)
Bias: last CLOSED 4h bar has market-structure trend +1 (swings k = 3). Setup: the concept's bullish event on a closed 1h bar.
Breakout-type concepts (BOS, CHOCH, DBL_BOTTOM, RANGE_BRK, TRIANGLE) also need volume >= average of the previous 20 1h bars.
Entry: the first of the next 8 closed 15m bars that closes up and above the 1h setup close -> fill at the next 15m open.
Exit: stop entry - 1.5 x ATR14(1h), target entry + 3 x ATR14(1h) (2R), time stop 96 15m bars; stop first when both touched in a bar.
One position per coin; each trade = 10 % of equity for the equity curve.

| Concept | Bullish event (detector) |
|---|---|
| BOS | close above the last confirmed swing high while the 1h trend is already up |
| CHOCH | close above the last confirmed swing high while the 1h trend was down/none |
| SR_BOUNCE | low within 0.5 x ATR of a support cluster (>= 2 swing touches within 0.5 x ATR, last 150 bars), close above it |
| SWEEP | low below the last swing low, close back above it |
| OB | retest (within 50 bars) of the last down candle before a bullish BOS/CHoCH, close above its low |
| FVG | retest (within 30 bars) of a bullish fair value gap (low[j] > high[j-2]), close above the gap bottom |
| BRK_RETEST | close above the 20-bar high, then within 10 bars a low back to the level (+0.25 ATR) and close above it |
| DBL_BOTTOM | two swing lows within 0.5 x ATR, >= 5 bars apart, then close above the neckline (within 40 bars) |
| RANGE_BRK | previous 30 bars span <= 4 x ATR, close above the range high |
| TRIANGLE | last two swing highs falling and last two swing lows rising, then close above the last swing high (within 30 bars) |
Double top is detected for the chart only (bearish; long-only spot never trades it).

## Evaluation and labels (R2 / R3)
- Walk-forward windows of research/walk_forward_v3 (train 4 m / test 2 m, purge = max hold): OOS = the test windows (Mar..Jun 2026),
  IS = before. No grid, so nothing is chosen; overfit flag = OOS PF < 1 while IS PF >= 1.3, or OOS PF < 0.6 x IS PF.
- Benchmarks: BTC buy-and-hold over the OOS period (same costs); 1,000 random-entry runs (same trades per coin + holding times, 15m bars).
- p-value: one-sided random-entry p on total net return over the whole dev window; BH FDR q = 0.05 over the whole register.
- Monte Carlo 10,000 reshuffles; reproducibility hashes in every file.
- Labels as R1: TOO EARLY (< 30 OOS trades or evidence missing), NO EDGE DEMONSTRATED (OOS <= 0 or beats neither benchmark),
  ROBUST (needs the lockbox -> impossible here), else PROMISING BUT FRAGILE.
