# Prompt 3 final report (written 2026-11-17 00:45 UTC / 05:45 PKT)

**Prompt 3: 12/13 steps DONE, 1 PARTIAL (Part C per-page redesign), 0 BLOCKED.** Deployed and verified on Render. Paper trading only.
Branch `prompt3/brain` (worktree `D:\sindhu_p3`), final code commit 04d5c47, deploy merge e4ab02a.

## Steps
| Step | Status | Commit | Evidence |
|---|---|---|---|
| Base: Prompt 2 + Prompt 1 merged in my own worktree | DONE | 05de116, 3f8c476 | merges only; other worktrees untouched until the take-over |
| A1 pre-registration before any backtest + 8 FDR register rows | DONE | d8434ae | docs/STRATEGY_PREREG_ST_PB4H_ST_BR4H.md |
| A2 ST-PB4H rules | DONE | 9516527 | tests/test_p3_rules.py |
| A3 ST-BR4H rules | DONE | 9516527 | tests/test_p3_rules.py (11 tests) |
| A4 validation run | DONE | ac105e2 | docs/strategies_v4/P3_ST4H_RESULT.md |
| A5 shadow mode | DONE | ac105e2, f15f59d | paper_trading/shadow_st4h.py, 5 tests; live rows NOT seen yet |
| B login (replaced by the owner's update: refined core sphere) | DONE | 12b33b3, ce57194 | docs/design/login_*.png; brain version (core_brain.js) removed |
| C tokens, Home, Guest links panel | DONE | b7e020c | real-browser check; list-refresh bug fixed |
| C shared layer on all 12 pages | DONE | 50c7f95 | at 390 px: no sideways scroll, helper line, 0 tap targets under 44 px, tables become cards |
| C per-page redesign of hierarchy (Wallet, Strategies, Chart, rest) | PARTIAL | - | backlog item 2 |
| E Home panel: sphere, status sentence, market light, feed, vitals, cards, endpoint | DONE | b7e020c, 50c7f95 | tests/test_p3_brain_api.py (7 tests, guest 403) |
| D quality pass, backlog, full suite | DONE | 04d5c47 | 3,353 passed, 4 skipped, 0 failed |
| Deploy + Render verification | DONE | e4ab02a | below |

## Backtest table (honest verdict)
Window: 4h candles 2025-12-21 .. 2026-07-07 (all that is stored), 10 allowlist coins, costs 0.30 % round trip, net RR 2.0. Lockbox not opened.

| Strategy | Grid points | Trades | Win % | PF | Avg R | Max DD | vs buy-and-hold / random | Class | Win >= 45 % |
|---|---|---|---|---|---|---|---|---|---|
| ST-PB4H | 4 | 0 | - | - | - | - | not measurable | TOO EARLY | not demonstrated |
| ST-BR4H | 4 | 0 | - | - | - | - | not measurable | TOO EARLY | not demonstrated |

BTC's daily close was below its 200-day average on all 199 days of the window, so the pre-registered regime rule blocked every long. Rules were not changed after seeing this. The owner's goal (45 % wins at net 1:2) is **not shown**; the two rules are unproven, neither good nor bad. Both run in SHADOW only.

## Tests
- New: test_p3_rules.py 11, test_p3_shadow_st4h.py 5, test_p3_brain_api.py 7; one more in test_p2_private_access.py (20 there now).
- Full suite on 04d5c47 (3 shards): 1,048 + 1,134 + 1,171 = **3,353 passed, 4 skipped, 0 failed**.
- Earlier full runs on this branch: ce57194 3,349 passed / 2 failed (config file keys, chart test: fixed in Prompt 2's 0638ce6), 3f8c476 3,351 passed, f15f59d 3,352 passed.

## Deploy and Render verification (2026-11-17 UTC)
- Render deploy `dep-dbtpv2h42hec73dlvnlg` (e4ab02a, tree identical to 04d5c47) live 00:29:36. An earlier Prompt 3 deploy (bad1f48, 00:14) was replaced by this one after the /guest fix.
- Engine auto-resumed: `[2026-11-17 00:29:27] [paper-trading] engine started`. No `Traceback` line.
- Scans: `00:34:15 scan finished: complete, 10 coins, 0 errors, 288s` (cold), `00:35:34 ... 0 errors, 19s`, `00:36:51 ... 0 errors, 17s`, `00:38:09 ... 0 errors, 18s`, `00:39:27 ... 0 errors, 18s`.
- Memory (Render metric): 189-232 MB between 00:30 and 00:40. Below 450 MB.
- Live checks (curl): `/health` 200 `{"status":"ok"}`; `/`, `/guest`, `/guest.js` 404 `Not found`; `/api/v4/brain` and `/api/wallet` 401 without a login; `/login` serves the new page (contains `SECURE ACCESS` and `SYSTEM ONLINE`).
- Found on the live site and fixed (04d5c47): `/guest` without any session redirected to `/login`, which hinted that the path exists. It is now the same neutral 404.

## Login (Part B) checks
- Real browser, local dev server: no console errors; wrong password -> only the form shows "Incorrect username or password." (no full-screen effect); correct password -> the leave flash was seen and the app opened. Measured flash-to-leave 852 ms with a 480 ms timer while two test suites were loading the laptop; the timer is now 360 ms. **The 600 ms limit is NOT VERIFIED on an idle machine.**
- No WebGL (context forced to fail): quality `2d`, one static frame drawn (19,683 lit pixels), not animating. Reduced motion: quality `still`, not animating. The saved login screenshots are the reduced-motion static frame.
- Extra JS: core_sphere.js is about 15 KB raw (limit 250 KB). No third-party requests.

## Screenshots (docs/design/)
login_desktop.png (1440), login_mobile.png (390), login_panel_desktop.png, login_panel_mobile.png, home_mobile_sphere.jpg (390, captured while the pane was hidden, so mid-transition and before the amber tint), home_panel_amber_crop.png (Home panel in the amber "idle" state), settings_{desktop,mobile}_{before,after}.png (headless, not inspected).

## NOT VERIFIED
- Frame rate (60 fps desktop / 30 fps phone) and device tilt for the sphere.
- The live signed-in pages on Render (Home panel, Settings, the others): they need the owner login. Checked on the local dev server only.
- Shadow module on Render: no `SHADOW_ST4H` journal row yet (it writes only when a 4h signal appears); its exchange reads were not observed.
- Sphere pulse on a completed scan, and the blue and red states of the Home panel (the local engine was stopped; amber was seen, the rule table is unit-tested).
- Contrast of the new colours (chosen by eye). Desktop Home screenshot with loaded data.
- This report, the state file and the backlog were committed after the deploy and are on the `prompt3/brain` branch only (not pushed to the deploy branch, to avoid one more Render restart).

## Left for the owner
- Render env vars, one at a time: `SINDHU_ENTRY_TOKEN`, then `SINDHU_ENTRY_CODE`, and `OWNER_CHAT_ID` (docs/PRIVATE_ACCESS.md, docs/OWNER_TODO.md).
- GitHub pull request for the Sindhu repo: https://github.com/Sindhu788/Sindhu/compare/main...codex/trading-intelligence (not created; do not merge to main without a look).
- Older 4h history if the two strategies should be tested in a rising market. Dark as the default theme or not.

## Dev tools added
scripts/dev_local_server.py (port 8431, isolated data, safe start, local test owner; password only in %TEMP%/sindhu_p3_dev/dev_owner.txt), scripts/dev_screens.py, and a `sindhu-p3-dev` entry in D:\sindhu\.claude\launch.json.
