# P2 finish: structural parity, Lighthouse, gitleaks, 25 Nov 2026

## 1. Parity MAIN vs DEMO (DOM tree + CSS classes + bounding boxes + pixel diff)
Tool: `scripts/demo/parity_struct.py` (33 pages incl. /legacy x 1280/360 px x dark/light = 132 views, 0 errors). Raw numbers: `struct_report.json`.
Both servers local, empty data, banner/note/demo-only classes ignored, box tolerance 3 px.

| Measure | Result |
|---|---|
| Identical DOM tree (tag+depth+classes) | **33 of 132 views** (7 of 33 pages identical in all 4 views: execution, leaderboard, prereg, settings, tools, trades, whynot; scoreboard 3/4) |
| Mean tree similarity | 0.78 |
| Elements matched / MAIN total | 16,493 / 31,311 |
| Elements with box diff > 3 px | 9,587 (every view has some) |
| Class drift at same depth+tag | 657 |
| Mean pixel changed | 4.46 % (10 views < 1 %; worst 12.9 % chartlab 360 dark) |

**Verdict: parity NOT met.** The requirement "only text/number differs" is not true yet. Largest gaps (tree similarity): chartlab 0.13 (MAIN 1170 elements vs DEMO 95), scorecard 0.34, strategies 0.46, backtests 0.51, wallets 0.52, results 0.52, system 0.58, whatif 0.59, limits 0.61, home 0.64, legacy 0.65.
Likely cause (UNVERIFIED, not yet opened page by page): MAIN renders lists from its local files/data (strategy library, wallets) while DEMO returns empty or fixed data, so the row count differs; some pages also differ in demo-only wrappers. Fixing = per-page work, left for the owner's decision (see OWNER_TODO).

## 2. Lighthouse 12 (local DEMO server, headless shell, default throttling)
- login: performance 40, accessibility 100, best-practices 96, SEO 54
- home: performance 40, accessibility 94, best-practices 96, SEO 54
Local-laptop numbers, not production; home page content behind the cookie was not separately confirmed.

## 3. gitleaks triage (50 history findings)
All 50 are under `tests/` (49 fixture strings, 1 JWT-shaped string in a redaction test): 0 real, 0 unknown. Values never printed; file + key name list was reported in chat and `gitleaks_history_names_only.json`.
Caveat: verdict by file path + comparison of hashes with `.env.master` values (no match); no per-finding manual read of values.

## 4. Render paste file
`D:\sindhu\render_demo_env_paste.txt` exists (outside git). Variable names only: DEMO_MODE, DEMO_GUEST_HASHES, DEMO_SESSION_SECRET.
ender_demo_env_paste.txt` exists (outside git). Variable names only: DEMO_MODE, DEMO_GUEST_HASHES, DEMO_SESSION_SECRET.

## 5. 4080 tests
4080 passed, 4 skipped, 0 failed on integration HEAD 9fed807 (full suite, after /legacy was added); later commit 1641796 changes docs only.
