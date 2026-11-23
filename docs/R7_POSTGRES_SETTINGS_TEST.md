# R7 / C3 - Settings 50-cycle test on Postgres

Status: BLOCKED (2026-11-08). Test NOT run. No result claimed.

## Checked on this machine
- `psql`, `pg_ctl`: not on PATH. `C:\Program Files\PostgreSQL`: does not exist.
- `Get-Service postgres*`: no service.
- `docker --version`: command not found.
- `TEST_DATABASE_URL`: no `.env` file in `D:\sindhu_wtA` or `D:\sindhu`.
- The live Supabase `DATABASE_URL` was NOT used and no Supabase branch was created (rule: never production).

## What is ready
`tools/settings_cycles.py --postgres` exists. It reads `TEST_DATABASE_URL` from the local, git-ignored `.env`
and refuses to run when that URL has the same host and database as the production `DATABASE_URL`.
The SQLite version of the 50-cycle test is already reported in `docs/SETTINGS_TEST_REPORT.md`.

## One-line owner instruction to enable it
Create a disposable Postgres (a Neon branch or a free empty Neon/Supabase project that is NOT production, or install local
PostgreSQL), put its URL only in `D:\sindhu\.env` as `TEST_DATABASE_URL=...`, then run
`D:\sindhu_venv_stable\Scripts\python.exe tools\settings_cycles.py --postgres --write`.
