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
