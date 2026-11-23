# BACKTEST ALL RESULTS (Grand Phase 1)

Generated 2026-11-17 14:46 UTC. Data: Binance spot 1m candles (UTC) 2025-11-01 .. 2026-11-04 (version in docs/backtests/frozen/g1_*.json).
Design = entries 2025-11-01 .. 2026-07-31, LOCKBOX = 2026-08-01 .. 2026-11-04 (opened once per strategy and frozen config: docs/backtests/LOCKBOX_REGISTER.json).
Costs: the engine cost model (commission 0.10 % + spread + slippage per side, at least 0.14 % per side), next-candle entry, closed candles only. Paper trading only.

## Coverage

Coins finished per strategy: [25, 26, 27, 31, 49]. PARTIAL = not every coin finished before the compute cap (coins are processed most liquid first).

## Verdicts

PASS 0 | FAIL 38 | INCONCLUSIVE 4 | NOT RUN 0

| ST | id | strategy | TF | design trades | design PF | lockbox trades | win % | PF | exp R | avg RR | max DD R | beats random % | verdict | cfg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ST3 | 0897eb126593 | 4-Hour Range Breakout-Retest [Manual Build] | 5m | 5800 | 0.77 | 1998 | 31.9 | 0.76 | -0.215 | 1.54 | 434.7 | 7.7 | **FAIL** | f93482f7414d |
| ST4 | 86ceac60820b | 9-20 EMA SMC Hybrid [Manual Build] | 15m | 733 | 0.66 | 284 | 36.6 | 0.84 | -0.128 | 1.45 | 46.9 | 92.2 | **FAIL** | 31d1d0eafed2 |
| ST5 | 480cc42075a4 | Asian Range London Sweep [Manual Build] | 5m | 1311 | 0.78 | 459 | 30.1 | 0.66 | -0.276 | 1.53 | 134.4 | 15.1 | **FAIL** | 489f10580c77 |
| ST6 | 2f6ff7755c8f | Candle Range Theory (Loose) [Manual Build] | 1h | 8890 | 0.64 | 3076 | 35.3 | 0.73 | -0.261 | 1.25 | 824.8 | 99.8 | **FAIL** | 55ca5144ef8a |
| ST7 | eba4cc77ee31 | Candle Range Theory (Strict) [Manual Build] | 1h | 1422 | 0.63 | 461 | 35.4 | 0.69 | -0.257 | 1.25 | 122.1 | 87.4 | **FAIL** | 940287270266 |
| ST8 | 1be394d92302 | Candlestick Pattern Reversal Strategy [Manual Bu | 15m | 8906 | 0.62 | 2283 | 39.3 | 0.64 | -0.253 | 0.97 | 622.7 | 22.7 | **FAIL** | f7bb786cbb29 |
| ST9 | b36687e8401a | Daily Liquidity Scalping Strategy [Manual Build] | 1m | 17000 | 0.73 | 6384 | 45.0 | 0.70 | 0.215 | 1.63 | 327.2 | 100.0 | **FAIL** | c4eafdeedea7 |
| ST10 | 0113516effdb | Donchian LWTI Volume Confluence [Manual Build] | 15m | 5232 | 0.48 | 1517 | 54.4 | 0.65 | -0.135 | 0.53 | 319.0 | 26.7 | **FAIL** | 7213914a6ddc |
| ST11 | c502890cdef2 | Dumb Money Concepts -- Combined Confirmation [Ma | 4h | 625 | 0.67 | 285 | 17.9 | 0.74 | -0.265 | 3.35 | 82.4 | 22.9 | **FAIL** | 6e630799c8db |
| ST12 | 2d7299c7a197 | Dumb Money Concepts -- Confirmation Entry [Manua | 4h | 768 | 0.85 | 311 | 19.0 | 0.88 | -0.118 | 3.74 | 95.7 | 56.0 | **FAIL** | 729abc6de182 |
| ST13 | 74c3a80238d4 | Equal Highs/Lows Reversal [Manual Build] | 15m | 8383 | 0.61 | 2271 | 46.0 | 0.71 | -0.127 | 0.89 | 521.0 | 85.1 | **FAIL** | 52964dacd61f |
| ST14 | e2d090ed4ff4 | Fibonacci Golden Zone Retracement [Manual Build] | 1h | 9092 | 0.65 | 2721 | 35.6 | 0.73 | -0.256 | 1.20 | 758.9 | 31.9 | **FAIL** | c9d42bd3c3e9 |
| ST15 | 433942cfbbe0 | Fixed Range Volume Profile -- Market Shape [Manu | 1h | 10406 | 0.58 | 3294 | 40.1 | 0.68 | -0.271 | 0.91 | 909.6 | 89.8 | **FAIL** | 6fa07ef835f5 |
| ST16 | df643d86c987 | FVG Momentum Pullback (Structure) [Manual Build] | 1h | 4107 | 0.61 | 1330 | 30.5 | 0.53 | -0.387 | 1.22 | 514.3 | 36.0 | **FAIL** | 1e2b2abfbbb1 |
| ST17 | edb442d731aa | FVG Pure + Inverse FVG (Fixed 1:2) [Manual Build | 1h | 8791 | 0.62 | 2890 | 31.8 | 0.61 | -0.355 | 1.28 | 1029.6 | 61.7 | **FAIL** | 8b1b890f20e0 |
| ST18 | 7c8a8f40ce2a | FVG Pure + Inverse FVG (Structure) [Manual Build | 1h | 8628 | 0.61 | 2874 | 36.8 | 0.54 | -0.326 | 0.90 | 965.6 | 94.8 | **FAIL** | 05045a9d780c |
| ST19 | e25028146948 | Heikin Ashi Trend Reversal [Manual Build] | 15m | 560 | 0.74 | 232 | 25.0 | 0.56 | -0.427 | 1.64 | 106.3 | 34.0 | **FAIL** | da979f6da9bf |
| ST20 | 45040c58cf5a | HTF-LTF FVG/OB Confluence Entry [Manual Build] | 15m | 7195 | 0.61 | 792 | 48.0 | 0.94 | 0.089 | 1.29 | 202.3 | 86.9 | **FAIL** | 12c1583c6110 |
| ST21 | 04598eaca214 | Ichimoku 15m Indicator-Exit [Manual Build] | 15m | 28250 | 0.52 | 9953 | 21.8 | 0.50 | -0.265 | 1.75 | 2638.4 | 82.7 | **FAIL** | 1d09845f47e2 |
| ST22 | beab3636067e | Ichimoku 15m Trailing-SL [Manual Build] | 15m | 213 | 1.84 | 44 | 13.6 | 2.40 | 1.241 | 14.31 | 43.4 | 77.5 | **INCONCLUSIVE** | 37c85345a15e |
| ST23 | d781b37694ef | Ichimoku 1d Indicator-Exit [Manual Build] | 1d | 255 | 1.24 | 97 | 27.8 | 1.17 | 0.105 | 3.01 | 24.4 | 37.7 | **FAIL** | c853589f2385 |
| ST24 | 8d94d5ee403f | Ichimoku 1d Trailing-SL [Manual Build] | 1d | 45 | 1.36 | 20 | 25.0 | 0.86 | -0.126 | 2.51 | 14.7 | 6.9 | **INCONCLUSIVE** | 1686b8fdf02c |
| ST25 | ca0777badd9f | Ichimoku 1h Indicator-Exit [Manual Build] | 1h | 6295 | 0.64 | 2029 | 25.6 | 0.74 | -0.174 | 2.01 | 355.3 | 100.0 | **FAIL** | cd909b8d769b |
| ST26 | 770d68250de1 | Ichimoku 1h Trailing-SL [Manual Build] | 1h | 113 | 1.11 | 18 | 38.9 | 3.30 | 1.524 | 5.16 | 12.0 | 73.6 | **INCONCLUSIVE** | 6f718f771df7 |
| ST27 | 86a1e5062c20 | Ichimoku 5m Indicator-Exit [Manual Build] | 5m | 65724 | 0.37 | 23198 | 16.2 | 0.28 | -0.339 | 1.56 | 7861.4 | 7.6 | **FAIL** | d0aa66f52c9f |
| ST28 | 6c9dddb14b67 | Kotegawa Bear Market Reversal Strategy [Manual B | 15m | 2061 | 0.72 | 340 | 28.5 | 0.98 | -0.011 | 2.47 | 120.5 | 2.7 | **FAIL** | b12089f12835 |
| ST29 | 1f43468bb6af | Laxman Rekha 5-EMA Trigger-Candle Strategy [Manu | 5m | 7035 | 0.75 | 2227 | 25.3 | 0.76 | -0.188 | 2.31 | 437.8 | 54.3 | **FAIL** | 273d77696161 |
| ST30 | 872544b77a57 | Liquidity Sweep + CISD (Pure Swing Variant) [Man | 5m | 4619 | 0.61 | 1517 | 39.0 | 0.66 | -0.263 | 0.99 | 442.5 | 66.9 | **FAIL** | 9c74b01bd0a7 |
| ST31 | 96f7cb9100f0 | Liquidity Sweep + Engulfing Candle (Loose) [Manu | 5m | 13430 | 0.65 | 4765 | 32.0 | 0.67 | -0.300 | 1.36 | 1460.9 | 18.1 | **FAIL** | 290e280a3004 |
| ST32 | 594c16205e7f | Liquidity Sweep + Engulfing Candle (Strict) [Man | 5m | 8586 | 0.64 | 3028 | 33.0 | 0.74 | -0.266 | 1.38 | 821.9 | 82.5 | **FAIL** | 8f4eb57b1085 |
| ST33 | bddde91aee6d | Liquidity Sweep Multi-Confirmation [Manual Build | 5m | 3500 | 0.74 | 1340 | 19.1 | 0.53 | -0.450 | 2.29 | 645.6 | 0.3 | **FAIL** | ec48d954fd96 |
| ST34 | 59978271c6ce | Liquidity Sweep Reversal Strategy [Manual Build] | 15m | 11235 | 0.72 | 3024 | 45.1 | 0.77 | -0.153 | 0.91 | 497.2 | 77.8 | **FAIL** | 80b6d02396d8 |
| ST35 | 87c0c79ac0cb | Market Structure Shift Reversal [Manual Build] | 15m | 5046 | 0.66 | 1691 | 50.3 | 0.66 | -0.183 | 0.61 | 325.8 | 60.7 | **FAIL** | 33705d54808e |
| ST36 | 52c6ab43fd4a | Order Block Trading (Strict) [Manual Build] | 1h | 2169 | 0.65 | 657 | 43.4 | 0.72 | -0.162 | 0.93 | 112.0 | 55.8 | **FAIL** | a1e041edd6fe |
| ST37 | 1e0a42397286 | OTE Liquidity Sweep Reversal [Manual Build] | 15m | 6692 | 0.68 | 2280 | 22.3 | 0.55 | -0.433 | 1.97 | 1065.6 | 8.7 | **FAIL** | cfd0a02f8688 |
| ST38 | 7775cebf0fd3 | PDH/PDL Multi-Timeframe Reversal [Manual Build] | 5m | 4136 | 0.69 | 1410 | 26.2 | 0.72 | -0.281 | 1.97 | 403.1 | 87.1 | **FAIL** | b6c5eb66fc7a |
| ST39 | 62e44ad0fa92 | Previous High/Low Reversal [Manual Build] | 15m | 7874 | 0.63 | 1945 | 41.3 | 0.78 | -0.179 | 1.01 | 413.0 | 87.6 | **FAIL** | b79706108233 |
| ST40 | 8a048e8a2224 | Range Breakout Volume Confirmation [Manual Build | 15m | 1383 | 0.60 | 275 | 47.3 | 0.99 | -0.044 | 1.02 | 61.1 | 74.4 | **FAIL** | 98115db81618 |
| ST41 | f4bfea4e22e0 | SAR + SMC (CISD Entry) [Manual Build] | 5m | 114 | 0.31 | 28 | 42.9 | 0.71 | -0.139 | 1.00 | 9.8 | 72.3 | **INCONCLUSIVE** | c79cbc4077aa |
| ST42 | 99fbf2454f8a | SMA-Alignment Strategy (Approximate - ZIP Indica | 1h | 609 | 0.84 | 704 | 37.2 | 0.89 | -0.068 | 1.50 | 85.7 | 92.8 | **FAIL** | eb288ff7addb |
| ST43 | 4334392c8c67 | Supply/Demand Zone Strategy [Manual Build] | 1h | 245 | 0.86 | 79 | 15.2 | 0.50 | -0.498 | 2.80 | 41.3 | 15.4 | **FAIL** | d6c10d508ec7 |
| ST44 | e636f066f17e | Support/Resistance + Liquidity Sweep (Fixed-RR)  | 1h | 3221 | 0.62 | 993 | 44.3 | 0.68 | -0.225 | 0.82 | 281.3 | 36.6 | **FAIL** | e75de5fc5503 |

## Top 5 / Bottom 5 by lockbox profit factor (50+ lockbox trades)

| ST | strategy | PF | trades | verdict |
|---|---|---|---|---|
| ST23 (best) | Ichimoku 1d Indicator-Exit [Manual Build] | 1.17 | 97 | FAIL |
| ST40 (best) | Range Breakout Volume Confirmation [Manual Build | 0.99 | 275 | FAIL |
| ST28 (best) | Kotegawa Bear Market Reversal Strategy [Manual B | 0.98 | 340 | FAIL |
| ST20 (best) | HTF-LTF FVG/OB Confluence Entry [Manual Build] | 0.94 | 792 | FAIL |
| ST42 (best) | SMA-Alignment Strategy (Approximate - ZIP Indica | 0.89 | 704 | FAIL |
| ST27 (worst) | Ichimoku 5m Indicator-Exit [Manual Build] | 0.28 | 23198 | FAIL |
| ST21 (worst) | Ichimoku 15m Indicator-Exit [Manual Build] | 0.50 | 9953 | FAIL |
| ST43 (worst) | Supply/Demand Zone Strategy [Manual Build] | 0.50 | 79 | FAIL |
| ST16 (worst) | FVG Momentum Pullback (Structure) [Manual Build] | 0.53 | 1330 | FAIL |
| ST33 (worst) | Liquidity Sweep Multi-Confirmation [Manual Build | 0.53 | 1340 | FAIL |

## What was NOT run (and why)

- 79 library strategies are archived variants of the 42 above (same idea, other parameters): not run, would only add overfitting risk.
- 33 non-archived library strategies are outside the Prompt 4 validation protocol and heavy for this engine (Python per-bar loop): NOT RUN, listed in docs/GRAND_PREFLIGHT.md.
- ST-PB4H / ST-BR4H (ST1, ST2): already tested with their own frozen protocol, see the Results page and docs/PHASE2_REPORT.md.
- V3 ST01-ST10, V4 R1 and M2 chart concepts: earlier results are reused as they are, their lockbox was NOT opened again here.
- Every number above comes from a PARTIAL run (see Coverage); a full-coin run needs about 3 more hours of compute and was cut by the 90-minute cap.

## What we learned

- 42 library strategies were run over the full year on the most liquid coins first (coins finished per strategy: 25 to 49 of 49 with data; the rest hit the compute cap, so results are PARTIAL): PASS 0, FAIL 38, INCONCLUSIVE 4 (rule: >= 50 lockbox trades, PF >= 1.2, expectancy > 0, beats 90 % of random entries).
- Of the 38 strategies with at least 50 lockbox trades, 1 had a lockbox profit factor of 1.0 or more after costs; the median was 0.71.
- Market regime: design period BTC -42.88 % (DOWN), 0.7 % of days above the 200-day average; lockbox BTC 28.14 % (UP), 81.2 % of days above.
- Does BTC below its 200-day average explain weak results? Whole year, per strategy (30+ trades on both sides): 21 of 39 strategies had a higher profit factor on trades taken while BTC was ABOVE the 200-day average than while it was below.
- Every strategy took trades in the design period: the library strategies have no BTC filter, so their results are not empty because of a regime filter (the empty design result of ST-PB4H / ST-BR4H came from their own BTC >= 200-day gate).
- Evidence, not proof: the same one year of data served as design and lockbox, several strategies were also examined on the older development window (to 2026-09-01) in the earlier protocol, and PASS would only make a strategy a CANDIDATE: MAIN_WALLET still needs the Prompt 1 validation and the forward test.
