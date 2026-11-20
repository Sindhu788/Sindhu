-- Grand plan Phase 2 + 4: flags, state, research market signals, journal notes. RLS on, no anon/authenticated rights.
CREATE TABLE IF NOT EXISTS grand_flags (k TEXT PRIMARY KEY, v TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS grand_state (k TEXT PRIMARY KEY, v TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS research_market_signals (day TEXT, source TEXT, metric TEXT, symbol TEXT, value DOUBLE PRECISION, quality TEXT,
  fetched_at TEXT, PRIMARY KEY (day, source, metric, symbol));
CREATE TABLE IF NOT EXISTS trade_notes (ref TEXT PRIMARY KEY, note TEXT, tags TEXT, device_id TEXT, updated_at TEXT);
ALTER TABLE grand_flags ENABLE ROW LEVEL SECURITY;
ALTER TABLE grand_state ENABLE ROW LEVEL SECURITY;
ALTER TABLE research_market_signals ENABLE ROW LEVEL SECURITY;
ALTER TABLE trade_notes ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON grand_flags, grand_state, research_market_signals, trade_notes FROM anon, authenticated;
