# Portfolio story (master plan A26 / P25): honest, no profit claims

## README "About" section (also in README.md)
SINDHU is a crypto **paper-trading research system**: no real money, no real orders. It imports trading strategies, backtests them
on 24.6 million Binance 1-minute candles with costs, a sealed holdout and multiple-testing checks, and paper-trades them live on a free
cloud instance with strict safety gates (statistical gate, confluence, freshness, drawdown breaker, kill switch). A single $100
"real-like" paper wallet applies the rules of a real small account: 1 % risk per trade, $5 minimum order, fees and slippage, a daily
loss limit. So far **no strategy has shown a robust edge** (0 ROBUST, 1 FRAGILE, 36 FAILED, 5 INSUFFICIENT_DATA; two new trend
strategies FRAGILE). Finding that out honestly is the point of the project.

## 5 CV bullet points
- Built a Python/FastAPI paper-trading platform (local SQLite + cloud Postgres on a 512 MB free instance) with a resumable research
  pipeline over 24.6 M market-data rows and SHA-256-verified, read-only data files.
- Designed a backtest protocol with pre-registration, a sealed holdout, walk-forward windows, a random-entry null model and
  Benjamini–Hochberg control over 44 tests. Found and fixed a trade-counting bug (legs vs positions) that had inflated sample sizes.
- Diagnosed production problems from logs and per-stage timing: exchange geo-blocks (HTTP 451/403), a 20-day re-download loop,
  database connection storms, and memory at 517–536 MB on a 512 MB plan. Fixed them with incremental fetching, deadlines, rate
  limiting and a connection breaker (memory 386–406 MB on the first measured scan afterwards).
- Implemented safety-first automation: public signals off by default, owner-only bot commands, config validation that refuses
  only new entries, a kill switch with an in-page confirmation, and 2,596 automated tests with deterministic replacements for flaky ones.
- Reported negative results openly: 0 robust strategies so far, and new strategies labelled FRAGILE rather than tuned until they looked good.

## Short LinkedIn post
> I spent the last weeks building SINDHU, a crypto **paper-trading** research system: no real money.
> The surprising part was not the code but the honesty: on 10 months of 1-minute data for 47 coins, with fees and a sealed holdout,
> **none** of 42 imported strategies held up. Two new trend-following strategies did better than buy-and-hold on risk, but not well
> enough to rule out luck across 44 tests.
> I also learned more about production than about trading: exchange geo-blocks, a 512 MB server at 530 MB, and database connection
> storms, all visible only through careful logging.
> Next: a 2-month forward test before anyone trusts any number. #python #backtesting #datascience

---
# Portfolio story V3 (master plan V3 T1, 8 Nov 2026) - honest version

Every number below is copied from a repo document (source in brackets). Nothing is invented. Where there is no measured number the item is described, not quantified.

## One paragraph
SINDHU is a crypto paper-trading research platform I built end to end: data pipeline, backtest and validation framework, a live paper-trading engine on a free cloud instance, a login-gated dashboard and Telegram alerts. It trades no real money. Its main result is a negative one, reported openly: **no strategy has shown a proven trading edge.** At plan time 0 strategies were ROBUST under the project's own validator, and the ten strategies added in V3 again produced 0 ROBUST [docs/MASTER_PLAN_V3_COMPLETE.md, docs/STRATEGIES_V3_SUMMARY.md]. The value of the project is the engineering and the honest method, not a profitable system.

## What I built (and how it is evidenced)
| Area | What | Measured / evidence |
|---|---|---|
| Research data | read-only, hash-verified candle datasets | 24.6 M 1-minute candles; 748 Parquet files re-hashed, 0 mismatches [earlier section above, docs/SECURITY_REVIEW.md Day 7] |
| Validation | pre-registration, sealed lockbox, walk-forward, random-entry null model, Benjamini-Hochberg control, test register | 47 earlier tests registered; 7 raw-significant, 2 after correction [docs/MASTER_PLAN_V3_STATE.md step 24]; lockbox 2026-07-08 to 2026-11-05 [docs/LOCKBOX.md] |
| Honest results | strategy classes | plan time: 0 ROBUST, 1 FRAGILE, 36 FAILED, 5 INSUFFICIENT_DATA [docs/MASTER_PLAN_V3_COMPLETE.md]. V3 ten: 0 ROBUST; ST03/04/07/10 FAILED, ST08 FRAGILE (not an edge), ST01/02/05/06/09 INSUFFICIENT_DATA [docs/MASTER_PLAN_V3_STATE.md] |
| Performance | tiered scan with a candle-close memo; shorter fast-role lookback | 83 % of evaluations reused, identical candidates in 160 replayed scans; rows per fast series -65 %; first cold scan 85 s to 24 s; RSS 216-245 MB on a 512 MB plan [state file: steps 6, 7, H1 note] |
| Reliability gates | data-quality monitor, feed-down pause, clock-drift check, limit guardian, closed-candle guard | each has unit tests; 345-check live-vs-backtest replay for the closed-candle guard [state file: steps 8, 15-17, 50] |
| Operations | backups on a free database without automatic backups, restore test, runbook, handover pack | documented restore drills matched row counts [docs/RUNBOOK.md section 9, state file step 49] |
| Security | login with CSRF, throttling, session rotation, neutral public surface, secret scan of repo and history | 35 security/public-surface tests passed in the 8 Nov check; no secret found [docs/SECURITY_CHECKS_V3.md] |
| Testing | large automated suite | 2,881 passed on the deploy commit; one timing test failed under load and passes alone [state file header] |
| Migration under pressure | moved the Cloud database from Neon to Supabase after a quota outage | 7 Nov 2026 [docs/MASTER_PLAN_V3_PART1.md section 4] |

## CV bullets (V3)
- Built a Python/FastAPI paper-trading research platform (cloud Postgres on Render free tier, local SQLite) with a pre-registered, multiple-testing-corrected validation pipeline; reported **0 robust strategies** instead of tuning until something looked good.
- Cut the first cold live scan from 85 s to 24 s and held memory at 216-245 MB on a 512 MB instance by memoising closed-candle evaluations (83 % reused, identical output checked by replay tests).
- Added stricter-only safety layers (data-quality and feed-down gates, clock-drift check, portfolio heat and cluster caps, a limit guardian), each with tests; never loosened a gate to improve results.
- Recovered from a cloud-database quota outage by migrating to Supabase, and wrote backup, restore, rollback and handover documentation so someone else can run the system.
- Hardened a login-gated dashboard (CSRF, throttling, no project words on the public surface), checked by automated tests, and scanned the repository and its history for leaked secrets (none found).

## What not to claim
- No profitable strategy, no edge, no live-money results. Paper results do not predict real results.
- Do not quote backtest profit factors as performance: the best-looking V3 result (ST08) was FRAGILE with profit factor 0.52 and passed the random-entry comparison only because random entries were even worse after costs [docs/MASTER_PLAN_V3_STATE.md].
- The forward test that could show an edge started 6 Nov 2026 and has no verdict yet [docs/MASTER_PLAN_V3_COMPLETE.md section 1.1].
- Not verified in this check: the live Cloud security surface, Supabase Data API exposure, repository visibility [docs/SECURITY_CHECKS_V3.md].
