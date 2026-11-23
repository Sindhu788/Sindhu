# Prompt 3 final report (written 2026-11-16 19:10 UTC / 2026-11-17 00:10 PKT)

**Prompt 3: 9/14 steps DONE, 4 PARTIAL, 1 BLOCKED.** Paper trading only. Nothing is deployed. Branch `prompt3/brain` (worktree `D:\sindhu_p3`).

## Steps
| Step | Status | Commit | Evidence |
|---|---|---|---|
| Base: Prompt 2 (410434b) + Prompt 1 (76d3dac) merged in my own worktree | DONE | 05de116 | one doc conflict (OWNER_TODO.md, both sides kept) |
| A1 pre-registration before any backtest + 8 FDR register rows | DONE | d8434ae | docs/STRATEGY_PREREG_ST_PB4H_ST_BR4H.md |
| A2 ST-PB4H rules | DONE | 9516527 | tests/test_p3_rules.py |
| A3 ST-BR4H rules | DONE | 9516527 | tests/test_p3_rules.py (11 tests pass) |
| A4 validation run | DONE | ac105e2 | docs/strategies_v4/P3_ST4H_RESULT.md / .json |
| A5 shadow mode live module | PARTIAL | ac105e2 | paper_trading/shadow_st4h.py, 4 tests; NOT VERIFIED against a live exchange |
| B brain login | PARTIAL | 2c751ef, b7e020c | docs/design/login_*.png; see NOT VERIFIED |
| C tokens (navy / electric blue) | DONE | b7e020c | sindhu_web/static/css/tokens.css |
| C Home | DONE | b7e020c | docs/design/home_mobile_after_dark.jpg, _light.jpg |
| C Settings "Guest links" opened in a real browser, bug fixed | DONE | b7e020c | list did not refresh after "Link banao"; fixed, rows 2 -> 3 after create; no horizontal scroll at 375 px |
| C Wallet, Strategies, Chart, remaining pages | PARTIAL (tokens only) | b7e020c | backlog item 2 |
| E brain panel, status sentence, feed, market light, vitals, cards | DONE | b7e020c | GET /api/v4/brain; tests/test_p3_brain_api.py (7 pass, guest 403 included) |
| E7 transitions / skeletons across the app | PARTIAL | b7e020c | Home panel only |
| D backlog, report, full suite started | DONE | 0a57b1f | docs/PROMPT3_BACKLOG.md; suite result: see below |
| Deploy | BLOCKED | - | Prompt 1 and Prompt 2 are not deployed and verified on Render |

## Backtest table (honest verdict)
Window: 4h candles 2025-12-21 .. 2026-07-07 (all that is stored), 10 allowlist coins, costs 0.30 % round trip, net RR 2.0. Lockbox not opened.

| Strategy | Grid points | Trades | Win % | PF | Avg R | Max DD | vs buy-and-hold / random | Class | Win >= 45 % |
|---|---|---|---|---|---|---|---|---|---|
| ST-PB4H | 4 | 0 | - | - | - | - | not measurable | TOO EARLY | not demonstrated |
| ST-BR4H | 4 | 0 | - | - | - | - | not measurable | TOO EARLY | not demonstrated |

BTC's daily close was below its 200-day average on all 199 days of the window (last day 63,364 vs 74,528), so the pre-registered regime rule blocked every long. Rules were not changed after seeing this. Diagnostic counts only (no P&L computed): with the daily bias but without the BTC rule, 41 PB and 33 BR trades would have been allowed. The owner's goal (45 % wins at net 1:2) is **not shown**; the two rules are unproven, neither good nor bad. Both are SHADOW only.

## Tests
- New: test_p3_rules.py 11, test_p3_shadow_st4h.py 4, test_p3_brain_api.py 7 (all pass).
- Targeted run (7 files): 86 passed, 1 failed. The failure, `test_html_500_never_shows_a_traceback`, also fails on the Prompt 2 branch (404 instead of 500: Prompt 2 answers the neutral 404 when no session cookie is sent). The test now sends a cookie (0a57b1f). Its re-run is part of the full suite.
- Full suite on 0a57b1f: started detached 2026-11-16 ~19:05 UTC, 3 shards, output /tmp/fullP3_{0,1,2}.txt, completion line in /tmp/fullP3.log. **Result NOT KNOWN at the time of writing.**
- Note: I ran that one failing test once inside the Prompt 2 worktree (read-only, no file changed) to see whether the failure predates Prompt 3. The brief said not to test there.

## Screenshots (docs/design/)
login_desktop.png, login_mobile.png, login_panel_desktop.png, login_panel_mobile.png (headless Chromium, software WebGL); home_mobile_after_dark.jpg, home_mobile_after_light.jpg, home_desktop_after_dark_loading.jpg (real browser pane, local test data, engine stopped so the brain is amber); settings_{desktop,mobile}_{before,after}.png (headless; NOT inspected).

## NOT VERIFIED
- Anything on Render: deploy, auto-resume, scans, memory.
- Shadow module with real exchange data; its memory cost on the free tier.
- Login: frame rate (60 fps desktop / 30 fps phone), success flash, reduced-motion frame, no-WebGL frame, device tilt. Extra JS is about 17 KB raw (limit 250 KB).
- Home "before" screenshots (headless capture was blank and was deleted) and a desktop Home screenshot with loaded data.
- Brain pulse on a completed scan and the blue / red moods (local engine was stopped; only amber and the fixed-rule table test were seen).
- WCAG AA contrast was chosen by eye for the new tokens, not measured.
- Pages other than Home and Settings after the colour change.

## Left for the owner
- Decide the deploy order: Prompt 1 (its full suite is green: 3,310 passed, 4 skipped on 76d3dac), then Prompt 2, then Prompt 3.
- Older 4h history (before 2025-11) if the two strategies should be tested in a market above the 200-day average.
- Dark as the default theme or not.
- Earlier items unchanged: OWNER_CHAT_ID, SINDHU_ENTRY_TOKEN, SINDHU_ENTRY_CODE on Render (docs/OWNER_TODO.md).

## Dev tools added
scripts/dev_local_server.py (port 8431, isolated data, safe start, local test owner; password only in %TEMP%/sindhu_p3_dev/dev_owner.txt) and scripts/dev_screens.py. A `sindhu-p3-dev` entry was added to D:\sindhu\.claude\launch.json.
