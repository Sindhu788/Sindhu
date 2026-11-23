-- NX N4.1 (21 Nov 2026): forward daily candles after the research cut-off. RLS ON, no policies, no anon/authenticated grants.
-- Rollback: sql/nx_daily_fwd_rollback.sql. Additive only: no existing table, row, MAIN or tracker data is touched.
CREATE TABLE IF NOT EXISTS research_candles_daily_fwd (
    exchange TEXT NOT NULL, symbol TEXT NOT NULL, day TEXT NOT NULL,
    open DOUBLE PRECISION, high DOUBLE PRECISION, low DOUBLE PRECISION, close DOUBLE PRECISION, volume DOUBLE PRECISION,
    fetched_at TEXT,
    PRIMARY KEY (exchange, symbol, day),
    CONSTRAINT research_candles_daily_fwd_after_cutoff CHECK (day > '2026-11-04'));
ALTER TABLE research_candles_daily_fwd ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON research_candles_daily_fwd FROM anon, authenticated;
