# GGM state (resume file)

**NEXT STEP:** R1 scorecard (research/ggm/scorecard.py).

Worktree `D:\sindhu_m2` (mobile2/main); deploy = merge into `D:\sindhu_h1`, push `codex/trading-intelligence` (never main).

## Baseline B0 (2026-11-20 09:52 UTC)
| item | value |
|---|---|
| MAIN | cash 100.00000000, epoch 2, 66 rows: 0 open / 66 closed; wallet_positions md5 8a63edc101a2311a7948351a8bff81fc |
| S-A-vt tracker (p13_shadow) | 12 rows, last day 2026-11-20; rows up to 2026-11-19 md5 5d87d9daa61222f606d38c36be0715bf (tracker adds its own rows daily) |
| LAB | members LAB-1:2 LAB-2:9 LAB-3:14 LAB-4:13 LAB-5:3; 23 closed trades, realised -0.8013 USD |
| RLS | 93/93 tables, anon/authenticated grants 0 |
| Render live | real `1401a20` (dep-dc00vku0tbcc73agla70); demo `38e5ccd` |
| tests | server 3738 passed / 4 skipped (local, 20 Nov); CI tests 44707299998 green |
| app | 1.1.0+4 |
| D: free | 29.1 GB of 100 GB |

## Items
| ID | status | evidence |
|---|---|---|
| B0 | DONE | above (SQL + Render API + PowerShell) |
| B1 | DONE | docs/GGM_PLAN.md |
| R1 | DONE (local) | research/ggm/scorecard.py -> docs/research/SCORECARD.md, scorecard.csv, docs/backtests/results/ggm_scorecard.json; 0/45 pass; trade counts + gross totals equal grand_integrity.json for 42/42 (spot-check, also tests/test_ggm.py); web page #/scorecard; report-only note |
| R2 | DONE (local) | 16 fee-killers; library by timeframe: positive before -> after: 15m 7->1, 1h 9->1, 5m 1->0, 4h 1->0, 1d 1->1 |
| R4 | DONE (local) | paper_trading/ggm_prereg.py (immutable, commit + SHA-256 stamp, hash-checked runs), table ggm_preregistrations (sql/ggm.sql), web #/prereg, md export endpoint |
| R5 | DONE (local) | paper_trading/ggm_jobs.py monthly_scoreboard on the 1st (stored, Telegram), web #/scoreboard, PDF endpoint (no extra library) |
| R6 | PARTIAL | web Home edge card DONE; app Home in Phase 4 (M7) |
| R7 | BLOCKED | owner decision: deadline date (suggested 2027-08-15) -> docs/OWNER_TODO.md |
| P1 | PARTIAL | web Home strip DONE (MAIN current epoch / LAB + per wallet / forward test; prev-period delta; vs BTC via Kraken daily; <30 warning); SQL spot-check in tests/test_ggm.py; app in M7 |
| T1 | DONE | flag t1_paper_vs_live OFF, "no live account" (ggm_trading.paper_vs_live, web #/execution) |
| T2 | DONE | execution_quality (fill vs research entry; fee/notional) + hourly alert once/day |
| T3 | DONE | shadow_real (research/execution.cost_per_side, >= 0.15 %/side), web #/execution |
| T4 | PARTIAL | web #/tradereplay (candles via OKX live, 10 s cap; details always shown); app in M7 |
| T5 | DONE | leaderboard 7/30/90 d, "not a recommendation", <30 warning |
| T6 | DONE | risk_of_ruin Monte Carlo (bootstrap or win%/R), web #/tools |
| T7 | DONE | position_size (spot, risk <= 2 %, capped at account), web #/tools |
| T8 | DONE (web LAB charts) | BTC buy-and-hold + monthly DCA lines on LAB detail equity chart (shown when the curve spans >= 2 days) |
| T9 | DONE | heatmap + streaks for MAIN, each LAB, S-A-vt; web #/heatmap |
| T10 | DONE | savt_alert reads tracker rows only (test proves rows unchanged), once per day |
| W1 | PARTIAL | scan-gap detector + catch-up log + alert (ggm_jobs.scan_gaps); tracker missed days already backfilled by m1_watch.backfill_missing; paper engine NOT re-run for missed windows (would open MAIN/LAB trades late: decision GGM-D3) |
| W2 | DONE / BLOCKED | docs/KEEP_AWAKE.md (paid ~$7 BLOCKED owner purchase; cron-job.org BLOCKED owner account; GitHub Actions rejected: minutes); live /health 200, 15 bytes, no login |
| W3 | BLOCKED | live LAB walk-through needs the owner's password (tests/web_lab_e2e/run_ui.py; steps in OWNER_TODO); unauthenticated checks live: LAB routes 401 |
| W4 | DONE (local) | paper_trading/lab_exits.py on the GGM tick (flag w4 ON): breakeven, partial 50 %, trail (R-based), time stop, cooldown entry check; tests/test_lab_exits_shorts.py proves an exit profile changes exits + reconcile ok + MAIN untouched |
| W5 | DONE (local) | simulated shorts for custom LAB: flag w5_lab_shorts OFF + per-wallet allow_shorts; borrow 0.03 %/day; label "simulated short (not spot)"; tests |
| W6 | DONE | Advanced grouped (Research / Wallets & trades / Tools / System & learning), nothing removed; docs/WEB_PAGES.md |
| W7 | DONE (local) | tests/web_lab_e2e/check_360.py: 32/32 pages no overflow after fixing the Home strip |
| W8 | DONE (local) | paper_trading/ggm_alerts.py + alert history in grand_risk._send; web #/alerts with filters + explanations |
| W9 | DONE (local) | restore drill button (POST /api/v6/ggm/restore-drill, confirm, 1 per 10 min); monthly drill already in grand tick (k11) with Telegram |
| W10 | PARTIAL | web: automatic retry with countdown while the server wakes (timeout/502/503, up to 6 x 15 s); app in Phase 4 |
| DEPLOY-1 | DONE | Phase 1-3 deploy 5080b7e live 10:47:16 UTC; /health 200; /api/v6/ggm/* 401 without login; GGM tick live "ok" 10:49; migration ggm_tables applied (tested first inside BEGIN..ROLLBACK: 3 tables, 3 RLS, cut-off check; rollback -> 0); RLS 96/96, grants 0; MAIN md5 8a63edc1 + cash 100 + epoch 2 and tracker md5 5d87d9da identical at 10:51 |
| L1 | DONE | docs/PC_STATE.md: 9 uncommitted files in D:\sindhu, secret scan clean, decision = leave all (checkout 560 commits behind; meta.json touches the frozen library and must never be committed) |
| L2 | DONE | 21 worktrees tabled; 13 clean + merged (~0.7 GB) -> scripts/pc/close_safe_worktrees.ps1 (dry run default, NOT run) |
| L3 | DONE | docs/VENVS.md (stable 77 pkgs, data 11; difference pyarrow 21.0.0), requirements-research.txt, requirements-data.txt |
| L4 | DONE | scripts/pc/refresh_market_data.ps1 + per-user task "SINDHU research data refresh" Ready, next run 21 Nov 03:30 (verified Get-ScheduledTask); disable: Disable-ScheduledTask -TaskName "SINDHU research data refresh" |
| L5 | DONE | research/ggm/runner.py (prereg sha256 check, no data after 2026-11-04, never imports engine/wallets) + scripts/pc/run_research.ps1; tests/test_pc_tools.py 5 passed |
| L6 | BLOCKED | scripts/pc/weekly_backup.ps1 copy-only; Google Drive for desktop not installed (exit 3) |
| L7 | DONE | scripts/pc/disk_check.ps1 (warn < 20 GB); D: 29.1 GB free |
| L8 | DONE | docs/INDEX.md (180 docs grouped) |
| L9 | DONE | dev_local_server.py + Playwright scripts documented as the standard safe UI test path |
| B1 | pending | book addendum (21 Nov) |
| B2 | pending | |
| B3 | pending | |
| B4 | pending | |
| B5 | pending | |
| R3 | DONE (local) / deploy pending | research/ggm/history.py: Bitstamp + Coinbase daily for BTC ETH XRP LTC BCH ADA SOL up to 2026-11-04 (BTC from 2011-08-18), 43,424 rows in D:\sindhu_research_data\daily; docs/research/DATA_QUALITY.md: 0 non-positive, 0 after cut-off, cross-exchange disagreement 0.05-0.50 % of days (flag/drop rule); table research_candles_daily (RLS, CHECK day <= 2026-11-04) filled by the server itself (paper_trading/ggm_history_sync.py, once per day until complete) |
| CI-1 | FIXED | CI 44721925840 failed 1 test (guard: research code may not contain the sealed table's name; history.py docstring named it) -> wording fixed; tests/test_mobile_p1.py 33 passed |
| DEPLOY-2 | DONE | 62d4a23 live 06:58:33 UTC (21 Nov); /health 200; logs 06:58-07:19 clean (scans 0 errors; only the old coingecko fallback line); research_candles_daily filled by the server: 39,917 rows at 07:19, max day 2026-11-04; MAIN md5 8a63edc1 + cash 100 + epoch 2, tracker (<= 19 Nov) md5 5d87d9da identical |
| M1-M7, M9, W10-app, R6-app, P1-app, T4-app | DONE (server) / CI pending (Flutter) | app fork: sindhu_web/api/mobile_ggm.py (11 GET + devices + crash), lab_custom_create control action, per-strategy pause with decay confirm, widget lines, crash reporter, offline test, Home edge + performance, scorecard/leaderboard/heatmap/alerts/replay screens; server tests 89 passed (mobile_ggm 8 new); flutter analyze 0 errors / 0 warnings; Flutter widget tests run only in CI |
| M3 | DONE (server) | paper_trading/ggm_crash.py (sanitised twice, device hash only, 20/device/hour) + daily Telegram summary wired in ggm_jobs.tick |
| M5 | DONE | docs/MOBILE_DECISIONS.md decisions 55-61 |
| M8 | in progress | 1.2.0+5, docs/RELEASE_NOTES_1.2.0.md; CI release next |
| M9 | BLOCKED | push needs the owner's Firebase setup |
| CI-2 | DONE | mobile CI 44879754189 failed 2 tests (test-side: lazily built button off-screen; update-check fixture "1.2.0" no longer newer than the 1.2.0 build) -> fixed; CI 44880477016 mobile green (9m49s) + 44880477027 tests green |
| Q1-anon | PASS | publishable (anon) key REST read on ggm_preregistrations, research_candles_daily, ggm_crash_reports, wallet_positions, lab_trades -> 401 (42501) each |
| Q1-secrets | PASS | secret-pattern scan of GGM commits (693be7a~1..HEAD) and of all history (+ lines, all branches): 0 hits |
| Q1-deps | PASS (after fix) | pip-audit requirements-cloud: 6 advisories in urllib3 / certifi / multidict (pinned by ccxt 4.5.78) -> ccxt 4.5.93 + urllib3 2.8.0, certifi 2026.11.20, multidict 6.9.1; exchange tests 76 passed; pip-audit: no known vulnerabilities |
| M8 | DONE (CI) / local verify pending | tag mobile-v1.2.0 on e887b6b; mobile run 44881595950 green (check 10m27 + release 8m17) + tests 44881596052 green; apk 58,891,780 B sha256 c7155217...077e, aab 57,861,674 B sha256 e8cf3483...069e (CI SHA256SUMS); AAB cert SHA-256 92:2C:42:81..F3:40:DD = recorded upload key; secret scan in build clean; artifact download to D:\sindhu_releases\1.2.0 slow (~9 KB/s, rel.zip in raw/) -> local apksigner pending; /app_version still 1.1.0 until APK is with the owner; Play upload BLOCKED |
| DEPLOY-3 | DONE | e887b6b live 07:44:57 UTC; logs after: only old coingecko fallback line; MAIN md5 8a63edc1 / cash 100 / epoch 2 and tracker (<= 19 Nov) md5 5d87d9da identical (21 Nov ~09:40 UTC); server research_candles_daily 43,424 rows, max day 2026-11-04 |
| REPORT | DONE | docs/GGM_REPORT.md (sections 1-9), docs/OWNER_TODO.md GGM section; overall ~92 % |
| BK1-BK4, B1-B5 | DONE / cover BLOCKED | book fork: D:\sindhu\book\SINDHU_Book_v1.pdf, 287 pages (pypdf), 48 bookmarks, 26 TOC links, sha256 0884b849d6e6...; 20 chapters + appendices A-F, every chapter 5-point summary + FAQ; B1 journey (EXACT/ESTIMATED dates), B2 languages (178,396 lines measured), B3 35 prompts / 101,314 words, B4 six owner boxes + derived lessons, B5 wired + weekly refresh scripts; re-checked by me: 0 email addresses, 0 secret patterns, tests/test_book_tools.py 8 passed; cover image not found -> placeholder (owner places SINDHU_BOOK_COVER_FINAL.png); PDFs/build kept out of git (.gitignore) |
