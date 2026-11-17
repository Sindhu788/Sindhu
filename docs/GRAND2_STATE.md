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
| D2-D4 | Pre-register + run edge research | TODO (needs D1) | | |
| AI | Provider layer, chart image, daily report | TODO | | |
| FINAL | Live QA, docs, report | TODO | | |

Owner actions so far: generate QA link in Settings and paste into `.qa_link.local` (git-ignored); set OWNER_CHAT_ID; set AI key later.
