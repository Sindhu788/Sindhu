# Prompt 4 final report (17 Nov 2026)
Branch: work on `prompt4/main` (a8251c9); deployed by merge c27ab9b into `codex/trading-intelligence` (the branch Render deploys). Render deploy dep-dbu0v9oae00c73a47ggg live 08:27 UTC.

| Part | Result | Evidence |
|---|---|---|
| 0 preflight | DONE | docs/PROMPT4_PREFLIGHT.md, docs/p4_data_audit.json: 49 coins, 1m, 2025-11-01..2026-11-04 UTC, 0 gaps, 0 duplicates, 3 one-minute spikes noted |
| A old look | DONE (live) | files restored from 05de116; screenshots docs/design/prompt4; full suite 3,374 passed / 4 skipped / 0 failed on 13e68bd |
| B decay SQL | CODE DONE, test passes; live log check below | tests/test_p4_alert_sql.py |
| C framework | DONE | research/p4/framework.py, docs/BACKTEST_RULES.md, 9 tests |
| D strategies | DONE | docs/BACKTEST_RESULTS_PROMPT4.md: ST-PB4H FAIL (390 lockbox trades, PF 0.91), ST-BR4H FAIL (271 trades, PF 1.05) |
| E Results page | DONE (live) | Advanced > Results; 10 tests; screenshots results_*.jpg |

NOT VERIFIED: signed-in Results page on Render (needs the owner login); the hourly decay-sweep line after deploy (see state file for the latest check); phone-width Home and login screenshots were taken at desktop/pane size only for Home; the brain panel in dev shows "Peeli batti: could not be computed (TypeError)" on an empty local DB (idle_state with no wallet data) - not investigated, Render shows the real state to the owner.

## Render verification (17 Nov, after deploy c27ab9b live 08:27 UTC)
- Public surface: `/` `/guest` `/guest.js` 404; `/api/v4/brain`, `/api/v4/results`, `/api/wallet` 401; `/health` 200; `/login` 200 with noindex / no-referrer / DENY headers and no "trad" word in the page (env vars still unset, fail-safe open as before).
- Scans after the restart: 08:32:46 complete 10 coins 0 errors (309 s cold start), 08:34:36 complete 10 coins 0 errors (49 s). Log search for error/Traceback/SyntaxError since deploy: only the "0 errors" scan lines.
- Wallet unchanged: MAIN_WALLET cash 84.40019113 before and after. `[p1-regime]` line seen: BTC 64,879 vs 200-day 72,921 BELOW (no new long).
- NOT VERIFIED: the hourly "Win-rate decay sweep" line had not run yet since the deploy (it is hourly). To check: Render logs, search "decay"; the SyntaxError must be absent. Unit test proves the SQL no longer puts a value after IS.
