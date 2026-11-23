# P13 results: S-A-vt deep validation (paper only). Verdict by the frozen rules: **ROBUST**

Pre-registration sha256 `88fc175dbb15b85bf58f8209e0a8ee35370d7bb5cd33a171dfba2b3b00a6b734` (docs/P13_PREREG.md, written before any 2017-2019 data was downloaded). Frozen config `P12-SA-vt` hash `f32140099158c1b3`, unchanged. Costs 0.10% + 0.05% per side unless stated.

## ROBUST checklist
| criterion | result | numbers |
|---|---|---|
| 1. 2018 lockbox | PASS | S-A-vt CAGR 13.7% DD -19.4% Sharpe 0.68 vs BTC CAGR -22.3% DD -70.0% Sharpe -0.02 |
| 2. Rolling windows | PASS | lower-DD share 12m 90% / 24m 100%; median excess Sharpe 0.50 / 0.46 |
| 3. Plateau | PASS | neighbours failing: none |
| 4. 2x costs and 1-day delay | PASS | 2x CAGR full 35.4% lock 12.8%; delay full 32.8% lock 7.4% |
| 5. Beats controls (median Calmar) | PASS | 12m: SAVT 1.89, vt-only 0.91, SMA200 1.67 | 24m: SAVT 1.69, vt-only 0.77, SMA200 1.30 |

## D1 unseen lockbox 2018-03-06 .. 2019-12-31 (opened once per config; BTC check OK: independent -36.84% vs engine -36.84% total)
| | CAGR | max DD | Sharpe | Sortino | exposure | turnover/yr | cost drag/yr | CAGR at 2x cost | CAGR with 1-day delay | 2018 | 2019 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S-A-vt | 13.7% | -19.4% | 0.68 | 0.49 | 14% | 5.4 | 0.81% | 12.8% | 7.4% | -16.2% | 50.8% |
| S-A | 19.7% | -30.5% | 0.70 | 0.48 | 20% | 4.9 | 0.73% | 18.9% | 14.2% | -16.2% | 65.7% |
| BTC buy-and-hold | -22.3% | -70.0% | -0.02 | -0.02 | 100% | 0.3 | - | - | - | -67.7% | 95.8% |
| Cash | 0.0% | 0.0% | 0.00 | - | 0% | 0 | 0 | - | - | 0.0% | 0.0% |

Note: S-A-vt was in the market only 14% of the time in this window, so most of the benefit is simply avoiding the 2018 fall; the window is short (665 days) and starts on 2018-03-06 because SMA200 needs 200 days of data (BTC spot starts 2017-08-17).

## Full sample 2018-03-06 .. 2026-10-31 (includes the lockbox, measurement only)
| strategy | CAGR | max DD | Sharpe |
|---|---|---|---|
| S-A-vt (frozen) | 37.5% | -35.8% | 1.21 |
| S-A plain trend | 45.7% | -53.7% | 1.11 |
| vol-target only (control) | 22.1% | -65.6% | 0.67 |
| 200d SMA only (control) | 36.1% | -60.7% | 0.89 |
| 50/200 cross (control) | 29.1% | -72.0% | 0.77 |
| universe BTC-only | 32.2% | -34.3% | 1.10 |
| universe ETH-only | 34.9% | -40.2% | 1.08 |
| universe top-5 as-of (survivorship flag) | 15.7% | -21.5% | 0.89 |
| BTC buy-and-hold | 24.7% | -76.6% | 0.67 |

## D2 rolling windows (monthly starts 2020-2026; overlapping, not independent; slices of one continuous run)
| window | n | share with lower DD than BTC | median excess Sharpe | median CAGR diff vs BTC | worst CAGR diff | median DD ratio | median Calmar: S-A-vt / vol-only / SMA200 / cross / S-A |
|---|---|---|---|---|---|---|---|
| 12 months | 71 | 90% | 0.50 | -8.7% | -548% | 0.41 | 1.89 / 0.91 / 1.67 / 0.44 / 1.83 |
| 24 months | 59 | 100% | 0.46 | 16.3% | -85% | 0.35 | 1.69 / 0.77 / 1.30 / 0.59 / 1.52 |

In a typical 12-month window S-A-vt earns LESS than BTC (median diff above) but with a much smaller drawdown: it is risk reduction, not a return booster. The worst CAGR difference is huge because annualising a short BTC rally exaggerates it.

## D3 parameter grid (full sample; frozen cell = lookback 60 / vol target 40%). Cells: CAGR / max DD / Sharpe
| lookback \ vol target | 20% | 30% | 40% | 50% | 60% |
|---|---|---|---|---|---|
| 40 | 26% / -26% / 1.33 | 34% / -30% / 1.31 | 39% / -32% / 1.26 | 42% / -35% / 1.22 | 42% / -42% / 1.15 |
| 50 | 23% / -23% / 1.20 | 30% / -30% / 1.18 | 35% / -34% / 1.16 | 38% / -39% / 1.12 | 38% / -44% / 1.07 |
| 60 | 23% / -24% / 1.21 | 32% / -31% / 1.23 | 37% / -36% / 1.21 | 41% / -40% / 1.17 | 42% / -46% / 1.13 |
| 80 | 18% / -25% / 0.98 | 24% / -31% / 0.97 | 29% / -36% / 1.00 | 32% / -41% / 0.97 | 32% / -45% / 0.93 |
| 100 | 18% / -26% / 0.96 | 24% / -35% / 0.97 | 28% / -44% / 0.95 | 30% / -51% / 0.92 | 31% / -57% / 0.88 |
| 150 | 18% / -27% / 0.95 | 23% / -37% / 0.91 | 25% / -45% / 0.86 | 26% / -52% / 0.81 | 25% / -57% / 0.77 |

## D4 cost, delay and band (S-A-vt)
| case | window | CAGR | max DD | Sharpe | turnover/yr | cost drag/yr |
|---|---|---|---|---|---|---|
| cost_1x | full | 37.5% | -35.8% | 1.21 | 10.1 | 1.51% |
| cost_2x | full | 35.4% | -36.3% | 1.16 | 10.1 | 3.03% |
| cost_3x | full | 33.3% | -36.7% | 1.11 | 10.1 | 4.54% |
| delay1 | full | 32.8% | -35.9% | 1.09 | 0.0 | - |
| band_0.05 | full | 38.7% | -36.3% | 1.23 | 9.7 | 1.46% |
| band_0.1 | full | 36.6% | -39.4% | 1.16 | 9.5 | 1.43% |
| cost_1x | lock | 13.7% | -19.4% | 0.68 | 5.4 | 0.81% |
| cost_2x | lock | 12.8% | -20.0% | 0.64 | 5.4 | 1.62% |
| cost_3x | lock | 11.9% | -20.6% | 0.61 | 5.4 | 2.43% |
| delay1 | lock | 7.4% | -26.3% | 0.42 | 0.0 | - |
| band_0.05 | lock | 13.3% | -20.6% | 0.66 | 5.2 | 0.78% |
| band_0.1 | lock | 14.5% | -21.3% | 0.68 | 5.2 | 0.79% |

## D7 Monte Carlo (paired block bootstrap, 3-year paths, 5000 paths)
P(S-A-vt max DD worse than BTC in the same path) = 0.1%; P(3y CAGR < BTC CAGR - 10pp) = 32.2%; P(negative 3y return) = 3.4%.

## D8 walk-forward (train 24m / test 6m, 13 windows; stability only)
The frozen cell was the best train cell in 0% of windows (so re-tuning by train Sharpe would pick different cells every time). Mean test Sharpe of the train-picked cell 0.92 vs frozen cell 1.05: picking by recent Sharpe did not help, which supports not tuning.

## Multiple-testing register
46 configs evaluated in P13 (D1 2 openings, D3 30 cells, D4 7 incl. baseline band, D5 3, D6 4) plus D8 9 cells per train window, on top of 9 P12 openings. The ROBUST rule rests on the frozen cell and four named neighbours only. If the first P12 pass was luck, the new unseen lockbox plus 5 independent criteria is the check; it passed, but one lockbox of 665 days with 14% exposure is thin evidence.

![equity](design/p13/equity_full.png)
![drawdown](design/p13/drawdown_full.png)
![grid](design/p13/grid_heatmaps.png)
![rolling](design/p13/rolling12.png)

## Mission reality check (HYPOTHETICAL arithmetic, before tax, assumes the edge persists, paper only)
| account | $/day at full-sample CAGR 37.5% | $/day at 2018 lockbox CAGR (conservative) 13.7% |
|---|---|---|
| $100 | $0.09 | $0.04 |
| $1,000 | $0.87 | $0.35 |
| $2,500 | $2.18 | $0.88 |
| $10,000 | $8.72 | $3.52 |

Capital needed for $3 per day on average: $3,441 at full-sample CAGR; $8,533 at 2018 lockbox CAGR (conservative). $3/day is 3% per day on $100: not possible. A paper edge must survive forward testing before any real money is considered.

## What this does and does not prove
- It supports (not proves) that a BTC+ETH trend filter with volatility targeting cut drawdowns in the 2018 and 2022 bear markets at the cost of lower return than BTC in bull years.
- Only two coins, both survivors (BTC, ETH are the assets that did not die); top-5 universe uses a hindsight-chosen list.
- Only about nine years and a handful of regimes; windows overlap; trend following can fail in long sideways chop and sudden gaps.
- Paper fills at the next open with fixed costs; no liquidity impact, exchange outage, funding or tax. Fee tiers and rules can change.
- Regime dependence: the 2018 result is mostly 'was in cash' (14% exposure).