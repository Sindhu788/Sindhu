# GRAND PLAN state (resume file)

**NEXT STEP:** R1 experiments ledger.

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
