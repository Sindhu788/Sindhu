-- Web demo guests (SINDHU Intelligence website). RLS on, no anon/authenticated rights (service role only).
CREATE TABLE IF NOT EXISTS demo_guests (username TEXT PRIMARY KEY, password_hash TEXT, created_at TEXT, expires_at TEXT, revoked_at TEXT,
  created_by TEXT, last_login_at TEXT, login_count INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS demo_guest_events (id TEXT PRIMARY KEY, username TEXT, event TEXT, at TEXT, ip_hash TEXT);
ALTER TABLE demo_guests ENABLE ROW LEVEL SECURITY;
ALTER TABLE demo_guest_events ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON demo_guests, demo_guest_events FROM anon, authenticated;
