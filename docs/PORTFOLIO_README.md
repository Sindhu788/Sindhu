# SINDHU - crypto paper-trading research platform (portfolio summary)

Written 8 Nov 2026, 20:45 UTC (9 Nov 01:45 PKT). Every number comes from a repo document (source in brackets). **No profit claim is made: no strategy has demonstrated an edge.**

## What it is
SINDHU is a research system I built end to end to answer one question honestly: *does any crypto trading strategy survive costs and proper statistics?* It trades **no real money** - no real orders, no exchange trading keys. It has:
- a data pipeline of hash-verified Binance candles (24.6 M 1-minute candles, 748 files re-hashed, 0 mismatches) [docs/PORTFOLIO_STORY.md];
- a backtest and validation framework: pre-registration, walk-forward, a sealed 120-day lockbox opened once per strategy, random-entry and buy-and-hold benchmarks, Benjamini-Hochberg false-discovery-rate control over a project-wide test register;
- a live paper-trading engine on a free cloud server with a "real-like" $100 wallet (1% risk per trade, 15% position cap, max 4 positions, 0.1% fee + 0.05% slippage per side, -5% daily loss stop, long-only) and stricter-only safety gates;
- a login-gated dashboard and private Telegram alerts (public signals off by default).

## Architecture
```
Binance/OKX public candles --> closed-candle guard --> tiered strategy evaluation --> entry gates (data quality, feed guard,
                                                                                       heat/cluster caps, drawdown throttle, kill switch)
                                                                                  --> paper wallet --> reports / Telegram (owner only)
Laptop (research)                         Cloud (live, Render free 512 MB)                Database
- backtests, walk-forward, lockbox        - FastAPI app (cloud_runtime/app.py)            - Supabase Postgres (free, 500 MB)
- ST1-ST10 strategy runs                  - scan + paper engine every 60 s                - local SQLite on the laptop
- backups, restore tests                  - dashboard, /health, Telegram                  - weekly owner-run backup (no auto backup on free)
```
Stack: Python, FastAPI/uvicorn, pandas/numpy, Postgres/SQLite, vanilla JS dashboard, pytest (about 3,000 tests; last full run 3,008 passed on `9ed6da8`) [docs/MASTER_PLAN_V4.md Section 2]. Deploy: push to one branch, Render auto-deploys; gates require the full suite green (CHANGELOG.md).

## Results (honest)
| Item | Result | Source |
|---|---|---|
| Strategies classified ROBUST | **0** | docs/STRATEGIES_V3_SUMMARY.md |
| Ten pre-registered V3 strategies (ST1-ST10) | 0 ROBUST; 4 FAILED, 1 FRAGILE (profit factor 0.52, loses after costs), 5 INSUFFICIENT_DATA | docs/MASTER_PLAN_V3_FINAL_REPORT.md |
| Earlier tests in the register | 47 tests: 7 looked good before multiple-testing correction, 2 after | docs/MASTER_PLAN_V4.md Section 2 |
| Confidence model | AUC 0.463 out of sample (worse than random) | docs/MASTER_PLAN_V4.md Section 2 |
| Capacity | every strategy with trades has negative expectancy after costs | docs/MASTER_PLAN_V3_FINAL_REPORT.md |
| Forward test | started 6 Nov 2026; first verdict not before 5 Jan 2027 | docs/FORWARD_TEST_PROTOCOL.md |
**Conclusion: no edge demonstrated.** The value of the project is the engineering and the honest method.

## Engineering highlights
- Cut the warm live scan to about 24 s and held memory at 216-245 MB on a 512 MB instance (candle-close memo, 83% of evaluations reused, identical output in replay tests) [docs/PORTFOLIO_STORY.md].
- Recovered from a cloud-database quota outage (Neon, 6 Nov 2026) by moving to Supabase in a day, then added a limit guardian so a limit is never hit silently again.
- Stricter-only risk layer and a test that pins every gate value (24/24) [`f5e4f5a`].
- Private public surface: the login page shows no project words, `/health` says only `ok` when signed out [tests/test_login_v3.py].
- Ops docs any assistant or human can follow: runbook (incl. Hinglish "Cloud band ho to kya karna hai"), rollback, handover prompts, secrets rotation, RLS plan [docs/HANDOVER/].

## Screenshots (in the repo)
| Screen | Desktop | Phone |
|---|---|---|
| Home | [light](ui/v3d/home_desktop_light.png), [dark](ui/v3d/home_desktop_dark.png) | [light](ui/v3d/home_phone_light.png), [dark](ui/v3d/home_phone_dark.png) |
| Edge report (honest labels, NOT VERIFIED badges) | [light](ui/v3d/edge_desktop_light.png), [dark](ui/v3d/edge_desktop_dark.png) | [light](ui/v3d/edge_phone_light.png), [dark](ui/v3d/edge_phone_dark.png) |
| System (safety tiles) | [light](ui/v3d/system_desktop_light.png), [dark](ui/v3d/system_desktop_dark.png) | [light](ui/v3d/system_phone_light.png), [dark](ui/v3d/system_phone_dark.png) |
| Login V3 | [sign-in](ui/v3/login_desktop.png), [intro](ui/v3/intro1_desktop.png) | [sign-in](ui/v3/login_phone.png) |
More: docs/ui/README.md. Note: the V3 screens were captured mostly in an empty or near-empty data state (V3-UI is PARTIAL); V4 screens (new login, Settings) are not linked until they are committed.

## What not to claim
Do not say the system is profitable, "AI that beats the market", or production trading. Say: "a paper-trading research platform that found, and reported, no robust edge".
