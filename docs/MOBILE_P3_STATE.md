# MOBILE P3 state (resume file)

Worktree `D:\sindhu_m2`, branch `mobile2/main`; deploy = merge into `D:\sindhu_h1`, push `codex/trading-intelligence` (never main).
Flutter tests/builds only on GitHub Actions (Smart App Control). Local: only the server tests changed in this prompt.

## Part 0 baseline (2026-11-19 21:22 UTC)
| item | value | status |
|---|---|---|
| Prompt 2 | finished: mobile-v0.2.0 signed AAB+APK in `D:\sindhu_releases\0.2.0`, signature + checksums verified, report written | VERIFIED |
| MAIN_WALLET | cash 100.00000000, epoch 2, 0 open, 66 closed | VERIFIED (SQL) |
| RLS | 78/78 public tables RLS on; anon/authenticated grants 0 | VERIFIED (SQL) |
| Render live | df1bb3d (dep-dbvme44srouc7396lv7g live), /health 200 | VERIFIED |
| heartbeat / scans | heartbeat 21:20:36 UTC, last paper scan 21:18:34 UTC | VERIFIED |
| server tests | 3553 passed, 4 skipped (P2 baseline); tests.yml green on df1bb3d (run 44617023021) | VERIFIED (CI) |
| Flutter tests | 60/60 in CI run 44608714386 | VERIFIED (CI) |
| D: drive | 70.57 GB used, 29.43 GB free; 72 items in D:\, 74 items in D:\sindhu | VERIFIED |

## Parts
| part | status | evidence |
|---|---|---|
| 0 gate + baseline | DONE | above |
| A LAB wallets | DONE, live verified | commit 463ce5a (deploy 3841656 live 21:43 UTC); migration mobile_p3_lab_wallets_and_control applied (RLS 86/86, anon 0); snapshot LABSNAP-20261119214549-e012be: LAB-1 2, LAB-2 9, LAB-3 14, LAB-4 13, LAB-5 3; SQL cross-check 41/41 rows, 0 missing, 0 extra; 4 ineligible (<50 trades); local tests 29/29 + related 95/95 |
| B owner controls | DONE (server), live verified | live: no control token 403, no reauth 403, MAIN 403 main_forbidden, non-allow-listed 403, pause/resume LAB-4 200 (state back to resumed), replay 200 replayed, 6th action 429; audit rows for all; control token stored as SHA-256 only; MAIN unchanged. App side: Part F |
| C app lock | pending | |
| D push | pending | |
| E update check | pending | |
| F LAB screens | pending | |
| G security audit | pending | |
| H release v1.0.0 | pending | |
| I docs | pending | |
| J deploy + live verify | pending | |
| K D: organisation | pending | |
| L folder report | pending | |
| M UI review kit | pending | |
| N final report | pending | |
