-- Rollback of sql/nx_daily_fwd.sql. Drops ONLY research_candles_daily_fwd (collected public prices; re-creatable by the collector).
DROP TABLE IF EXISTS research_candles_daily_fwd;
