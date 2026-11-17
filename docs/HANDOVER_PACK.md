# SINDHU handover pack (master plan V3 O4) - for any AI assistant or human taking over

Written 8 Nov 2026. Everything here comes from the repo. No secret values are in this file or anywhere in the repo; names and locations only.
Read this first, then docs/MASTER_PLAN_V3_COMPLETE.md (rules), docs/MASTER_PLAN_V3_STATE.md (what is done), docs/RUNBOOK.md (symptoms -> fixes), docs/OWNER_TODO.md (what only the owner can do).

## 1. What SINDHU is
A crypto **paper-trading** research system. No real money, no real orders, no trading API keys. It imports strategies, backtests them (fees 0.1 %/side, slippage 0.05 %), validates them (ROBUST / FRAGILE / FAILED / INSUFFICIENT_DATA, false-discovery-rate control), and paper-trades approved ones live. Telegram signals go to the owner chat; public signals are OFF by default. **No proven trading edge exists** (see docs/STRATEGIES_V3_SUMMARY.md: 0 ROBUST).

## 2. Architecture
| Part | Where | Notes |
|---|---|---|
| Cloud runtime (the live system) | `cloud_runtime/app.py` (FastAPI), started by `python -m uvicorn cloud_runtime.app:app --host 0.0.0.0 --port $PORT --no-server-header` (render.yaml) | Render free plan, 512 MB; scan + paper engine + Telegram + dashboard + self-check threads; loads no backtest/evolution code |
| Full local app | `sindhu_web/server.py`, `run.py`, `web_main.py` | owner's laptop, port 8420; SAFE_START keeps the engine off; research and backtests run here |
| Paper trading | `paper_trading/` (wallet, engine, gates, reports, guards) | MAIN_WALLET (the $100 real-like wallet) plus research books |
| Strategies | `strategies/` (library, meta.json per strategy), `sindhu_strategy/`, research strategies in `research/` | enabled set lives in the Cloud database (`paper_strategy_config`) |
| Backtests / validation | `backtest_engine/`, `data_platform/` (dataset, lockbox, test register), `research/` (walk-forward, job queue, ST runner) | datasets are outside git (`D:\sindhu_data`) |
| Data access | `data_engine/` (db backend SQLite or Postgres, clock drift, DB size guard) | `DATABASE_URL` set = Postgres (Supabase), else SQLite |
| Dashboard | `sindhu_web/` (API in `sindhu_web/api/`, v2 pages in `sindhu_web/static/`) | login-gated; only sign-in files are public |
| Tools | `tools/` (backup_cloud, restore_test, explain_decision, equivalence/parity tools), `scripts/` | |
| Docs | `docs/` | |
Data flow: exchange public candles (live source OKX on Cloud; Binance data for research) -> closed-candle guard -> tiered strategy evaluation -> entry gates -> wallet rules -> paper trade -> reports/alerts.
Cloud database: Supabase (free, session pooler, 39 tables, 500 MB). It moved from Neon on 7 Nov 2026; Neon data was not migrated.

## 3. How to run
- Python: `D:\sindhu_venv_stable\Scripts\python.exe` (no pyarrow). Research with parquet data: `D:\sindhu_venv_bt\Scripts\python.exe`.
- Local app: `D:\sindhu_runtime\start_supervised.cmd` or `OPEN_SINDHU.cmd`; URL http://127.0.0.1:8420. Troubleshooting: RUNBOOK sections 10, 11.
- Cloud: pushes to branch `codex/trading-intelligence` auto-deploy on Render (service Sindhu-cloud--1). Health: `GET /health` -> `{"status":"ok"}`; details after login at `/health/details`.
- Engine ON/OFF: System page engine card (Start/Stop, confirm dialog) or `/legacy#paper_trading`. The saved state is restored after restarts; "Staying OFF" in the log means it was off when stopped.
- Deploy discipline: full tests green first; deploy from a clean worktree; check /health, log lines (`Restoring to ON`, `engine started`, scan finished), memory below 450 MB; rollback in docs/ROLLBACK.md.

## 4. Tests
- Run all: `D:\sindhu_venv_stable\Scripts\python.exe -m pytest -q -p no:cacheprovider` (pytest.ini: `tests/`, `test_*.py`; ~406 test files; the last recorded full runs were 2,757 and 2,881 passed in docs/MASTER_PLAN_V3_STATE.md; one timing test `test_health_light` can fail under load and passes alone).
- CI: `.github/workflows/tests.yml` runs the suite on every push (it does not block the Render deploy unless the owner enables it).
- Key files: test_login_v3.py (public surface), test_security_hardening.py, test_entry_gates_v3.py, test_tiered_scan_equivalence.py, test_closed_candle_guard.py, test_backup_v3.py, test_limit_guardian.py, test_public_signals_default_off.py.
- Register of all statistical tests (multiple-testing count): docs/TEST_REGISTER.md / .json.

## 5. Rules (do not break; full text in docs/MASTER_PLAN_V3_PART1.md section 2)
1. Paper trading only; never add a path that places a real order.
2. Never loosen a safety gate (validation classes, FDR threshold, freshness 15 min / 0.5 % / 60 s, daily loss -5 %, position cap 15 %, minimum notional $5, max 4 open positions, fees/slippage minimums, kill switch). Stricter is allowed with a log line.
3. Never print, log, commit or write a secret.
4. Never change Render env vars or database security settings (RLS, roles, Data API) yourself; write owner steps in docs/OWNER_TODO.md (Hinglish).
5. Nothing activates from research automatically: ROBUST plus one owner click.
6. Public signals stay OFF; anything sent carries the disclaimer.
7. Login/recovery must never lock the owner out (env owner login plus saved account plus `tools/reset_dashboard_user.py`).
8. The sign-in page and everything signed-out must not reveal what the project does.
9. Honesty: label unverified claims NOT VERIFIED; report negative results plainly; never mark DONE when it is not.

## 6. The state file and resume protocol
`docs/MASTER_PLAN_V3_STATE.md` is the resume file: a table of steps with status (DONE / PARTIAL / TODO), commit and evidence. Read it, `git log --oneline -30` and `git status` before working; never redo DONE steps; update the row when you finish a step. Older plans: MASTER_PLAN.md, MASTER_PLAN_V2.md with their STATE/FINAL_REPORT files. Decisions: docs/DECISIONS.md, docs/OWNER_DECISIONS.md.

## 7. Where secrets live (names only, no values)
| Secret | Lives in |
|---|---|
| Database connection string | Render env `DATABASE_URL` (Supabase pooler); never in the repo |
| Owner dashboard password | Render env `DASHBOARD_PASSWORD` (user `owner`) and/or the saved account in the database (`auth_*` tables, hashed) |
| Telegram bot token, channel id, owner chat id | Render env `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ID`, `OWNER_CHAT_ID`; the laptop token must stay EMPTY |
| Groq key (AI helper; trading never calls it) | Render env `GROQ_API_KEY`; laptop `data/config/ai_settings.json` (git-ignored) |
| Sync secret and API token | Cloud database table `cloud_settings`; laptop `data/config/*.json` (git-ignored) |
| Monitor login | env `SINDHU_MONITOR_USER` / `SINDHU_MONITOR_PASSWORD` |
`data/` is git-ignored. Rotation guide: docs/SECRETS_ROTATION.md (read the corrections in docs/OWNER_TODO.md, 8 Nov V3 security). Security evidence: docs/SECURITY_CHECKS_V3.md, docs/SECURITY_REVIEW.md.

## 8. Current state (8 Nov 2026) - verify before relying on it
- Gate H1 done: 259a29f deployed; Cloud on Supabase, engine restored ON, scans about 24 s, RSS 216-245 MB (docs/MASTER_PLAN_V3_STATE.md header).
- Ten new strategies ST1-ST10 were run: 0 ROBUST (docs/STRATEGIES_V3_SUMMARY.md).
- Open owner items: docs/OWNER_TODO.md (repo private, Data API / RLS decision, secret rotation, weekly backup, Supabase usage check).
- Open technical items: see TODO/PARTIAL rows in the state file (e.g. S3 resample cache, D3/D4, X15/X17 alert priority and config log, UI1 remainder, Z1/Z2).
- Weekly routine: RUNBOOK section 10 and the V3 sections appended at its end.

## 9. First hour checklist for a new assistant
1. Read the files named at the top. 2. `git status`, `git log --oneline -10`. 3. Run the four security tests and the gate tests. 4. `GET /health`. 5. Read OWNER_TODO for pending owner steps. 6. Pick a TODO row; write evidence into the state file when done.

## Grand + School (Nov 2026)
Grand phases 1-3 are deployed (90f2672). School is on branch school/main; see docs/SCHOOL_FINAL_REPORT.md. All paper trading; every new flag is OFF; guests get 403.

## Grand 9-10-11 (Nov 2026)
Deployed as 1dc426d on codex/trading-intelligence: phone overhaul, owner-made read-only QA link, strategy audit, Telegram /wallets /aaj, real-money meter, why-not-taken, trade replay, coin cards, AI chart opinion (needs an env key), edge research. See docs/GRAND2_FINAL_REPORT.md. MAIN stays in cash; nothing auto-promoted.
