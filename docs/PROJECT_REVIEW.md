# Project review - 30 points (master plan V4 Section 10)

Checked against the repo on 8 Nov 2026, 20:40 UTC (9 Nov 01:40 PKT), branch `masterplan/partA` at `65950c0` (+ this commit). Live Cloud: Gate H3 merge `115b950` (= `9aba467`, deployed 8 Nov 20:32 UTC (9 Nov 01:32 PKT)); no V4 feature is live yet.
Status: **FIXED** (evidence in repo) / **IN PROGRESS** (partly done or being built) / **OWNER** (needs the owner) / **LATER** (plan only). A point is FIXED only when a file or commit proves it; V4 work is not on Cloud yet.

## A. 10 mistakes
| # | Point | Status | Proof (one line) |
|---|---|---|---|
| 1 | Weak secrets / repo exposure | OWNER | Repos private + 2FA by owner 8 Nov (docs/OWNER_TODO.md V4 tasks); secret scan clean except test fixtures (`f5e4f5a`, `tools/secret_scan.py`); rotation of DB password / bot token / dashboard password still owner (docs/SECRETS_ROTATION.md) |
| 2 | Login page showed trading | FIXED | Login V3 `99d8d95` live in H1 `259a29f`; tests/test_login_v3.py checks no project words on page, files and network |
| 3 | No DB backup; Cloud history lost in the DB move | IN PROGRESS | Backup export + weekly tool + restore test `a36dc05` (tools/backup_cloud.py, tools/restore_test.py); first live Cloud backup run is owner task 8 (NOT VERIFIED); Neon history before 7 Nov cannot be recovered |
| 4 | RLS off on public tables | OWNER | Prepared, not applied: docs/RLS_PLAN.md + sql/rls_enable_all_public_tables.sql (`8169bf2`); needs "RLS laga do" or Data API off |
| 5 | Confidence model (AUC 0.463) still shown | IN PROGRESS | Hide flag exists but default OFF (`4caee0a`, paper_trading/telegram_bot.py `SINDHU_HIDE_CONFIDENCE`); V4 R5 "hide until AUC >= 0.55" not done |
| 6 | Many strategies failed, mostly 1m/15m | IN PROGRESS | ST1-ST10 0 ROBUST (docs/STRATEGIES_V3_SUMMARY.md); V4 R1 daily strategies work started (research/r1/, uncommitted at review time) - NOT VERIFIED |
| 7 | Heavy scan on a tiny free server | IN PROGRESS | Scan ~24 s, RSS 216-245 MB after H1 (S1 memo `5c5d132`, S9 `977fb50`, S5 `40cb102`); full tiered bias->armed->entry (V3-S1) still PARTIAL; V4 state says ~350 MB of 450 MB |
| 8 | Two tools and branches (Codex + Claude) mixed code | IN PROGRESS | Codex cleanup `cf5dc40` (docs/CODEX_CLEANUP.md); one deploy branch rule; old Render service on `main` still to suspend (owner task 7); several local branches remain |
| 9 | Moving on while tests failed | IN PROGRESS | V4 rule 8; failing test found on `b9f9b49` fixed in `9aba467`, full suite 3,046 passed before the H3 deploy; CI .github/workflows/tests.yml runs but Render does not wait for it (owner setting, OWNER_TODO section M) |
| 10 | Plan too big for the time | IN PROGRESS | V4 Section 3 tiers MUST/SHOULD/COULD/LATER and "drop COULD first"; V3 ended ~70% audited (docs/CARRY_OVER_AUDIT.md) - outcome for V4 not known yet |

## B. 10 suggestions
| # | Point | Status | Proof (one line) |
|---|---|---|---|
| 11 | BTC 200-day filter | IN PROGRESS | Used inside ST02/ST06/ST09 (docs/strategies_v3/ZERO_TRADES_CHECK.md); as a filter on all long strategies = V4 R1 #3, not done |
| 12 | Daily trend ensemble | IN PROGRESS | V4 R1 #5 (vote of Donchian 1d, TSMOM 1d, Ichimoku 1d); not built/committed at review time |
| 13 | Volatility sizing | FIXED | R2 vol-regime factor (can only shrink) wired in paper_trading/wallet.py (`dd241cc`); full vol-targeted sizing for R1-5 still to come |
| 14 | Trailing / time exits | IN PROGRESS | V4 X1 not started; older trailing logic exists in paper_trading/position_manager.py but not as registered, backtested variants |
| 15 | WebSocket + cache | IN PROGRESS | S3 resample cache `b862271`; WebSocket feed wired as flag-gated fallback, default OFF (`c8809ad`); not live on Cloud |
| 16 | Daily backup | IN PROGRESS | Weekly (not daily) owner-run backup (`a36dc05`); Windows task "Weekly backup Sun" needs install_tasks.cmd (owner task 6); no automatic Cloud-side backup |
| 17 | Health dashboard | FIXED | System page safety tiles + `/health/details` limits (`9ed6da8`, `f06e6bf` limit guardian); V4 O1 extra /health fields still IN PROGRESS |
| 18 | Decay alert | FIXED | Decay monitor + WARN alert (never pauses) `774c84f`, `dd241cc`; reaches the owner only after OWNER_CHAT_ID (owner task 1); X5 auto-pause not built |
| 19 | Coin filter | IN PROGRESS | Cloud runs 10 coins "liquidity" mode (owner log 8 Nov); V4 X4 (top-20, block new listings and pumps) not built |
| 20 | Hide confidence model | IN PROGRESS | Same as point 5: flag `SINDHU_HIDE_CONFIDENCE` OFF by default; V4 R5 not done |

## C. 10 advice
| # | Point | Status | Proof (one line) |
|---|---|---|---|
| 21 | One deploy branch | OWNER | Only `codex/trading-intelligence` deploys SINDHU (render.yaml, V4 rule 12); old service `Sindhu-cloud-` still auto-deploys `main` until the owner suspends it (OWNER_TODO V4 task 7) |
| 22 | Tests before merge | OWNER | Rule + full-suite gates (H1/H2 recorded in docs/MASTER_PLAN_V3_STATE.md); making a red CI block the Render deploy is an owner setting (OWNER_TODO section M) |
| 23 | Heavy work on laptop | FIXED | Cloud imports no backtest/evolution/research code (`6c943fb`, docs/RUNBOOK.md section 11) |
| 24 | Prove 1d/4h first | IN PROGRESS | V4 R1 is all daily/weekly strategies; results not in yet |
| 25 | Register before test | FIXED | ST01-ST10 prereg commit `238a87c` before any run; test register `da12d36`; validator now requires a register entry (`0e6df3f`) |
| 26 | Do not touch the forward test until 5 Jan 2027 | FIXED | Forward discipline `2768743` (research/forward_discipline.py), docs/FORWARD_TEST_PROTOCOL.md; must hold until 5 Jan 2027 |
| 27 | Monitor free-plan limits | FIXED | Limit guardian `f06e6bf` (DB vs 500 MB at 70/90%, memory 430 MB, restarts); V4 A3 80% Telegram alert still IN PROGRESS; Supabase egress not measured |
| 28 | Runbook | FIXED | docs/RUNBOOK.md incl. Hinglish section 0 "Cloud band ho to kya karna hai" (`8169bf2`) |
| 29 | Cut scope by priority | FIXED | docs/MASTER_PLAN_V4.md Section 3 priority tiers + LATER items moved to docs/HANDOVER/LATER_PLANS.md (`022a8e6`) |
| 30 | Version notes / changelog | FIXED | CHANGELOG.md (this commit, from git log); build id in the dashboard footer since V2 (`2989fcb`) |

## Counts
Exact list: FIXED = 2, 13, 17, 18, 23, 25, 26, 27, 28, 29, 30 (**11**); IN PROGRESS = 3, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 19, 20, 24 (**15**); OWNER = 1, 4, 21, 22 (**4**); LATER = none (**0**). Total 30.

## Hinglish summary
30 mein se 11 point theek ho chuke hain (saboot ke saath), 15 par kaam chal raha hai, aur 4 tumhare haath mein hain: secrets badalna, RLS ka faisla, purani Render service suspend karna, aur Render ko "CI pass hone ke baad deploy" par lagana. Sabse badi sachchai wahi hai: abhi koi strategy ROBUST nahi, edge saabit nahi.
