# Backup

Weekly (Sunday after 01:00 UTC) and on demand (`POST /api/backup/run`, owner session).
**Content:** wallets (MAIN + LAB), positions, journals, paper results, shadow-tracker rows, backfill log, safe settings, fresh-data manifest (counts + hashes, no prices) and the research registers.
**Never included:** auth tables, sessions, token hashes, mobile devices/pairing/audit, guest/QA links, Telegram queues, other cloud settings.
**Format:** `sindhu-backup-<UTC>.json.gz` with a manifest (rows + SHA-256 per table, payload hash, gzip hash).
**Destinations:** (1) private Supabase Storage bucket `sindhu-backups` when `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` are set on Render (OWNER step: create the private bucket first); (2) table `m1_backups` in the same database (always on); (3) laptop folder `backups/` (git-ignored) when run locally. Retention: last 8 of each. A Telegram message follows every backup; the last backup shows in `/api/system/health`.
**Honest limit:** a copy inside the same database is not a disaster backup. The Storage bucket or the laptop pull is.
**Restore check (dry run):** `GET /api/backup/restore-check` or `m1_backup.restore_check(blob)` verifies every checksum and loads each table into an in-memory SQLite database to compare row counts. It never writes to live tables.
**Local pull:** with DATABASE_URL pointing at the cloud database, run `python -c "from paper_trading import m1_backup; print(m1_backup.run_backup(kind='manual')['restore_check'])"`.
