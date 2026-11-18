# P12 results (paper only, lockbox 2020-01-01 .. 2023-10-31, baseline cost 0.15% per side)

Pre-registration sha256 is in `docs/P12_STATE.md`; frozen configs in `docs/backtests/frozen/p12_frozen.json`. Verdicts follow `docs/P12_PREREG.md` only.

## Verdict table (lockbox)
| id | verdict | CAGR | max DD | Sharpe | Sortino | Calmar | exposure | turnover/yr | cost drag/yr | worst month | CAGR cheap/2x cost | reasons |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P12-SA | **FAIL** | 67.5% | -49.7% | 1.28 | 1.29 | 1.36 | 50% | 10.7 | 1.61% | -30.1% | 68.3% / 64.8% | drawdown above 0.6x BTC |
| P12-SA-vt | **PASS** | 49.6% | -35.8% | 1.37 | 1.47 | 1.39 | 37% | 10.8 | 1.61% | -15.8% | 50.4% / 47.3% | - |
| P12-SB | **FAIL** | 21.2% | -68.2% | 0.65 | 0.70 | 0.31 | 55% | 27.7 | 4.15% | -39.7% | 22.7% / 16.2% | drawdown above 0.6x BTC; Sharpe<=BTC |
| P12-SB-iv | **FAIL** | 25.0% | -64.6% | 0.68 | 0.73 | 0.39 | 55% | 31.1 | 4.66% | -46.4% | 26.8% / 19.3% | drawdown above 0.6x BTC; Sharpe<=BTC |
| P12-SC | **FAIL** | 19.9% | -62.0% | 0.61 | 0.63 | 0.32 | 48% | 8.4 | 1.26% | -33.1% | 20.3% / 18.4% | drawdown above 0.6x BTC; Sharpe<=BTC |
| P12-SC-nf | **FAIL** | 42.5% | -75.8% | 0.86 | 1.03 | 0.56 | 63% | 5.3 | 0.80% | -36.6% | 42.9% / 41.4% | drawdown above 0.6x BTC; Sharpe<=BTC |
| P12-SD | **PASS** | 8.1% | -0.6% | 9.58 | 11.41 | 12.74 | 91% | 8.9 | 0.70% | -0.3% | 8.3% / 7.3% | - |
| P12-SD-top3 | **PASS** | 6.5% | -1.9% | 6.33 | 14.59 | 3.49 | 48% | 60.0 | 2.80% | -0.5% | 7.4% / 3.5% | - |
| P12-SE | **FAIL** | 21.5% | -30.9% | 0.80 | 0.82 | 0.69 | 24% | 9.3 | 1.39% | -24.4% | 22.0% / 19.8% | Sharpe<=BTC |
| BTC buy-and-hold | baseline | 50.4% | -76.6% | 0.95 | 1.24 | 0.66 | 100% | 0.3 | 0.04% | -37.3% | - | - |
| EW top-20 monthly | baseline | 34.5% | -87.1% | 0.80 | 0.98 | 0.40 | 100% | 3.9 | 0.58% | -35.5% | - | - |
| Cash | baseline | 0.0% | 0.0% | 0.00 | - | - | 0% | 0 | 0 | 0 | - | - |

## Per-year net returns and regimes (annualised return in the regime)
| id | 2020 | 2021 | 2022 | 2023 | bull | bear | sideways | Sharpe diff vs BTC 95% CI | CAGR 95% CI |
|---|---|---|---|---|---|---|---|---|---|
| P12-SA | 117.5% | 163.4% | -1.8% | 28.4% | 173.0% | -10.7% | 45.9% | [0.26, 2.31] | [-1.0%, 189.3%] |
| P12-SA-vt | 131.0% | 75.0% | -1.8% | 18.0% | 97.4% | -2.7% | 82.8% | [0.34, 2.36] | [5.9%, 115.6%] |
| P12-SB | 34.9% | 161.2% | 0.0% | -40.7% | 27.0% | -0.4% | 99.2% | [-0.35, 1.57] | [-48.1%, 158.8%] |
| P12-SB-iv | 57.8% | 130.2% | 0.0% | -35.3% | 45.6% | -0.4% | 34.4% | [-0.30, 1.62] | [-45.5%, 165.3%] |
| P12-SC | 45.3% | 83.4% | -16.9% | -9.5% | 26.3% | -6.6% | 133.7% | [-0.37, 1.55] | [-32.4%, 112.9%] |
| P12-SC-nf | 101.0% | 451.3% | -65.7% | 2.5% | 123.7% | -42.7% | 333.7% | [-0.25, 1.89] | [-34.4%, 191.1%] |
| P12-SD | 11.3% | 17.9% | 0.1% | 2.5% | 15.0% | -0.1% | 5.6% | [7.82, 11.65] | [5.4%, 11.4%] |
| P12-SD-top3 | 9.4% | 18.5% | -0.6% | -1.2% | 13.3% | -1.4% | 3.1% | [4.27, 8.36] | [3.5%, 10.5%] |
| P12-SE | 56.0% | 55.0% | 0.0% | -12.9% | 40.0% | -0.1% | 22.4% | [-0.35, 1.83] | [-13.0%, 72.6%] |
| BTC buy-and-hold | 301.4% | 59.8% | -64.2% | 108.4% | 91.0% | -13.5% | 253.6% | [0.00, 0.00] | [-30.8%, 186.0%] |
| EW top-20 | 161.3% | 426.6% | -80.6% | 16.6% | 97.1% | -44.6% | 433.9% | [-0.81, 0.57] | [-48.9%, 205.0%] |

## Design-period grid (2023-11..2026-10, Sharpe; pick by plateau)
| variant | Sharpe by grid value | plateau score | pick |
|---|---|---|---|
| P12-SA | 60: 0.95, 100: 0.88, 150: 0.59 | 60: 0.91, 100: 0.81, 150: 0.73 | 60 |
| P12-SA-vt | 60: 1.24, 100: 1.02, 150: 0.74 | 60: 1.13, 100: 1.00, 150: 0.88 | 60 |
| P12-SB | 3: 0.65, 5: 0.64 | 3: 0.65, 5: 0.65 | 3 |
| P12-SB-iv | 3: 0.63, 5: 0.65 | 3: 0.64, 5: 0.64 | 3 |
| P12-SC | 35: 0.58, 55: 0.43, 90: 0.19 | 35: 0.51, 55: 0.40, 90: 0.31 | 35 |
| P12-SC-nf | 35: 0.26, 55: 0.39, 90: 0.46 | 35: 0.33, 55: 0.37, 90: 0.43 | 90 |
| P12-SD | 0.0: 9.59, 0.05: 3.59, 0.1: 3.84 | 0.0: 6.59, 0.05: 5.67, 0.1: 3.71 | 0.0 |
| P12-SD-top3 | 0.0: -0.16, 0.05: -0.78, 0.1: 2.42 | 0.0: -0.47, 0.05: 0.50, 0.1: 0.82 | 0.1 |

## Multiple-testing register
23 strategy configs designed (S-A 6, S-B 4, S-C 6, S-D 6, S-E 1) + 3 baselines; 9 lockbox openings, each once. With 9 openings and no correction, about 0.45 false PASS is expected at a 5% level by chance alone. Any PASS must be read with that in mind.

![equity](design/p12/equity.png)
![drawdown](design/p12/drawdown.png)

## Mission reality check (HYPOTHETICAL arithmetic, not a forecast; paper only)
Best lockbox CAGR among tested strategies: P12-SA 67.5% per year (BTC buy-and-hold 50.4%), i.e. about 0.141% per day compounded.

| account | $ per day at best CAGR | $ per day needed for $3 | daily % needed for $3 | gap |
|---|---|---|---|---|
| $100 | $0.14 | $3.00 | 3.00% | about 21.2x too low |
| $1,000 | $1.41 | $3.00 | 0.30% | about 2.1x too low |
| $10,000 | $14.15 | $3.00 | 0.03% | target reached on paper (hypothetical) |

Capital size matters: $3/day is 3% per day on $100 (impossible to sustain), 0.3% on $1,000, 0.03% on $10,000 (about 11% per year). A paper edge must first survive forward testing before any real-money thought.

## What this does not prove
- Survivorship: the candidate list was written with hindsight (direction: flatters results); delisted pairs only if the archive had them (see `P12_DATA_REPORT.md`).
- Only 2020-2023 (one bear, one bull, one chop) plus 2023-2026 design data; few independent regimes.
- Paper fills at next open with fixed costs, no liquidity or market impact, no taxes.
- S-D carry ignores margin/liquidation and basis P&L; it is a LAB concept (MAIN is long-only spot).
- Block-bootstrap CIs assume stationary dependence inside 20-day blocks.

## Interpretation (read with the caveats above)
- Primary directional strategies: S-A FAIL (drawdown -49.7% vs the -46% limit, a narrow miss), S-B FAIL, S-C FAIL, S-E FAIL. The only directional PASS is the descriptive variant S-A-vt (vol-targeted), chosen by the pre-registered table, not after looking; per the pre-registration it is a variant, not the primary verdict, and with 9 openings it may be luck. Its CAGR is below BTC buy-and-hold (49.6% vs 50.4%) but with about half the drawdown (-35.8% vs -76.6%) and a roughly flat 2022 bear (-1.8% vs BTC -64.2%).
- S-D carry shows PASS, but the Sharpe of 9.6 is an artefact of a model with NO margin, liquidation, exchange-risk or basis P&L; real carry is lower and riskier. CAGR 8.1% on total capital. LAB concept only (MAIN is long-only spot).
- Cross-sectional momentum (S-B) and Donchian (S-C) lost to BTC after costs; S-C without the BTC filter earned more but with a -75.8% drawdown.
- The trend filter (BTC > SMA200) is what protects in 2022; a filter that is right in one bear market is one observation, not proof.
