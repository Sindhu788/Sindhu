# GRAND PLAN state (resume file)

**NEXT STEP:** deploy Phase 1+2 server, then Phase 4 app screens (Flutter, CI only).

Worktree `D:\sindhu_m2` (branch `mobile2/main`); deploy = merge into `D:\sindhu_h1`, push `codex/trading-intelligence` (never main).
Flutter only on GitHub Actions. Local: only changed server tests.

## Phase 0 baseline (2026-11-19 23:49 UTC)
| item | value | status |
|---|---|---|
| MAIN_WALLET | cash 100.00000000, epoch 2, 0 open, 66 closed (wallet_positions 66 rows, md5 8a63edc1...) | VERIFIED (SQL) |
| wallet_journal | 1299 rows (md5 136f0b90...) | VERIFIED (SQL) |
| S-A-vt tracker (p13_shadow) | 6 rows, last day 2026-11-19 (md5 5d87d9da...); it adds 1 row per day by itself | VERIFIED (SQL) |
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
| K1-K11 | CODE DONE, deploy pending | `paper_trading/grand_risk.py`, `sindhu_web/api/mobile_grand.py`, tests/test_grand_risk.py (52 tests); tables grand_flags, grand_state, research_market_signals, trade_notes (RLS on, live) |
