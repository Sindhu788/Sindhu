# Pre-registration: ST-PB4H (trend pullback) and ST-BR4H (breakout and retest), net 1:2

Written 2026-11-16 UTC **before any backtest of these two rules** and committed before the first run. Code: `research/p3/` (`rules.py`, `run_p3.py`). Nothing below changes after results. SHADOW only, whatever the result.
Paper trading only. The lockbox (from 2026-07-08) is NOT opened.

## Equivalent existing work (checked, not duplicated)
M2 `BRK_RETEST` (docs/strategies_v4/M2_BRK_RETEST_RESULT.md) uses a 4h bias / 1h setup / 15m entry and ATR-multiple exits; its entry timeframe and exits differ, so ST-BR4H is a different, 4h-only test. No existing 4h "pullback to EMA20" test exists. R1/X7 (daily TSMOM with fixed 1:2) is a different signal family. New register ids: `v4:ST-PB4H:<n>` and `v4:ST-BR4H:<n>`.

## Common rules (both)
- Long only. Coins: the 10 MAIN_WALLET allowlist coins (Prompt 1, docs/PROMPT1_COIN_UNIVERSE.md): BTC, ETH, SOL, ZEC, XRP, BNB, NEAR, TRX, ADA, AVAX (USDT, Binance candles from the stored dataset).
- Closed 4h candles only. Entry = open of the next 4h candle after the signal candle.
- Costs per side: fee 0.10 % + slippage 0.05 % -> round trip c = 0.30 %.
- Target distance = 2 x stop distance + 3 x c x entry. Net RR after costs = (2S + 3c - c)/(S + c) = 2.0 exactly (S = stop distance in price, c in price terms).
- Sizing: risk 1 % of equity per trade, position fraction = min(0.01 / stop%, 0.25) of equity (cap 25 % of equity per position, fixed in advance). One position per coin. After a stop-out: 2 candles cooldown.
- Daily bias required at signal time, from the last CLOSED daily candle: close > EMA50(1d) AND EMA20(1d) > EMA50(1d). Daily history comes from the R1 daily panel (2019 onwards, same lockbox guard) so the EMAs are warm.
- BTC regime (backtest approximation of gate F2): BTC last closed daily close >= SMA200(1d). The live F2 gate (market_state labels trending_down/volatile + BTC 200d) applies on top in live shadow journaling; the labels are not reproducible on stored history, so the backtest only replicates the 200-day part. This is a stated limitation.
- Exits: stop is checked first when both stop and target fall inside one candle; gap through the stop fills at the open; time stop at the close of the 30th candle after entry. ATR = Wilder ATR(14) on 4h.
- Skip the trade if stop distance > 2.5 x ATR (both strategies; the stop is never closer than 1.0 x ATR).
- Data: 4h candles 2025-11-01 .. 2026-07-07 (all that is stored). Signals before 2025-12-21 are not generated (EMA/ATR warm-up). OOS = the existing walk-forward test windows of `research/walk_forward_v3` (purge = 30 candles), IS = before them. Small sample: said in the report.

## ST-PB4H "Trend pullback"
- Setup (4h candle s closed): |close_s - EMA20(4h)| <= p x ATR14 AND RSI14 in [lo, hi].
- Trigger (candle t = s + 1): close_t > high_s. Signal at close of t, fill at open of t + 1.
- Stop: min(low of candles t-5..t) - 0.25 x ATR; if that is closer than 1.0 x ATR, use entry - 1.0 x ATR. Time stop 30 candles.
- Grid (4 tests): (lo,hi) in {(40,55), (35,50)} x p in {0.5, 0.75}.

## ST-BR4H "Breakout and retest"
- Breakout candle b: close_b > max(high of the previous L candles) AND volume_b >= 1.5 x mean(volume of the previous 20 candles). Level = that max high.
- Retest: within the next W candles (b+1..b+W) the first candle j with low_j <= level + 0.3 x ATR AND close_j > level. Signal at close of j, fill at open of j+1. Only the first retest per breakout.
- Stop: min(low of b+1..j) - 0.25 x ATR, never closer than 1.0 x ATR. Time stop 30 candles.
- Grid (4 tests): L in {20, 30} x W in {6, 10}.

## Evaluation (existing pipeline, unchanged)
- Per grid point: trades, win %, PF after costs, average R (net result / initial risk incl. costs), max drawdown of the 1 %-risk equity curve, BTC buy-and-hold (same period and costs), random-entry (1,000 runs), Monte Carlo reshuffle, walk-forward overfit flag, BH FDR over the whole register (8 new tests added).
- Class labels exactly as `research/concepts_v4/run_m2.py` (TOO EARLY < 30 OOS trades; NO EDGE DEMONSTRATED; PROMISING BUT FRAGILE; ROBUST impossible without the lockbox). The reported headline per strategy is its best grid point by **in-sample PF** (chosen before looking at OOS), but all 4 points are listed.
- **Owner goal, reported only (not a gate):** win rate >= 45 % at net RR 2.0 (break-even win rate at RR 2.0 is 33.3 %).
- Both strategies are SHADOW only. MAIN_WALLET eligibility is decided only by the existing validation-class rules (F1); nothing is promoted by this work.
