# Research integrity report (Grand plan R6, R10, R11)

Report only. No official verdict, frozen config, MAIN row or LAB membership was changed. Every number below is read from `docs/backtests/results/grand_integrity.json` and `grand_s43_s44.json` (generator: `python -m research.grand.report`).

## Plain summary (Hinglish)

- 42 purani library strategies ko teen naye tests se guzara: Deflated Sharpe (kitni strategies try hui, uska hisaab), walk-forward folds, aur sakht cost model. **0 / 42** DSR test paas karti hain. Sakht costs ke baad **1 / 42** net positive hain; costs se pehle (gross) 19 / 42 positive thin.
- 0 / 42 strategies 70 % ya zyada walk-forward folds mein positive hain.
- Overfit-suspect (design mein theek, lockbox mein kharab): 1. Baaki zyada tar strategies design mein bhi kharab thin, isliye unhein 'overfit' nahi, seedha 'edge nahi hai' kehna sahi hai.
- Do nayi pre-registered strategies: **S43 = FAIL**, **S44 = FAIL**. Dono BTC buy-and-hold ke Sharpe ko nahi hara sakin aur DSR / PBO / walk-forward tests mein fail hui. Koi LAB-6 nahi bana (sirf PASS wali jaati).
- Costs bahut bada farq dalte hain: neeche fee-drag table dekhein.

## R6 method

- Data: stored trades of the 42 g1 strategies (`D:\sindhu_g1_run\trades`), window 2025-11-01 .. 2026-11-04, lockbox from 2026-08-01.
- Daily series: each trade's P&L on its exit day; strategy book = sum over coins / (1000 USD x coins traded).
- R4 costs: each trade re-costed with `research/execution.cost_per_side` (liquidity + volatility buckets + square-root impact; floor 0.15 % per side); only extra cost above the engine's own cost is added, never less.
- DSR: trials = 70 (every config ever opened in `LOCKBOX_REGISTER.json`). Main column: V[SR] = 1/(T-1), the variance of the Sharpe estimator under the null of no skill (SR0 = 0.1252 per day, about 2.39 annualised). Also computed: V[SR] = cross-sectional variance of the 42 per-day Sharpes (0.1735, SR0 = 1.00 per day): that bar is impossible to pass because the spread comes from cost drag, so it is shown only as 'DSR (x-sec)' in the JSON.
- PBO (CSCV, S = 16, 12,870 combinations) over the 42-strategy library: **0.000**. Meaning: picking the best in-sample strategy almost always picks one that is also above the median out-of-sample. That is NOT good news here: the ranking is driven by cost drag (low-frequency strategies lose less), and even the best strategy loses money. PBO measures selection stability, not profitability.
- Walk-forward: 6 consecutive ~2-month test folds (nothing is fitted; train = 0).

## R6 per strategy (sorted by Sharpe after R4 costs)

| strategy | TF | verdict | trades | Sharpe (R4) | max DD | DSR | WF folds + | gross | net (engine) | net (R4) | fee drag | overfit suspect |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ichimoku 15m Trailing-SL [Manual Build] | 15m | INCONCLUSIVE | 574 | 0.09 | -13.2 % | 0.008 | 0 % | 5.6 % | 3.2 % | 0.3 % | 42 % |  |
| Ichimoku 1h Trailing-SL [Manual Build] | 1h | INCONCLUSIVE | 337 | -0.10 | -7.2 % | 0.009 | 0 % | 1.1 % | 0.2 % | -0.9 % | 83 % |  |
| Ichimoku 1d Trailing-SL [Manual Build] | 1d | INCONCLUSIVE | 165 | -0.38 | -3.3 % | 0.009 | 0 % | -0.0 % | -0.4 % | -1.0 % | 2499 % | yes |
| Ichimoku 1d Indicator-Exit [Manual Build] | 1d | FAIL | 695 | -0.72 | -4.0 % | 0.001 | 33 % | 3.1 % | 1.1 % | -1.2 % | 64 % |  |
| Kotegawa Bear Market Reversal Strategy [Manual B | 15m | FAIL | 4960 | -4.13 | -32.6 % | 0.000 | 17 % | -10.8 % | -20.5 % | -32.6 % | 89 % |  |
| Range Breakout Volume Confirmation [Manual Build | 15m | FAIL | 3692 | -5.44 | -34.1 % | 0.001 | 0 % | -1.3 % | -14.6 % | -31.3 % | 1003 % |  |
| Dumb Money Concepts -- Confirmation Entry [Manua | 4h | FAIL | 2025 | -5.49 | -21.1 % | 0.000 | 0 % | 0.0 % | -9.2 % | -20.0 % | 138175 % |  |
| SMA-Alignment Strategy (Approximate - ZIP Indica | 1h | FAIL | 2660 | -5.79 | -16.3 % | 0.000 | 0 % | 1.1 % | -6.8 % | -16.3 % | 726 % |  |
| Dumb Money Concepts -- Combined Confirmation [Ma | 4h | FAIL | 1764 | -6.11 | -20.4 % | 0.000 | 0 % | -3.1 % | -11.2 % | -20.3 % | 260 % |  |
| Supply/Demand Zone Strategy [Manual Build] | 1h | FAIL | 618 | -6.84 | -7.9 % | 0.000 | 0 % | 0.2 % | -3.1 % | -7.6 % | 1950 % |  |
| HTF-LTF FVG/OB Confluence Entry [Manual Build] | 15m | FAIL | 14193 | -7.62 | -66.8 % | 0.005 | 0 % | 0.4 % | -31.3 % | -63.2 % | 8177 % |  |
| Ichimoku 5m Indicator-Exit [Manual Build] | 5m | FAIL | 165290 | -7.93 | -87.3 % | 0.000 | 0 % | -6.8 % | -63.4 % | -87.9 % | 832 % |  |
| Donchian LWTI Volume Confluence [Manual Build] | 15m | FAIL | 6749 | -9.80 | -44.6 % | 0.004 | 0 % | -4.3 % | -20.4 % | -42.0 % | 369 % |  |
| Order Block Trading (Strict) [Manual Build] | 1h | FAIL | 4882 | -9.81 | -36.6 % | 0.000 | 0 % | -1.9 % | -17.2 % | -34.7 % | 794 % |  |
| Daily Liquidity Scalping Strategy [Manual Build] | 1m | FAIL | 49964 | -10.80 | -86.9 % | 0.000 | 0 % | -4.9 % | -56.8 % | -86.9 % | 1050 % |  |
| Equal Highs/Lows Reversal [Manual Build] | 15m | FAIL | 19915 | -10.96 | -74.1 % | 0.000 | 0 % | -3.2 % | -40.7 % | -72.3 % | 1176 % |  |
| SAR + SMC (CISD Entry) [Manual Build] | 5m | INCONCLUSIVE | 319 | -11.18 | -5.6 % | 0.000 | 0 % | -0.1 % | -2.3 % | -5.6 % | 3620 % |  |
| Asian Range London Sweep [Manual Build] | 5m | FAIL | 3339 | -11.47 | -28.6 % | 0.000 | 0 % | -1.0 % | -13.6 % | -28.6 % | 1214 % |  |
| Heikin Ashi Trend Reversal [Manual Build] | 15m | FAIL | 1657 | -12.24 | -22.4 % | 0.000 | 0 % | 3.4 % | -8.0 % | -22.5 % | 336 % |  |
| Liquidity Sweep Multi-Confirmation [Manual Build | 5m | FAIL | 9267 | -12.41 | -65.5 % | 0.000 | 0 % | -6.2 % | -37.2 % | -64.1 % | 502 % |  |
| 9-20 EMA SMC Hybrid [Manual Build] | 15m | FAIL | 2296 | -13.01 | -29.8 % | 0.000 | 0 % | 1.9 % | -11.6 % | -29.8 % | 712 % |  |
| Liquidity Sweep + Engulfing Candle (Loose) [Manu | 5m | FAIL | 33459 | -13.58 | -86.1 % | 0.000 | 0 % | -8.5 % | -58.8 % | -86.1 % | 595 % |  |
| Ichimoku 1h Indicator-Exit [Manual Build] | 1h | FAIL | 16290 | -14.06 | -73.3 % | 0.000 | 0 % | -1.2 % | -45.9 % | -73.3 % | 3649 % |  |
| Ichimoku 15m Indicator-Exit [Manual Build] | 15m | FAIL | 59399 | -14.97 | -88.4 % | 0.000 | 0 % | 6.2 % | -62.1 % | -88.5 % | 1095 % |  |
| Previous High/Low Reversal [Manual Build] | 15m | FAIL | 18128 | -15.12 | -76.6 % | 0.000 | 0 % | -8.1 % | -45.3 % | -75.8 % | 458 % |  |
| FVG Pure + Inverse FVG (Structure) [Manual Build | 1h | FAIL | 20651 | -15.52 | -83.6 % | 0.000 | 0 % | 5.5 % | -48.3 % | -82.4 % | 970 % |  |
| Support/Resistance + Liquidity Sweep (Fixed-RR)  | 1h | FAIL | 8399 | -15.55 | -62.3 % | 0.000 | 0 % | -3.1 % | -33.8 % | -62.2 % | 986 % |  |
| Market Structure Shift Reversal [Manual Build] | 15m | FAIL | 11742 | -15.58 | -60.3 % | 0.001 | 0 % | -6.7 % | -31.7 % | -59.0 % | 375 % |  |
| Laxman Rekha 5-EMA Trigger-Candle Strategy [Manu | 5m | FAIL | 16356 | -15.71 | -75.0 % | 0.000 | 0 % | -1.1 % | -44.8 % | -75.3 % | 4164 % |  |
| Liquidity Sweep Reversal Strategy [Manual Build] | 15m | FAIL | 27531 | -17.70 | -84.2 % | 0.000 | 0 % | 0.6 % | -51.6 % | -84.0 % | 8412 % |  |
| 4-Hour Range Breakout-Retest [Manual Build] | 5m | FAIL | 14818 | -17.85 | -72.3 % | 0.000 | 0 % | -5.3 % | -43.3 % | -72.5 % | 716 % |  |
| Candle Range Theory (Strict) [Manual Build] | 1h | FAIL | 3614 | -18.44 | -41.1 % | 0.000 | 0 % | 0.9 % | -19.5 % | -41.1 % | 2299 % |  |
| Liquidity Sweep + Engulfing Candle (Strict) [Man | 5m | FAIL | 22015 | -18.62 | -82.9 % | 0.000 | 0 % | -3.7 % | -53.7 % | -82.9 % | 1349 % |  |
| OTE Liquidity Sweep Reversal [Manual Build] | 15m | FAIL | 16810 | -19.95 | -82.0 % | 0.000 | 0 % | 3.4 % | -51.2 % | -82.0 % | 1595 % |  |
| PDH/PDL Multi-Timeframe Reversal [Manual Build] | 5m | FAIL | 10593 | -20.29 | -72.5 % | 0.000 | 0 % | 0.7 % | -42.0 % | -72.5 % | 6303 % |  |
| Fixed Range Volume Profile -- Market Shape [Manu | 1h | FAIL | 24601 | -21.34 | -83.0 % | 0.000 | 0 % | -5.0 % | -53.6 % | -82.9 % | 974 % |  |
| FVG Momentum Pullback (Structure) [Manual Build] | 1h | FAIL | 10518 | -22.08 | -73.5 % | 0.000 | 0 % | 2.3 % | -40.2 % | -72.9 % | 1833 % |  |
| Fibonacci Golden Zone Retracement [Manual Build] | 1h | FAIL | 21151 | -23.70 | -82.2 % | 0.000 | 0 % | 4.2 % | -49.1 % | -82.0 % | 1269 % |  |
| Candlestick Pattern Reversal Strategy [Manual Bu | 15m | FAIL | 21195 | -24.48 | -82.1 % | 0.000 | 0 % | -12.3 % | -54.1 % | -82.0 % | 339 % |  |
| FVG Pure + Inverse FVG (Fixed 1:2) [Manual Build | 1h | FAIL | 23099 | -28.49 | -85.9 % | 0.000 | 0 % | 2.2 % | -55.1 % | -86.0 % | 2651 % |  |
| Liquidity Sweep + CISD (Pure Swing Variant) [Man | 5m | FAIL | 11090 | -29.51 | -71.6 % | 0.000 | 0 % | -1.6 % | -41.0 % | -71.6 % | 2474 % |  |
| Candle Range Theory (Loose) [Manual Build] | 1h | FAIL | 21933 | -32.41 | -85.2 % | 0.000 | 0 % | 7.3 % | -53.1 % | -85.3 % | 829 % |  |

Fee drag = (gross - net) / |gross|: the share of the gross result eaten by costs (above 100 % = costs turned a gain into a loss).

## R7-R10: pre-registered S43 and S44

Pre-registration: `docs/preregistration/S43_S44.md`, commit `c374108c7149` (original text committed first in f570557; amendment A1 before any data run). Code commit of the run: `44218d036f00`. Window 2019-08-01 .. 2026-10-31, daily data, R4 costs, account 10,000 USD. One run each, enforced by the lockbox register.

### GP-S43 - S43 relative-strength rotation: **FAIL**

Net: CAGR 7.4 %, Sharpe 0.44, max DD -73.8 %, trades 170, average exposure 58 %. Gross total 135.2 % vs net total 68.2 % (costs took 67.0 % of capital growth). BTC buy-and-hold: CAGR 32.4 %, Sharpe 0.77, max DD -76.6 %.

| # | criterion | result | pass |
|---|---|---|---|
| 1 | >= 50 trades | 170 | PASS |
| 2 | Sharpe > BTC buy-hold AND smaller max drawdown | sharpe 0.441, btc_sharpe 0.773, maxdd -0.738, btc_maxdd -0.766 | FAIL |
| 3 | DSR >= 0.95 (trials 44, amendment A1: V = 1/(T-1)) | 0.150 (original rule: 0.000, fail) | FAIL |
| 4 | PBO <= 0.20 (CSCV, S=16, 9 variants) | 0.569 | FAIL |
| 5 | walk-forward: positive in >= 70 % of 6-month folds | 0.500 | FAIL |
| 6 | >= 7 of 9 neighbours positive AND median Sharpe >= 50 % of frozen | positive 8, median_sharpe 0.577, frozen_sharpe 0.441 | PASS |

Neighbourhood (lookback, top_n): (60, 2) Sharpe 0.31 total -22 %; (60, 3) Sharpe 0.58 total 224 %; (60, 4) Sharpe 0.57 total 222 %; (90, 2) Sharpe 0.49 total 101 %; (90, 3) Sharpe 0.44 total 68 %; (90, 4) Sharpe 0.60 total 262 %; (120, 2) Sharpe 0.66 total 398 %; (120, 3) Sharpe 0.77 total 692 %; (120, 4) Sharpe 0.60 total 259 %.

Survivorship risk: YES (multi-coin universe chosen in 2026; see `docs/SURVIVORSHIP.md`).

### GP-S44 - S44 dip-in-uptrend: **FAIL**

Net: CAGR 4.3 %, Sharpe 0.48, max DD -11.4 %, trades 96, average exposure 5 %. Gross total 53.5 % vs net total 35.7 % (costs took 17.7 % of capital growth). BTC buy-and-hold: CAGR 32.4 %, Sharpe 0.77, max DD -76.6 %.

| # | criterion | result | pass |
|---|---|---|---|
| 1 | >= 50 trades | 96 | PASS |
| 2 | Sharpe > BTC buy-hold AND smaller max drawdown | sharpe 0.484, btc_sharpe 0.773, maxdd -0.114, btc_maxdd -0.766 | FAIL |
| 3 | DSR >= 0.95 (trials 44, amendment A1: V = 1/(T-1)) | 0.179 (original rule: 0.000, fail) | FAIL |
| 4 | PBO <= 0.20 (CSCV, S=16, 9 variants) | 0.749 | FAIL |
| 5 | walk-forward: positive in >= 70 % of 6-month folds | 0.643 | FAIL |
| 6 | >= 7 of 9 neighbours positive AND median Sharpe >= 50 % of frozen | positive 9, median_sharpe 0.414, frozen_sharpe 0.484 | PASS |

Neighbourhood (rsi_entry, sma_trend): (5, 150) Sharpe 0.41 total 21 %; (5, 200) Sharpe 0.57 total 31 %; (5, 250) Sharpe 0.40 total 18 %; (10, 150) Sharpe 0.44 total 31 %; (10, 200) Sharpe 0.48 total 36 %; (10, 250) Sharpe 0.41 total 29 %; (15, 150) Sharpe 0.35 total 27 %; (15, 200) Sharpe 0.32 total 25 %; (15, 250) Sharpe 0.31 total 23 %.

**Verdict in plain words:** both new strategies FAILED their pre-registered tests. S44 has a much smaller drawdown than BTC, but its return and Sharpe are lower and the deflated Sharpe is far below 0.95. S43 roughly matches BTC's drawdown with half its Sharpe. They are not re-tuned and not re-run. No LAB-6 wallet was created because nothing passed.

## R11 fee drag for LAB wallets

| wallet | fees paid (USD, paper) | open positions | closed trades | realised P&L |
|---|---|---|---|---|
| LAB-1 | 0.0000 | 0 | 0 | 0.0000 |
| LAB-2 | 0.0111 | 2 | 0 | 0.0000 |
| LAB-3 | 0.0071 | 2 | 0 | 0.0000 |
| LAB-4 | 0.0073 | 1 | 0 | 0.0000 |
| LAB-5 | 0.0000 | 0 | 0 | 0.0000 |

LAB wallets started on 2026-11-19; fees so far are entry fees of the first positions. Gross vs net per closed trade will fill in as trades close.

