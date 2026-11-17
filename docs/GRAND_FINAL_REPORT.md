# GRAND 5-6-7 FINAL REPORT (2026-11-17)

Paper trading only. Deploy branch `codex/trading-intelligence` @90f2672 (never main). Render deploy `dep-dbua4h15efls73c9at80`.

## Verdict table (Phase 1, frozen configs, lockbox opened once each, fees 0.1 %/side + 0.05 % slippage)
PASS 0 | FAIL 38 | INCONCLUSIVE 4 (PARTIAL: 25-49 of 49 coins per strategy, time cap). Best: ST23 Ichimoku 1d, PF 1.17 (FAIL, needs 1.2). Details: `docs/PHASE1_REPORT.md`, `docs/BACKTEST_ALL_RESULTS.md`. VERIFIED.

## Is any strategy good enough for a LAB wallet?
No strategy passed the lockbox. A LAB wallet is an experiment and may run FAILED strategies, but nothing here earns trust. Do not move real money anywhere on this evidence.

## What-if findings (Phase 2)
Exit rules tested on the 1,090 trades of ST-PB4H and ST-BR4H. Lockbox verdict NOT_BETTER: no rule beat the baseline. Stop-to-entry saved 53 and cut 40 of 251 stopped trades in design. `docs/PHASE2_REPORT.md`. VERIFIED.

## Wallets and limits (Phase 3)
See `docs/PHASE3_REPORT.md`. Live logged-in click-through of Results / What-If / Wallets / Limits / Home cards: NOT VERIFIED.

## Live facts (VERIFIED)
Render deploy live; no ERROR lines after the deploy (only known warnings: public-signal block notice, entry-token notice, restarts from my deploys); MAIN open 0 / closed 66 / journal 1147 unchanged by the deploy; anonymous `/api/v5/wallets` = 401.

## Open risks
1. Same-year data for design and lockbox; a fresh-data lockbox is needed before any trust.
2. Deploy branch is `codex/trading-intelligence`, not main; a PR to main is the owner's decision.
3. MAIN wallet is mostly in cash.
4. The new pages have not been clicked while logged in (needs the owner's login).
