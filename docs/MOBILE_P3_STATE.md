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
| C app lock | DONE (CI), NOT VERIFIED on a phone | commit 9932288 + fix 4ca2672 (lifecycle bug found by test); widget/unit tests in CI run 44625594485 (83 tests + 104 golden/screenshot tests green) |
| D push | BLOCKED (owner Firebase) | flag only (`SINDHU_PUSH_ENABLED` off, app `SINDHU_PUSH` off); /push/register -> 503 push_disabled (live); owner steps in OWNER_TODO (MOBILE P3 item 5) |
| E update check | DONE | live /app_version 200; app check every 6 h, banner + force screen (tests); App Distribution BLOCKED (needs Firebase); PLAY_STORE_PLAN updated, nothing submitted |
| F LAB screens | DONE (CI), NOT VERIFIED on a phone | overview + detail + pause/resume; screenshots 18/19 in 4 variants (run 44625594485) |
| G security audit | DONE | docs/MOBILE_SECURITY.md table: all server checks PASS with live evidence; anon key 86/86 tables 401; logs 0 secret hits; APK checks run in the release workflow (Part H) |
| H release v1.0.0 | DONE | tag mobile-v1.0.0 -> c798d25, run 44629022189 green (1st try); D:\sindhu_releases\1.0.0: APK 56,832,288 B sha fb7282235c4b..., AAB 56,010,042 B sha c78688a03644...; sha256sum -c OK; apksigner Verifies v2 (laptop); cert = upload key 92:2C:...:40:DD; secret scan clean; no cleartext; RELEASE_NOTES.md + 88 screenshots |
| I docs | DONE | LAB_WALLETS (new), MOBILE_API, MOBILE_SECURITY, MOBILE_DECISIONS 30-45, MOBILE_SCREENS, MOBILE_DESIGN_SYSTEM (restyle), INSTALL_ON_PHONE (Hinglish), OWNER_TODO, PLAY_STORE_PLAN, BOOK_UPDATES, CHANGELOG |
| J deploy + live verify | DONE | final deploy 29b70f8 live 22:57:30 UTC, /health 200; 0 error/critical logs 22:57-23:15 (scans complete, 0 errors); auth matrix: 11 GET endpoints 401 without / 200 with token, MAIN via lab 404, push 503, control 403 without proof; test device e1d7e927830f revoked via the live device_revoke action -> access 401, refresh 401; 0 active devices; MAIN 100 / epoch 2 / 0 / 66; RLS 86/86, anon 0; advisor 0 ERROR; heartbeat 23:14 |
| K D: organisation | DONE | 21 moves, 0 skipped, 51 protected paths intact, git status unchanged (local .git/info/exclude); D:\sindhu\_ORGANIZE\{PLAN.md, plan.json, move_log.csv, UNDO.ps1 (parse OK, not run), manifests} |
| L folder report | DONE | D:\sindhu\_ORGANIZE\FOLDER_REPORT.md + .csv (1,003 folders); duplicates 37,880 groups, ~26.7 GB reclaimable (owner decides) |
| M UI review kit | DONE | 88 screenshots (22 screens x dark/light x EN/Hinglish) in D:\sindhu_releases\1.0.0\screenshots; docs/UI_REVIEW.md; restyle guide in MOBILE_DESIGN_SYSTEM.md |
| N final report | DONE | docs/MOBILE_P3_REPORT.md (also posted in chat) |

## Extra fixes found tonight
- LAB money columns were REAL (4-byte) in the first live migration -> 99.9999 shown; widened to DOUBLE PRECISION + exact split
  (sql/lab_wallets_p3_double.sql, applied 22:2x UTC, no LAB position/trade existed; all five wallets now sum to exactly 100).
- Telegram /pair added (prompt asks for a code from Telegram; only the web button existed).
- Home "Market gate" (P2 decision 29) fixed.

## Final tests
Server tests.yml on 29b70f8 (run 44633133460): 3592 passed, 5 skipped. Flutter (run 44627893929): 84 + 104 golden/screenshot, analyze 0 errors.
