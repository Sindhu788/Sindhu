-- Grand plan Phase 1 (R1): experiments ledger. RLS on, no anon/authenticated rights (service role only).
CREATE TABLE IF NOT EXISTS research_experiments (id TEXT PRIMARY KEY, created_at TEXT, kind TEXT, strategy_id TEXT, name TEXT,
  code_commit TEXT, config_hash TEXT, config TEXT, data_window TEXT, data_source TEXT, cost_model TEXT, seed INTEGER, metrics TEXT,
  verdict TEXT, survivorship_risk INTEGER, notes TEXT);
CREATE INDEX IF NOT EXISTS research_experiments_kind_idx ON research_experiments (kind, created_at);
ALTER TABLE research_experiments ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON research_experiments FROM anon, authenticated;
