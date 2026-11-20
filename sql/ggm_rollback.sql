-- Rollback of sql/ggm.sql (GGM). Drops ONLY the three GGM tables. Nothing else is touched.
-- Note: dropping ggm_preregistrations loses the pre-registration records; export them first (scripts/export_preregs.py).
DROP TABLE IF EXISTS ggm_crash_reports;
DROP TABLE IF EXISTS research_candles_daily;
DROP TABLE IF EXISTS ggm_preregistrations;
