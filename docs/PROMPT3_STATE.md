# PROMPT 3 state (one line per step; read first on restart)
Base: branch prompt3/brain in D:\sindhu_p3 = Prompt 2 (410434b) + Prompt 1 (76d3dac) merged at 05de116. Do not touch other worktrees.
| id | status | commit | time UTC / PKT | next action |
|---|---|---|---|---|
| BASE | DONE | 05de116 | 2026-11-16 | - |
| A1-A4 | DONE | d8434ae, 9516527, ac105e2 | 2026-11-16 | result 0 trades, TOO EARLY |
| A5 shadow wiring | PARTIAL | ac105e2 | 2026-11-16 | watch first Render day for SHADOW_ST4H journal rows |
| B login brain | PARTIAL | 2c751ef, b7e020c | 2026-11-16 19:00 / 00:00 | polish folds; check flash, reduced motion, no-WebGL, fps in a browser |
| C design system | PARTIAL | b7e020c | 2026-11-16 19:00 / 00:00 | tokens + Home + Guest links done; next Wallet, Strategies, Chart (backlog 2) |
| E brain home | DONE (E7 partial) | b7e020c | 2026-11-16 19:00 / 00:00 | - |
| D wrap-up | DONE | 0a57b1f + report commit | 2026-11-16 19:10 / 00:10 | read /tmp/fullP3.log and /tmp/fullP3_{0,1,2}.txt; put the result into PROMPT3_FINAL_REPORT.md |
| DEPLOY | BLOCKED | | | needs Prompt 1 and Prompt 2 live on Render and the full suite green |

Dev server: python scripts/dev_local_server.py (port 8431; first start ~40 s; restart it after Python changes).
