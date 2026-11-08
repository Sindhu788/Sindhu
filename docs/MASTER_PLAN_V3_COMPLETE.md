# SINDHU MASTER PLAN V3 — COMPLETE (A to Z)
## One document: rules, current state, speed, data, 10 new strategies, validation, risk, learning, operations, security, 7-day schedule, deploy gates, final report

**Owner:** Sindhu. **Executor:** Claude Code on the owner's laptop. **Language of the final summary:** Hinglish bullets. **Language of code and docs:** English.
**Written:** 2026-11-07 (Pakistan evening). **Target window:** 7 days, 2026-11-07 to 2026-11-13, because the owner's Claude subscription ends around 2026-11-13 and cannot be renewed. Everything in this plan is designed so that SINDHU keeps running safely on its own after that date.

> HOW TO USE THIS FILE: Claude Code must read this whole document before starting. Sections 1–5 define the purpose, rules, resume protocol, current state and the registry of every point (ID, name). Sections 6–23 define the steps, schedule, gates and final report. The master index in Section 1.3 lists every step in execution order. Nothing may be skipped silently: every point ID in Section 5 ends up in the final report with a status.

**Contents**
- Sections 1–8: Purpose and index · Hard rules · Resume protocol · Current state · Point registry · Preflight · Speed and stability · Data
- Sections 9–14: New strategies · Validation · Risk and portfolio · Learning from mistakes · Background backtests · Strategy reporting
- Sections 15–23: Operations · Security · Interface and documents · 7-day schedule · Deploy gates · Evidence standards · Owner tasks · Verification and freeze · Final report · Ending statement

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

| # | Step | Points |
|---|---|---|
| 1 | F1 Close previous tasks cleanly | F1 |
| 2 | F2 Baseline measurements | F2 |
| 3 | F3 Read-only audit of current code paths | F3 |
| 4 | SEC1 Finish Login V3 and deploy-readiness | SEC1 |
| 5 | S2 Per-stage profiling (local and Cloud) | S2 |
| 6 | S1 Tiered multi-timeframe scan | S1 |
| 7 | S9 Shrink 1m window, incremental everywhere | S9 |
| 8 | D1 Closed-candle guard and test | D1 |
| 9 | S3 Resampled-candle cache | S3 |
| 10 | S4 Live vs backtest candle parity test | S4 |
| 11 | S6 Database latency on Supabase, batching | S6 |
| 12 | S5 Memory headroom | S5 |
| 13 | S7 Local speed and hygiene | S7 |
| 14 | S8 Workload split (heavy local, live on Cloud) | S8 |
| 15 | D2 Data-quality monitor | D2 |
| 16 | X03 Feed-down auto-pause | X03 |
| 17 | X04 Clock drift check | X04 |
| 18 | D3 Free context data: funding, open interest, sentiment | D3 |
| 19 | D4 Two-exchange cross-check | D4 |
| 20 | ST0 Research and pre-registration | ST0 |
| 21 | V1 Benchmarks (buy-and-hold, random entry) | V1 |
| 22 | V2 Walk-forward framework | V2 |
| 23 | X13 Lockbox | X13 |
| 24 | V3 Multiple-testing accounting | V3 |
| 25 | ST1–ST10 Ten new strategies (parallel background) | ST1–ST10 |
| 26 | ST11 Library pruning | ST11 |
| 27 | R1 Correlation clusters | R1 |
| 28 | X08 Strategy correlation matrix | X08 |
| 29 | R2 Volatility-based sizing | R2 |
| 30 | R3 Portfolio heat | R3 |
| 31 | X12 Drawdown risk throttle | X12 |
| 32 | X02 Liquidity-based slippage | X02 |
| 33 | X01 Signal expiry and drift check | X01 |
| 34 | X05 Market-wide shock breaker | X05 |
| 35 | X06 Macro event-day filter | X06 |
| 36 | X07 Stablecoin depeg guard | X07 |
| 37 | X09 Capacity check | X09 |
| 38 | L1 Mistake tags | L1 |
| 39 | L2 Sample-size gate for lessons | L2 |
| 40 | X10 Decay detection | X10 |
| 41 | X11 Champion vs challenger | X11 |
| 42 | X16 Backtest-vs-live drift report | X16 |
| 43 | X20 Honest edge report | X20 |
| 44 | V4 Forward-test discipline | V4 |
| 45 | O1 Background job queue (parallel backtests) | O1 |
| 46 | X14 Reproducibility hashes | X14 |
| 47 | X15 Alert priority and daily digest | X15 |
| 48 | X17 Config change log and confirm | X17 |
| 49 | X18 Backup plan on free Supabase | X18 |
| 50 | X19 Limit guardian | X19 |
| 51 | O2 Daily/weekly reports verified | O2 |
| 52 | O3 Local autostart verified | O3 |
| 53 | SEC2–SEC5 Security and secrecy checks | SEC2–SEC5 |
| 54 | UI1 Small UI additions | UI1 |
| 55 | O4 Handover pack for any AI assistant | O4 |
| 56 | O5 RUNBOOK and owner docs | O5 |
| 57 | T1 Portfolio and CV story | T1 |
| 58 | Z1 Full verification and freeze | Z1 |
| 59 | Z2 Final report | Z2 |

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

1. Small commits, one per step or sub-step, clear messages. Local commits are free; **push only at deploy gates** (Section 19).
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

---

## 9. PART ST — NEW STRATEGIES

### 9.0 Why this part is dangerous, and how it is made safe

Adding strategies is the easiest way to fool yourself. SINDHU already ran 44 tests under a false-discovery-rate correction and most failed. Every new strategy, every extra parameter value and every extra coin universe is another test. If ten new strategies are each tried with ten parameter sets, that is a hundred new tests, and by pure luck several will look good. The tools that stop this are:

1. **Pre-registration:** the rules, parameters, universe, timeframes, cost model and the exact pass criteria are written and committed **before** any result is seen. After results, the rules are not edited to rescue a bad result.
2. **Small, declared parameter grids:** at most 3 to 6 combinations per strategy, listed in advance. Count every combination as a test.
3. **Multiple-testing accounting (V3):** all tests, old and new, are counted when the project's false-discovery-rate correction runs.
4. **Lockbox (X13):** the most recent slice of data is never used for design or selection. Each surviving strategy is evaluated on it exactly once.
5. **Benchmarks (V1):** a strategy that does not beat buy-and-hold and random entries after costs has no edge worth the complexity, even if it is profitable.
6. **No gate weakening** (Rule 2.1.2).

**Expect most of these to fail.** If zero of ten pass, that is a normal, honest outcome and must be reported as such. The deliverable is the **truth about each strategy**, not a list of winners.

### ST0. Research and pre-registration

**Step 1: research (if web access is available).** For each of the ten families below, collect 2 to 4 independent sources (academic papers, practitioner documentation, reputable exchange or data-vendor research). Record in `docs/strategies_v3/RESEARCH.md`: the source URL, what rules it states, what market and period it was tested on, and what its authors say about costs and failure modes. Treat blog posts and videos as **ideas, not evidence**. If web access is not available, write "SOURCES NOT VERIFIED" and use the specifications below as they stand. Do not invent citations.

**Step 2: freeze the specification.** For each strategy, create `docs/strategies_v3/STxx.md` with: name, family, hypothesis (one sentence on why it might work), universe, timeframes, entry, exit, stop, sizing note, parameter grid, expected number of trades, cost model, pass criteria. Commit with message `prereg: STxx` **before** running any backtest. Store the hash of that commit in the state file. A later change creates a new version and counts as a new test.

**Step 3: universe rules.** Unless a strategy says otherwise, the universe is the project's 50-coin dataset restricted to coins with at least 365 days of history at the test start, ranked by average daily dollar volume; use the top 20 for 15m and lower timeframes (liquidity matters for slippage) and the full eligible set for daily strategies. Stablecoins and leveraged tokens are excluded.

**Step 4: common test settings (apply to all ten):**
- Costs: fee 0.1 percent per side and slippage 0.05 percent as a **minimum**; where X02 (liquidity-based slippage) is available, use the larger of the two.
- Long-only spot. No leverage. No shorting.
- Entry on the **next bar's open after a signal bar closes** (or the close of the entry bar when the strategy says "enter at close"; state which, and keep it identical in live code).
- Data windows: development window and lockbox as defined in X13; walk-forward windows as defined in V2.
- Minimum trades for a strategy to be judged: 100 trades total across the universe in the development window. Fewer is `INSUFFICIENT_DATA` and is reported as such, not as a pass or fail.
- Output per strategy: trades, win rate with a confidence interval, profit factor, average win and loss, expectancy per trade, maximum drawdown, longest drawdown, exposure percent, turnover, performance by year and by regime, performance versus both benchmarks, and the validator's class.

### ST1. BTC 200-day moving-average regime filter

- **Hypothesis:** crypto trends persist; staying invested only when the largest asset is above its long-term average avoids most of the deepest drawdowns.
- **Universe:** BTC/USDT and ETH/USDT, daily.
- **Entry:** daily close above SMA(L) × (1 + buffer).
- **Exit:** daily close below SMA(L) × (1 − buffer), or a trailing stop at 3 × ATR(14) below the highest close since entry.
- **Grid:** L in {150, 200, 250}; buffer in {0 percent, 2 percent}. Six combinations, six tests.
- **Expected trades:** low (tens). Likely `INSUFFICIENT_DATA` for per-coin judgement; judge as a pooled BTC+ETH result and say so.
- **Special use:** also exported as a **regime flag** (`btc_above_200d`) for other strategies and the regime layer, not only as a standalone strategy.

### ST2. Cross-sectional momentum, weekly rebalance

- **Hypothesis:** coins that outperformed over recent weeks tend to keep outperforming for a short time.
- **Universe:** the eligible 50 (daily data).
- **Rule:** every Sunday 00:00 UTC (closed daily candle), rank coins by total return over the lookback; hold the top K equal-weight; sell positions that fall out of the top; stay in cash if BTC is below its 200-day average (ST1 flag).
- **Grid:** lookback in {30, 60, 90} days; K in {4, 5}. Six combinations. (K = 4 matches the wallet's maximum of four open positions; K = 5 runs in the research book only.)
- **Costs:** every rebalance pays fees and slippage on both legs. Report turnover.
- **Wallet note:** the MAIN_WALLET's four-position limit and per-position cap still apply; a signal that cannot fit is recorded as a rejected candidate with the reason.

### ST3. Mean reversion inside an uptrend (RSI(2))

- **Hypothesis:** in an uptrending coin, very short-term oversold moves tend to snap back.
- **Timeframes:** 4h trend filter, 1h entry.
- **Entry:** 4h close above EMA(100); 1h RSI(2) below T at the close of a 1h candle; enter at the next 1h open.
- **Exit:** RSI(2) above 60, or 24 hours elapsed, or stop.
- **Stop:** 2 × ATR(14, 1h) below entry.
- **Grid:** T in {5, 10, 15}. Three combinations.
- **Universe:** top 20 by dollar volume.
- **Caution:** mean reversion has high win rate and rare large losses. The edge report must show the **worst loss**, not only the win rate.

### ST4. Volatility squeeze breakout (4h)

- **Hypothesis:** periods of unusually low volatility often precede directional expansion.
- **Entry:** Bollinger(20, 2) bandwidth at or below the P-th percentile of its last 120 bars (the squeeze), then a 4h close above the upper band with volume at least 1.5 × the 20-bar average volume; enter at the next 4h open.
- **Exit:** trailing stop at 3 × ATR(14) below the highest close, or close back below the middle band.
- **Stop:** initial stop at the middle band or 2 × ATR below entry, whichever is closer to entry but not closer than 1 × ATR.
- **Grid:** P in {10, 20}. Two combinations.
- **Universe:** top 20.

### ST5. Supertrend / ATR trailing trend (4h)

- **Hypothesis:** an ATR-based trailing line captures sustained trends with a defined exit.
- **Entry:** Supertrend(period, multiplier) flips up on a 4h close and the daily close is above EMA(50); enter at the next 4h open.
- **Exit:** Supertrend flips down on a 4h close.
- **Grid:** period in {10, 14}; multiplier in {2, 3}. Four combinations.
- **Universe:** top 20.

### ST6. BTC and ETH volatility-targeted allocation

- **Hypothesis:** scaling exposure inversely to realized volatility improves risk-adjusted returns by holding less when risk is high.
- **Universe:** BTC and ETH, daily.
- **Rule:** weekly, set the invested fraction f = min(1, V_target / V_realized), where V_realized is the 30-day realized volatility (annualized) of an equal-risk blend of BTC and ETH, and V_target is a constant. The remainder stays in cash (USDT). Only invest if BTC is above its 200-day average; otherwise f = 0.
- **Grid:** V_target in {30 percent, 40 percent, 50 percent}. Three combinations.
- **Honesty note:** this is closer to a portfolio-construction rule than a signal strategy. Its main value is as a **risk-scaling reference** that R2 and X12 can reuse; judge it mostly on drawdown and risk-adjusted return versus buy-and-hold.

### ST7. Trend pullback with multi-timeframe entry (1h → 15m → 1m)

This is the strategy that matches the owner's description: check 1 hour, analyze on 15 minutes, enter on 1 minute.

- **Hypothesis:** inside a confirmed uptrend, shallow pullbacks to a moving average that hold and then resume offer entries with tight, well-defined risk.
- **1h bias (tier A):** EMA(20) above EMA(50) and the last closed 1h candle above EMA(50).
- **15m analysis (tier B):** price has pulled back to within 0.5 × ATR(14, 15m) of EMA(20, 15m) and RSI(14, 15m) is between 35 and 50, on a closed 15m candle. The coin becomes **armed**.
- **1m entry (tier C):** while armed, the first closed 1m candle that closes above the previous 1m candle's high and above EMA(9, 1m). Enter at the next 1m open.
- **Stop:** below the lowest low of the pullback (last 8 15m candles) or 1.5 × ATR(14, 15m) below entry, whichever is closer, but never closer than 0.5 × ATR(15m).
- **Target:** 2R (twice the stop distance); time stop after 4 hours; armed state expires when the 1h bias flips or after 8 15m candles without entry.
- **Grid:** pullback RSI band {35–50, 30–45}; target {1.5R, 2R, 3R}. Six combinations.
- **Universe:** top 10 to 15 by dollar volume (1m execution needs liquidity).
- **Execution realism:** this strategy trades small moves; costs matter a lot. Report the **average gross edge per trade versus the round-trip cost** explicitly. If the average winning trade is smaller than about three times the round-trip cost, say so.
- **Live note:** this strategy is only valid if S1, D1 and S4 are in place. It must not run live before the equivalence test of S1 passes.

### ST8. Session open-range breakout (15m)

- **Hypothesis:** the first hour of a major trading session sets a range; a break above it with volume often continues for a few hours.
- **Sessions (UTC):** Asia 00:00, London 07:00, New York 13:00 (use the opening hour of each).
- **Range:** high and low of the first four 15m candles after the session start.
- **Entry:** a 15m close above the range high with volume at least 1.3 × the 20-bar average, only within the next 3 hours after the range forms; enter at the next 15m open.
- **Stop:** range low, capped at 1.5 × ATR(14, 15m) below entry. **Target:** 1.5R. **Exit:** session end plus 2 hours at the latest.
- **Grid:** target {1.5R, 2R}; session set {all three, London and New York only}. Four combinations.
- **Universe:** BTC, ETH, SOL, BNB, XRP (the most liquid).

### ST9. Relative strength versus BTC

- **Hypothesis:** coins making new highs against BTC lead the market in alt-friendly periods.
- **Daily rule:** ratio = coin price / BTC price. Enter when the ratio closes above its 20-day high **and** the coin closes above its SMA(50) **and** BTC is above its 200-day average; enter at the next daily open.
- **Exit:** ratio closes below its 10-day low, or a 3 × ATR(14) trailing stop.
- **Grid:** breakout window {20, 40}; exit window {10, 20}. Four combinations.
- **Universe:** the eligible 50 excluding BTC.

### ST10. VWAP reversion (15m)

- **Hypothesis:** when price stretches far below the daily volume-weighted average inside an uptrend, it tends to revert toward it.
- **Anchor:** VWAP anchored at 00:00 UTC each day.
- **Entry:** 15m close below VWAP − 2σ (σ is the standard deviation of price minus VWAP over the last 96 15m candles), the 1h close above EMA(50), and no new 24-hour low in the last 3 candles; enter at the next 15m open.
- **Exit:** price touches VWAP, or 12 candles elapsed, or stop.
- **Stop:** 1.5 × ATR(14, 15m) below entry.
- **Grid:** σ multiple {1.5, 2, 2.5}. Three combinations.
- **Universe:** top 15.

### Total new tests declared

ST1: 6 · ST2: 6 · ST3: 3 · ST4: 2 · ST5: 4 · ST6: 3 · ST7: 6 · ST8: 4 · ST9: 4 · ST10: 3 = **41 declared parameter combinations**, on top of the 44 already counted. The multiple-testing step (V3) must count **all 85 plus any extra**, and every extra experiment must be added to the register. This will make passing harder. That is intended.

### ST11. Library pruning

The library has roughly forty strategies, many imported from videos and documents. After the ten new strategies are judged:

1. Produce a table of every strategy: class (ROBUST, FRAGILE, FAILED, INSUFFICIENT_DATA), number of trades, whether it is in the wallet, whether it is in a research book, and its correlation to others (X08).
2. Propose a **short list of at most six strategies** for continued live research: all ROBUST ones, the best FRAGILE ones with clearly different logic, and nothing that is highly correlated with another kept strategy.
3. For the rest: **do not delete.** Mark `ARCHIVED_RESEARCH` (stop scanning them live, keep their records and graveyard entry). Fewer live strategies means less load and fewer false signals.
4. Anything that changes live behaviour (archiving a strategy that currently runs in a research book) needs a log line and a note in the owner report. The MAIN_WALLET is not changed by this step beyond what the existing auto-pause already does; strategy approval into the wallet stays the owner's decision.

---

## 10. PART V — VALIDATION

### V1. Benchmarks

Every strategy report must include two benchmarks **over the same period, same coins, same costs**:

1. **Buy-and-hold:** equal-weight buy-and-hold of the strategy's universe (or BTC alone for BTC-only strategies), with rebalancing costs if rebalanced.
2. **Random entry with the same exit logic:** for each strategy, simulate **at least 1,000** random-entry runs that take the same number of trades per coin, the same holding-time distribution and the same stop and target logic, but with entry bars chosen at random. The strategy's profit factor and total return are compared with that distribution; report the percentile. A strategy whose result sits inside the central 90 percent of random runs has **no demonstrated edge from its entry rule**.

A strategy can be declared ROBUST by the existing validator only if it also beats both benchmarks (add this as an **additional, stricter** requirement and log it). The result table must show the strategy, buy-and-hold, and the random percentile side by side. Also compute a simple result for the **whole library** versus buy-and-hold to answer the plain question: does the system as a whole beat "just hold BTC"?

### V2. Walk-forward framework

1. Use rolling windows: **train** (choose among the declared grid) on 12 months, **test** on the next 3 months, roll forward by 3 months. For daily strategies with few trades, use 24-month train and 6-month test and say so.
2. The grid choice is made **only** on train windows; test windows are scored with the chosen setting. Report the concatenated out-of-sample result.
3. Compare in-sample and out-of-sample profit factor for each strategy. A large gap (for example, in-sample 1.8 and out-of-sample 0.9) marks overfitting and the strategy is not promoted.
4. Purging: when a trade can last longer than one day, leave a gap between train and test windows equal to the maximum holding time, so overlapping trades do not leak.
5. Output `docs/WALK_FORWARD_RESULTS.md` with one table per strategy and a one-line verdict.

### X13. Lockbox

1. Reserve the **most recent 120 days** of the historical dataset as the lockbox (the exact start date is recorded in `docs/LOCKBOX.md` and in the state file). All design, selection and parameter choice use only data before it.
2. For each strategy that survives V2 and V3 on the development window, evaluate it **once** on the lockbox. Record the result, mark the lockbox as used for that strategy, and never rerun it after changes. A modified strategy is a new strategy and counts as a new test (and the lockbox is then not clean for it; say so).
3. The forward test that started 2026-11-06 is **separate** from the lockbox. Do not mix them.
4. A strategy that passes the development window but fails the lockbox is reported as FAILED_LOCKBOX and is not promoted.
5. Tests: a guard in the backtest runner raises an error if a development run requests data inside the lockbox without the explicit lockbox flag.

### V3. Multiple-testing accounting

1. Locate how the project's validator computes the false-discovery-rate correction (the audit F3 records the function and threshold). **Do not change the threshold or method.**
2. Maintain `docs/TEST_REGISTER.md`: one row per test ever run (old 44 first, then the new ones), with date, strategy, parameters, universe, window. Every new run appends a row **before** its result is read.
3. The correction uses the **total** count in the register. Report each strategy's raw p-value-like statistic and its adjusted value, and the class after correction.
4. If the validator cannot take the larger count, extend it so that it can, with tests, keeping the old behaviour for the old tests.
5. Report honestly: how many of the new tests would have looked significant **without** correction, and how many remain after. This number is educational: it shows how much luck there would have been.

### V4. Forward-test discipline

1. The forward test log (`docs/FORWARD_TEST_LOG.md`) records: the start time, every rule change with UTC time and reason, every strategy added or archived. After 2026-11-06, a rule change **restarts the clock for that strategy**. This is stated in the log.
2. For each strategy in the forward test, show on the edge report (X20): number of trades so far, win rate with a confidence interval, profit factor with a bootstrap interval, and the number of trades still needed before a verdict (at least 100, preferably 200).
3. No verdict, positive or negative, is written for a strategy with fewer than 100 forward trades. Label it "too early".
4. Set the earliest evaluation date in the report as 2027-01-05 for the first verdict and say plainly that a result before then is not evidence.

---

## 11. PART R — RISK AND PORTFOLIO

### R1. Correlation clusters and cluster risk cap

Four altcoin longs often behave like one large long. The wallet needs to know that.

1. Each day, compute the correlation matrix of daily returns (last 30 days; also compute with 90 days for stability) for the coins in the universe. Cluster coins whose pairwise correlation exceeds a threshold (default 0.7) using a simple, deterministic method (connected components on the "above threshold" graph is enough; no random clustering).
2. **Cluster risk cap:** the sum of the risk-per-trade (stop-distance risk as a percent of equity) of open positions in the same cluster must not exceed **2 percent** of equity. A new signal that would breach it is rejected with the reason `cluster_cap` and recorded as a rejected candidate.
3. Log the cluster assignment in every journal row. Show current clusters on the System or Home page in plain text.
4. Tests: a synthetic correlated pair triggers the cap; an uncorrelated pair does not; the matrix is stable when a day of data is missing (the step must not crash).

### R2. Volatility-based sizing

1. Risk per trade stays at **1 percent** of equity at most (existing rule). Position size is computed from the stop distance, and the stop distance should come from **ATR** of the entry timeframe, not from a fixed percent, whenever the strategy does not define its own stop.
2. Apply the existing **15 percent notional cap** after sizing. If the cap binds, record `size_capped` in the journal.
3. In high-volatility regimes (ATR percentile above a threshold over the last 90 days), reduce risk per trade by a factor (default 0.75). Log the factor.
4. Tests: sizing math to the cent; cap binds; reduced risk in a synthetic high-volatility series.

### R3. Portfolio heat limit

1. **Portfolio heat** is the sum of the stop-distance risk of all open wallet positions, as a percent of equity. Set the maximum at **4 percent** (this equals four positions at 1 percent each, so it is binding mainly when sizing has been scaled up or positions are added over time).
2. A new entry that would push heat above the maximum is rejected (`heat_cap`).
3. Show heat on the Home and System pages. Include it in the daily digest.

### X12. Drawdown-based risk throttle

1. Track the wallet's equity peak and drawdown from peak.
2. At drawdown of 5 percent from peak, multiply risk per trade by 0.5. At 8 percent, no new entries until the next UTC day (this is in addition to the −5 percent **daily** loss limit, which stays). At 12 percent, no new entries until the owner acknowledges on the dashboard (a clear message tells them what happened; owner login is never locked).
3. When equity recovers above the earlier threshold level plus a margin, the factor returns to normal automatically (except the owner-acknowledge level).
4. Alerts: WARN at the first level, CRITICAL at the last.
5. Tests with synthetic equity paths.

### X02. Liquidity-based slippage model

The fixed 0.05 percent slippage is optimistic for large orders in thin markets and fine for tiny ones. With a paper wallet of $100 the order is tiny, but the system is being built as if it could scale.

1. Estimate the expected slippage for an order from the coin's recent 1-minute dollar volume and the order's notional (for example slippage = base + k × (order notional / 1-minute dollar volume)). Use the **larger** of this and the fixed minimum slippage. Calibrate k conservatively and say how it was chosen; do not claim it is exact.
2. Record the assumed slippage in the journal.
3. Add a **scaling table** to the edge report: what would the profit factor of the wallet's strategies be at order sizes of $100, $1,000, $10,000, $100,000 under the model? This answers the "$100k budget" question honestly: many of these strategies would stop working at larger size because of costs and liquidity.
4. Tests: slippage increases with order size and decreases with volume; never below the fixed minimum.

### X01. Signal expiry and price-drift check

1. Every signal (wallet entry, or a Telegram signal if sending is ever turned on) has an **expiry time** (default one entry-timeframe candle) and a **maximum drift** (default 0.3 percent from the signal price, or 0.25 × ATR, whichever is smaller).
2. At entry time, if the price has drifted more than the maximum or the signal is expired, the entry is **rejected** with the reason `expired` or `drifted`.
3. Any Telegram message includes the expiry and the "do not chase beyond this price" line, plus the disclaimer.
4. Tests for each rejection path.

### X05. Market-wide shock breaker

1. Define a market shock as: BTC moves more than X percent within one hour (default 4 percent, in either direction), or the share of top-20 coins moving more than Y percent in the same direction exceeds Z (default 70 percent of coins, 5 percent).
2. On a shock: pause new entries for a cooldown (default 2 hours or until volatility normalizes), keep stops and targets managed, send a WARN alert, and mark journal rows with `shock_pause`.
3. Tests with synthetic shocks. Make thresholds visible in settings with validation; do not allow thresholds that disable the breaker entirely.

### X06. Macro event-day filter

1. Maintain a small, **owner-editable** list of scheduled high-impact macro events (US CPI, FOMC decisions, and similar) from a free official calendar source or typed manually if no free source is reachable. Mark the source and the date it was last updated.
2. On the event day, in the window from 30 minutes before to 2 hours after the announcement time, either pause entries or reduce risk by half (setting; default pause). Log `event_window`.
3. If the list is empty or stale, the filter does nothing and the System page says so. It must never block entries because of a missing file.

### X07. Stablecoin depeg guard

1. Watch USDT (and USDC if the exchange offers it) price against USD from the exchange's USDT-based pairs (for example the USDC/USDT pair). If the deviation exceeds a threshold (default 0.5 percent), pause new entries and send a CRITICAL alert.
2. Resume when the deviation is back within half the threshold for 15 minutes.
3. Tests with synthetic data.

### X08. Strategy return-correlation matrix

1. For strategies that have closed trades, compute the correlation of their daily returns in the research books over the last 30 and 90 days (needs enough days; mark pairs without enough overlap as `n/a`).
2. Treat pairs above 0.7 as **the same bet**. In the wallet, apply a combined limit to highly correlated strategies the same way R1 applies to coins (their summed open risk counts toward a shared cap).
3. Show the matrix on the Strategies page as a plain table with a short explanation. Use it in ST11 pruning.

### X09. Capacity check

For each strategy, estimate the **largest order size** at which expected costs (X02) still leave the strategy's expected value above zero, by repeating the backtest at several assumed order sizes. Report the capacity per strategy. This is for honesty about scale and has no effect on live behaviour.

---

## 12. PART L — LEARNING FROM MISTAKES

### L1. Mistake tags (loss attribution)

Every closed trade gets a **deterministic** set of tags computed from the journal and price path, with no AI involved:

| Tag | Rule (illustrative, refine from the audit) |
|---|---|
| `STOP_TOO_TIGHT` | Stop hit, then price reached the original target within N bars after exit |
| `ENTRY_EARLY` | Large adverse excursion shortly after entry before any favourable move |
| `EXIT_LATE` | Large favourable excursion earlier, then closed at a loss or smaller gain |
| `REGIME_MISMATCH` | Trade taken in a regime the strategy's declared hypothesis does not cover |
| `SLIPPAGE_HIGH` | Realized slippage above twice the assumed |
| `DATA_STALE_OR_DEGRADED` | D2 status was not OK when the trade was taken |
| `SHOCK_EVENT` | The trade overlapped a shock or event window (X05, X06) |
| `NORMAL_LOSS` | Loss within expected variance, no other tag applies |

1. Tags are stored on the trade record and aggregated per strategy and regime.
2. The Trades page shows tags in plain language. The edge report shows the **share of losses by tag** per strategy.
3. **Most losses are `NORMAL_LOSS`.** The module must not invent reasons to explain randomness. State that on the page.
4. Tests with hand-built trades for each tag, including a trade that matches several tags.

### L2. Sample-size gate for lessons

1. A lesson (auto or candidate) can only become a **suggestion** when the evidence behind it has at least **30 trades** for that (strategy, tag or condition) combination, **and** the effect is outside a bootstrap confidence interval of the baseline (95 percent). Below that, the lesson candidate is stored but labelled `INSUFFICIENT_EVIDENCE` and has no effect.
2. Even above the threshold, a lesson never changes the MAIN_WALLET automatically. It creates a **suggestion** shown to the owner, with the data behind it, the expected change and the risk, and requires the owner's approval. Approved lessons are applied as an explicit, logged configuration change (X17).
3. A lesson that was applied is itself tracked: a before-and-after comparison is computed after at least 30 further trades, and the lesson is rolled back automatically in the research book if it did not help (and flagged for the owner).
4. Tests: the gate blocks lessons at 29 trades and allows at 30 with a clear effect; a suggestion is never applied without approval.

### X10. Decay detection

1. For each strategy with at least 30 closed trades, compute a rolling profit factor and rolling expectancy over the last 30 trades and compare with the strategy's long-run values. Also run a cumulative-sum (CUSUM) change detector on trade returns.
2. When the rolling values fall below a set fraction of the long-run values for two consecutive checks, or CUSUM triggers, mark the strategy `DECAY_WARNING`, send a WARN alert and show it on the Strategies page. The existing auto-pause rules remain separate and unchanged.
3. Tests with a synthetic series that degrades and one that is stable.

### X11. Champion versus challenger (Tier 3)

1. For a strategy with a proposed change (new parameters, new filter), the existing version is the **champion** and the modified one is the **challenger**. Both run in research books on the same live data.
2. A challenger replaces the champion only after **at least 100 closed trades each** and a result better by more than the confidence interval, and then only with the owner's approval.
3. If time is short, implement only the data structure and the report page, and mark the promotion logic as future work.

### X16. Backtest-vs-live drift report

1. Weekly (and on demand), compare for each strategy: backtest expectations (win rate, average win, average loss, trades per week, average slippage and fees) against what the live paper book actually produced.
2. Highlight drifts above a tolerance (for example trade frequency off by more than 50 percent, average slippage more than twice the assumption, win rate outside the backtest's interval).
3. Report the likely causes by checking the usual suspects: closed-candle differences (S4), data degradation (D2), rejected candidates (wallet full, cluster cap), and execution timing.
4. Output in `docs/DRIFT_REPORT.md` and a short section in the weekly scorecard.

### X20. Honest edge report

A page (and a markdown export) that states, strategy by strategy and for the system as a whole:

1. Number of trades (research and wallet), period covered.
2. Win rate and profit factor **with confidence intervals**; maximum drawdown; worst single loss.
3. Result versus buy-and-hold and versus random entries (V1), percentile shown.
4. Validation class and the number of tests in the register (V3).
5. Walk-forward in-sample versus out-of-sample (V2) and lockbox result (X13) where available.
6. Capacity (X09) and costs sensitivity.
7. Status in plain words: `NO EDGE DEMONSTRATED`, `TOO EARLY`, `PROMISING BUT FRAGILE`, `DEMONSTRATED (forward test)`. The last label is only used after the forward-test rules in V4 are met.
8. A short sentence at the top: "These numbers are from paper trading and backtests. They do not predict future results."

The page must be usable on a phone and must **never round up**. If every strategy says `NO EDGE DEMONSTRATED`, that is what it shows.

---

## 13. BACKGROUND EXECUTION OF BACKTESTS (how the ten strategies run in parallel)

(The queue itself is step O1 in Section 15. This section states the requirements from the strategy side.)

1. Each strategy has a job list: strategy × parameter set × coin × window. Jobs are independent and write results to disk as they finish.
2. The queue respects the resource governor: at most N workers (default: half the CPU cores, minimum 1), lower process priority than the live scanner, and pause automatically if the live scanner's scan duration exceeds its normal range.
3. Resume after restart: finished jobs are detected by an output file with a matching specification hash and skipped.
4. Progress is visible in the state file and on the System page (jobs done / total, estimated time left).
5. If the laptop will sleep, the queue stops cleanly and continues on wake.
6. Order: ST1 through ST10 in order of cheapness (daily strategies first, 1m-based strategy ST7 last because it is the heaviest).

---

## 14. STRATEGY REPORTING

For every strategy ST1–ST10, `docs/strategies_v3/STxx_RESULT.md` contains: the frozen specification hash, the table of results with costs, benchmarks, walk-forward, correction, lockbox (if reached), the validator class, and one honest paragraph in plain Hinglish: "Kya mila, kya nahi, aur kyun". For the whole part, `docs/STRATEGIES_V3_SUMMARY.md` lists a table of all ten with class, trades, profit factor, benchmark percentile, and recommended action (archive, keep researching, promote for owner approval). **Promotion to the MAIN_WALLET is only a recommendation.** The owner decides.

---

---

## 15. PART O — OPERATIONS AND AUTOMATION

### O1. Background job queue (parallel, resumable backtests)

The ten strategies and their grids make for thousands of backtest jobs. They must run in the background on the laptop while engineering continues.

1. **Job definition:** `(strategy id, version hash, parameter set, coin, window)`. Output file name includes the specification hash, so a changed specification never reuses an old result.
2. **Workers:** a small pool (default: half the CPU cores, at least 1). Lower process priority than the live scanner. Maximum memory per worker set so that the sum stays below a safe fraction of laptop RAM.
3. **Backpressure:** if the live scanner's scan duration exceeds 1.5 × its normal p95, the queue pauses for five minutes and checks again. If the laptop is on battery, run with one worker or pause (setting).
4. **Resumability:** a job is finished only when its result file is complete and its hash matches. On restart the queue lists unfinished jobs and continues. Partial files are discarded safely.
5. **Visibility:** the System page and the state file show jobs done and total, per strategy, and an estimated time to finish. A single log line every few minutes.
6. **Failure handling:** a job that crashes is retried once, then marked `FAILED_JOB` with the error summary. One failing job must never stop the rest.
7. **Daily candle update** (existing automatic job, verify it still runs) must not be blocked by the queue.
8. **Tests:** kill the queue mid-run, restart, and confirm no duplicates and no lost results.

### X14. Reproducibility hashes on every signal

1. Every journal row (entry, exit, rejection) stores: the git commit of the running code, the hash of the strategy specification, the hash of the configuration in force, and the identifiers (hash or timestamp range) of the candle data used for the decision.
2. A command-line tool `tools/explain_decision.py <journal_id>` rebuilds and prints the decision from stored inputs, so that any past signal can be explained and, where the data is still available, reproduced. If the data is no longer available, it says so.
3. Tests: a decision replayed from stored inputs matches the original.

### X15. Alert priority levels and daily digest

1. Three levels: **CRITICAL** (needs attention now: data down for long, depeg, drawdown level 3, kill-switch, repeated crashes), **WARN** (worth knowing today: decay warning, shock pause, degraded data, limit above 70 percent), **INFO** (routine).
2. CRITICAL goes to the owner's private chat immediately (and only there; when the owner chat id is not configured, the alert is stored and shown on the dashboard, and the missing configuration is itself shown as a CRITICAL setup warning).
3. WARN and INFO are **batched** into one daily digest message at a fixed time in the owner's time zone (Asia/Karachi), not sent one by one.
4. Deduplicate: the same alert is not repeated within a cooldown (default 60 minutes for WARN, 15 minutes for CRITICAL) unless its state changed.
5. The digest contains: wallet equity and day change, open positions, rejected candidates by reason, strategy status changes, data quality summary, limits used (X19), and a one-line system status.
6. Public groups never receive operational alerts.
7. Tests: deduplication, batching, and routing by level.

### X17. Configuration change log and confirmation

1. Every change to a trading or safety setting (risk, caps, limits, breaker thresholds, strategy enable or disable, public signals on or off, kill-switch) is written to an append-only audit log with UTC time, the old and new values, and the source (dashboard, Telegram owner command, file).
2. Dangerous changes (risk increase, any cap or limit increase, turning public signals on, turning off a breaker) require a confirmation step on the dashboard that states the consequence in plain words. Settings have validated ranges; values outside are refused. Safety limits cannot be set to values that disable them.
3. The audit log is visible on the System page and is included in the monthly export.
4. Tests: refused out-of-range values, logged changes, confirmation required.

### X18. Backup plan on the free Supabase tier

**Fact to verify, not assume:** free Supabase projects may not include automatic backups (paid plans do). Verify from Supabase's current documentation or the project's dashboard and write down what is true. If there are no backups, the data on Cloud exists in one place only.

1. **Primary mechanism: an authenticated export through the application**, not a direct database connection. A route behind login (owner only) streams a compressed export (CSV or JSON lines per table) of the important tables: wallet state, positions, journal, performance tables, strategy config, lessons, audit log. This avoids putting the database connection string on the laptop.
2. A laptop script downloads this export weekly (using the owner's login credentials stored in the local credential store of the OS or typed at runtime; never in a repository file), saves it as `D:\sindhu_backups\cloud_<UTC date>.zip`, keeps the last eight, and verifies that the archive can be read.
3. **Restore test:** a script that loads an export into a **throwaway local database** (SQLite or a local Postgres if present) and checks row counts. Run it once now and record the result. Do not restore into the live Cloud database in this task.
4. **Optional second mechanism (owner decision):** direct database dump using the pooler connection from the laptop. Only describe how in `OWNER_TODO.md`; it requires the owner to put the connection string in a local-only environment variable, which Claude Code must not read.
5. Local SQLite is backed up by the existing weekly local backup (P42 from the earlier plan; verify it exists and works).
6. Tests: export contains expected tables and counts; archive integrity check; the route requires login.

### X19. Limit guardian

The free tiers have hard limits. Hitting one silently is how the Neon outage happened.

1. **Supabase (free, per the dashboard seen on 2026-11-07):** database size 500 MB; egress 5 GB per month; the project can pause after a week of inactivity (not an issue while the scanner runs). Track database size inside the application with a size query, record daily, and project when it would reach 500 MB at the current growth rate. Alert at 70 percent (WARN) and 90 percent (CRITICAL).
2. **Retention policy** to stay below the limit: define for each large table (`paper_decision_log`, `activity_log`, `confluence_score_log`, `near_miss_log`, `telegram_message_log`, and similar) how long raw rows are kept (for example 30 to 90 days) and archive summaries before purging. Archive to the weekly export (X18) before any purge. Never purge wallet, positions, journal of closed trades, performance aggregates or the audit log.
3. **Egress:** the application cannot see the provider's egress counter reliably. Estimate it from the rows read per day and warn if the estimate exceeds half the monthly limit; mark the estimate as an estimate. Add to `OWNER_TODO.md`: look at the Supabase usage page weekly.
4. **Render:** free instance hours and memory; alert if memory exceeds 430 MB in the live process; log instance restarts (the existing restart log table) and include the count in the digest.
5. **UptimeRobot:** the owner checks that the monitor is Up (owner task).
6. Show all limits as small gauges on the System page with a plain label, current value, limit and projected date.
7. Tests with synthetic sizes.

### O2. Daily and weekly reports verified

Earlier plans created a daily health report and a weekly scorecard. Verify that both exist and run, on Cloud and local as appropriate.

1. Daily digest (X15) at a fixed hour in Asia/Karachi.
2. Weekly scorecard: strategies' counts and statistics, edge report summary (X20), drift report (X16), limits (X19), top three issues. It is sent to the owner chat only.
3. Evidence: a captured sample message (with no secrets) in `docs/samples/`.
4. If either report does not exist or does not run, fix it.

### O3. Local autostart and sleep guide verified

1. Confirm the Windows scheduled tasks (installed by `ops/windows_tasks/install_tasks.cmd`) exist after the owner runs them; if the owner has not yet run the installer, keep the exact one-line instruction in `OWNER_TODO.md`.
2. Laptop sleep is the biggest practical risk for local jobs. Write a one-page Hinglish guide: which power settings to use when running SINDHU for days, how to see that it is alive (the clear terminal line and the System page), and how to restart (double-click `start_local.cmd`).
3. The app must resume cleanly after sleep: scans pick up with an incremental fetch; the queue (O1) continues; no duplicate entries (existing duplicate guard).
4. Test: simulate a 30-minute pause and confirm the next scan repairs the gap and does not double-enter.

---

## 16. PART SEC — SECURITY AND SECRECY

### SEC1. Login V3 closed out and deploy-ready

1. Read `docs/TASK_LOGIN_V3_REPORT.md`. Confirm the items: local app opens by `start_local.cmd` with the clear line; intro and English login page with no trading words; "forgot password" removed; `/health` minimal (`{"status":"ok"}`, HEAD 200); the public endpoint for the login scene is gone; robots disallow all; headers clean.
2. Confirm the full test suite is green (the last known state was 3 failures in one part). Fix what is red. Record counts.
3. **Outdated statement:** the Login V3 report says the Cloud deploy is blocked by the Neon quota. That is no longer true: the Cloud now runs on Supabase. Update the report and `OWNER_TODO.md` accordingly.
4. Because the Cloud database is new and empty, the saved-account table is empty; Cloud login relies on `DASHBOARD_PASSWORD` set by the owner (user `owner`). Verify that the login code handles both cases correctly, and that wrong credentials always return the same generic message with no lockout.
5. Prepare the deploy-ready commit; deploy at gate H1 (Section 19) with the rest of the speed work, or earlier alone if the owner asks. After deploying, check `/health` GET and HEAD, then ask the owner to log in once and report.
6. **Comparison with the approved design:** the earlier task could not find the reference file and built the page from the written spec. Screenshots in `docs/ui/v3/` must be compared with the owner's approved design (cyan neural sphere, boot lines, "SINDHU", "Core online", Enter button, English login card). List any differences honestly.

### SEC2. Repository private (owner step)

Write exact Hinglish steps in `OWNER_TODO.md` for the owner to make the GitHub repository private (Settings, General, Danger Zone, Change visibility). Note that Render needs to keep access to the repository; after the change, check that Render's connection still works and the next deploy succeeds. If Render loses access, the owner re-authorizes the GitHub connection in Render. Never ask the owner to paste a token.

### SEC3. Row-level security decision (owner step)

1. The Supabase advisor reports row-level security disabled on all 39 tables. Whether the Data API is exposed is not confirmed.
2. **Facts to establish and document:** is the Data API enabled for the project? Does the application connect with the privileged `postgres` role through the pooler (which bypasses row-level security)? If yes, enabling row-level security with no policies blocks the public API roles and should not affect the application, **but this must be tested on a copy first**.
3. Do not change the security settings. Prepare a script and a plain-language explanation; the owner decides. The owner has been offered the option ("RLS laga do"); if the owner approves, the assistant who has the Supabase connector applies it and checks the application afterwards. Claude Code must not do this on its own.
4. Report: the advisory text, the decision status (OPEN, APPROVED, APPLIED) and the check results.

### SEC4. Secret rotation guide

1. List **every secret** the system uses by name only (never the value): database password, dashboard password, Telegram bot token, any exchange or AI keys, the shared secret variables on Render.
2. Provide a guide to rotate them **one at a time**, because each Render environment change restarts the service: where to generate, where to set, how to confirm it works, and how to roll back.
3. Flag high-priority items: the database password has appeared in conversation context during setup (treat it as exposed and rotate it after things settle); a personal email password was visible on a photographed ID sticker earlier (rotate that email password; it is not part of SINDHU but it guards recovery of every account); the Telegram bot token if it has ever been shown in a screenshot.
4. Include the "after rotation" checklist (health, login, Telegram test message).

### SEC5. Public surface audit

1. List every route reachable **without** login on the Cloud and local network interface, with its response. Expected: the login page and its static files, and `/health` returning only the status. Everything else must require login or return a plain 404 without framework banners.
2. Check pages, titles, meta tags, scripts, error pages, headers, `robots.txt`, favicon for any word or content that reveals what the project does.
3. Run a check on the **Supabase side**: confirm from the project settings that no table is readable with the public key, or record that it is (see SEC3).
4. Output `docs/SECURITY_PUBLIC_SURFACE.md` with the list and verdicts.

---

## 17. PART UI AND DOCUMENTS

### UI1. Small interface additions

Keep it simple. The goal is truthful information, not decoration.

1. **Edge report page** (X20) with the status labels.
2. **Strategy status chips** (class, DECAY_WARNING, ARCHIVED_RESEARCH, PAUSED) on the Strategies page, with text labels, not only colours.
3. **System page tiles:** data quality (D2), clock drift (X04), limits (X19), queue progress (O1), tier statistics (S1), shock/event/depeg status (X05, X06, X07), cluster map (R1) and heat (R3).
4. **Phone-first:** all new pages work at 390×844 without horizontal scroll, and with the existing design system. Do not add libraries. Do not reveal anything on pages visible without login.
5. Take Playwright screenshots into `docs/ui/v3b/` and attach to the report. No console errors.

### O4. Handover pack for any AI assistant

The owner's Claude access ends around 2026-11-13. Other assistants (for example Codex, or any other coding assistant the owner can use for free) may be used afterwards. Prepare a self-contained pack so that a fresh assistant can continue **safely**:

1. `docs/HANDOVER/README.md` explaining what SINDHU is, how it runs locally and on Cloud, and where everything is.
2. `docs/HANDOVER/RULES_FOR_ANY_AI.md`: the hard rules from Section 2 in short form, the owner-only list, and the instruction "do not weaken safety gates".
3. `docs/HANDOVER/PROMPT_TEMPLATES.md`: five copy-paste prompts the owner can give to an assistant: (a) "diagnose why the app is not running", (b) "add a new strategy with pre-registration", (c) "investigate a failing test", (d) "explain a signal using explain_decision", (e) "prepare a deploy and check health". Each prompt tells the assistant to read the rules file first and to keep a state file.
4. `docs/HANDOVER/MAP.md`: a file map of the code base (directories and what they do), from the F3 audit.
5. `docs/HANDOVER/CHECKLIST_WEEKLY.md`: what the owner should look at every week (digest, usage pages, UptimeRobot, backups).
6. Keep it plain and short; test it by asking: could a stranger run, restart and diagnose the system from this folder alone?

### O5. RUNBOOK and owner docs

Update `docs/RUNBOOK.md`, `docs/OWNER_ONE_PAGE_HINGLISH.md`, `docs/OWNER_TODO.md`, `docs/SECURITY_REVIEW.md`, `docs/PARITY.md`, `docs/FORWARD_TEST_LOG.md`, `docs/ROLLBACK.md`. Required content:

- How to open the local app, how to see it is alive, how to restart.
- How to log in on Cloud (`DASHBOARD_PASSWORD`, user `owner`), how to recover (laptop CLI is for local; Cloud recovery is the Render environment variable) and how not to lock yourself out.
- What each daily and weekly message means.
- What to do when a limit alert comes (X19), when data is delayed (X03), when a shock pause appears (X05).
- How to roll back a bad deploy (Render deploy history, rollback button) and what to check afterwards.
- A list of **owner tasks with exact steps** in Hinglish, in the order they matter.

### T1. Portfolio and CV story (Tier 3)

Write `docs/PORTFOLIO_STORY.md`: an honest, one-page description of the project suitable for a CV, a LinkedIn post or an interview: the problem, the engineering done (data, validation with multiple-testing control, risk layer, monitoring, free-tier constraints), what was **learned** (including that most strategies failed validation and why that is a good result of the process), and what is **not** claimed (no live trading, no profitability claim). Include three screenshots that do not reveal secrets and no performance claims that the data does not support. For a cyber-security student the security points are valuable: private repository, minimal public surface, no lockout recovery design, secret handling, reproducible audit trail.

---

## 18. THE 7-DAY SCHEDULE

Dates are in the owner's time zone (Asia/Karachi). Day 1 starts the evening of 2026-11-07. The subscription ends around 2026-11-13, so Day 7 is the last full day with Claude available. Work in index order; this table shows the intended grouping. If time runs short, follow the tiers in Section 3.3.

| Day | Date | Focus | Steps |
|---|---|---|---|
| 1 | Sat 7 Nov (evening) | Close Login V3, baseline, profile, research prep | F1, F2, F3, SEC1, S2, ST0 (research and pre-registration for ST1, ST2, ST3, ST4, ST5), O1 skeleton |
| 2 | Sun 8 Nov | Tiered scan, incremental fetch, closed-candle guard, cache; start background backtests of ST1, ST2, ST3, ST4, ST5 | S1, S9, D1, S3, V1 framework, V3 register, X13 lockbox, O1 queue running |
| 3 | Mon 9 Nov | Parity, database timing, memory, local hygiene, workload split, data quality; start ST6, ST7, ST8, ST9, ST10 | S4, S6, S5, S7, S8, D2, X03, X04, ST0 for ST6–ST10, **Gate H1 deploy** |
| 4 | Tue 10 Nov | Risk layer | R1, X08, R2, R3, X12, X02, X01, X05, X06, X07, X09, V2 results for early strategies |
| 5 | Wed 11 Nov | Learning loop and validation results; lockbox runs for survivors; pruning | L1, L2, X10, X16, X20, V4, ST11, D3, D4, X11 (if time), **Gate H2 deploy** |
| 6 | Thu 12 Nov | Operations, backups, limits, alerts, security, interface, handover | X14, X15, X17, X18, X19, O2, O3, SEC2, SEC3, SEC4, SEC5, UI1, O4, O5, D5 (only if everything else is done) |
| 7 | Fri 13 Nov | Freeze and verify; no new features | Z1, Z2, T1, **Gate H3 deploy**, final owner checklist |

Rules for the schedule:
- Background backtests keep running across days. A strategy whose results are not ready by Day 5 is reported as `NOT FINISHED` with the percentage of jobs done; do not rush or shorten its pre-registered test.
- Do not start a new feature on Day 7. Day 7 is for verification, documents, deployment and the report.
- If the owner's session ends earlier than planned, the state file, the handover pack and the owner TODO must already describe exactly where things stand. Update them at the end of **every** step, not only at the end of the day.

---

## 19. DEPLOY GATES

Cloud auto-deploys from the deploy branch when a commit is pushed. Push only at these gates.

- **H1 (end of Day 3):** after S1, S9, D1, S3, S4, S6, D2, X03, X04 and SEC1. Before pushing: full test suite and CI green; equivalence test of S1 passed; parity test (S4) verdict recorded; memory measured.
- **H2 (end of Day 5):** after the risk layer, learning loop and reports. Before pushing: full suite green; new gates tested (cluster cap, heat cap, drawdown throttle, shock breaker, drift rejection).
- **H3 (Day 7):** final state. Before pushing: everything green; docs updated; handover pack complete.

At each gate:
1. Tests and CI green. No red test is accepted.
2. Push to the deploy branch.
3. Wait until Render shows Live. Check `/health` with GET and HEAD, then `/health/details` after login (the owner logs in; do not ask for the password).
4. Watch logs for 10 minutes: no crash loop, memory below 450 MB, no database errors, scan duration within the expected range.
5. Record the commit, memory, errors and scan time in the state file.
6. **Roll back immediately** (see `ROLLBACK.md`) if memory exceeds 450 MB, the service crash-loops, `/health` fails, the scan stalls, or the wallet shows an inconsistency (cash plus open positions value must equal equity to the cent). Mark the gate BLOCKED with the reason and continue with local work.
7. Do not change Render environment variables yourself. If a step needs one, write it in `OWNER_TODO.md`.
8. Because the database is a fresh Supabase project, after every deploy check that the tables still exist and the wallet row is intact.

---

## 20. EVIDENCE STANDARDS

1. **Measurements:** before and after, same method, number of samples stated, units stated.
2. **Tests:** counts of passed, failed and skipped, with the command used. A skipped test is explained.
3. **Backtests:** specification hash, data range, coins, costs used, number of trades, and the results listed in ST0 Step 4.
4. **Screenshots:** stored under `docs/ui/...` with the viewport size in the file name. No secrets visible.
5. **Not verified:** anything not checked is labelled `NOT VERIFIED` with the reason. Never write "should work" as a result.
6. **No rounding up:** a profit factor of 1.04 with a confidence interval including 1.0 is "no edge shown", not "profitable".
7. **No invented sources:** if a claim cannot be linked to a source, it is not stated as sourced.

---

## 21. OWNER TASK LIST (to be copied into `docs/OWNER_TODO.md` in Hinglish with exact steps)

In order of importance:

1. **Login:** set `DASHBOARD_PASSWORD` on Render (a long random password, saved in a safe place) and log in once at the Cloud address with user `owner`. Tell the assistant it worked.
2. **GitHub repository private** (SEC2); check the next Render deploy still works.
3. **Row-level security decision** (SEC3): approve or refuse; the assistant with the Supabase connector applies and tests if approved.
4. **Password rotation** (SEC4) one at a time: database password first, then the Telegram bot token if it was ever shown, then the personal email password mentioned in SEC4.
5. **Telegram owner chat id** (`OWNER_CHAT_ID`) so that alerts go to a private chat (X15).
6. **Windows scheduled tasks:** run `ops/windows_tasks/install_tasks.cmd` once (O3), and the soak task installer if still pending.
7. **Old Render services:** suspend the old unused services (`Sindhu-cloud-`, and the three `Trading-best` ones) so they do not use free hours or confuse the owner.
8. **Free-tier checks every week:** Supabase usage page (size, egress), Render memory, UptimeRobot status (X19).
9. **Optional:** apply for the GitHub Student Pack again after fixing the reasons for rejection (two-factor authentication, profile name equal to the document, correct document). Do not use paid "approval" services. This is not required for SINDHU.
10. **Neon:** the old Neon database is abandoned. Do not delete it until the owner is sure nothing is needed from it. When Neon's quota resets, an export of old data may be taken as an optional archive.

---

## 21A. Z1 — FULL VERIFICATION AND FREEZE

Z1 happens on Day 7 before the final deploy. It is a checklist, and each line produces evidence for the final report:

1. **Full test suite** passes locally and in CI. Record passed, failed and skipped counts and the command.
2. **Re-measure every F2 metric** on local and on Cloud (after at least 60 minutes of Cloud running on the final commit) and fill the before-and-after table.
3. **Equivalence and parity:** the S1 equivalence test and the S4 parity test are rerun on the final commit and pass.
4. **Wallet reconciliation:** cash plus open positions value equals equity to the cent; the journal row count matches the number of decisions; no negative balances.
5. **Safety gates still intact:** run a script that reads the configured values of every gate listed in Rule 2.1.2 and prints them next to the required minimum; none is weaker. Save the output.
6. **Secret scan:** search the repository, documents and logs of this task for the patterns of secrets (database URL prefixes, token shapes, password assignments). The result must be empty. Fix and report anything found, without printing the secret.
7. **Public surface:** SEC5 checks rerun on the final commit.
8. **Forbidden-words test** for the login page (no trading words) still passes.
9. **Owner documents** are complete and consistent with the final behaviour (O4, O5).
10. **Freeze:** after this checklist, no feature changes. Only fixes for failures found by this checklist are allowed, each with its own test and a log line.

---

## 22. THE FINAL REPORT (Z2)

File: `docs/MASTER_PLAN_V3_FINAL_REPORT.md`. Structure:

1. **Header:** dates, commit hashes (start and end), number of days used, number of steps done out of 59.
2. **Summary in five lines** (honest, no marketing).
3. **Table of every point**, one row per ID in the registry (Section 5): `| ID | Name | Status (DONE / PARTIAL / NOT DONE / BLOCKED-OWNER / NOT VERIFIED) | Evidence (file or number) | Owner action |`. All 59 steps and all registry IDs appear. None may be missing; missing rows are treated as NOT DONE.
4. **Before and after table** of every metric in F2: scan time, evaluations per scan, memory, round trips, rows downloaded, log lines per hour, `/health` latency.
5. **Strategies table** for ST1–ST10: class, trades, profit factor with interval, benchmark percentile, walk-forward gap, lockbox result, recommendation.
6. **Risk layer table:** each rule, its threshold, a test reference and a live status.
7. **What failed or was blocked and why.**
8. **What is NOT VERIFIED.**
9. **Known risks that remain** (for example: free-tier limits, single instance, no real edge demonstrated yet, forward test not before 2027-01-05, Supabase backups, row-level security if still open).
10. **Owner actions in order** (Section 21), with their current status.
11. **Hinglish summary in bullets:** kya hua, kya nahi hua aur kyun, system ko khud chalane ke liye kya tayyar hai, tumhare agle kaam, aur ek seedhi line: "Edge abhi saabit nahi hua; asli faisla forward test ke baad."
12. **Where to find everything:** a short index of the new documents (RESEARCH, strategy specs and results, TEST_REGISTER, LOCKBOX, PARITY_CANDLES, DB_LATENCY_SUPABASE, DRIFT_REPORT, SECURITY_PUBLIC_SURFACE, HANDOVER folder, PORTFOLIO_STORY).

The final message to the owner is the Hinglish summary plus the path of the report file. It does not repeat the tables.

---

## 23. ENDING STATEMENT

This plan asks for a great deal in seven days. Doing a smaller number of steps properly is better than touching all of them badly. If time runs short: finish the Tier 1 items, keep the system safe at every commit, leave the state file, the owner TODO and the handover pack accurate, and report what is not finished. The system's value is that its numbers can be trusted. Protect that above everything else in this plan.
