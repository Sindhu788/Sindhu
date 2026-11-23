-- SINDHU V4 SEC-B: READ-ONLY checks for the RLS plan (docs/RLS_PLAN.md).
-- Safe to run at any time: it only SELECTs from the system catalog. It changes nothing.
-- Run in Supabase -> SQL Editor (owner), or psql with the owner's own connection (never paste the URL anywhere).

-- 1. Who am I, and does my role bypass RLS?
--    rolsuper or rolbypassrls = true  -> RLS never applies to this role (even with FORCE).
--    both false                       -> RLS is skipped only for tables this role OWNS, and only while FORCE is NOT set.
SELECT current_user                          AS connected_role,
       r.rolsuper                            AS is_superuser,
       r.rolbypassrls                        AS bypasses_rls
FROM pg_roles r
WHERE r.rolname = current_user;

-- 2. Every table in schema public: owner, RLS on/off, FORCE on/off, number of policies.
SELECT c.relname                                         AS table_name,
       pg_get_userbyid(c.relowner)                       AS owner,
       c.relrowsecurity                                  AS rls_enabled,
       c.relforcerowsecurity                             AS rls_forced,
       (SELECT count(*) FROM pg_policy p WHERE p.polrelid = c.oid) AS policies
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relkind IN ('r', 'p')          -- ordinary and partitioned tables
ORDER BY c.relname;

-- 3. Summary counts (expected BEFORE the change: rls_on = 0; AFTER: rls_off = 0, forced = 0).
SELECT count(*) FILTER (WHERE c.relrowsecurity)       AS rls_on,
       count(*) FILTER (WHERE NOT c.relrowsecurity)   AS rls_off,
       count(*) FILTER (WHERE c.relforcerowsecurity)  AS forced,
       count(*)                                       AS total_tables
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p');

-- 4. Tables NOT owned by the connected role (the enable script skips these and lists them; the app
--    would NOT bypass RLS on them if they were enabled, so they need a separate decision).
SELECT c.relname AS table_name, pg_get_userbyid(c.relowner) AS owner
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p')
  AND c.relowner <> (SELECT oid FROM pg_roles WHERE rolname = current_user)
ORDER BY 1;

-- 5. Which API roles still have table privileges in public (Supabase Data API roles).
SELECT grantee, count(DISTINCT table_name) AS tables_with_any_privilege
FROM information_schema.role_table_grants
WHERE table_schema = 'public' AND grantee IN ('anon', 'authenticated')
GROUP BY grantee;
