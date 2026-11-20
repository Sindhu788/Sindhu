-- GGM (20 Nov 2026): three new tables. RLS ON, no policies (only the server's own database role can read/write), no anon/authenticated grants.
-- Rollback: sql/ggm_rollback.sql. Additive only: no existing table, row or MAIN / tracker data is touched.

CREATE TABLE IF NOT EXISTS ggm_preregistrations (
    id TEXT PRIMARY KEY, title TEXT, hypothesis TEXT, rules TEXT, universe TEXT, timeframe TEXT, data_window TEXT, costs TEXT, pass_criteria TEXT,
    created_at TEXT, created_by TEXT, code_commit TEXT, content_sha256 TEXT, status TEXT, supersedes TEXT, run_log TEXT);

CREATE TABLE IF NOT EXISTS research_candles_daily (
    exchange TEXT NOT NULL, symbol TEXT NOT NULL, day TEXT NOT NULL,
    open DOUBLE PRECISION, high DOUBLE PRECISION, low DOUBLE PRECISION, close DOUBLE PRECISION, volume DOUBLE PRECISION,
    PRIMARY KEY (exchange, symbol, day),
    CONSTRAINT research_candles_daily_cutoff CHECK (day <= '2026-11-04'));   -- never the sealed fresh data (starts 2026-11-05)

CREATE TABLE IF NOT EXISTS ggm_crash_reports (
    id TEXT PRIMARY KEY, received_at TEXT, device_hash TEXT, app_version TEXT, platform TEXT, screen TEXT, kind TEXT, message TEXT, stack TEXT,
    count INTEGER DEFAULT 1);

ALTER TABLE ggm_preregistrations ENABLE ROW LEVEL SECURITY;
ALTER TABLE research_candles_daily ENABLE ROW LEVEL SECURITY;
ALTER TABLE ggm_crash_reports ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON ggm_preregistrations FROM anon, authenticated;
REVOKE ALL ON research_candles_daily FROM anon, authenticated;
REVOKE ALL ON ggm_crash_reports FROM anon, authenticated;
