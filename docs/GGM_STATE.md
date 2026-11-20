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
