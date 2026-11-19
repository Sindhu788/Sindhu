-- SINDHU Mobile P2 Part B ROLLBACK of sql/rls_v2_lockdown.sql. Run only if the app misbehaves after the lock-down.
-- Restores the previous state exactly: RLS off on owned public tables that have ZERO policies, and the Supabase default
-- grants for anon/authenticated (current and future tables). Rows are never touched.
BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '120s';
DO $$
DECLARE t record; n integer := 0;
BEGIN
    FOR t IN
        SELECT c.oid, c.relname FROM pg_class c JOIN pg_namespace s ON s.oid = c.relnamespace
        WHERE s.nspname = 'public' AND c.relkind IN ('r', 'p') AND c.relrowsecurity
          AND c.relowner = (SELECT oid FROM pg_roles WHERE rolname = current_user)
          AND NOT EXISTS (SELECT 1 FROM pg_policy p WHERE p.polrelid = c.oid)
    LOOP
        EXECUTE format('ALTER TABLE public.%I DISABLE ROW LEVEL SECURITY', t.relname);
        n := n + 1;
    END LOOP;
    RAISE NOTICE 'RLS disabled on % table(s)', n;
END $$;
GRANT ALL ON ALL TABLES IN SCHEMA public TO anon, authenticated;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public GRANT ALL ON TABLES TO anon, authenticated;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public GRANT ALL ON SEQUENCES TO anon, authenticated;
COMMIT;
