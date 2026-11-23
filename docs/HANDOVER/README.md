# SINDHU handover folder - start here (V4, 8 Nov 2026)

Written 8 Nov 2026, 18:10 UTC (23:10 PKT), updated from the V3 version of this file. No secret values are in this folder or anywhere in the repo: only names and places. Times are written `HH:MM UTC (HH:MM PKT)`; PKT = UTC+5.

---

## 1. SINDHU kya hai? (Hinglish)
- SINDHU ek **paper-trading research system** hai crypto ke liye. **Asli paisa nahi, asli order nahi**, koi exchange trading key nahi.
- Yeh strategies ka backtest karta hai (fees 0.1% + slippage 0.05% ke saath), unhe sakht tareeqe se check karta hai (walk-forward, lockbox, random-entry aur buy-and-hold se muqabla, multiple-testing correction), aur Cloud par 24/7 paper trades chalata hai.
- Ek "real-like" wallet hai: **MAIN_WALLET** - $100, har trade par 1% risk, max 4 positions, roz -5% par ruk jata hai, sirf long.
- **Sach:** abhi tak koi strategy ROBUST nahi nikli (0 ROBUST). Koi edge saabit nahi hua. Pehla imaandaar faisla forward test ke baad, **5 Jan 2027 se pehle nahi**.
- Telegram par sirf owner ko messages (public signals OFF).

## 1. What SINDHU is (English)
- A crypto **paper-trading research system**. No real money, no real orders, no trading API keys.
- It backtests strategies with costs, validates them strictly (walk-forward, a sealed 120-day lockbox, random-entry and buy-and-hold benchmarks, false-discovery-rate correction) and paper-trades on a free cloud server 24/7.
- One "real-like" wallet, **MAIN_WALLET**: $100, 1% risk per trade, 15% position cap, max 4 positions, daily loss stop -5%, long-only.
- **Truth:** 0 strategies are ROBUST; no trading edge has been demonstrated. The first honest forward-test verdict is not before **5 Jan 2027**.

---

## 2. Yeh kaise chalta hai / How it runs

| Part | Kahan / Where | Notes |
|---|---|---|
| **Cloud (the live system)** | Render web service, URL `https://sindhu-cloud-1.onrender.com` (older docs call the service `Sindhu-cloud--1`, the V4 plan calls it "Sindhu"; the URL is the reliable name) | Render free plan: 512 MB memory, sleeps after 15 min idle. Code entry: `cloud_runtime/app.py` (FastAPI, uvicorn). Auto-deploys every push to branch `codex/trading-intelligence`. Live gates: H1 `259a29f` (8 Nov, 11:46 UTC (16:46 PKT)), H2 `28ba1b5` (8 Nov, 14:41 UTC (19:41 PKT)), H3 merge `115b950` (8 Nov, 20:32 UTC (9 Nov 01:32 PKT)) - check docs/MASTER_PLAN_V4_STATE.md for newer gates. |
| **Database** | Supabase Postgres (free plan, us-west-1, session pooler), about 39 tables | 500 MB limit, **no automatic backups** on free. Connection string only in Render env `DATABASE_URL`. Moved from Neon on 7 Nov 2026 (Neon data was not migrated). |
| **Keep-awake** | UptimeRobot keyword monitor on `/health` (keyword `ok`) | Owner's account. Without it the free server sleeps and scans stop. |
| **Laptop runtime** | `D:\sindhu_runtime` - double-click `start_local.cmd` (or `OPEN_SINDHU.cmd`), opens `http://127.0.0.1:8420` | Safe mode: never sends Telegram, never touches the Cloud engine, uses local SQLite (`D:\sindhu\data`). Stop: `stop_local.cmd`. Log: `D:\sindhu_runtime\server.log`. |
| **Research / backtests** | Laptop only. Python `D:\sindhu_venv_bt\Scripts\python.exe` (parquet data); app and tests `D:\sindhu_venv_stable\Scripts\python.exe` | Candle data `D:\sindhu_data` (not in git; back it up monthly). |
| **Telegram** | Bot token in Render env `TELEGRAM_BOT_TOKEN`; owner chat in `OWNER_CHAT_ID` | Laptop token must stay EMPTY. Owner alerts and the daily report need `OWNER_CHAT_ID` (owner task). |
| **Code** | GitHub repo (private since 8 Nov 2026, 2FA on). Laptop clones/worktrees: `D:\sindhu`, `D:\sindhu_clean`, `D:\sindhu_wtA` | Deploy branch: `codex/trading-intelligence` only. |

Health check: `GET https://sindhu-cloud-1.onrender.com/health` must return `{"status":"ok"}`. Details (engine running, memory, DB, build id) only after login at `/health/details`.

**Zaroori:** Cloud chalane ke liye Claude ya Codex ki zaroorat nahi. Render + Supabase + UptimeRobot khud chalte hain. AI sirf naya kaam banane ke liye hai.

---

## 3. Is folder mein kya hai / Files in this folder

| File | Kab use karein / When to use |
|---|---|
| `README.md` | yeh file - start here |
| `RULES_FOR_ANY_AI.md` | hard rules (V4 Section 1) + owner-only list. Any assistant reads this first. |
| `PROMPT_1_RESUME.md` | kaam beech mein ruk gaya - resume from `docs/MASTER_PLAN_V4_STATE.md` |
| `PROMPT_2_FIX_CLOUD_DOWN.md` | Cloud band hai / site nahi khul rahi - diagnose and fix safely (also: laptop app not starting) |
| `PROMPT_3_ADD_STRATEGY.md` | nayi strategy add aur test karni hai (full Section 8 protocol) |
| `PROMPT_4_WEEKLY_REVIEW.md` | har hafte ka review + owner report (also: explain one signal) |
| `PROMPT_5_SAFE_UPGRADE.md` | library/security update, failing test, deploy with rollback |
| `LATER_PLANS.md` | ready plans for the LATER items (funding carry, meta-labeling, custom domain, TOTP, third-party skills review) - not built |
| `MAP.md` | code map (which folder does what) |
| `CHECKLIST_WEEKLY.md` | owner ka 15-minute weekly checklist |

**Kaise use karein:** kisi bhi coding assistant (Claude Code, Codex, ya koi aur) ko repo folder mein kholo, phir ek PROMPT file ka poora code block copy-paste karo. Har prompt mein hard rules pehle se likhe hain. Prompt mein kabhi password/token mat daalo.

**How to use:** open any coding assistant in the repo folder and paste the whole code block of one PROMPT file. Every prompt already contains the hard rules. Never put a password or token into a prompt.

## 4. Read order for a fresh assistant
1. `RULES_FOR_ANY_AI.md`  2. this README  3. `docs/MASTER_PLAN_V4_STATE.md` (resume file) and `docs/MASTER_PLAN_V4.md` (the plan)  4. `docs/RUNBOOK.md` (symptom -> fix; Hinglish section "Cloud band ho to kya karna hai")  5. `docs/OWNER_TODO.md` (owner-only tasks)  6. `git status`, `git log --oneline -10`.

## 5. Where the other important documents are
| Topic | File |
|---|---|
| Plan V4 + state | `docs/MASTER_PLAN_V4.md`, `docs/MASTER_PLAN_V4_STATE.md` |
| Older plans and honest audit | `docs/MASTER_PLAN_V3_FINAL_REPORT.md`, `docs/CARRY_OVER_AUDIT.md`, `docs/HANDOVER_PACK.md` (long V3 pack) |
| Project review (30 points) | `docs/PROJECT_REVIEW.md` |
| Version history | `CHANGELOG.md` |
| Rollback | `docs/ROLLBACK.md`, `docs/RUNBOOK.md` section 7 |
| Secrets (names, rotation) | `docs/SECRETS_ROTATION.md` |
| Database RLS plan (prepared, not applied) | `docs/RLS_PLAN.md`, `sql/rls_enable_all_public_tables.sql` |
| Security | `docs/SECURITY_REVIEW.md`, `docs/SECURITY_CHECKS_V3.md` |
| Strategy results | `docs/STRATEGIES_V3_SUMMARY.md`, `docs/strategies_v3/`, `docs/TEST_REGISTER.md` |
| Forward test | `docs/FORWARD_TEST_PROTOCOL.md`, `docs/FORWARD_TEST_LOG.md` |
| Portfolio write-up | `docs/PORTFOLIO_README.md` |

## 6. Self-test of this pack
Could a stranger run, restart and diagnose the system from this folder alone? "Mostly": rules, prompts, map, weekly routine and runbook are here. It has **not** been tried by a real second assistant: NOT VERIFIED.
