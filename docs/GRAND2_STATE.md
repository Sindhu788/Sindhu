# GRAND 9-10-11 STATE (resume file; read first after any restart)

Worktree `D:\sindhu_n1`, branch `grand2/main` (from deploy b5dd168). Deploy: merge into `D:\sindhu_h1` then push `HEAD:codex/trading-intelligence` (never main).
Python: tests `D:/sindhu_venv_stable/Scripts/python.exe`; research `D:/sindhu_venv_bt/Scripts/python.exe`.

| Part | Step | Status | Commit | Next |
|---|---|---|---|---|
| 0 | Preflight (docs/GRAND2_PREFLIGHT.md) | DONE | - | - |
| D1 | Older data download (`scripts/download_older_klines.py`, out `D:\sindhu_older_data`, resumable, log `progress.log`) | RUNNING in background (finished files are skipped on re-run) | - | when `SOURCE.md` exists it is done |
| M1 | QA link backend + Settings card + tests (`tests/test_qa_access.py` 10 pass; P2 suite 20 pass) | DONE locally | (see git log) | deploy with M2 |
| M2 | Mobile audit/fixes | TODO | | |
| M3 | School chart on phone + cold load | TODO | | |
| M4 | Screenshots + viewport smoke test | TODO | | |
| S | Strategy audit | TODO | | |
| F | E,F,A,B,C,D,G,H,I | TODO | | |
| D2-D4 | Pre-register + run edge research | TODO (needs D1) | | |
| AI | Provider layer, chart image, daily report | TODO | | |
| FINAL | Live QA, docs, report | TODO | | |

Owner actions so far: generate QA link in Settings and paste into `.qa_link.local` (git-ignored); set OWNER_CHAT_ID; set AI key later.
