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

## Mobile P2 (2026-11-19)
| # | decision | reason | how to change |
|---|---|---|---|
| 13 | RLS on all 78 public tables + REVOKE ALL from anon/authenticated + default privileges for future tables; no policies; never FORCE | app connects as `postgres` (owner, BYPASSRLS); nothing uses the Data API; anon could read login sessions | `sql/rls_v2_rollback.sql` |
| 14 | Hinglish = locale `en_IN` (not `hi`) | Material system texts stay English instead of Devanagari | `lib/l10n/app_en_IN.arb` |
| 15 | Typed models hand-written (no freezed/json_serializable code generation) | tolerant parsing of a changing server; no build_runner step | `lib/data/models.dart` |
| 16 | Charts: fl_chart 1.3.1 (line, bar, candlestick, pinch-zoom/pan) | well maintained, one package for all chart types | `pubspec.yaml` |
| 17 | Offline cache: hive_ce (no hive_ce_flutter) + path_provider | hive_ce_flutter pulled a shader package that the laptop cannot compile | `lib/core/cache.dart` |
| 18 | No certificate pinning | Render rotates its TLS certificates; a pin would lock the app out after a rotation | add pinning only with a backup pin + update path |
| 19 | Screenshot blocking (FLAG_SECURE) off by default, toggle in Settings | owner needs book screenshots | Settings |
| 20 | Tests, goldens, screenshots and builds run on GitHub Actions | Smart App Control blocks Flutter native tools on the laptop; security is not changed | `.github/workflows/mobile.yml` |
| 21 | Release only on tag `mobile-v*`; workflow_dispatch not used | dispatch needs the workflow on main, which we never touch | MOBILE_RELEASE.md |
| 22 | Slow screens (School, results, lab) never compute inside a request; "warming" answer + stale-while-refresh | School takes ~3 min cold on the free server | `sindhu_web/api/mobile_v1.py` |
| 23 | `material.dart` kept although Flutter 3.50 marks it deprecated (info only) | third-party widgets (charts) still depend on it | migrate to material_ui later |
| 24 | Home badge test injects its own alert | the live fixture has 0 open alerts; the badge path still needs a test | `mobile/test/screens_test.dart` |
| 25 | Splash screenshot captured while "waking" | splash navigates with the app router; the golden test has none. Also fixed a real bug: splash no longer uses `ref` after it is closed | `splash_screen.dart` |
| 26 | CI frees runner disk first (dotnet, ghc, CodeQL removed on the runner only) | Flutter + Android SDK + cache filled the 14 GB runner disk | `mobile.yml` |
| 27 | Keystore secret decoded with only base64 characters kept | the secret set from Windows PowerShell did not decode; same secret value, no rotation | `mobile.yml` |
| 28 | Tag `mobile-v0.2.0` moved once (6e61453 -> 6df091f) | first tag run failed at signing and produced nothing; no release ever existed on the old commit | MOBILE_RELEASE.md |
| 29 | Known small bug left for 0.2.1: Home "Market gate" row shows the system state | /home has no separate regime field yet; harmless text duplication | next prompt |
