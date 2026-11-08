# Carry-over audit (plan section 0.3 / F3 item 11), 8 Nov 2026

Method: read docs/MASTER_PLAN_FINAL_REPORT.md, docs/MASTER_PLAN_V2_FINAL_REPORT.md, both old state files, docs/MASTER_PLAN_V3_STATE.md, `git log` of D:\sindhu_wtA (HEAD c8ecb99) and the files that exist. Nothing was run on Cloud. Anything not seen in the repo is NOT VERIFIED. No code, no secrets, no commits.

## 1. Unfinished Plan V1 steps (C1)

The V1 final report does not print the number "7". Reading its point table, exactly seven rows are marked not done / blocked / excluded (the many PARTIAL rows are listed separately below). 37 + 7 = 44, which matches "37 of 44".

| V1 ID | Status in V1 report | Decision | Where it is now |
|---|---|---|---|
| P7 Cloud only 1h/4h/1d | Excluded by owner | OBSOLETE (owner exclusion stays, plan 0.2.3). Load is handled by the tiered scan | V3 S1 (candle-close memo, 83 % evaluations skipped; full bias/armed gating still PARTIAL) |
| P16 Old Render services | Blocked-owner | STILL NEEDED (owner task) | OWNER_TODO / plan section 21 item 7 |
| P17 Secrets rotation | Blocked-owner | STILL NEEDED (owner task) | V3 SEC4 + docs/SECRETS_ROTATION.md; SEC4 text still names Neon (gap noted in docs/SECURITY_CHECKS_V3.md) |
| P26 WebSocket 1m feed | Not done | COVERED by V3 D5 (= C2) | D5 not a row of the 59; uncommitted data_engine/ws_feed.py + tests/test_ws_feed.py in the tree |
| U5 Tables | Not done | OBSOLETE (done in Plan V2) | V2 U5 done: `S2.table` |
| U8 Charts | Not done | OBSOLETE (done in Plan V2) | V2 U8 done: uPlot charts |
| U10 Settings page | Not done | OBSOLETE (done in Plan V2) | V2 U10 / W8 done |

V1 PARTIAL rows and what happened to them: P5 closed in V2 R1; P27, P29, P34, P35, P46, U6, U7, U9 closed or reduced in V2 (U6, U7, U9, P46 remain partial for the 24 LEGACY pages, accepted); P9 = C3; P11 closed in V2 R3 (359-392 MB), then Supabase 216-245 MB; P15 OWNER_CHAT_ID still an owner task (V3 X15 shows a setup warning); P18-P20, P42, P44 Windows tasks installed by the owner only (V3 O3, owner item 6); P45 same.

## 2. Unfinished Plan V2 steps

V2 report: 34 of 36 done; blocked R7 and X1. Skipped Tier 3 items are counted as done by the report but are listed too.

| V2 ID | Status | Decision |
|---|---|---|
| R7 / P9 Postgres settings test | BLOCKED | STILL NEEDED as C3 (see table below); no local Postgres or Docker on this laptop (`which psql docker` empty) |
| X1 Deploy G2 | BLOCKED then | OBSOLETE: G2 2989fcb went live on Supabase; superseded by V3 gates H1 (259a29f) and H2 (28ba1b5) |
| R8 / P26 WebSocket | SKIPPED | COVERED by V3 D5 |
| LG6 / L7 TOTP | SKIPPED | NOT planned in V3 (C5), owner-optional |
| N3 / R9 soak | DONE with 7 samples | STILL NEEDED as C4; restarted 8 Nov ~15:23 UTC, still running |

## 3. Carry-over register C1-C7

| ID | Item | Status | Evidence |
|---|---|---|---|
| C1 | List and decide the 7 unfinished V1 steps | DONE (this document) | section 1; also recorded in state row F3 |
| C2 | WebSocket feed = D5 | NOT DONE (in progress, uncommitted) | `data_engine/ws_feed.py` and `tests/test_ws_feed.py` are untracked; no commit; not in the 59-row state file; plan says Tier 3, off by default on Cloud |
| C3 | Settings 50-cycle test on non-production Postgres | BLOCKED | no `psql`, `docker`, `pg_ctl` on PATH; `tools/settings_cycles.py --postgres` guard exists (b61a34c, tests/test_settings_cycles_pg_guard.py); SQLite 50/50 only (docs/SETTINGS_TEST_REPORT.md says Postgres BLOCKED). S6 (Day 3) did not run it. Needs: owner installs local Postgres, or decides to skip |
| C4 | 48 h soak on Supabase-backed Cloud | BLOCKED/IN PROGRESS | docs/SOAK_V3.md (uncommitted): started 8 Nov ~15:23 UTC, ends ~10 Nov 15:23 UTC, `tools/soak_monitor_v3.py`, `tools/soak_report.py`; report only possible after it ends; dies if the laptop sleeps. Final report lists it as not done |
| C5 | TOTP two-factor | NOT DONE (by plan) | not built; listed in V3 final report section 3 |
| C6 | Verify V2 G2 deploy checks once | DONE | G2 live 2989fcb on Supabase (state row F1: /health 200 0.95-1.86 s, commit 2989fcb); H1/H2 later re-verified /health GET+HEAD, RSS 205-245 MB. NOT VERIFIED separately: login/pages on Cloud (owner login confirmation still open) |
| C7 | Old owner tasks merged into V3 list | DONE (docs); owner actions OPEN | docs/OWNER_TODO.md (8 Nov V3 security section, sleep guide, Windows tasks, OWNER_CHAT_ID, old Render services, secret rotation); SECRETS_ROTATION.md still has the Neon step 4 |

## 4. Gaps found (plan requirements not traceable to a file or commit)

1. **Z1 has no evidence.** No Z1 commit or document: F2 metrics not re-measured, no script printing gate values vs required minimums (Rule 2.1.2), no final-commit secret scan (only SEC2 pattern scan on 32b3bdc), S1/S4 not rerun on the final commit, no wallet reconciliation record. State: PARTIAL.
2. **Z2 final report is incomplete vs plan section 22:** no per-ID table (59 steps + registry + C1-C7), no before/after table, no strategies table (ST1-ST10 with CI, percentile, lockbox), no risk-layer table. States "about 55 of 59" without a list.
3. **docs/MASTER_PLAN_V3_RESULTS.md never created** (plan Part S: every step ends with a before/after row).
4. **Handover pack deviates (O4):** single docs/HANDOVER_PACK.md; missing docs/HANDOVER/ folder, RULES_FOR_ANY_AI.md, PROMPT_TEMPLATES.md (5 prompts), MAP.md, CHECKLIST_WEEKLY.md. The pack also points to PART1/COMPLETE plan files.
5. **L1/L2/X10 are modules only** (`paper_trading/learning_v3.py`, no caller anywhere): tags not stored on trades, lesson gate not wired into `lesson_auto_apply` (the F3 audit flagged that it can promote lessons itself), no decay run/chip/alert, no 30-trade rollback.
6. **R2 volatility sizing not wired** into wallet sizing (functions exist in `risk_v3.py`; no call in `wallet.py`). R1 journal cluster logging and cluster map, R3 heat on Home/digest: not verified.
7. **X02.3 scaling table** ($100/$1k/$10k/$100k profit factor) missing from the edge report.
8. **V1/V3 not enforced in the validator:** `benchmarks_v3` is used only by research/analyze_st.py; the ROBUST class does not require beating both benchmarks; `data_platform/rigor.py` BH does not read the register total (two BH implementations remain). Whole-library vs BTC not computed.
9. **S1 only step 1** (candle-close memo): bias -> armed -> entry tiers and the 7-day stored-data replay (tools/tiered_equivalence.py) not done. S9 background backfill, S6 one-transaction-per-scan, S5 tracemalloc profile, S4 OKX parity (to run on Cloud) not done.
10. **UI1 mostly missing:** no edge report page (only `/api/edge-report`), no strategy status chips (DECAY_WARNING, ARCHIVED_RESEARCH), no queue/tier/limit gauges; screenshots in docs/ui/v3b cover only the engine card. System safety tiles and Strategies correlation table were never seen in a browser (V3 final report says so).
11. **X16 docs/DRIFT_REPORT.md not produced** (module and endpoint only); edge/drift/champion pages have no UI.
12. **SEC1 loose ends:** docs/TASK_LOGIN_V3_REPORT.md still says Neon blocks deploy (plan SEC1.3 asked to correct it); no comparison with the owner's approved design (reference file never found); owner has not confirmed Cloud login.
13. **SEC5 file name:** plan asks docs/SECURITY_PUBLIC_SURFACE.md; content lives in docs/SECURITY_CHECKS_V3.md; live Cloud route list, Supabase public-key check (SEC3/5.3) NOT VERIFIED.
14. **O5:** docs/SECURITY_REVIEW.md, PARITY.md, FORWARD_TEST_LOG.md, ROLLBACK.md not updated in V3 commits; SECRETS_ROTATION.md still names Neon.
15. **Zero-trade strategies:** ST02, ST06, ST09 report 0 trades over the development window. INSUFFICIENT_DATA is the correct label, but 0 (not a handful) should be confirmed as legitimate (BTC 200-day filter, universe) rather than an implementation fault. Not checked here.
16. **D5 and C4 in progress but uncommitted**; D5 is not a row in the state file.
17. **Commit hygiene:** commit e597af5 is titled "Test fake context accepts the S3 ohlcv_fn keyword" but contains the O2/O3 work (scorecard, digest sample, sleep guide, resume test). Traceability depends on this note.
18. **Unverified live paths** (all NOT VERIFIED per V3 final report): real Telegram sends (X15/O2), D4 second-exchange fetch, X07 live call, Windows task installer, sleep/wake, 409 handling in settings forms, S3 speed gain, X18 live restore test on a real Cloud export, X19 egress.

## 5. State file counts after this audit

59 steps: 25 DONE / 34 PARTIAL / 0 TODO / 0 BLOCKED. Row-by-row reasons are in docs/MASTER_PLAN_V3_STATE.md (tag `[Audit 8 Nov: ...]`).
