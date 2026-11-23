# RLS plan for the Supabase database (master plan V4 SEC-B) - PREPARED, NOT APPLIED

Written 8 Nov 2026, 18:40 UTC (23:40 PKT). **Nothing was run against Supabase.** By V4 rule 5 RLS is enabled only after the owner writes **"RLS laga do"**. No secret values in this file.

Files:
| File | What | Changes data? |
|---|---|---|
| `sql/rls_check.sql` | read-only checks (role, per-table RLS/FORCE/policies, counts, API grants) | no |
| `sql/rls_enable_all_public_tables.sql` | enable RLS on every public table owned by the connected role; no policies; no FORCE; one transaction | yes (table setting only, no rows) |
| `sql/rls_rollback_disable_all_public_tables.sql` | undo: disable RLS on owned public tables with RLS on and 0 policies | yes (table setting only) |

## 1. Why (the problem)
Supabase puts a **Data API** (PostgREST) in front of the `public` schema. Anyone who has the project URL and the public `anon` key (the anon key is designed to be public, e.g. in web apps) can read and write tables in `public` **unless RLS is on** or the grants are removed. SINDHU's ~39 tables are in `public` with RLS **off** (Supabase Security Advisor reports "RLS disabled in public"; V3 SEC3, docs/SECURITY_CHECKS_V3.md). SINDHU itself does not use the Data API: it connects directly to Postgres with `DATABASE_URL` (`data_engine/db_backend.py`, psycopg2). So the Data API exposure gives SINDHU nothing and is pure risk. Whether the anon key is actually reachable by anyone is NOT VERIFIED; the plan assumes it is.

Two independent fixes exist (either one closes the hole; both together are belt and braces):
- **A. Disable the Data API / remove `public` from exposed schemas** (Supabase -> Project Settings -> Data API). Already in OWNER_TODO (V3 SEC3) as the simplest option.
- **B. Enable RLS on all public tables** (this plan). Works even if the Data API is switched on again later.

## 2. Why the app keeps working (owner role and FORCE)
Postgres rules:
1. A role with `SUPERUSER` or `BYPASSRLS` is never filtered by RLS.
2. Otherwise, **the owner of a table skips RLS on that table** - unless the table has `FORCE ROW LEVEL SECURITY`.
3. Everyone else, on a table with RLS on, sees only rows allowed by a policy; **no policy = 0 rows, no writes**.

SINDHU connects through the Supabase session pooler as the project's `postgres` role, and that role created the tables (`CREATE TABLE IF NOT EXISTS` in `data_engine/storage.py::init_db`), so it **owns** them. Therefore after `ENABLE ROW LEVEL SECURITY` without FORCE, the app reads and writes exactly as before, while `anon` / `authenticated` (Data API roles, not owners, no BYPASSRLS) get nothing.
Whether the Supabase `postgres` role also has `BYPASSRLS` is NOT VERIFIED here; `sql/rls_check.sql` query 1 shows it. Either way the app is unaffected, as long as FORCE is not set.

**Never use `FORCE ROW LEVEL SECURITY` here.** With FORCE and no policies, the owner role is filtered too (unless it has BYPASSRLS) and the app would see 0 rows: scans, paper trades, login and the dashboard would break. The enable script refuses to commit if any public table ends up with FORCE.

## 3. Edge cases
- **Tables owned by another role** (query 4 of `rls_check.sql`): the script skips and lists them. If RLS were enabled on them, the app (not owner) would be blocked. Decide separately (usually: change owner to the app role, or leave off).
- **New tables created later** by a deploy (`init_db` creates missing tables at start-up) start with RLS **off**. After any deploy that adds a table, run `rls_check.sql` query 3; if `rls_off > 0`, run the enable script again (it only touches tables that are off). A Postgres event trigger could automate this; on Supabase free its availability for the `postgres` role is NOT VERIFIED, so it is not part of this plan. Disabling the Data API (fix A) covers new tables automatically.
- **Locks:** each `ALTER TABLE` needs a brief exclusive lock. The script sets `lock_timeout = 5s` and runs in one transaction: if a scan holds a lock, it fails and changes nothing; retry a minute later. Expected run time: well under a minute.
- **Backups:** `tools/backup_cloud.py` uses the app's own login and the app's DB role, so it is unaffected. Restore tests go to SQLite (no RLS there).
- **Supabase dashboard Table Editor** runs as a privileged role and still shows the data.
- **Optional REVOKE** (commented in the script): removes `anon`/`authenticated` table privileges as a third layer. Keep it off unless the owner asks; rollback has the matching GRANT.

## 4. Order of work (owner)
1. Decide (owner): write "RLS laga do" - or choose only fix A (Data API off), which needs no SQL.
2. Backup first: `D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu_clean\tools\backup_cloud.py`.
3. Test on a copy (section 5, step B) - strongly recommended; C3 (test Postgres) is BLOCKED until a test database exists.
4. Live apply in a quiet time (section 5, step C), one change only (no password rotation or env change in the same session).

## 5. Test plan
**Step A - read-only baseline on live (safe any time):** Supabase -> SQL Editor -> paste `sql/rls_check.sql` -> Run. Write down: connected role, `is_superuser`, `bypasses_rls`, total tables, `rls_on` (expected 0), tables of other owners (expected none), anon/authenticated grants. Supabase -> Advisors -> Security Advisor: note the "RLS disabled in public" count.

**Step B - on a disposable Postgres (not live Supabase):** options: a local Postgres on the laptop, or a second free Supabase project used only for tests (the free plan allows two projects; NOT VERIFIED for this account).
1. Point a laptop app run at the test DB only (`TEST_DATABASE_URL` in the local `.env`, never committed) and start it once so `init_db` creates all tables as that DB's owner role.
2. Create a non-owner role to stand in for `anon`: `CREATE ROLE rls_probe NOLOGIN; GRANT USAGE ON SCHEMA public TO rls_probe; GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA public TO rls_probe;`
3. Before: `SET ROLE rls_probe; SELECT count(*) FROM paper_scan_log; RESET ROLE;` -> returns the row count (the hole).
4. Run `sql/rls_enable_all_public_tables.sql`. NOTICE lines list every table; `rls_check.sql` query 3 shows `rls_off = 0`, `forced = 0`.
5. After: as `rls_probe` the same SELECT returns **0**, and an INSERT fails with "new row violates row-level security policy". As the owner role the SELECT returns the full count.
6. App still works on the test DB: `D:\sindhu_venv_stable\Scripts\python.exe tools\settings_cycles.py --postgres --write` (50 save/load cycles; the tool refuses production URLs), start the laptop app against the test DB and open Home, Paper Trading, Settings, System; log in/out once (auth tables).
7. Rollback test: run `sql/rls_rollback_disable_all_public_tables.sql`; `rls_on = 0` again; `rls_probe` sees rows again. Then re-apply to leave the copy in the target state.
8. Drop the test role / delete the test project.

**Step C - live apply (only after "RLS laga do"):**
1. Quiet time; backup done; one browser tab logged in to Cloud.
2. Supabase -> SQL Editor -> paste `sql/rls_enable_all_public_tables.sql` -> Run. Expect `Done: N table(s) enabled, 0 skipped`. On `lock timeout`: wait a minute, run again.
3. Run `sql/rls_check.sql`: `rls_off = 0` (or only listed skipped tables), `forced = 0`.
4. Within 10 minutes check: `/health` -> `{"status":"ok"}`; Render logs show `scan finished: complete` after the change, no `permission denied`, no `row-level security` errors; log in (new private window) works; Paper Trading and System pages load data; Settings save works once (a harmless value, saved back).
5. Supabase Security Advisor: the "RLS disabled in public" warnings are gone.
6. Optional external proof (owner, in his own terminal; never paste the key into any chat or doc): a Data API request with the anon key to one table returns `[]`.
7. Record the result (time `HH:MM UTC (HH:MM PKT)`, counts, checks) in docs/MASTER_PLAN_V4_STATE.md row SEC-B and in CHANGELOG.md.

## 6. Decision table
| Option | Protects | Effort | Risk to the app |
|---|---|---|---|
| A. Data API off (dashboard switch) | all tables, also future ones | 1 minute, no SQL | none known (app does not use it); NOT VERIFIED until done |
| B. RLS on (this plan) | current tables; re-run after new tables | ~5 minutes | none if no FORCE and all tables owned by the app role (checked by the script) |
| A + B | both | both | as above |
| REVOKE anon/authenticated | current tables | 1 extra statement | none for the app; Supabase features relying on those roles stop |
Recommended safest choice: A now (owner switch), and B when the owner writes "RLS laga do".

## 7. Rollback
If anything misbehaves after step C: Supabase -> SQL Editor -> run `sql/rls_rollback_disable_all_public_tables.sql` (disables RLS only where this plan enabled it: owned tables with 0 policies). Check `/health` and a scan again. The change touches only table settings, never rows, so there is no data to restore.
