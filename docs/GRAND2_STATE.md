# GRAND 9-10-11 STATE (resume file; read first after any restart)

Worktree `D:\sindhu_n1`, branch `grand2/main` (from deploy b5dd168). Deploy: merge into `D:\sindhu_h1` then push `HEAD:codex/trading-intelligence` (never main).
Python: tests `D:/sindhu_venv_stable/Scripts/python.exe`; research `D:/sindhu_venv_bt/Scripts/python.exe`.

| Part | Step | Status | Commit | Next |
|---|---|---|---|---|
| 0 | Preflight (docs/GRAND2_PREFLIGHT.md) | DONE | - | - |
| D1 | Older data download (`scripts/download_older_klines.py`, out `D:\sindhu_older_data`, resumable, log `progress.log`) | RUNNING in background (finished files are skipped on re-run) | - | when `SOURCE.md` exists it is done |
| M1 | QA link backend + Settings card + tests (`tests/test_qa_access.py` 10 pass; P2 suite 20 pass) | DONE locally | (see git log) | deploy with M2 |
| M2 | Mobile audit/fixes (360/390/768/1280: 0 pages overflow; was 21/22 pages at 360) | DONE locally | 9460a95 | deploy |
| M3 | School chart bottom sheet + closed-candle cache + prewarm | DONE locally (cold 2.7 s uncached coin; prewarmed BTC/ETH ~1.0 s; n=1, busy CPU) | 9460a95 | deploy |
| M4 | Screenshots `docs/design/mobile/` (390), `tests/test_viewport_smoke.py` | DONE | 9460a95 | before shots NOT kept (numbers only) |
| S1-S4 | Audit script, ST23 -> FAILED, Results cash box/filters, policy tests | DONE locally | see git log | S3: remaining Phase 1 jobs RUNNING (see below); S5 report TODO |
| S3-bg | `python -m research.g1.run_lib --workers 2 --cap-min 240` (resumable, log `D:\sindhu_g1_run\run3.log`) | RUNNING in background | - | after it ends: summarize as lockbox attempt #2 (logged), update Results |
| Suite | Full suite on grand2/main tip, 2 shards (`/d/sindhu_suites/runG2.sh`, results `fullG2_*.txt`, `fullG2.log` when done) | RUNNING | - | must be 0 failed before deploy M+S |
| F | E (/wallets,/aaj,/pause+/resume confirm), F meter, A (/api/g2/aaj), B why-not-taken, C replay page, D coin card+allow/block, G probation, H equity change marks | DONE locally, wired, 14 tests + suite fixes (3 old tests updated for new policy) | see git log | I (explain on every page) only partly: new pages have it; audit of older pages TODO. Deploy M+S+F next |
| D1 | Older data DONE: 47/50 coins (HYPE, GRAM, MARSCOIN have no history), 14 less_history flagged, 0 gaps, 2 spikes; `D:\sindhu_older_data` | DONE | - | - |
| D2 | Frozen EDGE_PREREGISTRATION.json (hash 66b18d63537159fd), E1 4h downtrend short, E2 regime-switch both ways, E3 daily trend long | DONE | 83eb47a | - |
| D3 | `python -m research.g2.edge_older --run` (lockbox opened ONCE per idea, logged in docs/research/EDGE_LOCKBOX_REGISTER.json; log `D:\sindhu_g1_run\edge_run.log`) | RUNNING | - | when edge_summary.json exists: add regime column to Results, answer D4 |
| Deploy | M+S+F merged to deploy branch 820ac33 and pushed (Render build pending when written) | PUSHED | 820ac33 | verify live (401 on /api/g2/*, no ERROR logs, MAIN unchanged) |
| AI | Provider layer (ai_g2.py, env key only), chart image page, daily report, scoreboard; 10 tests | DONE locally | ab0e55d | deploy after full suite (/d/sindhu_suites/fullG2.log) |
| D4 | Edge: E1 FAIL, E2 FAIL, E3 candidate (bull only) -> no proven edge; docs/EDGE_RESEARCH_REPORT.md | DONE | ab0e55d | - |
| Deploy2 | AI + edge + Part I merged, pushed 1dc426d; live, 401 anon, 0 ERROR logs, MAIN 0 positions | DONE VERIFIED | 1dc426d | - |
| S5 | Phase 1 finished 2100/2100; lockbox NOT re-opened (guard), attempt-1 verdicts kept: FAIL 38, INCONCLUSIVE 4 | DONE | - | - |
| FINAL | docs/GRAND2_FINAL_REPORT.md, OWNER_TODO, README, HANDOVER written; live QA NOT VERIFIED (no .qa_link.local) | DONE | see git log | stop serve.py 8432 |

Owner actions so far: generate QA link in Settings and paste into `.qa_link.local` (git-ignored); set OWNER_CHAT_ID; set AI key later.
