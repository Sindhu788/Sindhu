# SINDHU — GRAND MASTER PROMPT V4 (A to Z)

**Owner:** Sindhu | **Written:** 8 Nov 2026, 22:45 PKT (17:45 UTC) | **Subscription ends:** about 13 Nov 2026
**File location in repo:** `docs/MASTER_PLAN_V4.md`
**Language rule:** code, logs and docs in English; every summary to the owner in simple Hinglish.

---

## HOW TO START (paste this one line into Claude Code)

```
Read docs/MASTER_PLAN_V4.md fully. Do Section 0 first (finish all unfinished Plan V3 work), then follow the priority order in Section 3. Follow every rule in Section 1. Keep the progress line updated.
```

---

## SECTION 0 — FIRST: FINISH WHATEVER THE PREVIOUS PROMPT LEFT UNFINISHED

Before any new V4 work, finish Plan V3. Rule: **if anything from the previous prompt (Plan V3 / `docs/MASTER_PLAN_ALL.md`) is PARTIAL or NOT STARTED, complete it first.** Only skip an item if it is BLOCKED by an owner action, and then write it into `docs/OWNER_TODO.md` in Hinglish.

### 0.1 Resume check (do this in the first 10 minutes)
1. Read `docs/MASTER_PLAN_V3_STATE.md`, `docs/MASTER_PLAN_V3_FINAL_REPORT.md`, `docs/CARRY_OVER_AUDIT.md`, `docs/OWNER_TODO.md`.
2. Check `git log` for the last commit (last known: `b9f9b49`) and whether the final full suite on that commit passed.
3. Check whether Gate H3 was deployed (Render deploy list / `/health` build id).
4. Create `docs/MASTER_PLAN_V4_STATE.md` with one row per item in this document: ID, status (DONE / PARTIAL / NOT STARTED / BLOCKED), proof (commit + test name), last update time in **UTC and PKT**.

### 0.2 Plan V3 leftovers (from the audited final report, 8 Nov)
| ID | What is left | Done means |
|---|---|---|
| V3-H3 | Gate H3 deploy | Full suite green on the final commit → deploy → `/health` OK → Cloud logs show no new errors for 15 min |
| V3-WIRE | L1/L2/X10 learning modules, R2 sizing and the built risk rules (correlation clusters, total-risk cap, drawdown brake, signal expiry, shock/depeg pauses, liquidity slippage) are built but **not called by the live engine** | Live engine calls them; a replay test shows each rule firing at least once; MAIN_WALLET limits unchanged |
| V3-S1 | S1 tiered scan: only the candle-close memo is done | 1h bias → 15m analysis → 1m entry **only for armed coins**; 7-day replay on stored data shows same or explained signal differences |
| V3-VAL | Benchmarks (buy-and-hold, random entry) and the test register are not **enforced** in the validator | Validator refuses to mark any strategy ROBUST/FRAGILE without benchmark results and a register entry |
| V3-Z1 | Z1 evidence missing | F2 numbers re-measured on Cloud; final secrets scan of repo + history; result in report |
| V3-DOCS | Missing docs | `docs/HANDOVER/` (5 prompt templates, see Section 12), `docs/MASTER_PLAN_V3_RESULTS.md`, `docs/DRIFT_REPORT.md`; remove "Neon" from `docs/SECRETS_ROTATION.md` (database is now Supabase) |
| V3-ST0 | ST02, ST06, ST09 produced 0 trades | Find the cause (bug or genuinely no signals); fix bug if any; record the answer in the result files |
| V3-D5 | WebSocket feed module exists, not wired, real Binance connection NOT VERIFIED | Wire behind a flag (default OFF), test real connection on laptop, add library to requirements only when switched on |
| V3-C4 | Soak monitor (48 h, laptop) | Report written after it finishes (not before 10 Nov); if laptop slept, say so honestly |
| V3-C3 | Postgres settings test | BLOCKED until the owner gives a test Postgres URL — leave BLOCKED, do not use live Supabase |
| V3-UI | UI1 seen only in empty state | Check Edge cards and Watch/Paused colours with real trade data |
| V3-CG | CoinGecko top-coins fetch often fails | Add fallback to Binance/OKX 24h volume ranking; keep last good list on disk/DB so restarts do not lose it |
| V3-OWN | `OWNER_TODO.md` says "make repo private" | Mark DONE: owner made both GitHub repos private on 8 Nov |

**Gate H4 (end of Section 0):** all rows above DONE or BLOCKED-with-reason, full suite green, deployed, report updated.

---

## SECTION 1 — HARD RULES (never break these)

1. **Paper trading only.** No real orders, no real exchange trading keys, no withdrawal code. If any real-money path exists, disable it and report.
2. **Never weaken safety gates or risk limits.** MAIN_WALLET stays: $100, 1% risk per trade, 15% position cap, max 4 positions, fee 0.1% per side + 0.05% slippage, min order $5, daily loss stop −5%, long-only, auto-pause after 20 trades if profit factor < 0.9.
3. **No secrets.** Never print, log, commit, store or ask for passwords, tokens, database URLs or API keys. Mask them in any output.
4. **Do not change Render environment variables or Render service settings.** Write the exact steps for the owner in `docs/OWNER_TODO.md` (Hinglish).
5. **Do not enable Supabase RLS or change Supabase roles** unless the owner writes "RLS laga do". Prepare the SQL and a test plan only.
6. **Do not stop to ask questions.** For settings and design choices, pick the safest option, log the choice in `OWNER_TODO.md`, continue. Stop only for: an owner login, or an irreversible action.
7. **Never sit idle.** While tests, replays, backtests, downloads or deploys run, run them in the background and start the next independent step. Parallel work only on different files.
8. **Tests before deploy.** Full suite must pass on the exact commit being deployed. A failing test is fixed, never skipped or deleted to get green.
9. **Honesty labels.** Anything not measured is marked `NOT VERIFIED`. Never call a strategy profitable without the evidence standard in Section 9. Never round progress up.
10. **Time display: UTC + PKT everywhere** (see Section 2, T1). Example: `14:05 UTC (19:05 PKT)`.
11. **Commit often** (at least every finished item) so a usage limit or crash can resume from `MASTER_PLAN_V4_STATE.md`.
12. **Branch:** keep using the branch Render deploys from; merge only through gates. Do not create a second deploy branch.
13. **Login page secrecy:** no trading words, no charts, no prices on the public login page.
14. **Pre-registration:** any new strategy or concept is registered (rules + parameters) before its first backtest; parameters cannot change after results are seen. The lockbox (last 120 days) is opened once per strategy, at the end.
15. **Free tiers:** Render free (512 MB, sleeps after 15 min idle), Supabase free (500 MB DB, no automatic backups). Keep Cloud light; heavy work on the laptop.

---

## SECTION 2 — CURRENT STATE (8 Nov 2026, 22:45 PKT)

- Cloud: Render service "Sindhu" (URL `sindhu-cloud-1.onrender.com`, unchanged), Gates H1 (`259a29f`) and H2 (`28ba1b5`) live. Database: Supabase (us-west-1), ~20 ms per call.
- Cloud engine: running; 10 coins, "liquidity" mode; scan every 60 s; research risk 0.5%; dry_run false (paper fills only); memory ~350 MB of 450 MB limit.
- Strategies on Cloud: 62 enabled, 42 active, 20 paused. Decision on retiring 74 strategies: owner said **"Not yet"**.
- Plan V3: ~80% (audited). Last full suite: 3,008 pass on `9ed6da8`; final suite on `b9f9b49` was running.
- Research truth: no strategy has a demonstrated edge. Of 47 earlier tests, 7 looked good before multiple-testing correction, 2 after. Confidence model AUC 0.463 (worse than random).
- Forward test started 6 Nov 2026; first honest verdict not before **5 Jan 2027**.
- Owner done: Cloud login works; both GitHub repos private; GitHub 2FA on.
- Owner pending: OWNER_CHAT_ID (Telegram status pings skipped), password/token rotation, RLS decision, C3 test Postgres URL, `install_tasks.cmd`, suspend old Render services.

---

## SECTION 3 — PRIORITY ORDER (do in this order)

| Tier | Items | Why |
|---|---|---|
| **MUST** (do first, after Section 0) | T1 (UTC+PKT), U4 (Settings page), O1 (24/7 + survival after subscription), O2 (HANDOVER), U3 (Hinglish reports), U1 ("Aaj ka haal") | System must be usable and keep running after 13 Nov |
| **SHOULD** | U5 (blue brain login), R1 (5 strategies, proper backtest), M1 (Mission page basic), X1–X5 (exits, cooldown, news blackout, coin filter, decay) | Visible value + better research |
| **COULD** | U6 (Live Chart), M2 (chart-concept engine), D1–D4 (futures filter, session stats, Monte Carlo, reproducibility), A1 (weekly report) | Advanced, only if time is left |
| **LATER** (write a ready plan in HANDOVER, do not build) | Funding-rate carry (needs shorts), meta-labeling (needs AUC ≥ 0.55), custom domain, TOTP | Not safe or not possible before 13 Nov |

If time runs out, stop at a clean gate and write what is left into HANDOVER.

---

## SECTION 4 — SIMPLE + ALWAYS ON (U and T items)

### T1 — Pakistan time next to UTC everywhere
- Store all times in UTC. Display: `HH:MM UTC (HH:MM PKT)`; PKT = UTC+5, no daylight saving.
- Apply to: dashboard (every page), Telegram messages, daily/weekly reports, Mission page, Edge page, System page, logs shown in UI, report files.
- Add a small clock in the header: `UTC 14:05 | PKT 19:05`.
- Done means: grep shows no user-facing time without both zones; tests for the formatter (midnight rollover, date change between UTC and PKT).

### U1 — "Aaj ka haal" home (simple view)
One screen, big and clear, in Hinglish:
- Engine: **Chal raha hai / Ruka hua hai** (with last scan time UTC+PKT).
- Aaj: kitne scans, kitne signals, kitne trades khule/band hue.
- Aaj ka paper profit/loss in $ and %.
- Mission progress (from M1) as one bar.
- Koi problem? (red line only if something needs the owner).
- Everything else moves under an **"Advanced"** menu.
- Done means: works at 390 px and 1440 px width, light/dark, real data checked.

### U2 — Navigation clean-up
Main nav max 6 items: Aaj ka haal, Mission, Chart, Edge, System, Settings. All old pages under Advanced. `/legacy` kept but hidden.

### U3 — Hinglish reports (inside SINDHU + Telegram)
- **Daily report** (inside SINDHU page "Reports" and Telegram once a day at a fixed time, e.g. 23:30 PKT):
```
📊 SINDHU roz ki report — 9 Nov (19:00 UTC / 00:00 PKT tak)
Engine: chal raha hai ✅ | Scans: 1,412 | Errors: 0
Signals: 6 | Trades: 3 khule, 2 band
Aaj ka paper P&L: +$0.84 (+0.84%)
Mission $3: 28% ✅❌
Sabse achhi strategy: TSMOM_1d (+$0.61)
Dhyan do: CoinGecko 3 baar fail, backup list chali
Yaad rakho: ye paper trading hai, asli paisa nahi.
```
- If OWNER_CHAT_ID is not set: report is still saved inside SINDHU; Telegram part waits (write owner step in OWNER_TODO).
- Weekly report (A1, COULD): Sunday, equity curve vs BTC buy-and-hold, best/worst strategy, mistakes learned.

### U4 — Settings page (owner can change username and password)
- Page "Settings" (only after login).
- Change username: needs current password.
- Change password: current password + new password twice; minimum 12 characters; strength meter; reject common passwords.
- Store only a strong hash (argon2 or bcrypt); never log passwords.
- After change: all other sessions logged out; audit log entry (time UTC+PKT, IP hash, what changed — never the value).
- Rate limit wrong attempts; lockout with cool-down, but the env recovery path (`DASHBOARD_PASSWORD`) must keep working so the owner can never be locked out forever.
- Also show: "Last login" time and place (IP hash).
- Done means: tests for each path, including wrong current password, weak password, session invalidation, env recovery still works.

### O1 — 24/7 and survival after the subscription
- Cloud engine runs 24/7 on Render; UptimeRobot keyword monitor on `/health` keeps it awake (owner already has it).
- Engine must **auto-resume after restart/redeploy** if it was running before (persist `engine_running` in DB). Today it may need a manual Start — fix this.
- `/health` returns: status, engine_running, last scan time (UTC+PKT), memory MB, DB latency, build id. No secrets.
- Telegram error alert (once per 30 min per error type) when: scan fails 3 times, memory > 80% of limit, DB size > 80% of 500 MB, data stale.
- Everything needed to run must work **without Claude**. Claude/Codex are only for building.

---

## SECTION 5 — LOGIN PAGE: BLUE "ULTRON-STYLE" BRAIN (U5)

Owner approved the look of design preview 4 (fiery AI brain), **but in BLUE**. No heartbeat/ECG line. Do not copy any movie character's face, logo or exact design — only the mood: powerful, glowing, thinking AI mind.

**Layout**
- First view: **full-screen brain** on near-black background (#02050C range).
- Top-left: `SINDHU`, small, bold, light blue-white.
- Top-right (side): a pill button **"Sign in"**. Click → a glass panel slides in from the right with username, password, Sign in button, "Password bhool gaye?". The brain dims/blurs slightly behind it.
- No trading words, no candles, no prices, no "paper trading" text on this page.

**The brain (side view, facing left)**
- Shape: real brain silhouette (frontal lobe left, cerebellum lower right with striations, brain stem below).
- Inside: a dense neural web (~300–450 nodes, nearby nodes linked by thin lines), brain folds (gyri) as faint etched lines.
- Centre: a **glowing core** (white-hot centre → cyan → deep blue).
- **Lightning**: short jagged bolts jump between distant neurons every 1–3 s, then fade.
- Neurons flicker on/off softly; light pulses travel along links (thinking effect).
- Around it: thin **tech arcs** (broken circles) slowly rotating in opposite directions.
- Colours: core #E8FBFF → #6FE3FF → #00A8FF → #0047B3; outline glow #3CC8FF; background haze deep navy.
- The core "breathes" (slow brightness change every ~4 s) — this replaces the heartbeat.

**Performance and access**
- Canvas 2D or WebGL; cap 60 fps; pause animation when the tab is hidden; lower node count on phones (≤ 250) and when the battery saver/`prefers-reduced-motion` is on (then show a still glowing image).
- No heavy external libraries; page weight small; works offline after first load.
- Keyboard: Tab reaches "Sign in"; Enter opens the panel; Esc closes it.
- Done means: screenshots at 390 px and 1440 px, phone performance check (no jank), tests for the login flow unchanged, no console errors.

---

## SECTION 6 — MISSION PAGE: "$3 PER DAY" (M items)

**Owner's mission:** SINDHU should earn $3 per day. **Engineering truth (must be shown on the page):** $3 on a $100 wallet is 3% per day, which no professional fund achieves consistently. The page measures honestly; it never adds risk to chase the target.

### M1 — Mission page (separate nav item "Mission")
- Big progress ring: **today's net paper P&L ÷ $3 × 100%**, e.g. `$1.50 / $3 = 50%`. Also show the same as % of wallet.
- Today's trades list (strategy/concept, entry, exit, P&L, reason), times in UTC+PKT.
- History: days target hit / missed (calendar dots), week and month totals, average per day, best/worst day.
- Comparison line: same period BTC buy-and-hold.
- Label at top: `PAPER TRADING — asli paisa nahi`.
- Rules (enforced in code, shown on page):
  - When today's P&L ≥ $3 → no new mission trades today ("Target pura ✅").
  - When daily loss limit hits → stop for the day.
  - Risk per trade never above the MAIN_WALLET rules.

### M2 — Chart-concept engine (system reads charts by itself)
Each concept is a **pre-registered hypothesis**, starts in **shadow mode** (signals only), and can trade on paper only after it passes Section 9.
| Concept | Detection idea (closed candles only) |
|---|---|
| Market structure | Swing highs/lows; higher-high/higher-low = uptrend; break of structure (BOS) / change of character (CHoCH) |
| Support / resistance | Clusters of swing points, touched ≥ 2 times within a tolerance (ATR-based) |
| Liquidity sweep | Price wicks beyond a recent swing high/low (or equal highs/lows) and closes back inside within N candles |
| Order block | Last opposite candle before a strong move that broke structure |
| Fair value gap (FVG) | 3-candle gap where candle 1 high < candle 3 low (bullish) or the reverse |
| Breakout + retest | Close beyond a level, then a retest that holds |
| Classic patterns | Double top/bottom, range breakout, triangle (simple, rule-based; no "AI guessing") |
| Volume confirmation | Breakouts need volume above its 20-period average |
- Timeframes: decide bias on 4h/1h, setup on 15m, entry on 1m/5m (same tiered logic as S1).
- Each detection draws on the Live Chart (U6) with a label and the reason.
- Every concept gets its own result file: trades, win rate, profit factor, drawdown, vs random and vs buy-and-hold, honest label.

---

## SECTION 7 — LIVE CHART (U6, COULD)

- Nav item "Chart". BTC only for now (coin dropdown later).
- Library: TradingView **Lightweight Charts** (open source, Apache-2.0; keep the required attribution).
- Live price: browser connects **directly** to Binance public WebSocket (fallback OKX), so Render is not loaded.
- Server sends only small events: "strategy X matched at time T".
- Tabs: 1m / 15m / 1h / 4h / 1d. Toggles: 200-day average, Donchian channel, Ichimoku cloud, concept marks (M2).
- Markers: 🟡 setup found, 🟢 BUY signal (passed vote + risk), 🔴 blocked by risk (tap shows the reason). Entry/stop/target lines for open paper trades.
- Side panel during scan (example):
```
BTC scan 14:05 UTC (19:05 PKT)
BTC 200d filter ...... ✅ upar
TSMOM_1d ............. ✅ match
Donchian_1d .......... ⏳ wait
Liquidity sweep ...... 👁 shadow
Vote: 1/3 → signal nahi
```
- Uses the **same data function** as the signal engine (no separate maths).
- Works on phone width.

---

## SECTION 8 — STRATEGY RESEARCH (R items)

### R1 — Five evidence-based strategies (proper backtest, find 1–2 stable ones if they exist)
Pre-register first. Long-only spot (matches MAIN_WALLET).
1. **Donchian breakout, daily** (entry on close above N-day high, exit on close below M-day low; N/M from the registered grid only).
2. **TSMOM, daily** (sign of past 1–3 month return; vol-scaled size).
3. **BTC 200-day moving-average regime filter** (as a filter on all long strategies; also tested alone).
4. **Cross-sectional momentum, weekly** (rank top-20 liquid coins by past return; hold top 3–5; rebalance weekly).
5. **Trend ensemble** (vote of 1, 2 and Ichimoku 1d; trade when ≥ 2 of 3 agree; volatility-targeted size).
Notes: Donchian 1d and TSMOM 1d were tested before and came out FRAGILE — re-test only with the new protocol, register as new versions, and count them in the multiple-testing register.

### R2 — Backtest protocol (applies to R1, M2 and every new idea)
- Data: closed candles only; data quality grades (D2) respected; same data function as live.
- Entry at **next candle open**; fees 0.1% per side + slippage 0.05% (more for low-liquidity coins).
- Walk-forward (rolling train/test). Lockbox = last 120 days, opened once at the end.
- Benchmarks required: BTC buy-and-hold, and 1,000 random-entry runs with the same holding time and exposure.
- Multiple-testing (FDR) correction across all tests in the register.
- Reproducibility (D4): save config hash + data version + code commit for every run.
- Monte Carlo (D3): reshuffle trade order 10,000×; report risk of ruin and 95% worst drawdown.
- **Shadow mode for every new strategy or concept:** after passing the backtest it first runs live as signals only (no paper trades) for at least 2 weeks; only then may it open paper trades.

### R3 — Pass/fail labels
| Label | Meaning |
|---|---|
| ROBUST | Passes walk-forward + lockbox + beats both benchmarks after FDR, ≥ 100 trades |
| PROMISING BUT FRAGILE | Positive but fails one check or < 100 trades |
| NO EDGE DEMONSTRATED | Does not beat benchmarks |
| TOO EARLY | Not enough data |
If no strategy is ROBUST, the report must say so plainly. "Stable" in the owner's words = ROBUST only.

### R4 — Professional practices (must all be true in code)
1. Forward-test proof before any real money (not before 5 Jan 2027).
2. Max 1% risk per trade. 3. Every trade has a stop-loss. 4. Fees and slippage always counted.
5. Prefer 1d/4h strategies. 6. Regime filter. 7. Several uncorrelated strategies.
8. Daily/total loss limits + kill switch. 9. Overfitting checks (walk-forward, lockbox, random entry).
10. Compare with buy-and-hold. **Success metric:** beat BTC buy-and-hold after fees with lower drawdown.

### R5 — Edge ideas (status)
- Volatility-targeted sizing — SHOULD (part of R1-5).
- Fewer trades, lower fees — SHOULD (report trades/day and fee share).
- Confidence model: **hide from UI and decisions until AUC ≥ 0.55** on out-of-sample data.
- Meta-labeling filter — LATER (only after the confidence model passes).
- Funding-rate carry (spot long + perp short) — LATER, research-only design in HANDOVER (needs short support; never live).

---

## SECTION 9 — RISK, EXITS, DATA, OPERATIONS (X, D, A items)

### Exits and trade management (SHOULD)
- **X1 Exits:** trailing stop (ATR-based); time stop (close if no progress after N candles); **partial take-profit**: close 50% at +1R and move stop to break-even. Each is a registered variant, backtested before use.
- **X2 Cooldown:** after a stop-loss, no new entry in the same coin for a set time (e.g. 6 h on 1h strategies).
- **X3 News blackout:** no new entries ±30 min around major US events (CPI, FOMC). Use a config list of dates/times maintained in `config` (no paid API).
- **X4 Coin filter:** only coins in the top-20 by volume with enough history; block new listings and abnormal pump coins (e.g. +40% in 24 h on thin volume).
- **X5 Decay auto-pause:** if a strategy's rolling results fall far below its backtest (drift), reduce size, then pause; alert owner.
- **X6 Weekend / low-liquidity hours:** lower size or skip entries when spread/volume is poor.
- Already built (keep, wire in Section 0): stale-data guard, clock check, correlation clusters, total-risk cap, drawdown brake, signal expiry, shock/depeg pauses, kill switch.

### Data (COULD)
- **D1 Futures public data filter:** Binance/OKX public funding rate and open interest; avoid new longs when funding is extremely high (crowded). Filter only, no futures trading.
- **D2 Session stats:** results by Asia / Europe / US hours; flag hours that consistently lose.
- **D3 Monte Carlo risk of ruin** (see R2).
- **D4 Reproducible runs** (see R2).
- **D5 One config file:** every parameter (risk %, coins, timeframes, limits, report time, mission target) in one validated config file; no hard-coded numbers; config changes logged.

### Operations (MUST/SHOULD)
- **A1 Weekly auto report** (Sunday) — see U3.
- **A2 Backups:** automate the Supabase backup (weekly at least, daily if cheap) + restore test; owner steps for anything needing his login.
- **A3 Limit alerts at 80%:** Supabase 500 MB, Render memory 450/512 MB.
- **A4 Runbook:** `docs/RUNBOOK.md` in Hinglish — "Cloud band ho to kya karna hai", step by step.
- **A5 Changelog:** `CHANGELOG.md` with version, date (UTC+PKT), what changed; build id shown in UI footer.
- **A6 Faster scans:** keep S1/S5/S9 gains; DB indexes for the top slow queries seen in logs (`UPDATE paper_positions ... lowest_price_seen`, `SELECT strategy_id, enabled ...` run 41× per scan → batch or cache).
- **A7 Retry and timeouts** on every external call; no single API can stop a scan.

### Security (MUST)
- **SEC-A** Final secrets scan (repo + git history); report findings without printing values.
- **SEC-B** RLS: prepare the SQL to enable RLS on all public tables + a test showing the app still works (the app connects as the database owner). Apply only when owner says "RLS laga do".
- **SEC-C** Settings page (U4) security as specified.
- **SEC-D** Login page secrecy (Section 5).
- **SEC-E** Rotation guide `docs/SECRETS_ROTATION.md` updated for Supabase, Telegram, dashboard password — owner does the actual rotation.
- Optional, only if owner asks: security review of third-party GitHub "trading skills" before any use.

---

## SECTION 10 — PROJECT REVIEW CHECKLIST (from the owner's review)

Create `docs/PROJECT_REVIEW.md` with these 30 points and a status for each (FIXED / IN PROGRESS / OWNER / LATER):

**10 mistakes:** (1) weak secrets / repo exposure; (2) login page showed trading; (3) no DB backup, Cloud history lost in the database move; (4) RLS off on public tables; (5) confidence model AUC 0.463 still shown; (6) many strategies failed, mostly 1m/15m; (7) heavy scan on a tiny free server; (8) two tools and branches (Codex + Claude) mixed code; (9) moving on while tests failed; (10) plan too big for the time.

**10 suggestions:** BTC 200d filter; daily trend ensemble; volatility sizing; trailing/time exits; WebSocket + cache; daily backup; health dashboard; decay alert; coin filter; hide confidence model.

**10 advice:** one deploy branch; tests before merge; heavy work on laptop; prove 1d/4h first; register before test; do not touch the forward test until 5 Jan 2027; monitor free-plan limits; runbook; cut scope by priority; version notes/changelog.

---

## SECTION 11 — GATES AND SCHEDULE

| Gate | Contains | Pass condition |
|---|---|---|
| H4 | Section 0 complete | All V3 leftovers DONE/BLOCKED, suite green, deployed, `/health` OK 15 min |
| H5 | T1, U1–U4, O1, U3, SEC items | Suite green, phone + desktop screenshots, Settings tests, auto-resume proven by a restart |
| H6 | U5 brain login, M1 Mission, R1 results, X1–X6 | Suite green, result files with honest labels, Mission rules enforced in tests |
| H7 | U6 Chart, M2 concepts (shadow), D1–D5, A1 | Suite green, chart works on phone, concepts in shadow mode only |

**Schedule (usage-limit aware; times PKT):**
- **9 Nov:** Section 0 → Gate H4. Start T1 + U4 in parallel.
- **10 Nov:** U1, U2, U3, O1, SEC → Gate H5. Start R1 backtests in background.
- **11 Nov:** U5 brain login, M1 Mission, X1–X6; analyse R1 → Gate H6.
- **12 Nov:** U6 Chart, M2 concepts (shadow), D1–D5, A1 → Gate H7.
- **13 Nov (last day):** No new features. Final suite, final deploy, HANDOVER complete, final report. Stop by mid-day PKT.
If behind schedule: drop COULD items first, then SHOULD. Never drop Section 0, HANDOVER or security.

---

## SECTION 12 — HANDOVER (so work continues after the subscription) — MUST

Create `docs/HANDOVER/` with:
1. `README.md` — what SINDHU is, how it runs, where things are, in simple Hinglish + English.
2. `PROMPT_1_RESUME.md` — resume any unfinished item from `MASTER_PLAN_V4_STATE.md`.
3. `PROMPT_2_FIX_CLOUD_DOWN.md` — Cloud is down: diagnose with logs/health, fix safely.
4. `PROMPT_3_ADD_STRATEGY.md` — add and test a new strategy with the full protocol (Section 8).
5. `PROMPT_4_WEEKLY_REVIEW.md` — weekly review: results, decay, mistakes, owner report.
6. `PROMPT_5_SAFE_UPGRADE.md` — dependency/security update with tests and rollback.
Each prompt works with any coding assistant (Codex or other), includes the hard rules of Section 1, and never contains secrets. Also list every LATER item with a ready plan.

---

## SECTION 13 — EVIDENCE STANDARD

- Every DONE item lists: commit, test names, and how it was checked (replay, screenshot, log line).
- UI items: screenshots at 390 px and 1440 px, light and dark, with real data where possible.
- Cloud items: Render deploy id, `/health` output (no secrets), 15 minutes of clean logs.
- Strategy items: result file with the R3 label, benchmarks, lockbox note, register id.
- Anything not checked: `NOT VERIFIED`, and why.

---

## SECTION 14 — OWNER TASKS (Hinglish; Claude Code writes these into `docs/OWNER_TODO.md`)

1. Telegram mein `OWNER_CHAT_ID` set karna (Render env — sirf owner). Isse roz ki report aur alerts aayenge.
2. Supabase database password badalna, phir Render mein naya `DATABASE_URL` save karna (ek waqt mein ek cheez).
3. Telegram bot token badalna agar kabhi screen par dikha ho.
4. RLS ka faisla: likho "RLS laga do" to lagega, warna nahi.
5. C3 test ke liye ek alag test Postgres ka URL (live Supabase nahi).
6. Laptop par `install_tasks.cmd` chalana; laptop charger par, sleep band jab soak monitor chal raha ho.
7. Purani Render services suspend karna (sirf nayi "Sindhu" chalni chahiye).
8. Deploy ke baad weekly backup ek baar chalana (steps OWNER_TODO mein).
9. 74 strategies retire karne ka faisla — abhi "Not yet".
10. Baad mein: GitHub Student Pack (support ticket), custom domain.

---

## SECTION 15 — PROGRESS LINE AND FINAL REPORT

Keep this line updated at all times:
```
[PROGRESS xx% | items n/N done | now: ... | status: OK/WARN/BLOCKED | elapsed hh:mm | time: HH:MM UTC (HH:MM PKT) | parallel: ... | blockers: ...]
```
Percent = DONE + ½ PARTIAL over all items (audited, never rounded up).

**Final report** `docs/MASTER_PLAN_V4_FINAL_REPORT.md` and a short Hinglish summary in chat:
1. Kya poora hua (with proof). 2. Kya aadha hai aur kyun. 3. Kya skip hua (and moved to HANDOVER).
4. Strategy results with honest labels (say plainly if no edge). 5. Mission page numbers so far.
6. Cloud health (memory, DB size, errors). 7. Owner tasks list. 8. What to do after 13 Nov.

---

## APPENDIX A — ITEM INDEX (every point, one line each)

| ID | Item | Tier |
|---|---|---|
| V3-* | Finish all Plan V3 leftovers (Section 0) | MUST |
| T1 | UTC + PKT everywhere | MUST |
| U1 | "Aaj ka haal" simple home | MUST |
| U2 | Clean navigation, Advanced menu | MUST |
| U3 | Hinglish daily report (SINDHU + Telegram) | MUST |
| U4 | Settings page: change username/password | MUST |
| O1 | 24/7, auto-resume, health, alerts, works without Claude | MUST |
| O2 | `docs/HANDOVER/` with 5 prompts | MUST |
| SEC-A–E | Secrets scan, RLS plan, settings security, login secrecy, rotation guide | MUST |
| U5 | Blue Ultron-style brain login | SHOULD |
| M1 | Mission $3/day page with honest progress % | SHOULD |
| R1–R4 | 5 strategies, backtest protocol, labels, pro practices | SHOULD |
| R5 | Vol sizing, fewer trades, hide confidence model | SHOULD |
| X1–X6 | Exits, cooldown, news blackout, coin filter, decay, weekend sizing | SHOULD |
| A2–A7 | Backups, limit alerts, runbook, changelog, faster scans, retries | SHOULD |
| U6 | Live BTC Chart with strategy markers | COULD |
| M2 | Chart-concept engine (structure, S/R, liquidity sweep, order block, FVG, patterns) in shadow mode | COULD |
| D1–D5 | Futures filter, session stats, Monte Carlo, reproducibility, one config file | COULD |
| A1 | Weekly report vs BTC | COULD |
| Review | `docs/PROJECT_REVIEW.md` (30 points) | SHOULD |
| LATER | Funding carry, meta-labeling, custom domain, TOTP, skills review | LATER (plan only) |
| P1 | Portfolio README (what SINDHU is, screenshots, honest results) so the project can be shown for freelancing/jobs | COULD |

**End of document.** Start with Section 0. Keep it simple for the owner, strict for the code, and honest in every report.
