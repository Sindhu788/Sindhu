# Supabase lock-down (RLS) - APPLIED 2026-11-19 05:20 UTC (10:20 PKT)

Migration: `sindhu_rls_lockdown_v2` (Supabase project yzxqebpkrqagjedksjqd). Forward SQL `sql/rls_v2_lockdown.sql`, rollback `sql/rls_v2_rollback.sql`.

## B1 Inventory: who talks to the database, with which credential
| client | credential | affected by RLS? |
|---|---|---|
| Render cloud app (`data_engine/db_backend.py`, psycopg2) | `DATABASE_URL`: direct Postgres through the Supabase session pooler as role `postgres` | No: `postgres` owns all 78 tables and has `BYPASSRLS = true` (verified) |
| Laptop tools / scripts (`scripts/*`, `tools/*`, `ops/windows_tasks/*`) | same `DATABASE_URL` style (direct Postgres) | No (same role) |
| Backup upload to Storage (`paper_trading/m1_backup.py`) | `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` (Storage API only; service_role has BYPASSRLS) | No |
| Web frontend JS (`sindhu_web/static`) | none: talks only to the SINDHU server | n/a |
| Mobile app (`mobile/`) | none: talks only to the SINDHU server (`/api/mobile/v1`) | n/a |
| Supabase Data API (PostgREST, roles `anon` / `authenticated`) | public anon key | **Yes: this is what is now closed** |
Search: the whole repo has no anon/publishable key, no `/rest/v1` call and no JWT. Render env var NAMES used by the code: DATABASE_URL, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY (optional, backup only).

## Before (05:17 UTC)
- Advisor: **78 x ERROR "RLS Disabled in Public"**.
- Proof of the hole: as role `anon`, `SELECT count(*)` returned auth_sessions = 3, wallet_state = 85, mobile_devices = 2.
- Grants: anon and authenticated had ALL (SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER) on all 78 tables.

## What changed (rows never touched)
1. `ENABLE ROW LEVEL SECURITY` on all 78 public tables. No policies. NEVER `FORCE`.
2. `REVOKE ALL` on all public tables and sequences from `anon`, `authenticated`.
3. `ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public REVOKE ALL ... FROM anon, authenticated`: tables created later by the app get no Data API rights either.
`service_role` grants are unchanged.

## After (05:21 UTC)
- 78/78 RLS on, 0 forced, 0 grants for anon/authenticated, `has_table_privilege('anon','auth_sessions','select') = false`.
- App role still reads everything (wallet_state 85 rows) and writes (paper scan completed 05:21:06, after the change).
- Advisor: the 78 ERRORs are gone; only 78 x INFO "RLS enabled, no policy" remain, which is the intended deny-all.

## New tables later
New tables start with RLS off, but already have NO anon/authenticated rights (default privileges), so the Data API still cannot read them. The heartbeat now alerts if any public table has RLS off (`security` check), and re-running `sql/rls_v2_lockdown.sql` fixes it.

## Rollback (tested logic, ready)
Supabase -> SQL editor -> run `sql/rls_v2_rollback.sql`: disables RLS where there are no policies and restores the exact previous Supabase default grants (ALL to anon/authenticated, now and for future tables).

## B5 owner note: rotate the anon key?
Not urgent. The anon key was never in SINDHU's code, web pages or app, and it is now harmless (no table rights, RLS on). Rotating Supabase API keys is an owner decision; if you ever pasted it somewhere public, rotate it (Supabase -> Project Settings -> API). Never rotate the database password without updating DATABASE_URL on Render at the same moment.
