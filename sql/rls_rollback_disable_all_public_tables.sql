-- SINDHU V4 SEC-B ROLLBACK: undo sql/rls_enable_all_public_tables.sql.
-- STATUS: PREPARED ONLY. Run only if the app misbehaves after RLS was enabled (docs/RLS_PLAN.md section 7).
-- Who runs it: the owner, in Supabase -> SQL Editor.
--
-- What it does: DISABLE ROW LEVEL SECURITY (and NO FORCE, just in case) on every public table owned by the
-- connected role that has RLS on and ZERO policies. The enable script adds no policies, so this exactly
-- matches what it turned on. A table that has a policy was set up on purpose by someone else and is left alone
-- (it is listed in the output).

BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '60s';

DO $$
DECLARE
    t         record;
    disabled  integer := 0;
    kept      integer := 0;
BEGIN
    FOR t IN
        SELECT c.oid, c.relname,
               (SELECT count(*) FROM pg_policy p WHERE p.polrelid = c.oid) AS policies,
               (c.relowner = (SELECT oid FROM pg_roles WHERE rolname = current_user)) AS mine
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'public'
          AND c.relkind IN ('r', 'p')
          AND (c.relrowsecurity OR c.relforcerowsecurity)
        ORDER BY c.relname
    LOOP
        IF t.mine AND t.policies = 0 THEN
            EXECUTE format('ALTER TABLE public.%I NO FORCE ROW LEVEL SECURITY', t.relname);
            EXECUTE format('ALTER TABLE public.%I DISABLE ROW LEVEL SECURITY', t.relname);
            RAISE NOTICE 'RLS disabled: public.%', t.relname;
            disabled := disabled + 1;
        ELSE
            RAISE NOTICE 'KEPT (has % policy/policies or other owner): public.%', t.policies, t.relname;
            kept := kept + 1;
        END IF;
    END LOOP;
    RAISE NOTICE 'Rollback done: % disabled, % kept.', disabled, kept;
END
$$;

-- If the optional REVOKE block was run, restore the Supabase default grants (only then):
-- GRANT ALL ON ALL TABLES IN SCHEMA public TO anon, authenticated;
-- GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated;

COMMIT;
