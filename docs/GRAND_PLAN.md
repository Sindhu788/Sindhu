# SINDHU Grand Master Plan (Phases 0-5)

Started 2026-11-19 23:50 UTC. Paper only. State/resume file: `docs/GRAND_PLAN_STATE.md`.
Worktree `D:\sindhu_m2` (branch `mobile2/main`); deploy = merge into `D:\sindhu_h1`, push `codex/trading-intelligence` (never main).

Global acceptance for every item: tests added (unit + API; widget for app), docs updated, flag present, MAIN + S-A-vt tracker unchanged.

## Phase 0
| ID | item | acceptance | depends |
|---|---|---|---|
| P0 | baseline + this plan | baseline table in state file | - |

## Phase 1 - research integrity + 2 new strategies
| ID | item | acceptance | depends |
|---|---|---|---|
| R1 | experiments ledger | table `research_experiments` (RLS on, no grants) + rollback SQL; `research/ledger.py` record/list; owner API `/api/mobile/v1/research/experiments` | - |
| R2 | overfitting detector | `research/overfit.py`: PSR, DSR (Bailey & Lopez de Prado 2014), PBO via CSCV (Bailey et al. 2015); tests reproduce the published worked examples | - |
| R3 | walk-forward + purged k-fold with embargo | `research/cv.py`: `walk_forward_splits`, `purged_kfold` (no train label overlaps test, embargo respected) + generic `evaluate_folds` | - |
| R4 | realistic execution model | `research/execution.py`: liquidity/vol bucket slippage, partial fills, one-bar delay, fee tiers; property test: never cheaper than 0.10 % + 0.05 % per side | - |
| R5 | survivorship check | `research/survivorship.py` + `docs/SURVIVORSHIP.md`: which delisted coins are in the free archive, what is missing; `survivorship_risk` flag on multi-coin results | - |
| R6 | integrity report (report only) | all 42 g1 strategies through DSR / PBO / walk-forward / R4 costs; `docs/RESEARCH_INTEGRITY_REPORT.md`; no verdict/config/MAIN/LAB change | R2-R4 |
| R7 | pre-registration | `docs/preregistration/S43_S44.md` committed BEFORE any S43/S44 data run; commit hash recorded | - |
| R8 | S43 relative-strength rotation | frozen config, one evaluation run, ledger row | R7, R1-R4 |
| R9 | S44 dip-in-uptrend | frozen config, one evaluation run, ledger row | R7, R1-R4 |
| R10 | verdicts | PASS/FAIL/INCONCLUSIVE vs every pre-registered criterion; PASS -> LAB-6 only (never MAIN) | R8, R9 |
| R11 | fee-drag report | gross vs net and cost share for every strategy and LAB wallet | R6 |

## Phase 2 - risk, readiness, monitoring
| ID | item | acceptance |
|---|---|---|
| K1 | live-readiness scorecard | per strategy READY / NOT READY with reasons; never enables money |
| K2 | decay monitor (CUSUM) | LAB: alert + auto-pause behind flag; MAIN: alert only |
| K3 | circuit breakers | LAB active (daily loss, DD size scaling, emergency stop); MAIN shadow alert only |
| K4 | portfolio risk (shadow) | correlation, inverse-vol / HRP suggestion, concentration warnings; report only |
| K5 | regime detector | trend / range / high-vol from BTC; app shows it; LAB gating flag default OFF |
| K6 | market data signals | funding, open interest, stablecoin supply into research tables (RLS) + quality checks |
| K7 | data-quality monitor | missing / stale / outlier -> plain Telegram alert + retry status |
| K8 | forward-test dashboard | days to 2027-02-15, S-A-vt vs BTC equity + DD |
| K9 | strategy health card | verdict, why, trades, DSR/PBO, fee drag |
| K10 | backtest explorer | frozen settings, equity, trades, folds (read-only) |
| K11 | backup status + restore drill | last backup, monthly drill into scratch schema with row-count check |

## Phase 3 - neutral demo
D1 terminology map + CI ban-word test; D2 animated brain/rings; D3 synthetic deterministic data with "Demo - sample data" label;
D4 isolation (Plan B offline flavor if a separate service cannot be made) + no-production-URL test; D5 guest codes; D6 `.demo` app, release to `D:\sindhu_releases\demo-1.0.0\`.

## Phase 4 - usability (U1-U22)
Each feature behind a remote flag with local fallback; EN + Hinglish; dark + light; widget test.

## Phase 5
Q1 security audit; Q2 all CI green; Q3 release v1.1.0; Q4 live verification; Q5 docs; Q6 final report (`docs/GRAND_PLAN_REPORT.md`).
