# Strategy scorecard (GGM R1 + R2) - generated 2026-11-20 09:58 UTC

> Report only. This scorecard never changes MAIN eligibility, an official verdict, a frozen config or LAB membership. A strategy can reach MAIN only through a new pre-registered test.

**Strategies passing all tests: 0 / 45.** After fees = cost per side max(engine cost, 0.10 % fee + 0.05 % slippage).
Two groups with different windows: compare inside a group only. Sorted best -> worst after fees.

## Daily-allocation strategies (S-A-vt, S43, S44) - day-based win % / RR / PF

| strategy | verdict | window | rebalances | win % (after) | total before | total after | avg RR | PF | max DD | Sharpe | vs BTC | DSR | PBO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S-A-vt (forward test) | ROBUST | 2018-03-06..2026-10-31 | 369 | 52.73 | 1692.62 % | 1472.16 % | 1.16 | 1.30 | -35.78 % | 1.21 | 897.76 % | 0.88 | -- |
| S43 | FAIL | 2019-08-01..2026-10-30 | 170 | 52.58 | 135.21 % | 68.21 % | 0.98 | 1.09 | -73.76 % | 0.44 | -598.15 % | 0.15 | 0.57 |
| S44 | FAIL | 2019-08-01..2026-10-30 | 96 | 54.80 | 53.46 % | 35.73 % | 1.08 | 1.31 | -11.43 % | 0.48 | -630.63 % | 0.18 | 0.75 |

## 42 library strategies (2025-11-01 .. 2026-11-04, multi-coin, 1000 USD per coin) - trade-based

| # | strategy | TF | verdict | trades | win % | total before | total after | avg RR | PF | max DD | Sharpe | vs BTC | DSR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Ichimoku 15m Trailing-SL [Manual Build] | 15m | INCONCLUSIVE | 574 | 8.19 | 5.59 % | 3.21 % | 15.31 | 1.36 | -10.92 % | 0.27 | 32.63 % | 0.01 |
| 2 | Ichimoku 1d Indicator-Exit [Manual Build] | 1d | FAIL | 695 | 30.22 | 3.05 % | 1.07 % | 2.59 | 1.12 | -2.36 % | 0.65 | 30.49 % | 0.03 |
| 3 | Ichimoku 1h Trailing-SL [Manual Build] | 1h | INCONCLUSIVE | 337 | 13.35 | 1.11 % | 0.19 % | 6.91 | 1.06 | -6.22 % | 0.06 | 29.60 % | 0.01 |
| 4 | Ichimoku 1d Trailing-SL [Manual Build] | 1d | INCONCLUSIVE | 165 | 17.58 | -0.02 % | -0.44 % | 4.04 | 0.86 | -2.83 % | -0.16 | 28.97 % | 0.01 |
| 5 | SAR + SMC (CISD Entry) [Manual Build] | 5m | INCONCLUSIVE | 319 | 38.24 | -0.06 % | -2.30 % | 0.64 | 0.39 | -2.30 % | -5.71 | 27.11 % | 0.00 |
| 6 | Supply/Demand Zone Strategy [Manual Build] | 1h | FAIL | 618 | 23.14 | 0.17 % | -3.11 % | 2.42 | 0.73 | -3.65 % | -2.96 | 26.30 % | 0.00 |
| 7 | SMA-Alignment Strategy (Approximate - ZIP Indica | 1h | FAIL | 2660 | 35.90 | 1.09 % | -6.90 % | 1.42 | 0.80 | -7.73 % | -2.40 | 22.51 % | 0.00 |
| 8 | Heikin Ashi Trend Reversal [Manual Build] | 15m | FAIL | 1657 | 27.70 | 3.36 % | -8.07 % | 1.87 | 0.71 | -8.20 % | -4.66 | 21.34 % | 0.00 |
| 9 | Dumb Money Concepts -- Confirmation Entry [Manua | 4h | FAIL | 2025 | 17.78 | 0.01 % | -9.25 % | 3.47 | 0.75 | -10.99 % | -2.52 | 20.16 % | 0.00 |
| 10 | Dumb Money Concepts -- Combined Confirmation [Ma | 4h | FAIL | 1764 | 15.99 | -3.10 % | -11.21 % | 3.45 | 0.66 | -11.36 % | -3.40 | 18.20 % | 0.00 |
| 11 | 9-20 EMA SMC Hybrid [Manual Build] | 15m | FAIL | 2296 | 34.58 | 1.90 % | -11.72 % | 1.27 | 0.67 | -11.83 % | -5.60 | 17.70 % | 0.00 |
| 12 | Asian Range London Sweep [Manual Build] | 5m | FAIL | 3339 | 32.82 | -1.04 % | -13.79 % | 1.48 | 0.72 | -14.06 % | -5.31 | 15.62 % | 0.00 |
| 13 | Range Breakout Volume Confirmation [Manual Build | 15m | FAIL | 3692 | 41.85 | -1.32 % | -14.73 % | 0.82 | 0.59 | -18.84 % | -2.55 | 14.68 % | 0.01 |
| 14 | Order Block Trading (Strict) [Manual Build] | 1h | FAIL | 4882 | 40.99 | -1.92 % | -17.53 % | 0.95 | 0.66 | -20.19 % | -4.32 | 11.89 % | 0.00 |
| 15 | Candle Range Theory (Strict) [Manual Build] | 1h | FAIL | 3614 | 33.65 | 0.89 % | -19.77 % | 1.20 | 0.61 | -20.16 % | -8.51 | 9.64 % | 0.00 |
| 16 | Kotegawa Bear Market Reversal Strategy [Manual B | 15m | FAIL | 4960 | 22.36 | -10.81 % | -20.55 % | 2.55 | 0.73 | -20.76 % | -2.51 | 8.87 % | 0.00 |
| 17 | Donchian LWTI Volume Confluence [Manual Build] | 15m | FAIL | 6749 | 52.08 | -4.34 % | -20.95 % | 0.47 | 0.51 | -24.60 % | -4.47 | 8.46 % | 0.01 |
| 18 | HTF-LTF FVG/OB Confluence Entry [Manual Build] | 15m | FAIL | 14193 | 47.11 | 0.39 % | -32.09 % | 0.66 | 0.59 | -38.93 % | -3.15 | -2.68 % | 0.01 |
| 19 | Market Structure Shift Reversal [Manual Build] | 15m | FAIL | 11742 | 47.79 | -6.67 % | -32.32 % | 0.70 | 0.64 | -35.00 % | -7.33 | -2.90 % | 0.00 |
| 20 | Support/Resistance + Liquidity Sweep (Fixed-RR)  | 1h | FAIL | 8399 | 42.79 | -3.11 % | -34.26 % | 0.82 | 0.61 | -35.19 % | -7.74 | -4.84 % | 0.00 |
| 21 | Liquidity Sweep Multi-Confirmation [Manual Build | 5m | FAIL | 9267 | 20.85 | -6.17 % | -37.42 % | 2.50 | 0.66 | -40.06 % | -6.10 | -8.01 % | 0.00 |
| 22 | FVG Momentum Pullback (Structure) [Manual Build] | 1h | FAIL | 10518 | 30.72 | 2.32 % | -40.77 % | 1.28 | 0.57 | -42.35 % | -10.24 | -11.36 % | 0.00 |
| 23 | Equal Highs/Lows Reversal [Manual Build] | 15m | FAIL | 19915 | 43.64 | -3.19 % | -41.40 % | 0.76 | 0.58 | -45.78 % | -5.38 | -11.99 % | 0.01 |
| 24 | Liquidity Sweep + CISD (Pure Swing Variant) [Man | 5m | FAIL | 11090 | 38.33 | -1.59 % | -41.54 % | 0.95 | 0.59 | -41.76 % | -15.05 | -12.12 % | 0.00 |
| 25 | PDH/PDL Multi-Timeframe Reversal [Manual Build] | 5m | FAIL | 10593 | 25.04 | 0.68 % | -42.36 % | 1.93 | 0.65 | -42.67 % | -9.24 | -12.95 % | 0.00 |
| 26 | 4-Hour Range Breakout-Retest [Manual Build] | 5m | FAIL | 14818 | 32.51 | -5.31 % | -43.71 % | 1.52 | 0.73 | -43.40 % | -8.32 | -14.29 % | 0.00 |
| 27 | Laxman Rekha 5-EMA Trigger-Candle Strategy [Manu | 5m | FAIL | 16356 | 24.83 | -1.05 % | -45.14 % | 2.28 | 0.75 | -44.74 % | -8.23 | -15.72 % | 0.00 |
| 28 | Previous High/Low Reversal [Manual Build] | 15m | FAIL | 18128 | 40.69 | -8.11 % | -45.97 % | 0.90 | 0.61 | -47.83 % | -8.33 | -16.56 % | 0.00 |
| 29 | Ichimoku 1h Indicator-Exit [Manual Build] | 1h | FAIL | 16290 | 25.11 | -1.22 % | -46.01 % | 1.79 | 0.60 | -46.01 % | -7.46 | -16.59 % | 0.00 |
| 30 | FVG Pure + Inverse FVG (Structure) [Manual Build | 1h | FAIL | 20651 | 34.10 | 5.55 % | -49.09 % | 1.06 | 0.55 | -52.89 % | -6.93 | -19.68 % | 0.01 |
| 31 | Fibonacci Golden Zone Retracement [Manual Build] | 1h | FAIL | 21151 | 35.52 | 4.20 % | -49.75 % | 1.19 | 0.65 | -50.88 % | -12.80 | -20.33 % | 0.00 |
| 32 | OTE Liquidity Sweep Reversal [Manual Build] | 15m | FAIL | 16810 | 23.12 | 3.42 % | -51.70 % | 2.09 | 0.63 | -51.73 % | -10.39 | -22.28 % | 0.00 |
| 33 | Liquidity Sweep Reversal Strategy [Manual Build] | 15m | FAIL | 27531 | 45.82 | 0.62 % | -52.41 % | 0.82 | 0.69 | -53.65 % | -8.27 | -23.00 % | 0.00 |
| 34 | Candle Range Theory (Loose) [Manual Build] | 1h | FAIL | 21933 | 34.21 | 7.29 % | -53.71 % | 1.23 | 0.64 | -53.68 % | -17.81 | -24.30 % | 0.00 |
| 35 | Liquidity Sweep + Engulfing Candle (Strict) [Man | 5m | FAIL | 22015 | 31.79 | -3.70 % | -54.15 % | 1.37 | 0.64 | -54.28 % | -12.10 | -24.73 % | 0.00 |
| 36 | Fixed Range Volume Profile -- Market Shape [Manu | 1h | FAIL | 24601 | 37.71 | -4.99 % | -54.30 % | 0.97 | 0.58 | -54.95 % | -14.29 | -24.88 % | 0.00 |
| 37 | Candlestick Pattern Reversal Strategy [Manual Bu | 15m | FAIL | 21195 | 40.43 | -12.33 % | -54.71 % | 0.87 | 0.59 | -55.03 % | -14.06 | -25.30 % | 0.00 |
| 38 | FVG Pure + Inverse FVG (Fixed 1:2) [Manual Build | 1h | FAIL | 23099 | 31.68 | 2.16 % | -55.68 % | 1.26 | 0.58 | -55.56 % | -18.95 | -26.26 % | 0.00 |
| 39 | Daily Liquidity Scalping Strategy [Manual Build] | 1m | FAIL | 49964 | 45.20 | -4.94 % | -57.33 % | 0.85 | 0.70 | -57.43 % | -6.16 | -27.92 % | 0.00 |
| 40 | Liquidity Sweep + Engulfing Candle (Loose) [Manu | 5m | FAIL | 33459 | 32.48 | -8.46 % | -59.34 % | 1.33 | 0.64 | -59.45 % | -8.50 | -29.93 % | 0.00 |
| 41 | Ichimoku 15m Indicator-Exit [Manual Build] | 15m | FAIL | 59399 | 20.80 | 6.24 % | -62.31 % | 1.93 | 0.51 | -62.12 % | -9.64 | -32.90 % | 0.00 |
| 42 | Ichimoku 5m Indicator-Exit [Manual Build] | 5m | FAIL | 165290 | 15.87 | -6.80 % | -63.57 % | 1.89 | 0.36 | -62.76 % | -7.31 | -34.16 % | 0.00 |

Library PBO (CSCV, 42 strategies): 0.00 - measures selection stability, not profit.

## R2 fee-killers (positive before fees, negative after)

| strategy | TF | before | after | fees (% of capital) | fees = x times the gross profit |
|---|---|---|---|---|---|
| Ichimoku 15m Indicator-Exit [Manual Build] | 15m | 6.24 % | -62.31 % | 103.34 % | 16.60 x |
| Candle Range Theory (Loose) [Manual Build] | 1h | 7.29 % | -53.71 % | 83.97 % | 11.50 x |
| FVG Pure + Inverse FVG (Fixed 1:2) [Manual Build | 1h | 2.16 % | -55.68 % | 83.39 % | 38.60 x |
| OTE Liquidity Sweep Reversal [Manual Build] | 15m | 3.42 % | -51.70 % | 76.01 % | 22.20 x |
| FVG Pure + Inverse FVG (Structure) [Manual Build | 1h | 5.55 % | -49.09 % | 72.82 % | 13.10 x |
| Fibonacci Golden Zone Retracement [Manual Build] | 1h | 4.20 % | -49.75 % | 72.83 % | 17.30 x |
| Liquidity Sweep Reversal Strategy [Manual Build] | 15m | 0.62 % | -52.41 % | 74.75 % | 120.60 x |
| FVG Momentum Pullback (Structure) [Manual Build] | 1h | 2.32 % | -40.77 % | 54.62 % | 23.50 x |
| PDH/PDL Multi-Timeframe Reversal [Manual Build] | 5m | 0.68 % | -42.36 % | 55.72 % | 81.90 x |
| HTF-LTF FVG/OB Confluence Entry [Manual Build] | 15m | 0.39 % | -32.09 % | 39.06 % | 100.20 x |
| Candle Range Theory (Strict) [Manual Build] | 1h | 0.89 % | -19.77 % | 22.90 % | 25.70 x |
| 9-20 EMA SMC Hybrid [Manual Build] | 15m | 1.90 % | -11.72 % | 14.33 % | 7.50 x |
| Heikin Ashi Trend Reversal [Manual Build] | 15m | 3.36 % | -8.07 % | 11.73 % | 3.50 x |
| Dumb Money Concepts -- Confirmation Entry [Manua | 4h | 0.01 % | -9.25 % | 9.71 % | 971.00 x |
| SMA-Alignment Strategy (Approximate - ZIP Indica | 1h | 1.09 % | -6.90 % | 8.24 % | 7.60 x |
| Supply/Demand Zone Strategy [Manual Build] | 1h | 0.17 % | -3.11 % | 3.32 % | 19.50 x |

### By timeframe (library only)

| TF | strategies | positive before | positive after | fee-killed | avg fees (% of capital) |
|---|---|---|---|---|---|
| 1m | 1 | 0 | 0 | 0 | 79.65 % |
| 5m | 10 | 1 | 0 | 1 | 52.29 % |
| 15m | 14 | 7 | 1 | 6 | 40.56 % |
| 1h | 13 | 9 | 1 | 8 | 45.57 % |
| 4h | 2 | 1 | 0 | 1 | 9.22 % |
| 1d | 2 | 1 | 1 | 0 | 1.18 % |

## Plain words (Hinglish)

- Saari tests pass karne wali strategies: **0 / 45**. Ye report kisi strategy ko MAIN mein nahi bhejti.
- Fees se pehle 19 / 42 library strategies plus mein thin; fees ke baad 3 / 42.
- Chhote timeframe (1m / 5m / 15m) par trades bahut zyada, isliye fees sab munafa kha jaati hain.
- 'Pass' ka matlab: saare tests + forward test paas, yani MAIN ke qaabil. S-A-vt P13 research mein ROBUST hai aur backtest mein BTC se behtar dikhti hai, magar ye purana data hai; jab tak forward test (2027-02-15) poora na ho, isse pass nahi gina jata.
- S43 aur S44 fees ke baad bhi plus hain magar BTC se bahut peeche aur DSR / PBO tests mein fail.
