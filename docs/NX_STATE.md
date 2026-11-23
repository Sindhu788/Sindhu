# NX state (resume file)

**NEXT STEP:** commit + push (secret-scan first) via h1; check deploy (health, 10 min logs, hashes); queue final Telegram messages + book in outbox (notify); then final chat report. Everything else in NX is DONE or owner-BLOCKED (docs/NX_REPORT.md).
Hub folder is `D:\SINDHU_HUB` (not `D:\SINDHU`: Windows is case-insensitive, `D:\SINDHU` IS the repo `D:\sindhu`).

Worktree `D:\sindhu_m2` (mobile2/main); deploy = merge into `D:\sindhu_h1` (branch h1-deploy2), push `HEAD:codex/trading-intelligence`.

## GGM leftovers (checked 21 Nov 2026 13:05 UTC)
- Deploy 82207e6 live: /health 200 (curl), `/app_version` returns latest 1.2.0 (conflicts with NX N3.4; revert edited locally, needs push).

## Items
| ID | status | evidence |
|---|---|---|
| N1 | BLOCKED (outbox ready) | Book PDF opens: 287 pages, 21,962,009 B, mtime 2026-11-21 14:52 (pypdf). `TELEGRAM_BOT_TOKEN` / `OWNER_CHAT_ID` NOT set for this Windows user (env user/machine/process all false, no env file). Book + "what is next" message queued in `D:\SINDHU_HUB\_outbox`. Sender `scripts/tg_send.py`, `scripts/notify.py` (tests/test_tg_send.py 3 passed). Owner steps: OWNER_TODO "NX-1". Flush: `python scripts/tg_send.py --flush`. |
| N2.1 | DONE | `docs/FOLDER_INVENTORY.csv` (50 folders, 75.5 GB walked, classes LIVE/SAFE-ARCHIVE/REVIEW/NOT-SINDHU; `sindhu_keys` not walked); script `scripts/pc/folder_inventory.py` |
| N2.2 | DONE (deviation) | Hub `D:\SINDHU_HUB` with 1_Code..9_Archive + README.txt. Name differs from spec because `D:\SINDHU` == `D:\sindhu` (case-insensitive; would have put folders inside the git repo) |
| N2.3 | DONE | 40 junctions (`docs/FOLDER_JUNCTIONS.csv`, `scripts/pc/hub_setup.ps1`); no LIVE folder moved |
| N2.4 | DONE | `D:\sindhu_keys`: no junction points to it (0 found), outside every git repo (git: "outside repository"), not under OneDrive folder `C:\Users\sindh\OneDrive`, attributes plain Directory; hub `3_Keys` holds only a README note. USB backup = OWNER_TODO #1 |
| N2.5 | DONE | 2 SAFE-ARCHIVE moves (`sindhu_m_run` 17 files, `sindhu_school_run_smoke` 6 files; no code/Task Scheduler reference, git grep) -> `D:\SINDHU_HUB\9_Archive`; `docs/FOLDER_MOVES.csv`; after-move file counts and bytes match manifest; `scripts/pc/hub_undo.ps1 -DryRun` lists 42 steps (2 moves back + 40 rmdir) without error. Earlier 19 Nov plan (21 moves inside D:\sindhu\_ORGANIZE) was already done. Caches/g1_run etc. are referenced by code, so they stay (REVIEW/LIVE) |
| N2.6 | DONE | `docs/WORKTREES.md` (21 worktrees, 13 safe-to-close, 614 MB); close script = existing `scripts/pc/close_safe_worktrees.ps1` (not run) |
| N2.7 | DONE | `docs/FOLDER_MAP.md`, `docs/INDEX.md` updated |
| N2.8 | DONE | worktree uncommitted counts unchanged (sindhu 10, g1 15, m1 2, merge 66, h1 0); `git worktree list` 21 entries; `scripts/dev_local_server.py` started ("Application startup complete", safe start); tests/test_tg_send.py 3 passed; Task Scheduler "SINDHU research data refresh" still points to existing `D:\sindhu_m2\scripts\pc\refresh_market_data.ps1`. D: free 29.1 GB (B0) -> 28.8 GB (moves were same-drive renames; the 0.3 GB difference is other work such as the release download and the 22 MB outbox copy). Zero deletes of user data (one scratch CSV I had generated 2 minutes earlier, `FOLDER_INVENTORY_raw.csv`, was removed because it held bogus zero sizes; noted for honesty) |
| N3.1 | PARTIAL | docs/book commits a808c4e/7d074dd were already live (deploy 12:01 UTC); new NX commits (N1, N2, N3) still to push + deploy check |
| N3.2 | DONE | `scripts/pc/apk_inspect.py` (stdlib, read-only) on v0.2.0, v1.0.0, v1.1.0, v1.2.0, demo: same package `com.sindhuintelligent.sindhu` (demo `.demo`), versionCode 2/3/4/5, minSdk 24, targetSdk 36, ABIs arm64-v8a+armeabi-v7a+x86_64, v2 signing only, cert SHA-256 `92:2C:42:81:...:F3:40:DD` == recorded upload key on all, alignment 0 bad (12 .so stored, 16 KB aligned), no testOnly/debuggable/split markers, zip test ok, v1.1.0 sha256 == SHA256SUMS. Report + ranked causes: `docs/APK_INSTALL_DIAGNOSIS.md`. Signature validity itself NOT VERIFIED locally (no apksigner; CI ran it) |
| N3.3 | SKIPPED-WITH-REASON | no cause found in the build (evidence N3.2), so no v1.2.1 release; owner steps in OWNER_TODO NX-3; if the exact phone error shows a build cause, release v1.2.1 with v1+v3 signing and an arm64-only APK |
| N3.4 | BLOCKED-WAITING | `/app_version` reverted to 1.1.0 in code (tests/test_mobile_ggm.py 8 passed); live still 1.2.0 until the push below deploys; stays 1.1.0 until owner confirms an install |
| N3.5 | PARTIAL | 14 web screenshots (7 pages x 1280/360 px, dark) in `D:\sindhu_releases\1.2.0\screenshots` from the local dev server (isolated DB: empty/sample states, page errors 0); app screenshots NOT VERIFIED (CI cannot produce them without an emulator job) |
| N3.6 | DONE | `scripts/book_pdf_check.py`: 287 pages, 244 bookmarks (48 top level), 26 links all with target, secret/e-mail pattern hits 0 |
| N4.1 | DONE | `paper_trading/ggm_daily_fwd.py` + `sql/nx_daily_fwd.sql` (RLS, rollback SQL): forward-only daily table `research_candles_daily_fwd` (day > 2026-11-04), closed days only, quality checks, stale alert; tests/test_ggm_daily_fwd.py 5 passed. `research_candles_daily` stays stale BY DESIGN (docs/research/DAILY_DATA_STATUS.md) |
| N4.2 | DONE (reused) | existing p12/p13 archives reused; BTC dominance NOT built (no clean free history; disclosed) |
| N4.3/N4.4 | DONE | `docs/research/PROTOCOL_V2.md`, `PREREG_NX.md` + `.sha256` committed BEFORE the run (9b63829); trial counter N=87 |
| N4.5 | DONE | run 3 main written (3907 s); lockbox opened once (NX_LOCKBOX_OPENED.json); report `docs/research/NX_RESULTS.md`, `NX_VERDICTS.json`: no variant passed 10/10 (5-6 of 10), PBO 0.63, DSR 0.20-0.52; tests/test_nx_run.py 8 passed |
| N4.6 | DONE | `docs/research/MIN_TRACK_RECORD.md` |
| N4.7 | BLOCKED | deadline date: OWNER_TODO NX-8 (suggest 2027-08-15) |
| N7 | PARTIAL | chapters 17b/17c/17d + glossary; book 301 pages, 264 bookmarks, 29 links ok, secret hits 0, English cover; cover PNG BLOCKED (owner) |
| N8 full suite | VERIFIED | 3828 passed, 5 skipped, 0 failed, 4738 s (`D:\SINDHU_HUB\9_Archive\pytest_full_n8.log`) |
| N8 report | DONE | `docs/NX_REPORT.md` |
| final deploy | VERIFIED | commit 401fe6e live 05:05 UTC (22 Nov), /health 200 at 05:16, error logs 05:03-05:16 = 0, MAIN 8a63edc1... and tracker 5d87d9da... identical. This note itself is committed locally only (docs-only; goes out with the next push) |
| Telegram | BLOCKED (outbox) | final report + book (301 pages) queued in `D:\SINDHU_HUB\_outbox`; flush with `python scripts/tg_send.py --flush` after NX-1 |
| N5.1 | DONE | tests/test_nx_reliability.py (14 passed): 3-hour sleep gap logged once and never replayed, scan lock refuses overlap, late tag |
| N5.2 | DONE (flag OFF) | `/internal/nx/scan-trigger` (secret header, neutral 404, slot-idempotent, never starts a stopped engine); flag `nx_scan_trigger` OFF; scheduler accounts = OWNER_TODO NX-4 (BLOCKED) |
| N5.3 | PARTIAL | `scripts/pc/db_backup.py` encryption round trip VERIFIED (selftest ok); live backup + scratch-schema restore drill NOT VERIFIED (no DATABASE_URL here; OWNER_TODO NX-5) |
| N5.4 | DONE (unit level) | stale feed / exchange failure / DB outage / scan-failure streak / `_open_if_allowed` rejection tests; real outage NOT induced (NOT VERIFIED live) |
| N5.5 | DONE | `docs/RELIABILITY.md`; daily heartbeat flag `nx_heartbeat` ON; cold-start screens checked by code reading only (NOT VERIFIED on a phone) |
| N5 deploy | VERIFIED | commit b842d39 live (dep-dc0qdh7b9u1s73bqhurg 14:13:52 UTC), /health 200 at 14:24 and 14:3x, Render error-level logs 14:13-14:24 UTC = 0 lines, MAIN hash 8a63edc1... and tracker hash 5d87d9da... identical before and after, `/api/mobile/v1/app_version` latest 1.1.0 |
| N6 deploy | VERIFIED | commit 4ed0fd5 live, /health 200 at 15:06 UTC, Render error-level logs 14:57-15:09 UTC = 0 lines (window closed), MAIN 8a63edc1... and tracker 5d87d9da... hashes identical, chartlab endpoints 401/404 for anonymous |
| N4.5 run history | IN PROGRESS | run 1 vanished after build stage (context restart); run 2 (parallel random timing) died with the PC restart (boot time 22 Nov 08:30 local; log last written 21 Nov 19:55); run 3 started 22 Nov ~08:40 local, logs `D:\SINDHU_HUB\9_Archive\nx_main_run3.log/.err`. Nothing was lost from the repo/hub (hub folders and release files re-checked after the reboot). Same protocol, same seed, no numbers seen yet |
| docs push deploy | VERIFIED | commit 704e7f6 live (dep-dc0r8u3bc2fs7386c7b0, 15:12 UTC), /health 200 at 15:24, Render error-level logs 15:12-15:24 UTC = 0 lines, MAIN and tracker hashes identical (8a63edc1... / 5d87d9da...) |
| Flutter CI | NOT VERIFIED | no gh CLI / token on this PC and the repo is private, so I could not read the Actions status; no Flutter code changed in NX |
| N8 security (evidence so far) | PARTIAL | RLS 97/97 tables, anon read denied 42501 (live), web bundle + APK scan 0 secret hits, pip-audit clean, git-history scan: 2 hits = test placeholder `postgresql://user:<PW>@host/db` in tests/test_overnight_quality.py (not real). Full PASS/FAIL table goes into docs/NX_REPORT.md |
| N6.1-N6.3 | DONE (local) | `paper_trading/chartlab.py`, `sindhu_web/api/chartlab.py` (owner only), `pages_chartlab.js` (Advanced > Research), flag `chartlab_shadow` ON / `chartlab_autoscan` OFF; reuses frozen School detectors; label "SHADOW - signals only, no trades" |
| N6.4 | DONE | `sql/nx_chartlab.sql` + rollback: create -> RLS true, anon/authenticated grants 0, rollback drops it (tested in one transaction on the live DB, net zero) |
| N6.5 | DONE | tests/test_chartlab.py 9 passed incl. no-repaint (600 vs 900 candles: sweep/OB/FVG/candle/regime identical, >100 annotations compared; signals keep entry/stop/target). Finding: S/R levels re-cluster as touches accumulate (3 of 26 levels differ) -> shown only as "current levels", excluded from the no-repaint claim (docs/CHART_LAB.md) |
| N6.6 | DONE | Playwright `scripts/pc/chartlab_qa.py` 1280 and 360 px x dark and light: banner, chart canvas, 6-item checklist, no horizontal scroll, 0 page errors; scanner + shadow log clicked live on dev server (real exchange candles): 51 logged, 17 closed -> "too few (<30)" warning shown. Screenshots in D:\sindhu_releases.2.0\screenshots\chartlab_*.png |
| N6.7 | DONE | `docs/CHART_LAB.md` (Hinglish owner guide). Not in the web demo (separate app). Real-phone check NOT VERIFIED |

