# Implementation notes for ST1-ST10 (written 8 Nov 2026, before any run on real data)

Code: `research/strategies_v3/st01.py .. st10.py` (+ `_ind.py`, `_ind2.py`), 65 tests on synthetic data (no look-ahead, next-bar-open
entries, stops, grids). These are the small choices the frozen specs and DECISIONS.md did not fix; they are now part of the frozen version.

Shared conventions: signals on CLOSED bars only; entry at the next bar's open; a stop that gaps fills at the open (min(open, stop)); if stop
and target are both inside one bar the STOP counts first; a target fills at the target price; a position open at the end of the data
closes at the last close ("end_of_data"); higher-timeframe filters use the last bar CLOSED at the entry bar's close; weekly rebalances
(ST2, ST6) signal on the Saturday daily candle (closes Sunday 00:00 UTC) and fill at the Sunday open; costs are applied later
(0.1 % + 0.05 % per side).

Per strategy (from the implementers' reports):
- ST1: trailing stop = highest close since entry - 3 x ATR(14) of the last closed bar; re-entry allowed after a stop if the entry condition
  holds again; regime flag btc_above_200d = close > SMA(200), False while undefined.
- ST2: return = close[i] / close[i - lookback] - 1 in bars; ties by symbol name; sizing stop 2 x ATR(14, 1d).
- ST3: time exit at the first 1h open >= entry + 24 h.
- ST4: squeeze tested on the bar before the signal bar vs bars i-120..i-1 (numpy linear percentile); volume average i-20..i-1; Bollinger
  population std; initial stop = entry - max(min(entry - mid, 2 ATR), 1 ATR).
- ST5: classic hl2 Supertrend with Wilder ATR(period), starting "down"; sizing stop = max(2 x ATR(14,4h), distance to the Supertrend line).
- ST6: 30 daily log returns, annualised sqrt(365); inverse-vol weights x f, sum <= 1; sizing stop 2 x ATR(14, 1d).
- ST7: pull-back measured on the 15m close; arming needs the 1h bias at the 15m close; armed for 8 x 15m after arming; a new arming
  restarts the count; disarm at the first 1m close with a false 1h bias; time stop at the first 1m open >= entry + 4 h.
- ST8: volume average excludes the signal bar; signal must close by range end + 3 h; first signal per session; trade skipped if the stop
  is not below the entry.
- ST9: N-day high / M-day low of the ratio from the previous candles (current excluded); trailing stop never moves down.
- ST10: VWAP from typical price, reset 00:00 UTC; sigma over the previous 96 bars (signal bar excluded); "new 24 h low" = low below the
  previous 96 lows on the signal bar or the 2 before; VWAP exit uses the VWAP known at the bar's open; time exit at bar entry + 12.
