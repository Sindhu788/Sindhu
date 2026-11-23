# ENV migration checklist (nothing migrated yet: only the helper was added)

Goal: every SINDHU component reads secrets from the ONE master file `D:\sindhu\.env.master` through `sindhu_env.load_env()`.
Do these one by one, each in its own small change with its own test run. Names only in all notes.

| # | Component | Reads today | Step |
|---|---|---|---|
| 1 | Local server `sindhu_web/server.py` | process env, `data/config/*.json` | call `load_env()` first thing in `run()`; keep real env winning |
| 2 | Windows tasks `ops/windows_tasks/*.py` (`SINDHU_NEON_FILE`, `OWNER_CHAT_ID`, `TELEGRAM_BOT_TOKEN`) | own env / file path | `load_env()` at top; then retire the separate Neon file |
| 3 | `scripts/tg_send.py` (`SINDHU_TG_ENV_FILE`, `_outbox`) | separate Telegram env file | point to `.env.master` section TELEGRAM; this also unblocks the queued outbox |
| 4 | `ops/soak/soak_monitor.py`, `tools/backup_cloud.py` (`SINDHU_MONITOR_USER/PASSWORD`) | env | `load_env()` |
| 5 | QA scripts (`LAB_E2E_*`, `D:\sindhu\.env.qa`) | `.env.qa` | move names into section OTHER, delete nothing until verified |
| 6 | Render services (cloud) | Render dashboard env | unchanged: Render keeps its own copy; `.env.master` is the owner's reference and backup |
| 7 | `D:\sindhu_keys` | keystore, bridge secret | untouched; only listed in SECRETS_INDEX.md |

Checks after each step: component starts, its tests pass, `python -m sindhu_env status` still shows the same SET / empty names, `git status` shows no env file.
