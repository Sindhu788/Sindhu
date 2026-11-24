# SINDHU reliability (NX N5) - 21 Nov 2026

PAPER ONLY. Goal: the free server sleeps and wakes; nothing wrong must happen while it sleeps, and the owner must see a problem in plain words.

## 1. What happens today when the server sleeps (3-hour sleep)
| Piece | Behaviour | Test |
|---|---|---|
| Scan engine | No scans while asleep. On wake it scans normally on **fresh** data. Missed windows are **never replayed** with stale prices (decision GGM-D3, `docs/RESEARCH_DECISIONS.md`) | `tests/test_nx_reliability.py::test_three_hour_sleep_is_logged_once_and_never_replayed` |
| Gap log | `ggm_jobs.scan_gaps` logs each gap once (key = gap start); alert in Hinglish | same test (idempotent) |
| Scan overlap | `PaperTradingEngine._scan_lock`: a second scan is refused ("duplicate scan refused") | `test_scan_lock_refuses_overlapping_scan` |
| Duplicate trades | Signal fingerprint + `guards.reserve(book, exchange, symbol)` already stop the same entry twice (existing tests: `test_multi_strategy_independence.py`) | existing |
| Late scans | A scan started after a gap longer than 25 min is tagged `late_scan` in the catch-up log | `test_late_tag_*`, `test_trigger_after_sleep_*` |
| Forward tracker (S-A-vt) | Its own missed-day backfill (`m1_watch.backfill_missing`) fills a missed daily record - unchanged | existing |

## 2. The external trigger (recommended: stop relying on a sleeping server)
`POST|GET /internal/nx/scan-trigger` with header `X-Sindhu-Cron: <SINDHU_CRON_SECRET>` (same secret as `/internal/heartbeat`).
* Flag `nx_scan_trigger` is **OFF by default** (it changes behaviour). Turn it on only after the scheduler below is set up (env `SINDHU_FLAG_NX_SCAN_TRIGGER=on` on Render, or a `grand_flags` row).
* The call itself wakes the server. It is **idempotent per 5-minute slot**: calling twice in one slot = one scan at most.
* It never starts a stopped engine, never skips the kill switch / safe start / feed guard / data-quality / cross-check gates. It only asks the running engine for one normal tick; the scan lock refuses overlaps.
* Wrong or missing secret = neutral 404 (tested). Flag OFF = `{"status":"disabled"}` and nothing runs (tested).
* Result `status`: `started | recent_scan | scan_in_progress | duplicate_slot | engine_not_running | disabled`.

### Scheduler options (cheapest first) - owner decision, nothing here costs money
1. **Cloudflare Workers Cron (primary)** - free plan, cron trigger every 5 minutes calls the URL with the secret header. Most reliable of the free choices.
2. **Supabase pg_cron + pg_net (backup)** - runs inside our own Supabase project (`net.http_post(...)` every 5 minutes). Same URL and header. Two schedulers are safe because of the slot idempotency.
3. **Healthchecks.io (watchdog, not a trigger)** - the daily heartbeat (below) can ping it; if no ping arrives, Healthchecks e-mails/Telegrams the owner. Catches "the whole server is dead".
4. **GitHub Actions** - only for nightly jobs (cron drifts by 5-30 min and can be delayed; not for 5-minute scans).
5. **Oracle Cloud free VM** - **risky**: accounts get reclaimed/suspended without notice and need a card; not recommended as the only runner.
6. **Render paid plan (about 7 USD/month)** - the server never sleeps. Owner decision; the cleanest fix. If chosen, the trigger becomes optional.
Click-by-click steps for 1-3: `docs/OWNER_TODO.md` (NX-4). I cannot create these accounts for you.

## 3. Daily heartbeat (Telegram, Hinglish)
Flag `nx_heartbeat` (ON, read-only message). Once per UTC day after 03:00 UTC (08:00 PKT) from the GGM tick: last scan age, scans in 24 h, feed-guard state, research daily-data age. Says "sab theek hai" or "dhyan do: ...". An **empty scan log counts as a problem**, never a silent OK (`test_heartbeat_flags_a_problem_in_plain_hinglish`). Not sent under pytest. Delivery needs the Telegram credentials on Render (already set there for existing alerts).

## 4. Safe stop (what happens when things break)
| Failure | Result | Test |
|---|---|---|
| Data stale / feed frozen | New entries paused; auto-resume after 2 fresh checks; open positions keep their stops | `test_stale_feed_pauses_new_entries_and_resumes_by_itself` |
| Exchange unreachable | Counts as no data -> entries paused | `test_exchange_failure_pauses_entries` |
| Paused feed + an entry attempt | `_open_if_allowed` rejects, logs the reason, opens nothing | `test_open_is_rejected_while_feed_is_paused` |
| Database down | Watcher records `db_ok=False`, does not read DB size, never crashes | `test_database_outage_never_crashes_the_watcher` |
| 3 failed scans in a row | Owner alert `scan_failed`; recovery resets the streak | `test_failed_scans_then_recovery_resets_the_streak` |
Live behaviour of these under a real outage: **NOT VERIFIED** (only unit/integration tests; a real outage was not induced - it would risk MAIN).

## 5. Cold-start screens
* Mobile splash (`mobile/lib/features/splash/splash_screen.dart`): up to 90 s calm progress, never a raw error; FAQ text "Server jaag raha hai. Kyun?".
* Demo web (`demo_web/static/app.js`): "Waking up the lab... (first visit can take up to a minute)".
Checked by reading the code and strings, **not** by a live phone run.

## 6. Nightly encrypted local backup of Supabase
`scripts/pc/db_backup.py` (psycopg `COPY` binary, gzip, Fernet-encrypted tar, one file per night in `D:\SINDHU_HUB\5_Backups\db_nightly`).
* `backup` is read-only on the DB. `drill` restores the newest file into a **scratch schema** `restore_drill_<time>`, compares every table's row count with the manifest, then drops that schema. It never touches `public`.
* Key: `C:\Users\<you>\.sindhu\backup.key` (created on first run; **copy it to the USB**, without it a backup cannot be opened). DB URL: `%USERPROFILE%\.sindhu\db.env` (`DATABASE_URL=...`). Neither is ever printed, committed or sent.
* Schedule: `scripts/pc/register_backup_task.ps1` (no admin needed, 03:30 daily).
* Status: encryption round trip **VERIFIED** (`selftest ok`); live backup + restore drill **NOT VERIFIED** - this PC has no `DATABASE_URL` (owner step NX-5). The server also keeps its own weekly backup (`m1_backup`).

## 7. MASTER RUN P8: ready-to-use kit (NOT applied to production, owner steps only)
Everything below is a file on branch `codex/master-run-P8`; nothing was created in Cloudflare, Supabase or Healthchecks by this run. Secrets are only variable names.

| Piece | File | Owner steps |
|---|---|---|
| Free Cloudflare cron trigger (every 5 min, wakes the server) | `ops/reliability/cloudflare_worker_cron.js` | Cloudflare > Workers > create Worker, paste file, add variable `SINDHU_BASE_URL` and secret `SINDHU_CRON_SECRET`, Triggers > Cron `*/5 * * * *`. Then turn the flag on: Render env `SINDHU_FLAG_NX_SCAN_TRIGGER=on` |
| Supabase pg_cron backup trigger + nightly in-DB copy (7 days) | `ops/reliability/supabase_pg_cron.sql` | Supabase SQL editor: store the two values with `vault.create_secret(...)` (the file shows how, values are not in it), then run the file. Stop with the two `cron.unschedule` lines at its end |
| Idempotent scan with catch-up | already live: slot idempotency in `/internal/nx/scan-trigger`, scan lock, `late_scan` tag, gap log (sections 1-2). Missed windows are never replayed on stale prices (decision GGM-D3) | none |
| Healthchecks.io alerts | `ops/reliability/healthchecks_ping.py` (reads `HEALTHCHECKS_PING_URL`; no URL = does nothing) | healthchecks.io: one check, period 1 day, grace 3 h; put its ping URL in `.env.master`; call the script at the end of the nightly backup task (`python ops/reliability/healthchecks_ping.py ok`) |
| Nightly own-DB backup | `scripts/pc/db_backup.py` + `register_backup_task.ps1` (section 6) | needs `DATABASE_URL` in `%USERPROFILE%\.sindhu\db.env` |
| Monthly restore drill | `scripts/pc/db_backup.py drill` (scratch schema, row counts compared, dropped) and the "Restore drill abhi chalao" button on `#/alerts` | first Sunday of the month: run the drill, write the date and result in `docs/OWNER_TODO.md`; copy the key file to the USB again after any key change |
| Safe-stop proof | `tests/test_safe_stop_p8.py` (25 tests: timeout, HTTP 429, malformed JSON, connection reset, stale / NaN / zero / unsorted / duplicate / gapped / future candles, feed pause + auto resume, 3 failed scans = one alert) | none |

Status: Cloudflare Worker and pg_cron SQL are **UNVERIFIED** (not run anywhere; the JS parses, the SQL was read, not executed). The paid-plan option (Render about 7 USD/month, server never sleeps) remains the simplest fix and is the owner's decision.
