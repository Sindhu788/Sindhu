# GRAND PLAN state (resume file)

**NEXT STEP:** mobile CI green on 045161e -> tag mobile-v1.1.0 + demo-v1.0.0 -> copy releases -> /app_version 1.1.0 -> live verification -> final report.

Worktree `D:\sindhu_m2` (branch `mobile2/main`); deploy = merge into `D:\sindhu_h1`, push `codex/trading-intelligence` (never main).
Flutter only on GitHub Actions. Local: only changed server tests.

## Phase 0 baseline (2026-11-19 23:49 UTC)
| item | value | status |
|---|---|---|
| MAIN_WALLET | cash 100.00000000, epoch 2, 0 open, 66 closed (wallet_positions 66 rows, md5 8a63edc1...) | VERIFIED (SQL) |
| wallet_journal | 1299 rows (md5 136f0b90...) | VERIFIED (SQL) |
| S-A-vt tracker (p13_shadow) | 6 rows, last day 2026-11-19 (md5 5d87d9da...); the tracker itself adds 6 rows (one per key) each UTC day | VERIFIED (SQL) |
| LAB | 5 wallets, 41 members, 5 open positions, 0 closed trades | VERIFIED (SQL) |
| RLS | 86/86 public tables RLS on; anon/authenticated grants 0 | VERIFIED (SQL) |
| Render live | 1e56fbf, /health 200 | VERIFIED |
| server tests | 3592 passed, 5 skipped (tests.yml run 44636973405 green) | VERIFIED (CI) |
| Flutter tests | 84 + 104 golden/screenshot (P3) | VERIFIED (CI) |
| app version | 1.0.0+3 | VERIFIED |

## Items
| ID | status | evidence |
|---|---|---|
| P0 | DONE | this table; docs/GRAND_PLAN.md |
| R1 | DONE | `research/ledger.py`, table research_experiments (RLS on, live migration applied), 62 rows imported idempotently from result files on first API call; API /research/experiments |
| R2 | DONE | `research/overfit.py`; DSR reproduces the paper's worked example (SR0 0.1132, DSR 0.9004); PBO noise mean 0.50, skill < 0.05 (tests/test_grand_research.py) |
| R3 | DONE | `research/cv.py` walk-forward + purged k-fold with embargo; tests check no overlap / purge / embargo |
| R4 | DONE | `research/execution.py`; parametrised test: never below 0.10 % + 0.05 % per side |
| R5 | DONE | `research/survivorship.py`, `docs/SURVIVORSHIP.md`; delisted coins in archive listed; what is missing documented; flag on multi-coin rows |
| R6 | DONE | `docs/RESEARCH_INTEGRITY_REPORT.md`; 0/42 pass DSR, 1/42 net positive after R4 costs, 19/42 gross positive, library PBO 0.000 (explained) |
| R7 | DONE | prereg committed f570557 (before data); amendment A1 c374108 (before data: DSR variance under the null) |
| R8 | DONE | S43 one run: FAIL (Sharpe 0.44 vs BTC 0.77, DSR 0.15, PBO 0.57, WF 50 %) |
| R9 | DONE | S44 one run: FAIL (Sharpe 0.48 vs BTC 0.77, DD -11 % vs -77 %, DSR 0.18, PBO 0.75, WF 64 %) |
| R10 | DONE | both FAIL -> no LAB-6 created; lockbox register rows GP-S43 / GP-S44 |
| R11 | DONE | fee drag per strategy in the integrity report; LAB fees table (entries only so far) |
| K1 | DONE | readiness checklist API + screen; 0 READY (live) |
| K2 | DONE | CUSUM decay; live first run paused new LAB entries for 2 strategies (45040c58cf5a, 74c3a80238d4); MAIN alert only |
| K3 | DONE | LAB daily loss stop, DD size scaling, emergency stop (/lab_stop); MAIN shadow (main_shadow_last row; MAIN md5 unchanged) |
| K4 | DONE | correlation + inverse-vol + HRP report (shadow) |
| K5 | DONE | regime from BTC daily (public feed, cached 1 h), app meter; LAB gate flag OFF |
| K6 | DONE (code) / live fetch NOT VERIFIED yet | Kraken Futures + DefiLlama daily after 01:00 UTC into research_market_signals |
| K7 | DONE | hourly data-quality check live: dq_state ok at 00:21 UTC |
| K8 | DONE | forward-test dashboard (87 days left at 2026-11-20) |
| K9 / K10 | DONE | health cards + explorer (frozen settings, equity, folds, last 30 trades) |
| K11 | DONE (deviation) | backup status + monthly restore drill; drill loads into an in-memory scratch DB (existing m1_backup.restore_check), not a Postgres scratch schema |
| D1-D6 | DONE (release pending) | offline demo app `demo/` (Plan B), ban-word + isolation tests, guest codes /guest_*; demo CI 44648273085 green |
| U1-U22 | DONE in code, CI | see docs/MOBILE_SCREENS.md (Grand rows); U12 deep links work from widget / shortcuts / links, Telegram does not linkify custom schemes (NOT VERIFIED on a phone) |
| Q1 | DONE | docs/MOBILE_SECURITY.md Grand audit (16 checks; logs check NOT VERIFIED: Render log API 503) |
