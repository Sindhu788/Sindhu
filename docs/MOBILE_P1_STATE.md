# MOBILE P1 state (resume file)

Worktree `D:\sindhu_m1`, branch `mobile1/main` (from a1aafbd). Deploy = merge into `D:\sindhu_h1` and push to `codex/trading-intelligence`. NEVER main.
Toolchain installs into `D:\dev` (log `D:\dev\setup.log`, doctor output `D:\dev\doctor.txt`), script `scripts/mobile_toolchain_setup.ps1`.

## Preflight (2026-11-18)
- Branch codex/trading-intelligence = a1aafbd (origin same). Live deploy a1aafbd (P13).
- Local SINDHU engine: OFF. No local uvicorn / engine process is running on the laptop (checked: no flutter/java/python server processes for SINDHU; the cloud runner on Render is the only runner).
- Shadow tracker scheduling: `paper_trading/p13_shadow.py` runs a daemon thread inside the Render process (first run 90 s after start, then every 30 min; records once per UTC day after 00:02). It CANNOT run while Render free tier sleeps. Missed days were not recoverable before this prompt. Supabase table `p13_shadow` exists with 0 rows (first record due 2026-11-19 after 00:02 UTC).
- Supabase extensions before this prompt: plpgsql, pg_stat_statements, uuid-ossp, pgcrypto, supabase_vault (no pg_cron, no pg_net).
- Existing self keep-alive: `cloud_runtime/keepalive.py` (only when env SINDHU_KEEPALIVE_URL is set; value not checked).
- Baseline tests: see below.

## Parts
| part | status | note |
|---|---|---|
| 0 preflight | DONE | |
| A heartbeat | in progress | |
| B fresh data | pending | |
| C backup | pending | |
| D mobile API | pending | |
| E pairing | pending | |
| F brand | pending | |
| G toolchain/app | in progress (installing in background) | |
| H Play groundwork | pending | |
| I tests | pending | |
| J deploy | pending | |
| K docs/report | pending | |
