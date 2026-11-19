# Mobile decisions taken without the owner (change any time)

| # | decision | reason | how to change |
|---|---|---|---|
| 1 | Scheduler = in-process thread (every 10 min) PLUS protected endpoints `/internal/heartbeat` and `/internal/run-daily` for Supabase pg_cron | A thread cannot run while Render sleeps; a ping wakes it. The secret SINDHU_CRON_SECRET must come from the owner (I never invent secrets); ready SQL in `docs/CRON_SETUP.md` | OWNER step |
| 2 | Alerts go to OWNER_CHAT_ID, else the saved personal chat; "OWNER_CHAT_ID missing" shows in `/api/system/health` | existing behaviour of send_private_message | set OWNER_CHAT_ID on Render |
| 3 | Daily "All OK" at 03:00 UTC = 08:00 PKT; reminders every 6 h | morning check on a phone | constants in `paper_trading/m1_watch.py` |
| 4 | Tracker judged missing only after 01:00 UTC | it writes after 00:02 UTC and needs candle data | `TRACKER_GRACE_MIN` |
| 5 | Backfill only days after the last record, oldest first, max 30, closed candles, logged | same live rules, never edits rows | `backfill_missing()` |
| 6 | Fresh data from 2026-11-05, 1d + 4h, Binance spot, P12 universe | day after the 2026-11-04 cut-off | `m1_fresh.START_DAY` |
| 7 | Backup always lands in the same database too, plus Supabase Storage when keys exist | a backup must exist before you add storage keys | OWNER step |
| 8 | Access token 1 h, refresh 30 days rotating, pairing code 5 min / 5 tries | short-lived, one owner | `mobile_auth.py` constants |
| 9 | applicationId `com.sindhuintelligent.sindhu` | permanent after Play publish. If you own a domain, tell me BEFORE publishing | `mobile/android/app/build.gradle.kts` |
| 10 | Riverpod + go_router + dio | prompt suggestion | n/a |
| 11 | Pairing/admin endpoints use the owner's web session + X-Sindhu-Token | no new weakening | n/a |
| 12 | Toolchain installed user-level in `D:\dev` (JDK 17, Flutter, Android SDK); Android SDK licences accepted for this dev install | no admin rights, no system settings changed | delete `D:\dev` |
