-- SINDHU V4 SEC-B: enable Row Level Security on every table in schema public.
-- STATUS: PREPARED ONLY - NOT APPLIED. Run ONLY after the owner writes "RLS laga do" (master plan V4 rule 5),
--         and only after the test plan in docs/RLS_PLAN.md section 5 passed.
-- Who runs it: the owner, in Supabase -> SQL Editor (or psql with his own connection). Never paste a connection URL anywhere.
--
-- What it does:
--   * ENABLE ROW LEVEL SECURITY on each public table that is owned by the connected role and has RLS off.
--   * Adds NO policies. With RLS on and no policy, roles that do not own the table and do not have BYPASSRLS
--     (Supabase Data API roles `anon` and `authenticated`) see 0 rows and cannot write.
--   * Does NOT use FORCE ROW LEVEL SECURITY. The app connects as the table owner; an owner skips RLS unless FORCE
--     is set. With FORCE and no policies the app itself would see 0 rows and Cloud would stop working.
--   * Skips (and lists) tables owned by another role - those need a separate decision.
-- Rollback: sql/rls_rollback_disable_all_public_tables.sql.  Read-only checks: sql/rls_check.sql.

BEGIN;

-- Fail fast instead of waiting behind a running scan: ALTER TABLE needs a short exclusive lock per table.
-- If this times out, nothing is changed (the whole transaction rolls back); try again a minute later.
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '60s';

DO $$
DECLARE
    t        record;
    enabled  integer := 0;
    skipped  integer := 0;
BEGIN
    FOR t IN
        SELECT c.oid, c.relname, pg_get_userbyid(c.relowner) AS owner,
               (c.relowner = (SELECT oid FROM pg_roles WHERE rolname = current_user)) AS mine
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'public'
          AND c.relkind IN ('r', 'p')
          AND NOT c.relrowsecurity
        ORDER BY c.relname
    LOOP
        IF t.mine THEN
            EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', t.relname);
            RAISE NOTICE 'RLS enabled: public.%', t.relname;
            enabled := enabled + 1;
        ELSE
            RAISE NOTICE 'SKIPPED (owner is %, not %): public.%', t.owner, current_user, t.relname;
            skipped := skipped + 1;
        END IF;
    END LOOP;

    -- Safety net: this script must never leave FORCE on a table (that would lock the app out).
    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p') AND c.relforcerowsecurity
    ) THEN
        RAISE EXCEPTION 'A public table has FORCE ROW LEVEL SECURITY - stop, nothing committed. See docs/RLS_PLAN.md section 3.';
    END IF;

    RAISE NOTICE 'Done: % table(s) enabled, % skipped (other owner).', enabled, skipped;
END
$$;

-- Optional extra layer (OFF; separate owner decision, docs/RLS_PLAN.md section 6): remove Data API table privileges.
-- REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
-- REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM anon, authenticated;

COMMIT;

-- After COMMIT: run sql/rls_check.sql (query 3 must show rls_off = 0 or only the skipped tables, forced = 0),
-- then the live checks in docs/RLS_PLAN.md section 5, step C.
