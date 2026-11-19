-- SINDHU Mobile P2 Part B: lock down the Supabase Data API (PostgREST) on schema public.
-- Applied by Claude on 2026-11-19 as Supabase migration "sindhu_rls_lockdown_v2" (owner prompt Mobile P2 Part B).
-- Safe for the app: SINDHU connects directly to Postgres as role `postgres` (table owner, BYPASSRLS = true, verified).
-- What it does (rows are never touched):
--   1. ENABLE ROW LEVEL SECURITY on every public table owned by the connected role (no policies, NEVER FORCE).
--   2. REVOKE ALL table + sequence privileges in public from anon and authenticated (the Data API roles).
--   3. Future tables created by postgres in public: no automatic grants to anon/authenticated.
-- Rollback: sql/rls_v2_rollback.sql.
BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '120s';
DO $$
DECLARE t record; n integer := 0;
BEGIN
    FOR t IN
        SELECT c.relname FROM pg_class c JOIN pg_namespace s ON s.oid = c.relnamespace
        WHERE s.nspname = 'public' AND c.relkind IN ('r', 'p') AND NOT c.relrowsecurity
          AND c.relowner = (SELECT oid FROM pg_roles WHERE rolname = current_user)
        ORDER BY c.relname
    LOOP
        EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', t.relname);
        n := n + 1;
    END LOOP;
    IF EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace s ON s.oid = c.relnamespace
               WHERE s.nspname = 'public' AND c.relkind IN ('r', 'p') AND c.relforcerowsecurity) THEN
        RAISE EXCEPTION 'FORCE ROW LEVEL SECURITY found on a public table: nothing committed';
    END IF;
    RAISE NOTICE 'RLS enabled on % table(s)', n;
END $$;
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public REVOKE ALL ON SEQUENCES FROM anon, authenticated;
COMMIT;
