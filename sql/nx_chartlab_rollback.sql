-- Rollback of sql/nx_chartlab.sql. Drops ONLY chartlab_shadow (would-be signals; re-creatable by the scanner).
DROP TABLE IF EXISTS chartlab_shadow;
