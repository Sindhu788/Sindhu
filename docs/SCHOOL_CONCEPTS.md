# SCHOOL CONCEPTS (class 1: how SINDHU sees a chart)

Code: `school/concepts.py`. Parameters: `school/config.json` (frozen by hash BEFORE any exam; a change = new version = new hash = counts as a new lockbox attempt). All detectors work on CLOSED candles, UTC. Every annotation has `confirmed_at` = the CLOSE time of the candle that makes it knowable; replay mode on the chart shows it only from that moment. Pivots (swings) are only known `pivot_n` (3) candles after they happen.

Order of classes (fixed): 1 Trend/regime, 2 Support/Resistance, 3 Liquidity sweep, 4 Order block, 5 Fair value gap, 6 Candlestick patterns.

| Class | Definition (fixed) | Judgement part and how we fixed it |
|---|---|---|
| 1 Regime | Last two confirmed swing highs AND swing lows: both higher = UP, both lower = DOWN, else SIDEWAYS. Plus close vs 50 / 200 SMA and volatility state (ATR% vs its median of the last 100 candles: > 1.5x high, < 0.6x low). BTC master filter = BTC daily close vs its 200-day SMA. | Swing size is the only judgement: fixed at 3 candles each side. |
| 2 Support / Resistance | Confirmed swing points clustered within 0.5 ATR (ATR at the time the pivot is confirmed). A cluster with >= 2 pivots is a level; strength = number of pivots; kind = resistance / support / both by majority. | Cluster tolerance fixed at 0.5 ATR. Level strength shown on the chart can only be trusted up to the replay time (touch times are stored). |
| 3 Liquidity sweep | A candle whose wick goes beyond a confirmed swing high (low) by >= 0.1 ATR and CLOSES back inside. Equal highs/lows (two pivots within 0.2 ATR) count double. Closing beyond the level removes it (breakout, not a sweep). Levels live max 60 candles. | "Which swing" = any confirmed pivot not yet broken by a close. |
| 4 Order block | Last opposite-colour candle before an impulse whose CLOSE breaks the last confirmed swing (BOS) with >= 1.5 ATR displacement from the lowest low (highest high) of the last 6 candles, and that candle's low (high) is not undercut by the impulse. Mitigated when price later trades back into the zone; invalidated when a candle closes through the far side. One OB per broken swing. | "Last opposite candle" and "impulsive" are fixed by the numbers above. |
| 5 Fair value gap | 3 candles where candle 3's low > candle 1's high (bullish) or candle 3's high < candle 1's low (bearish), gap >= 0.3 ATR. Zone = the gap. Touched when price enters it, filled when price trades through the far edge. | None beyond the 0.3 ATR minimum. |
| 6 Candlestick patterns | doji (body <= 10 % of range), hammer / shooting star (wick >= 2x body, opposite wick <= 35 % of range, after 4 candles of down / up drift), pin bar (wick >= 60 % of range and the nose pokes beyond the previous candle, closing back inside it), bullish / bearish engulfing (body >= 0.3 ATR and bigger than the previous), morning / evening star (small middle body <= 30 % of the first, close beyond the first candle's midpoint), inside bar. | Trend context for hammer / star = close 1 candle ago vs close 4 candles ago. |

Not claimed: these definitions are one reasonable, fixed reading of ideas that traders draw differently. A concept that fails its exam only means THIS definition failed.

## Trade rule used by exams (frozen in `school/config.json`, section `trade`)
Entry at the OPEN of the candle after the signal candle closes. Stop beyond the concept's own invalidation point (+0.1 ATR), target = 2.5 x the stop distance, exit at the close after 24 candles at the latest, stop first when stop and target are both inside one candle. Costs 0.15 % per side (0.1 % fee + 0.05 % slippage). A signal whose net RR (after costs) would be below 2.0 is answered WAIT.
