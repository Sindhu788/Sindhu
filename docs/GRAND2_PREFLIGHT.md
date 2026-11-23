# GRAND2 PREFLIGHT (2026-11-18)

Read: GRAND_FINAL_REPORT, SCHOOL_FINAL_REPORT, PHASE3_REPORT (already known); deploy b5dd168 live on Render (School included, anonymous /api/school/* = 401).

## What already exists (VERIFIED by earlier reports/tests)
* Phase 1 backtest of all strategies: PASS 0 / FAIL 38 / INCONCLUSIVE 4. Results page (`pages_results.js`), What-If (`pages_whatif.js`), Wallets + Limits + Home wallet cards (`pages_wallets.js`, `pages_home.js`).
* School: concept engine, chart workbench (lightweight-charts 4.2.3 + canvas overlay), exams (14 units, all FAIL), teacher mode, report cards, mistakes, practice gates.
* Home traffic light ("Laal batti"), explain/"what is this" text exists on many pages; coverage gaps are tracked in part F-I.
* Private access (token link, access code, guest links, neutral 404) and gates F1-F8.
* NOT existing before this prompt: QA link (built in M1), mobile bottom nav, Telegram command family E, real-money meter, why-not-taken page, coin report card, change marks, AI layer.

## Environment
* Disk: D: 100 GB, 49 GB free. Local candle data `D:\sindhu_g1_run\dataroot` (1.1 GB, 1m, 2025-11..2026-11-04, read-only for me).
* Older data goes to its own folder `D:\sindhu_older_data` (never mixed with other jobs).
