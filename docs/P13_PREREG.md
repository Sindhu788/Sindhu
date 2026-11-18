# P13 pre-registration (FROZEN before any 2017-2019 download or look). Paper only.
Hash is computed on the LF-normalised text (strip CR) and stored in `docs/P13_STATE.md`.

## Frozen candidate
S-A-vt exactly as P12 frozen config id `P12-SA-vt`, hash `f32140099158c1b3` (file `docs/backtests/frozen/p12_frozen.json`): BTC+ETH 50/50 slots; asset long if 60-day return > 0 AND close > SMA200, else cash; weights scaled by min(1, 0.40 / 30-day realised annualised vol of the portfolio) refreshed every Sunday close; trade at next open; rebalance when a signal flips or weekly. Costs 0.10% fee + 0.05% slippage per side (2x = 0.30%, 3x = 0.45%). No parameter may change. Code defaults of `research/p12/strategies.py` stay identical; new parameters are added with defaults equal to the frozen values.

## New unseen lockbox (opened ONCE per config via the P4 register, ids P13-SAVT-2018 and P13-SA-2018)
Window 2018-03-06 .. 2019-12-31. Reason: BTC and ETH spot daily data start 2017-08-17, so SMA200 and the 30d vol are first valid for decisions on 2018-03-05; both strategy and BTC buy-and-hold are measured over the SAME window from 2018-03-06 (execution day). BTC buy-and-hold numbers for the window are re-computed independently from the raw monthly files and must match to 0.1 pp. Baselines: BTC buy-and-hold, 100% cash. Data sources: Binance archive spot monthly 1d klines, checksum-verified.
Other data: 2020-01 .. 2026-10 daily data from P12 (already seen) are used only for D2-D8 measurements and are NOT lockbox.

## Tests (all measurement with the frozen config; nothing is retuned)
- D1 lockbox above (2 openings). D2 rolling windows of 12 and 24 months, start on the 1st of each month from 2020-01, end <= 2026-10-31: S-A-vt vs BTC (CAGR diff, max DD ratio, Sharpe diff, worst window, share of windows with lower DD). Windows overlap, so they are not independent (stated).
- D3 grid: lookback {40,50,60,80,100,150} x vol target {20,30,40,50,60}% (30 cells, frozen = 60/40%), metrics CAGR, max DD, Sharpe on the full sample 2018-03-06..2026-10-31 (sample includes the 2018 lockbox and design years; measurement only).
- D4 cost 1x/2x/3x; 1-day execution delay (trade at open t+2); rebalance band 0/5/10% (skip an asset's trade when |target - current| < band, exits to zero always allowed); turnover and cost drag per year.
- D5 universes: BTC-only, ETH-only, BTC+ETH (frozen), top-5 by trailing 90d quote volume as-of from candidate list {BTC ETH BNB XRP LTC ADA EOS TRX BCH XLM NEO} (flag: survivorship, hindsight list).
- D6 controls: vol-target-only (BTC+ETH always long, same scaling), 200d-SMA-only (each asset long if close > SMA200, 0.5 each), 50/200 SMA cross (long when SMA50 > SMA200), plain trend S-A (60d return>0 and > SMA200, no vol target).
- D7 Monte Carlo: paired moving-block bootstrap (block 20 days, 5000 resamples, seed 13) of daily returns of S-A-vt and BTC over 2018-03-06..2026-10-31; 3-year (1095 days) paths; report P(max DD worse than BTC in the same path), P(3y CAGR < BTC CAGR - 10pp), P(negative 3y return).
- D8 walk-forward over 2018-03..2026-10: train 24 months, test 6 months; on each train window pick the best-Sharpe cell of the D3 sub-grid lookback {60,100,150} x vol {30,40,50}; report test-window Sharpe of that pick versus the frozen config, and how often the frozen cell is picked. Stability check only.

## ROBUST (all five required; else NOT ROBUST; INCONCLUSIVE if the lockbox has < 18 months of tradable days or the rolling test has < 24 windows)
1. 2018 lockbox, baseline costs: max DD (as a fraction) <= 0.6 x BTC buy-and-hold max DD AND Sharpe >= BTC Sharpe AND net CAGR >= BTC CAGR minus 10 percentage points (units: CAGR as a fraction, 0.10 = 10pp).
2. Rolling windows (12m and 24m separately): share of windows with S-A-vt max DD lower than BTC's >= 70% AND median (Sharpe_SAvt - Sharpe_BTC) > 0.
3. Plateau on the full sample: the four neighbours (lookback 50 and 80 at 40% target; vol target 30% and 50% at lookback 60) all have net CAGR > 0, Sharpe >= 0.75 x the frozen Sharpe, and max DD <= 0.6 x BTC max DD.
4. Net CAGR > 0 at 2x costs AND with the 1-day delay, both on the 2018 lockbox and on the full sample.
5. Controls: median rolling-window Calmar (CAGR / |max DD|) of S-A-vt is higher than that of vol-target-only AND of 200d-SMA-only, for both the 12m and 24m windows.

## Multiple-testing register
Counted before running: D1 2 openings; D3 30 cells; D4 3 cost + 1 delay + 3 band = 7; D5 3 extra universes; D6 4 controls; D8 9 grid cells per train window. Total distinct configs evaluated = 2 + 30 + 7 + 3 + 4 = 46 on top of the 9 P12 openings. All reported next to the verdict; the ROBUST rule above does not depend on any single cell except the frozen one and its four named neighbours.
