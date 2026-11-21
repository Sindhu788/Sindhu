-- NX N6 (21 Nov 2026): Chart Lab shadow log. RLS ON, no policies, no anon/authenticated grants. Rollback: sql/nx_chartlab_rollback.sql.
-- Additive only: records would-be signals; nothing here is read by any trading path (MAIN / LAB / tracker untouched).
CREATE TABLE IF NOT EXISTS chartlab_shadow (
    id TEXT PRIMARY KEY, logged_at TEXT, coin TEXT, tf TEXT, concept TEXT, name TEXT, side TEXT,
    decided_at BIGINT, entry_t BIGINT, entry DOUBLE PRECISION, stop DOUBLE PRECISION, target DOUBLE PRECISION, net_rr DOUBLE PRECISION,
    wait INTEGER, status TEXT, r DOUBLE PRECISION, exit_t BIGINT, config_hash TEXT);
ALTER TABLE chartlab_shadow ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON chartlab_shadow FROM anon, authenticated;
