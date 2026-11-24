# Changelog

All times are commit author times from `git log --format='%h %ad %s'`, shown as `HH:MM UTC (HH:MM PKT)` (PKT = UTC+5). "Deployed" means the commit went live on the Cloud service (Render, `sindhu-cloud-1.onrender.com`, branch `codex/trading-intelligence`); deploy times come from docs/ROLLBACK.md. Paper trading only in every version. No version demonstrated a trading edge.
The build id is shown in the dashboard footer (`build <commit>-<hash>`, since V2) and in `/health/details` after login.


## Reliability + owner docs (24 Nov 2026, MASTER RUN P8/P10, branches codex/master-run-P8 / -P10, not deployed)
- P8: 30 safe-stop tests (bad/stale/duplicate candles, feed pause and resume, entry reject with reason, scan_failed alert), `ops/reliability/` kit (Cloudflare Worker cron, Supabase pg_cron SQL, Healthchecks.io ping helper; none executed), `docs/RELIABILITY.md` section 7, read-only browser sweep script `tests/web_lab_e2e/qa_sweep.py`. No trading logic changed.
- P10: `docs/OWNER_GUIDE.md` (Hinglish) + `docs/OWNER_GUIDE_EN.md`, `docs/GLOSSARY.md`, prioritised master-run list at the top of `docs/OWNER_TODO.md`.
## Home explainer (24 Nov 2026, MASTER RUN P6, branch codex/master-run-P6, not deployed)
- Home card "Why does MAIN_WALLET have 0 trades?" (last 3 days of journal reasons, read only, Hinglish + English), edge card shows last scan, progress strip arrows for win %, PnL, RR and a books label per row. Scorecard re-run reproduced the stored numbers (0/45 pass).

## Web LAB wallets (20 Nov 2026) - LAB-1..5 and custom LAB on the web dashboard
- Root cause of the "nothing happens" create form: the POST reached the server and got 400 (validation); the reason showed only in a short toast.
  Now: browser-side checks, field-level errors (EN + Hinglish), server logs the failing field, searchable checklist picker.
- Wallets page: MAIN (+ NO_ELIGIBLE_STRATEGY explainer), research groups LAB-1..5, custom LAB; LAB detail page; per-strategy pause/resume (web + phone);
  skip journal for the research groups; custom LAB now also gets the shared LAB risk gate. No new tables. MAIN unchanged.

## Web demo (20 Nov 2026) - SINDHU Intelligence website
- `8255d03` real server: web guests (bcrypt 12, max 5), narrow bridge (verify / session-check), Telegram /guest_new|list|extend|revoke|revoke_all
  (offline Android codes moved to /guest_code*). `cddb76d` demo_web site + tests + Playwright/Lighthouse workflow.
- New Render service `sindhu-intelligence-demo` (free); real server deploys `9f7db74`, `b611532`, `cb37c56`. MAIN unchanged.

## Grand plan (20 Nov 2026) - research integrity, S43/S44, risk + monitoring, demo app, 22 usability features, app 1.1.0
- `0e123d3` R1-R4: experiments ledger, DSR/PSR + PBO (CSCV), walk-forward + purged k-fold, cost-floor execution model.
- `f570557` / `c374108` pre-registration of S43 / S44 (+ amendment A1), both committed before any data run. `f185ae9` integrity report,
  one evaluation run each: **S43 FAIL, S44 FAIL**; risk + readiness + monitoring server (LAB gates, MAIN shadow). Deployed `8209c88`.
- `4eea1f4` app: research hub, forward test, readiness, risk, ledger, compare, backup; Home today card, lights, weather, favourites, search,
  "Kya badla?", summary + voice + PDF, quiet hours, glossary, help, tour, notes, export, widget, shortcuts, deep links. Deployed `da66142`.
- demo app "SINDHU Intelligence" (offline, synthetic data, guest codes) + Telegram `/panel`, `/quiet`, `/lab_stop`, `/guest_*`. Deployed `519ac0a`.
Paper only. MAIN, gates, epoch 2 and the S-A-vt forward test unchanged (verified by SQL).

## Mobile P3 (20 Nov 2026) - app 1.0.0, five LAB research wallets, owner controls, app lock
- `463ce5a` - five backtest-bucket LAB wallets (own tables, frozen snapshot, mirrors existing research positions), owner controls
  (allow-list, 10-min control token, idempotency, 5 per 10 min, MAIN rejected), `/app_version`, push flag (off). Deployed (`3841656`).
- `9932288` - app: PIN + fingerprint lock, LAB overview/detail with pause/resume, update banner, Settings sections, v1.0.0+3.
- `4ca2672` (deploy) - app lock lifecycle fix found by the new widget test.
- Home "Market gate" shows the real BTC daily-average reading (P2 decision 29 fixed).
Paper only. MAIN, gates, epoch 2 and the S-A-vt forward test unchanged (verified by SQL).

## V4 - in progress (started 8 Nov 2026, 17:50 UTC (22:50 PKT)) - V4 features NOT deployed yet (H3 carried only V3 work)
Plan: docs/MASTER_PLAN_V4.md; live status: docs/MASTER_PLAN_V4_STATE.md. Commits so far on `masterplan/partA` (not merged to the deploy branch):
- `9aba467` 17:51 UTC (22:51 PKT) 8 Nov - fix outdated L2 lesson test; add MASTER_PLAN_V4.md. `e36fb60` 17:56 UTC (22:56 PKT) - V4 state file.
- `022a8e6` 18:14 UTC (23:14 PKT) - O2 HANDOVER folder: Hinglish/English README, 5 prompts with the hard rules, LATER_PLANS.
- `c8809ad` 18:16 UTC (23:16 PKT) - V3-D5 WebSocket feed verified on the laptop, flag-gated fallback (default OFF).
- `0e6df3f` 18:18 UTC (23:18 PKT) - V3-VAL validator refuses ROBUST/FRAGILE/PROMISING without benchmarks + register entry.
- `8169bf2` 18:25 UTC (23:25 PKT) - SEC-B RLS plan + prepared SQL (not applied), SEC-E rotation guide, A4 Hinglish runbook section.
- `72a8ee2` 18:28 UTC (23:28 PKT) - V4 owner tasks in OWNER_TODO (repo private / 2FA marked DONE).
- `d9abaf0` 20:29 UTC (01:29 PKT, 9 Nov) - V3-WIRE proof: cluster, same-bet and heat caps fire through the live wallet path.
- `65950c0` 20:31 UTC (01:31 PKT, 9 Nov) - T1/U3 backend: UTC+PKT formatter, daily Hinglish report, `/api/v4/aaj`, `/api/v4/daily-reports`.
- Later commits (R1 pre-registration `f275173`/`040738a`, U5 login `4fbdef1`, Z1 `737c438`, ...): see `git log`. This file, docs/PROJECT_REVIEW.md and docs/PORTFOLIO_README.md landed inside `4fbdef1` (shared index), wording fixes after it.
Next gate: H4 (Section 0 complete, full suite green, deploy, `/health` OK 15 min).

## V3 - Gate H3 - merge `115b950` (tree = `9aba467`) - deployed 8 Nov 2026, 20:32 UTC (9 Nov 01:32 PKT) - LIVE
All post-H2 V3 work (soak monitor, WebSocket module off, L1/L2/X10/R2 wiring, Z1 evidence, V3 docs, UI1 Edge page and chips) plus the L2 test fix. Full suite on `9aba467`: 3,046 passed, 1 timing flake that passes alone. 9.5 h later: /health GET+HEAD 200, memory 201-219 MB, warm scans ~20 s (docs/MASTER_PLAN_V4_STATE.md, `e7af522`).

## V3 - Gate H2 - `28ba1b5` - committed 8 Nov 2026, 14:38 UTC (19:38 PKT); deployed 14:41 UTC (19:41 PKT)
S3 bounded resampled-candle cache; D3/D4 free context data and second-exchange cross-check; X06 macro event window, X07 stablecoin depeg pause, X08 same-bet cap, X09 capacity check; X01 signal expiry, X02 liquidity slippage, X05 shock pause, X12 drawdown throttle; X11 champion vs challenger (never promotes), X15 alert levels + daily digest, X16 drift report, X17 config change log (looser changes need confirm), X20 honest edge report; reports API, safety tiles on the System page; docs.
After H2 (deployed later with H3): `a00008f` soak monitor + WebSocket module, `b96d6b1` carry-over audit (25 DONE / 34 PARTIAL), `dd241cc` L1/L2/X10/R2 wired, `f5e4f5a` Z1 evidence (gate values, secret scan, zero-trade check), `300e6e1` V3 docs, `b9f9b49` 17:12 UTC (22:12 PKT) UI1 Edge page and status chips.

## V3 - Gate H1 - `259a29f` - committed 8 Nov 2026, 11:40 UTC (16:40 PKT); deployed 11:46 UTC (16:46 PKT)
Speed (S1 candle-close memo, S5 memory release, S6 cached strategy config, S9 7-day fast-role window): warm scan about 24 s on Supabase. Safety gates (D1 closed-candle guard tests, D2 data quality, X03 feed guard, X04 clock drift), wallet heat 4% and cluster 2% caps, X13 lockbox + test register, X14 reproducibility block, X18 owner-only backup export, X19 limit guardian, ST1-ST10 pre-registered research (0 ROBUST), Login V3 (private public surface), engine Start/Stop card on the System page.

## Login V3 - `99d8d95` - 7 Nov 2026, 15:27 UTC (20:27 PKT) (went live inside H1)
New intro and sign-in, `/health` minimal for signed-out users, details behind login, local launcher with plain-words errors, local app always on SQLite.

## Database move Neon -> Supabase - 7 Nov 2026
Neon refused connections from 6 Nov 2026, 17:32 UTC (22:32 PKT) (quota). Cloud moved to Supabase on 7 Nov; Neon data was not migrated (Cloud trade history before 7 Nov is not on Cloud).

## V2 - Gate G2 - `2989fcb` - 7 Nov 2026, 09:57 UTC (14:57 PKT)
Design system, login v2, new pages (`/` new app, `/legacy` old dashboard), R2/R5 fixes (cloud_settings read cache). Deploy first failed at start-up because of the Neon quota; live on Supabase afterwards.

## V2 - Gate G1 - `ab38f58` - 6 Nov 2026, 07:38 UTC (12:38 PKT)
R1-R7, R9, R10 (reliability, memory, login recovery).

## Master plan V1 - D1 / D2 / D3 - 5-6 Nov 2026
- D1 `6390321` 5 Nov, 22:37 UTC (6 Nov 03:37 PKT): HEAD on /health, light 404, incremental candles, deadlines, Neon breaker, no Bybit, public signals off.
- D2 `02d12c3` 5 Nov, 23:07 UTC (6 Nov 04:07 PKT): MAIN_WALLET ($100 real-like rules), owner-only commands, Cloud password guard, self-check, `/health/details`.
- D3 `3eabeac` 6 Nov, 03:37 UTC (08:37 PKT): UI part C, wallet sizing cap, ops scripts, docs.

## Recovery days 1-7 - 3-5 Nov 2026
`100a297` 3 Nov, 08:45 UTC (13:45 PKT) recovery/stable; Codex cleanup (`cf5dc40`), hermetic tests, DB size guard, safe local start, stale-data logging, scorecard. Day 7 final `c035ca3` 5 Nov, 13:28 UTC (18:28 PKT).

## Codex period - 10-15 Oct 2026 (branch `codex/*`)
`5fa95f3` 10 Oct, 16:45 UTC (21:45 PKT) educational trading intelligence and isolated virtual sessions; public candle archives and offline research validation; shared paper wallet `c223070` 15 Oct, 23:26 UTC (16 Oct 04:26 PKT). Most of it was removed again in the 3 Nov Codex cleanup (docs/CODEX_CLEANUP.md).

## Cloud + feature batches - 1-17 Sep 2026
Cloud runner and Render deploy with `/health` (1 Sep), exchange failover for Render geo-blocks, Postgres schema fixes, Grand Master Prompt phases, Telegram signal quality, PKT time display, pinned cloud dependencies. Security note: `1712668` 13 Sep removed a temporary diagnostic endpoint that had exposed the bot token in a response (token rotation is still an owner task). Last `main` commit: `b2e790c` 16 Sep, 23:31 UTC (17 Sep 04:31 PKT).

## Feature batches - 1-5 Aug 2026
Multi-pass AI strategy extraction, optimizer speed-up, Roman Urdu toggle, Daily Honest Report, Challenge Mode (tracking only), Strategy Wizard.

## Baseline - `9262319` - 12 Jul 2026, 17:02 UTC (22:02 PKT)
First commit of the SINDHU research bot; July added the backtest engine fixes, automation pipeline, evolution engine, paper trading groups and Telegram integration (`4d6a592` 27 Jul, 10:46 UTC (15:46 PKT)).
