# PROMPT 3 state (one line per step; read first on restart)
Base: branch prompt3/brain in D:\sindhu_p3 = Prompt 2 (410434b) + Prompt 1 (76d3dac) merged at 05de116. Do not touch other worktrees.
| id | status | commit | time UTC / PKT | next action |
|---|---|---|---|---|
| BASE | DONE | 05de116 | 2026-11-16 | - |
| A1 prereg + register | DONE | d8434ae | 2026-11-16 | - |
| A2/A3 rules + tests | DONE | 9516527 | 2026-11-16 | 11 tests in tests/test_p3_rules.py |
| A4 backtest | DONE | ac105e2 | 2026-11-16 | result: 0 trades, TOO EARLY (BTC below 200d whole window). docs/strategies_v4/P3_ST4H_RESULT.md |
| A5 shadow wiring | DONE (NOT VERIFIED live) | ac105e2 | 2026-11-16 | paper_trading/shadow_st4h.py, 4 tests; never run against a live exchange |
| B login brain | IN_PROGRESS | this commit | 2026-11-16 | core_brain.js renders (WebGL, no console errors) but is TOO DIM/small at 800x450; last brightness edit may not have reached the browser (check the bundle cache in sindhu_web/assets.py, restart dev server). Then tune, take docs/design/login_desktop.png + login_mobile.png, test sign-in flash, reduced motion, no-WebGL. |
| C design system | TODO | | | start with Home; open Settings > Guest links on the dev server |
| E brain home | TODO | | | core_brain.js already has compact mode, setMood(), pulse() for it |
| D wrap-up | TODO | | | full suite detached; PROMPT3_BACKLOG.md; PROMPT3_FINAL_REPORT.md |

Known: tests/test_v2_login_and_assets.py::test_html_500_never_shows_a_traceback fails on this branch (45 others in the 3 login files pass); not yet checked whether it already fails on the Prompt 2 branch.
Dev server: python scripts/dev_local_server.py (port 8431, isolated data, test owner in %TEMP%/sindhu_p3_dev/dev_owner.txt; slow first start ~40 s).
