# SINDHU MASTER PLAN V3 — PART 1 OF 3
## Rules, Current State, Point Registry, Speed and Data

**Document set:** PART 1 (this file) · PART 2 (`MASTER_PLAN_V3_PART2.md`: strategies, validation, risk, learning) · PART 3 (`MASTER_PLAN_V3_PART3.md`: operations, security, 7-day schedule, deploy gates, final report).
**Owner:** Sindhu. **Executor:** Claude Code on the owner's laptop. **Language of the final summary:** Hinglish bullets. **Language of code and docs:** English.
**Written:** 2026-11-07 (Pakistan evening). **Target window:** 7 days, 2026-11-07 to 2026-11-13, because the owner's Claude subscription ends around 2026-11-13 and cannot be renewed. Everything in this plan is designed so that SINDHU keeps running safely on its own after that date.

> HOW TO USE THESE THREE FILES: Claude Code must read all three parts before starting. Part 1 defines rules and the registry of every point (ID, name). Part 2 and Part 3 define the steps. The master index in Section 1.3 lists every step in execution order. Nothing may be skipped silently: every point ID in Section 4 ends up in the final report with a status.

---

## 1. PURPOSE AND INDEX

### 1.1 What this plan is for

SINDHU is a self-learning crypto **paper-trading** system. It imports strategies, backtests them, paper-trades the ones that pass, and sends Telegram signals (public signals are OFF by default). The owner wants it to become as close as possible to what a professional quantitative desk would run on free data, in seven days, and then keep running without anyone babysitting it.

Be honest about what "intelligent" can mean in seven days. Plan-time facts: 0 strategies were ROBUST, 1 was FRAGILE, 36 FAILED, 5 had insufficient data. The confidence score had an AUC of 0.463, which is worse than a coin flip. The forward test that can actually prove an edge started on 2026-11-06 and its verdict cannot come before 2027-01-05. So the goal of these seven days is **not** to claim profitability. The goal is:

1. A system whose numbers can be **trusted** (correct data, honest validation, honest reporting).
2. A system that is **fast and stable** on the free tiers it runs on.
3. A system with a **professional risk layer** and a learning loop that does not fool itself.
4. A **wider and better pool of candidate strategies** (10 new ones), tested without weakening any gate.
5. A system that **runs and reports by itself**, with a handover pack, once the subscription ends.

If an edge exists, the forward test will show it. If it does not, the system must say so plainly.

### 1.2 Mental model: how a live signal is produced (the pipeline this plan hardens)

For a coin such as BTC/USDT with a multi-timeframe strategy:

1. **Data layer:** candles arrive from an exchange (free public API). Only **closed** candles are ever used for decisions.
2. **1h = bias.** Evaluated once per closed 1h candle: is the larger trend/zone favourable?
3. **15m = analysis.** Evaluated once per closed 15m candle, but only for coins whose 1h bias passed.
4. **1m = entry.** Evaluated once per closed 1m candle, but only for "armed" coins (bias and analysis both passed). Typically 2–5 coins out of 50, not all 50.
5. **Gates:** freshness, duplicate guard, wallet rules, risk limits, daily loss limit, shock breakers, cluster caps.
6. **Decision journal:** every entry, exit and rejection is written with the inputs that caused it.
7. **Outcome tracking:** win or loss, with costs, attributed to a reason.
8. **Learning:** only after enough trades per strategy, and only as a *suggestion* that needs owner approval.
9. **Monitoring:** health, data quality, limits, decay, daily/weekly reports.

Today's scanner (plan-time understanding, not fully verified) evaluates broadly each scan. The biggest speed and cost win is the tiered flow in step S1.

### 1.3 Master index (execution order)

| # | Step | Part | Points |
|---|---|---|---|
| 1 | F1 Close previous tasks cleanly | 1 | F1 |
| 2 | F2 Baseline measurements | 1 | F2 |
| 3 | F3 Read-only audit of current code paths | 1 | F3 |
| 4 | SEC1 Finish Login V3 and deploy-readiness | 3 | SEC1 |
| 5 | S2 Per-stage profiling (local and Cloud) | 1 | S2 |
| 6 | S1 Tiered multi-timeframe scan | 1 | S1 |
| 7 | S9 Shrink 1m window, incremental everywhere | 1 | S9 |
| 8 | D1 Closed-candle guard and test | 1 | D1 |
| 9 | S3 Resampled-candle cache | 1 | S3 |
| 10 | S4 Live vs backtest candle parity test | 1 | S4 |
| 11 | S6 Database latency on Supabase, batching | 1 | S6 |
| 12 | S5 Memory headroom | 1 | S5 |
| 13 | S7 Local speed and hygiene | 1 | S7 |
| 14 | S8 Workload split (heavy local, live on Cloud) | 1 | S8 |
| 15 | D2 Data-quality monitor | 1 | D2 |
| 16 | X03 Feed-down auto-pause | 1 | X03 |
| 17 | X04 Clock drift check | 1 | X04 |
| 18 | D3 Free context data: funding, open interest, sentiment | 1 | D3 |
| 19 | D4 Two-exchange cross-check | 1 | D4 |
| 20 | ST0 Research and pre-registration | 2 | ST0 |
| 21 | V1 Benchmarks (buy-and-hold, random entry) | 2 | V1 |
| 22 | V2 Walk-forward framework | 2 | V2 |
| 23 | X13 Lockbox | 2 | X13 |
| 24 | V3 Multiple-testing accounting | 2 | V3 |
| 25 | ST1–ST10 Ten new strategies (parallel background) | 2 | ST1–ST10 |
| 26 | ST11 Library pruning | 2 | ST11 |
| 27 | R1 Correlation clusters | 2 | R1 |
| 28 | X08 Strategy correlation matrix | 2 | X08 |
| 29 | R2 Volatility-based sizing | 2 | R2 |
| 30 | R3 Portfolio heat | 2 | R3 |
| 31 | X12 Drawdown risk throttle | 2 | X12 |
| 32 | X02 Liquidity-based slippage | 2 | X02 |
| 33 | X01 Signal expiry and drift check | 2 | X01 |
| 34 | X05 Market-wide shock breaker | 2 | X05 |
| 35 | X06 Macro event-day filter | 2 | X06 |
| 36 | X07 Stablecoin depeg guard | 2 | X07 |
| 37 | X09 Capacity check | 2 | X09 |
| 38 | L1 Mistake tags | 2 | L1 |
| 39 | L2 Sample-size gate for lessons | 2 | L2 |
| 40 | X10 Decay detection | 2 | X10 |
| 41 | X11 Champion vs challenger | 2 | X11 |
| 42 | X16 Backtest-vs-live drift report | 2 | X16 |
| 43 | X20 Honest edge report | 2 | X20 |
| 44 | V4 Forward-test discipline | 2 | V4 |
| 45 | O1 Background job queue (parallel backtests) | 3 | O1 |
| 46 | X14 Reproducibility hashes | 3 | X14 |
| 47 | X15 Alert priority and daily digest | 3 | X15 |
| 48 | X17 Config change log and confirm | 3 | X17 |
| 49 | X18 Backup plan on free Supabase | 3 | X18 |
| 50 | X19 Limit guardian | 3 | X19 |
| 51 | O2 Daily/weekly reports verified | 3 | O2 |
| 52 | O3 Local autostart verified | 3 | O3 |
| 53 | SEC2–SEC5 Security and secrecy checks | 3 | SEC2–SEC5 |
| 54 | UI1 Small UI additions | 3 | UI1 |
| 55 | O4 Handover pack for any AI assistant | 3 | O4 |
| 56 | O5 RUNBOOK and owner docs | 3 | O5 |
| 57 | T1 Portfolio and CV story | 3 | T1 |
| 58 | Z1 Full verification and freeze | 3 | Z1 |
| 59 | Z2 Final report | 3 | Z2 |

Total: **N = 59 steps** (some steps contain several points). Background work (backtests of the ten strategies) starts early and runs in parallel with the engineering steps.

---

## 2. HARD RULES AND PERMISSIONS

The owner has given broad permission to improve the system. That permission has limits. These rules override everything else in this plan.

### 2.1 Absolute rules (never violated)

1. **Paper trading only.** No real money, no real exchange orders, no API keys with trading permission. If any code path could place a real order, remove it or block it and report it.
2. **Never weaken a safety gate** to make a number look better. This includes: the validation classes (ROBUST, FRAGILE, FAILED, INSUFFICIENT_DATA), the false-discovery-rate threshold, freshness rules (15 minutes, 0.5 percent, 60 seconds), the daily loss limit (−5 percent), the position cap (15 percent), minimum notional ($5), the max open positions (4), fees (0.1 percent per side) and slippage (0.05 percent) as minimums, and the kill-switch. Gates may be made **stricter** with a log line. Never looser.
3. **Never print, log, commit or write into any document a secret:** database URLs, passwords, tokens, API keys, Telegram bot tokens, session cookies. If a command output contains one, redact it before showing it. Never paste a connection string into a report.
4. **Never change Render environment variables.** Only the owner does that, one variable at a time, because each change restarts the service. If a step needs one, write exact Hinglish owner steps in `docs/OWNER_TODO.md` and continue with other work.
5. **Never change database security settings** (row-level security, roles, Data API) without the owner's explicit approval. The RLS decision is an owner step (SEC3).
6. **Do not touch Windows Smart App Control or any system security setting.**
7. **No lockout:** the owner must always be able to recover login (environment-based login plus the laptop CLI). Never add an account lock that cannot be cleared by the owner.
8. **Nothing activates automatically from research.** A strategy enters the MAIN_WALLET only if it is ROBUST by the project's own validator **and** the owner approves with one click. FRAGILE and FAILED strategies stay in research books.
9. **Public signals stay OFF by default.** Any signal that is ever sent carries the disclaimer.
10. **Project secrecy:** the login page and everything visible without login must not reveal what the project does (no trading words). See SEC1 and SEC5.

### 2.2 Honesty rules

1. Every claim in a report carries evidence (a file, a command output summary, a number). Claims that could not be verified are labelled **NOT VERIFIED** and the reason is given.
2. Never present a measured number from a different setting as if it applied here. Say what was measured and where.
3. If a step fails, say so. Do not mark DONE. A BLOCKED or PARTIAL status with a reason is better than a false DONE.
4. If a result is bad (a strategy fails, a test is red, a speed-up did not help), report it plainly. A negative result is a valid result.
5. If this plan contradicts what the code or data show, trust the code and data, write the contradiction into the report, and continue safely.

### 2.3 Engineering rules

1. Small commits, one per step or sub-step, clear messages. Local commits are free; **push only at deploy gates** (Part 3, Section 5).
2. Every change has tests. Never leave the suite red at a gate. If an old test must change because a rule became stricter, change it deliberately and note it in the report.
3. Never use `git reset --hard` or force-push. Never delete data without a backup. Before any migration or cleanup that touches stored data, export what is being changed to `archive/<UTC timestamp>/`.
4. Idempotent steps: running a step twice must not duplicate data or break anything.
5. Prefer measuring before optimizing. Every performance claim needs a before and after number on the same measurement.
6. Keep memory on Cloud under 400 MB steady and never above 450 MB (free plan has 512 MB).
7. Do not add paid services or paid APIs. Free tiers only. If something would need money, write it into the report as an owner decision.

### 2.4 What is the owner's job (Claude Code must not do these)

- Setting or changing Render environment variables (including `DASHBOARD_PASSWORD`).
- Deciding whether to enable row-level security on the cloud database (the advisory is open; see SEC3).
- Making the GitHub repository private.
- Rotating secrets (Telegram bot token, database password, and others), one at a time.
- Approving a strategy into the MAIN_WALLET.
- Anything involving payment.

---

## 3. RESUME PROTOCOL AND PROGRESS REPORTING

The laptop may sleep or turn off. The usage limit may be reached. The session may end mid-task. The work must continue from where it stopped, never from zero.

### 3.1 State file

Maintain `docs/MASTER_PLAN_V3_STATE.md`:

| step | status (TODO / IN_PROGRESS / DONE / PARTIAL / BLOCKED) | commit | evidence file or note | updated (UTC) |

Rules:
- Mark IN_PROGRESS **before** starting a step. Mark DONE with the commit hash **after** it is finished and tested.
- If a step cannot finish, mark BLOCKED or PARTIAL with the reason and the exact owner action needed, write that action into `docs/OWNER_TODO.md` in Hinglish, and move on to the next step. Never wait idle.
- If the session restarts: read these three plan files, read the state file, read `git log --oneline -30` and `git status`. Do not redo DONE steps. If a step is IN_PROGRESS, inspect what was changed (`git diff`), finish it or revert it to the last good commit, then continue with the first unfinished step.
- Background jobs (backtests) must also be resumable: they write progress to disk after each unit (strategy × coin × window) and skip finished units on restart.

### 3.2 Progress line

Every message Claude Code writes starts with:

`[PROGRESS xx% | steps n/59 done | now: <step id and short name> | status | elapsed hh:mm | blockers: <none or list>]`

The percentage is steps done divided by total, with a half credit for the IN_PROGRESS step. Keep it honest.

### 3.3 Task order and tiers (if time or limits run out)

Work in the master index order. If the session must stop early, the system must be safe at every commit. Priority tiers:

- **Tier 1 (must):** F1, F2, F3, SEC1, S1, S2, S9, D1, S4, S6, D2, X03, V1, V2, X13, V3, ST0, ST1–ST10 (run, even if results are poor), R1, R2, R3, X12, X01, X02, X05, L1, L2, X20, X14, X18, X19, O2, O3, O4, O5, Z1, Z2.
- **Tier 2 (should):** S3, S5, S7, S8, X04, D3, D4, X06, X07, X08, X09, X10, X15, X16, X17, ST11, V4, O1, SEC2–SEC5, UI1.
- **Tier 3 (nice):** X11, T1.

Never deploy a half-finished step. If a step cannot be finished, revert it to the last good commit, mark it BLOCKED, and move on.

---

## 4. CURRENT STATE (as of 2026-11-07, evening)

Treat these as context. Re-verify anything that matters before relying on it.

### 4.1 Infrastructure

- **Cloud service:** Render free web service `Sindhu-cloud--1`, Oregon, auto-deploy from branch `codex/trading-intelligence`. Free plan: 512 MB RAM, about 0.15 CPU, sleeps after 15 minutes without inbound traffic. Latest live commit at the time of writing: `2989fcb` (V2 gate G2: design system, login v2, new pages, R2 and R5 fixes).
- **Cloud database:** **moved from Neon to Supabase** on 2026-11-07. Neon's free compute quota was exceeded (suspended since 2026-11-06 17:32 UTC); the old Neon data is not readable and was not migrated. The Cloud now runs on a **new, empty Supabase project** (region us-west-1, Nano/free) through the shared **session pooler** (IPv4, port 5432). 39 tables were created by the application at first start. Supabase's advisor reports **row-level security disabled on all 39 tables** (critical advisory). Whether the Data API is exposed is not confirmed. This is the owner's decision (SEC3); do not change it.
- **Consequence of the move:** the MAIN_WALLET history, research books, and saved login account that existed on Neon are gone from Cloud. The Cloud wallet started fresh on 2026-11-07. Do not treat Cloud history before that time as available. Local SQLite has its own data.
- **Dashboard login:** Cloud login uses `DASHBOARD_PASSWORD` set by the owner on Render (user `owner`) because the saved-account table is empty. The owner is setting it. Do not assume it exists; the app must handle both cases.
- **Pinger:** UptimeRobot Keyword monitor on `/health`, keyword `ok`, every 5 minutes (GET; the old HTTP monitor sent HEAD and got 405).
- **Local app:** `D:\sindhu_runtime\start_local.cmd`, venv `D:\sindhu_venv_stable`, address `127.0.0.1:8420`, SQLite database, supervisor. The Login V3 task fixed the start script (it now opens the browser and prints a clear line). Local must not depend on any cloud database.
- **Dataset:** Binance 1-minute candles, 50 coins, 748 files, 24,587,700 rows, hashed, `D:\sindhu_data` with a copy on `C:`.
- **Telegram:** groups exist; owner-only chat id is a pending owner task; public signals OFF by default.

### 4.2 Trading state

- **MAIN_WALLET:** $100 starting balance, one shared account for all strategies, risk 1 percent per trade, position cap 15 percent of equity (changed from 25), max 4 positions, fee 0.1 percent per side, slippage 0.05 percent, minimum $5, daily loss limit −5 percent, long-only, strategy auto-pause after 20 closed trades if profit factor below 0.9 or drawdown contribution above 3 percent. Research books (one per strategy) remain for learning statistics.
- **Validation (plan time):** 0 ROBUST, 1 FRAGILE (Ichimoku 1d), 36 FAILED, 5 INSUFFICIENT_DATA. Two strategies added in V1 (Donchian 1d, volatility-scaled time-series momentum 1d) were both FRAGILE after the false-discovery-rate correction over 44 tests.
- **Forward test:** started 2026-11-06; verdict not before 2027-01-05.
- **Confidence score AUC:** 0.463 (worse than random). Do not use that score to rank or size anything.
- **Known earlier problems that were fixed or are being fixed:** 20-day 1m refetch loop (incremental fetch added; a refetch-limit regression was fixed in G2), scanner stall in `_prefetch_candles`, Neon timeouts (no longer relevant), `HEAD /health` 405 (fixed), Bybit 403 geo-block on Cloud (Bybit off on Cloud), false "Strong 2/2" confidence (now UNKNOWN when data is missing).

### 4.3 What is running or pending right now

- **Login V3 task** (separate prompt, already running or finishing): new intro and login page, local start fix, privacy hardening (`/health` minimal, public surface reduced). Its full suite had 3 failures at the last report and no deploy-ready commit yet. **Do not start this plan until Login V3 writes its final report**, then run SEC1 here to close it out.
- **Cloud database change** was made by the owner after that task started; the Login V3 report still says "Neon blocks deploy". That statement is outdated. Cloud now runs on Supabase, so deploys are possible once tests are green.

### 4.4 Questions the owner answered by default

- New strategies are **long-only spot** (the wallet is long-only).
- Strategies on 1m and 5m **stay on Cloud** (the owner excluded moving them in an earlier plan). Solve their load with the tiered scan (S1), not by removing them. If the load still cannot fit, report with numbers and let the owner decide.

---

## 5. POINT REGISTRY (every ID used in this plan)

### 5.1 Preflight and speed

| ID | Name |
|---|---|
| F1 | Close previous tasks cleanly |
| F2 | Baseline measurements |
| F3 | Read-only audit of current scan, MTF and live-candle paths |
| S1 | Tiered multi-timeframe scan (1h bias, 15m analysis, 1m entry for armed coins only) |
| S2 | Per-stage profiling, local and Cloud |
| S3 | Resampled-candle cache |
| S4 | Live vs backtest candle parity test |
| S5 | Memory headroom |
| S6 | Database latency on Supabase and write batching |
| S7 | Local speed and hygiene |
| S8 | Workload split (heavy work local, live scan on Cloud) |
| S9 | Shrink 1m lookback and keep every fetch incremental |

### 5.2 Data

| ID | Name |
|---|---|
| D1 | Closed-candle guard and test |
| D2 | Data-quality monitor (gaps, spikes, stale, duplicates) |
| D3 | Free context data: funding rate, open interest, sentiment |
| D4 | Two-exchange cross-check |
| D5 | Optional: WebSocket 1m feed for armed coins only (Tier 3, only if time) |

### 5.3 Strategies and validation

| ID | Name |
|---|---|
| ST0 | Research and pre-registration |
| ST1 | BTC 200-day moving-average regime filter |
| ST2 | Cross-sectional momentum, weekly rebalance |
| ST3 | Uptrend mean reversion (RSI(2)) |
| ST4 | Volatility squeeze breakout, 4h |
| ST5 | Supertrend / ATR trailing trend, 4h |
| ST6 | BTC and ETH volatility-targeted allocation |
| ST7 | Trend pullback, 1h bias, 15m confirm, 1m entry |
| ST8 | Session open-range breakout, 15m |
| ST9 | Relative strength versus BTC |
| ST10 | VWAP reversion, 15m |
| ST11 | Library pruning |
| V1 | Benchmarks (buy-and-hold, random entry) |
| V2 | Walk-forward framework |
| V3 | Multiple-testing accounting |
| V4 | Forward-test discipline |

### 5.4 Risk and learning

| ID | Name |
|---|---|
| R1 | Correlation clusters and cluster risk cap |
| R2 | Volatility-based position sizing |
| R3 | Portfolio heat limit |
| L1 | Mistake tags (loss attribution) |
| L2 | Sample-size gate for lessons |

### 5.5 Operations, security, interface, story

| ID | Name |
|---|---|
| O1 | Background job queue (parallel, resumable backtests) |
| O2 | Daily and weekly reports verified |
| O3 | Local autostart and sleep guide verified |
| O4 | Handover pack for any AI assistant |
| O5 | RUNBOOK and owner docs |
| SEC1 | Login V3 closed out and deploy-ready |
| SEC2 | Repository private (owner step) |
| SEC3 | Row-level security decision (owner step) |
| SEC4 | Secret rotation guide, one at a time |
| SEC5 | Public surface audit |
| UI1 | Small UI additions (edge report, strategy status, limits tiles) |
| T1 | Portfolio and CV story |
| Z1 | Full verification and freeze |
| Z2 | Final report |

### 5.6 The twenty new points (X01–X20)

| ID | Name |
|---|---|
| X01 | Signal expiry and price-drift check |
| X02 | Liquidity-based slippage model |
| X03 | Feed-down or stale-data auto-pause of entries |
| X04 | Clock drift check against the exchange |
| X05 | Market-wide shock breaker |
| X06 | Macro event-day filter |
| X07 | Stablecoin depeg guard |
| X08 | Strategy return-correlation matrix |
| X09 | Strategy capacity check |
| X10 | Decay detection |
| X11 | Champion versus challenger |
| X12 | Drawdown-based risk throttle |
| X13 | Lockbox data period |
| X14 | Reproducibility hashes on every signal |
| X15 | Alert priority levels and daily digest |
| X16 | Backtest-vs-live drift report |
| X17 | Configuration change log and confirmation |
| X18 | Backup plan on free Supabase |
| X19 | Limit guardian (database size, egress, hours) |
| X20 | Honest edge report |

---

## 6. PHASE 0 — PREFLIGHT

### F1. Close previous tasks cleanly

1. Check that the Login V3 task has written `docs/TASK_LOGIN_V3_REPORT.md` and that its state file shows no IN_PROGRESS step. If it is still running, finish waiting for it; do not run two engineering tasks at once.
2. Run `git status`. Commit or stash anything with a clear name. Never discard.
3. Create `docs/MASTER_PLAN_V3_STATE.md` with all 59 steps as TODO.
4. Confirm the local app starts with `start_local.cmd` and the Cloud `/health` returns `{"status":"ok"}`. Record both facts.
5. Record the current commit hash of the deploy branch and of local HEAD.

### F2. Baseline measurements (before any change)

Write `docs/MASTER_PLAN_V3_BASELINE.md`. Measure and record, with the method used for each:

- Local scan: duration cold and warm, scans per hour, CPU and memory of the scanner process.
- Cloud scan: duration cold and warm, scans per hour, memory min/avg/max (Render metrics or logs), errors per hour by type (from logs of the last 24 hours; note that the database changed 2026-11-07, so label measurements before and after that moment).
- `/health` latency (10 samples, report p50 and max).
- Number of database round trips per scan and the latency of a trivial query from the Cloud instance to Supabase (use the existing health/details timing; if not available, add a light measurement behind the owner-only details route).
- Candle download volume per scan (rows, pages, seconds) for 1m, 15m and 1h.
- Log lines per hour.
- Dashboard home page: load time, payload size, number of requests.
- Count of coins, strategies and timeframes evaluated per scan, and how many (coin, strategy, timeframe) evaluations actually happen per scan. This number is the baseline for S1.

All of these are measured again in Z1. A speed-up claim without a before and after number is not a claim.

### F3. Read-only audit

Do not change code in this step. Produce `docs/MASTER_PLAN_V3_AUDIT.md` answering, with file and function references:

1. Where does a scan start, and what is its loop order (coins, strategies, timeframes)?
2. How are live candles fetched for each timeframe today? Is each timeframe fetched from the exchange directly, or derived from 1m? What lookback window is requested for each timeframe?
3. Where is the multi-timeframe context built (`mtf_context.py`), and how does it prevent look-ahead? Does the live path use the same code as the backtest path?
4. Where are the gates (freshness, duplicate, wallet, daily loss limit) and in what order?
5. Where is confluence/regime computed, and what are its inputs?
6. Where is the trade journal written and what does a row contain?
7. Where do lessons, near-miss and auto-lessons tables get written, and what reads them?
8. How is the false-discovery-rate correction computed (which function, which threshold, how many tests are counted)?
9. Which parts run on Cloud and which only locally?
10. What can run on a schedule or in the background, and what resource governor exists?

Mark anything not found as NOT FOUND. This audit becomes the factual base for S1, S4, V3, L1 and X10.

---

## 7. PART S — SPEED AND STABILITY

**Principle: measure first, then fix, then measure again.** Every step in this part ends with a before/after row in `docs/MASTER_PLAN_V3_RESULTS.md`.

### S2. Per-stage profiling (local and Cloud)

- Each scan logs **one line** with timing per stage: prefetch, resample, indicators, strategy evaluation, gates, database writes, Telegram, other. Per-stage counts too (candles processed, evaluations, writes).
- Add a rolling summary (last 20 scans: p50, p95 per stage) to the owner-only System page / `/health/details`.
- Run a profile on the laptop (cProfile or py-spy if installable; otherwise sampling by timers) for one full scan and save the top 15 functions by cumulative time into `docs/PROFILE_LOCAL.md`. For Cloud, use the stage timers only (no profiler on the free instance).
- Output: a ranked list of the biggest time sinks, local and Cloud, with numbers. This list decides the order of S1, S3, S6.

### S1. Tiered multi-timeframe scan

The idea: do the expensive work only where the cheap checks say it can matter.

**Tier A, higher-timeframe bias (for example 1h and 4h):** evaluated only when a new closed candle of that timeframe appears. Output per coin and strategy: `bias_ok` (true/false) plus a short reason and the timestamp of the candle used. Stored in memory with a time-to-live equal to one candle of that timeframe.

**Tier B, analysis timeframe (for example 15m):** evaluated only when a new 15m candle closed **and** the coin's Tier A `bias_ok` is true. Output: `armed` (true/false), with the reason and candle timestamp.

**Tier C, entry timeframe (for example 1m):** evaluated only when a new 1m candle closed **and** the coin is armed for that strategy. Only here does an entry decision happen, followed by the gates.

Rules:
1. Each strategy declares its timeframe roles through the existing MTF configuration (bias, trend, analysis, entry, confirmation). Do not invent new fields; map the existing ones. If a strategy has a single timeframe, it behaves as a one-tier strategy evaluated on that timeframe's candle close.
2. **Candle-close driven, not wall-clock driven.** Decide "new closed candle" from candle open timestamps, never from the system clock alone. A scan cycle that wakes every N seconds simply finds nothing to do for tiers whose candle did not close.
3. **Disarm rules:** armed state expires when the analysis candle that armed it is superseded, or when bias flips. Entry must use the state as of the last closed candle; never a half-formed candle (see D1).
4. **Equivalence test (critical):** with tiering ON and OFF, the set of generated signals must be **identical** on a replay of at least 7 days of stored data for at least 5 strategies. Any difference must be explained (it should not exist). Save the test and its result. Without this proof, tiering must not be turned on.
5. Feature flag `SINDHU_TIERED_SCAN` (default ON locally after the equivalence test; ON on Cloud at gate H1). If anything fails, the old path is still available by flag.
6. Measure: number of (coin, strategy, timeframe) evaluations per scan before and after; scan duration; CPU; memory. Target: a large reduction of evaluations, scan duration down accordingly, no change in generated signals.

### S9. Shrink the 1m lookback and keep every fetch incremental

Logs earlier showed full 20-day 1m downloads per coin (about 28,800 rows, 97 pages, ~49 seconds each). V1 added incremental fetch; V2 fixed a refetch-limit regression. Make it airtight:

1. For each (coin, timeframe), the required lookback is **computed from the strategies that use it** (largest indicator period times a safety factor, plus MTF context needs), not a fixed 20 days. A 1m entry rule that uses a 20-period average needs a few hundred 1m candles, not 28,800.
2. Higher timeframes are fetched on their own timeframe (or derived from the stored base data when the project already does that) with their own lookback.
3. After a restart, only the missing tail is downloaded. A gap larger than a limit triggers one background backfill, never an inline blocking one.
4. A maximum number of full refetches per scan (the existing budget) stays in force and is visible on the System page.
5. Test: second scan downloads at most two pages per coin per timeframe; restart after one hour of downtime downloads only the missing hour plus context; no lookahead.
6. Measure rows, pages and seconds per scan before and after.

### D1. Closed-candle guard (also belongs to Part S because it protects S1)

Every decision input must come from a **closed** candle. Implement a single function that returns the last closed candle index for a timeframe given the data and the current time (UTC), and make every live path use it. A unit test creates a data window where the last candle is still forming and asserts that no decision reads it. A second test replays a day of data and asserts that live-path decisions equal backtest-path decisions at every closed candle.

### S3. Resampled-candle cache

The base storage is 1-minute data, and other timeframes are built on the fly. For backtests this repeats the same resampling thousands of times.

1. Add a cache of resampled series keyed by (coin, timeframe, data hash range). Keep it on disk as compact arrays (float32 where precision allows; keep float64 for price fields if a test shows float32 changes any signal).
2. Invalidate or extend the cache only when new base candles arrive.
3. The cache must be bit-for-bit consistent with on-the-fly resampling: a test compares both for 10 coins × 5 timeframes and asserts equality.
4. Local only for backtests. On Cloud, memory is tight; use it only for the live window.
5. Measure: backtest time for one strategy on one coin over one year, before and after.

### S4. Live vs backtest candle parity

The backtest builds, for example, a 1h candle from sixty 1m candles. The live path may receive a 1h candle straight from the exchange. If they differ, backtest results do not describe live behaviour.

1. Pick at least 10 coins and 48 consecutive hours of past data. For each hour, compare the live-path 1h candle (as fetched from the exchange) with the 1m-derived candle: open, high, low, close, volume.
2. Define tolerances: open/high/low/close exact to the exchange's tick; volume equal within a tiny tolerance (exchange rounding). Report every mismatch by coin and hour.
3. Check **alignment**: candle boundaries must be UTC-aligned the same way in both paths (for 4h and 1d especially). Check the daily candle boundary and the weekly boundary if used by ST2.
4. If mismatches exist, find the cause (missing 1m candles, timezone, partial candle, rounding) and fix or document. If a specific coin is bad, flag it in D2.
5. Output `docs/PARITY_CANDLES.md` with a table and a verdict (PASS / PASS WITH NOTES / FAIL). A FAIL blocks strategy results from being used for live decisions until fixed.

### S6. Database latency on Supabase and write batching

The earlier measurement (Neon in Ohio, Render in Oregon) showed the database was 56 to 62 percent of the warm scan time at about 47 ms per round trip. The new database is in us-west-1 (Northern California), which is closer to Render's Oregon. Whether this really helps is **not measured yet**.

1. Measure the round trip of a trivial query from the Cloud instance (p50, p95) and the number of round trips per scan. Compute the share of scan time spent in the database. Write the answer in `docs/DB_LATENCY_SUPABASE.md`: VERIFIED better, NO CHANGE, or WORSE, with numbers.
2. Cheapest safe fixes that do not require moving anything: batch inserts per scan, one transaction per scan, cache read-only config for the scan duration, avoid per-row commits in loops, avoid repeated identical selects. Implement the safe ones with tests.
3. Connection behaviour on the session pooler: pooler connections can be dropped on idle; keep pre-ping and short recycle; retry once for idempotent reads; never retry a non-idempotent write blindly.
4. Do not alter any database security settings (SEC3).

### S5. Memory headroom

Target ≤ 400 MB steady, never above 450 MB on Cloud. Profile (tracemalloc locally, RSS sampling on Cloud), then apply: compact arrays for cached candles, per-timeframe caps by lookback, free backtest objects on Cloud, lazy imports of heavy modules not needed on Cloud, no per-coin DataFrame copies. S1 should reduce memory because fewer series are held hot. Table: before and after.

### S7. Local speed and hygiene

1. Report the laptop's CPU/RAM and what else was using CPU during a scan (the earlier animation test saw other apps at 50 to 76 percent). Provide a one-page owner note in Hinglish: plug in the charger, set the Windows power plan to high performance while SINDHU runs, close heavy apps, keep the data drive healthy.
2. Fix the double `web_main.py` process on port 8420 found earlier: add a start-time check that refuses to start a second instance and prints one clear line.
3. Clean the 16 old "running" batches stuck in the database: mark them as failed or abandoned with a note after archiving the rows.
4. Confirm SQLite is in WAL mode and has useful indexes on the hot tables (`klines_1m` by coin and timestamp). Check with `EXPLAIN QUERY PLAN`; add indexes only where the plan shows a full scan.
5. Heavy jobs get a lower process priority than the live scanner (below normal), and the resource governor ceiling is verified.

### S8. Workload split

1. Cloud runs the live scan, wallet, Telegram, dashboard. It must **not** run backtests, evolution search, or large data jobs. Verify by reading the Cloud startup path; if any heavy job can start on Cloud, disable it behind a Cloud-mode check.
2. Local runs backtests, evolution, research, parity tests. Results that matter for the Cloud wallet (for example strategy validation status) must reach Cloud by an existing mechanism or by an owner-approved export; describe what exists. If nothing exists, write the gap in the report. Do not invent a new sync that carries secrets.
3. Document the split in `docs/RUNBOOK.md`.

---

## 8. PART D — DATA

### D2. Data-quality monitor

A small deterministic module that checks, per coin and timeframe, for the data in use:

1. **Gaps:** missing candles in the expected sequence. Short gaps (1 to 2 candles) are repaired by refetch; longer gaps flag the coin as `DATA_DEGRADED` and block new entries on that coin until repaired.
2. **Spikes:** a candle whose range or close-to-close change exceeds a threshold relative to recent ATR and also disagrees with a second source (D4). A one-sided spike without confirmation is treated as bad data, not as a trade signal.
3. **Staleness:** the newest closed candle is older than allowed (reuse the freshness rules; do not loosen them).
4. **Duplicates and out-of-order timestamps.**
5. **Zero-volume candles** in liquid coins (an exchange glitch indicator).
6. Output: a per-coin status (`OK`, `DEGRADED`, `BLOCKED`) shown on the System page, a count per hour in the daily digest, and one log line per status change (not per check).
7. Tests with injected gaps, spikes, duplicates and stale feeds.

### X03. Feed-down or stale-data auto-pause of entries

If the live feed is stale or the exchange is unreachable for more than a configurable time (default 3 minutes for 1m-based strategies, and one candle of the entry timeframe for others), the system pauses **new entries** automatically, keeps existing stops and targets managed from the last good data, raises a WARN alert (X15), and resumes automatically after data is fresh for two consecutive checks. A clear status line appears on the dashboard: "Data delayed, entries paused." Tests simulate the outage and recovery.

### X04. Clock drift check

Compare the system clock (laptop and Cloud) with the exchange server time (from a public time endpoint) once per few minutes. If the drift exceeds one second, log a warning; if it exceeds a larger limit (default 5 seconds), flag `CLOCK_DRIFT` and treat candle-close decisions cautiously (do not use "closed" status derived from the wall clock; rely on candle timestamps). Show it on the System page. Cheap, and it prevents subtle off-by-one-candle errors.

### D3. Free context data

Add **optional context features** from free public sources, cached and rate-limited:

- Funding rate and open interest (exchange public endpoints for perpetual futures, read-only).
- Fear and Greed index (a free public daily series).
- Stablecoin supply or flow summary from a free public source if reachable.

Rules: these are **context only** at first. They feed the regime layer and the edge report, and are logged with every journal row. They do not change entry decisions until a validated strategy uses them. If a source is unreachable from Render (geo-block), fall back to local only and log once. No source may require an API key with payment. Store each series with its fetch time so the data can be audited. Mark each source `VERIFIED REACHABLE` or `NOT REACHABLE` per environment.

### D4. Two-exchange cross-check

For a short list of the most liquid coins (the top 10), compare the last closed 1m or 15m close from the primary exchange with a second exchange reachable from that environment. A difference above a small threshold (default 0.5 percent, tuned from observed spread) marks the sample as suspicious for D2 and blocks entries on that coin for one candle. Cloud must not call exchanges that geo-block it (Bybit is off on Cloud); use whichever second exchange is reachable and report which. If no second source is reachable on Cloud, the check runs locally only and Cloud reports `NOT AVAILABLE`.

### D5. Optional WebSocket for armed coins only (Tier 3)

The WebSocket plan was skipped earlier because of memory and time. With S1 in place, only a handful of coins are armed at any time, so a small WebSocket subscription to 1m candles for **armed coins only** becomes feasible. Do this step only if all Tier 1 and Tier 2 items are done and there is more than half a day left. It must fall back to REST cleanly and be off by default on Cloud.

---

*(End of Part 1. Continue with `MASTER_PLAN_V3_PART2.md`.)*
