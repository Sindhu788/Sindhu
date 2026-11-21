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
| 30 | LAB data source = `backtest_runs` stage 'lockbox', newest per strategy; eligibility >= 50 lockbox trades | the lockbox row is the run that carries the recorded verdict of the frozen config; design rows are in-sample | `paper_trading/lab_buckets.py`, docs/LAB_WALLETS.md |
| 31 | New LAB tables are `lab_wallet_positions` / `lab_trades` etc., NOT `lab_positions` | `lab_positions` / `lab_journal` already belong to the older multi-wallet LAB system; reusing them would mix two systems | docs/LAB_WALLETS.md |
| 32 | LAB-5 uses the stored `net_r` (engine costs >= 0.14 %/side), not a re-run at exactly 0.10 % + 0.05 % | per-trade data is not stored with the result; re-running backtests is out of scope and would touch research configs | docs/LAB_WALLETS.md |
| 33 | LAB signals only mirror research positions (existing `multi_wallet.on_offer` / `on_research_close` hooks); both long and short mirrored | prompt rule: reuse existing signal paths, no new strategy logic; a mirror keeps the strategy's own side, stop and target | `lab_buckets.on_signal` |
| 34 | Member risk = its frozen `risk_pct` (1 % for all 42) of the member's sub-allocation | "same risk logic as each strategy's own frozen rules, scaled to its sub-allocation" | `lab_buckets._risk_pct` |
| 35 | Owner role = a non-demo device paired with the owner's one-time code | only the owner can create pairing codes (web login / Telegram); no new role table needed | `mobile_control.is_owner` |
| 36 | The server trusts the app's fresh PIN/biometric re-check for /control/session | the PIN never leaves the phone (by design); the device token + 2-minute freshness + allow-list limit the damage | docs/MOBILE_SECURITY.md |
| 37 | Control actions in one endpoint with an allow-list (`/control/action`) | one place to audit, rate-limit and reject (MAIN -> 403) | `sindhu_web/mobile_control.py` |
| 38 | App lock overlay above the router (own Overlay), not a route | back navigation and deep links cannot reveal or skip it; the app's navigation state is kept while locked | `lock_screen.dart` |
| 39 | PIN hash = 20 000 rounds of HMAC-SHA256 with a random salt (package `crypto`) | no plain PIN anywhere; slows guessing even if storage leaks; no native crypto plugin needed | `core/app_lock.dart` |
| 40 | MainActivity -> FlutterFragmentActivity | required by `local_auth` (fingerprint) | `MainActivity.kt` |
| 41 | Push (Part D) BLOCKED: flag only, no Firebase packages in the build | no Firebase project / config exists; adding firebase packages without `google-services.json` would break the build | OWNER_TODO |
| 42 | Update check: `/app_version` max once per 6 h; never downloads; force screen only below min_supported_version | owner installs APKs by hand (no Play yet) | `core/update_check.dart` |
| 43 | Home "Market gate" now shows the BTC daily-average reading from the MAIN gate's own cache (fixes 29) | read-only peek, no new download or logic; "--" until the gate has read it | `mobile_v1._regime_text` |
| 44 | Screenshots in dark + light x English + Hinglish, named NN_screen_theme_lang | UI review kit (Part M) | `test/screenshots_test.dart` |
| 45 | Lifecycle fix found by test: keep the first background time (Android passes "hidden" again on the way back) | otherwise the 60 s lock never fired | `LockController.onBackground` |

## Grand plan (2026-11-20)
| # | decision | why | where |
|---|---|---|---|
| 46 | Grand screens read answers through a small tolerant map wrapper `J` instead of one model class per endpoint | 20+ new endpoints; a missing field shows "--" instead of crashing | `lib/data/grand.dart` |
| 47 | Remote feature flags from `/flags`, cached on the phone, with local fallbacks (all read-only features ON) | owner can switch a feature off without a new APK | `Flags`, `paper_trading/grand_risk.FLAGS` |
| 48 | Home opens in **Simple mode** (today card, favourites, weather, key tiles); Expert mode shows every section | the owner is not a trader; less on the first screen | `UiPrefs.expert` |
| 49 | Voice summary, home-screen widget, app-icon shortcuts and deep links are done with small native code (TextToSpeech, AppWidgetProvider, shortcuts.xml, intent filter), not plugins | fewer dependencies; on-device TTS only | `MainActivity.kt`, `StatusWidget.kt` |
| 50 | Only new package: `share_plus` (export CSV / PDF to the share sheet). PDFs are made by the server with a tiny built-in writer | no PDF library on the server image | `export.dart`, `mobile_grand.pdf_bytes` |
| 51 | Demo = separate offline Flutter project (Plan B), own app id `.demo`, no INTERNET permission, own SHA-256/HMAC (no packages) | isolation is provable from the manifest; no production secret can be inside | `demo/`, `docs/DEMO.md` |
| 52 | Demo guest-code key is public by design (ships in the APK); codes cannot be revoked early | offline; the demo holds only synthetic data | `paper_trading/demo_guests.py` |
| 53 | Test fixtures for the new endpoints are generated by the server code itself (local TestClient + repo result files) | contract and screens use the real shapes | `test/fixtures/grand_*.json` |
| 54 | Big JSON (> 50 KB) is decoded in an isolate; test fixtures stay under that size | isolates do not run inside widget tests | `core/api.dart decodeJson` |

## GGM Phase 4 (2026-11-21)
| # | decision | why | where |
|---|---|---|---|
| 55 | **View-first audit (M5).** Controls kept in the app, all owner-only behind confirm dialog -> fresh PIN / fingerprint -> server allow-list: (1) pause / resume a LAB research group LAB-1..5, (2) pause / resume ONE strategy inside a LAB wallet (decay-paused needs a second, explicit confirmation because it clears the pause for all LAB wallets), (3) create a custom LAB wallet, (4) change the app PIN (security settings). Not in the app (web only): archive a custom LAB, change limits, exit profiles, simulated shorts, pre-registration, restore drill, kill switch | the phone is for looking; every write that changes how LAB trades, or anything irreversible, stays on the web dashboard with its CSRF token | `features/ggm/ggm_screens.dart`, `core/control.dart`, `sindhu_web/mobile_control.py` |
| 56 | Owner writes from the phone reuse `/control/action` (allow-list `lab_custom_create`, `lab_strategy_pause`, `lab_strategy_resume`), never a new write endpoint | one audited, rate-limited (5 / 10 min), idempotent path; MAIN rejected server-side and client-side | `mobile_control.ALLOWED` |
| 57 | GGM screens read `/api/mobile/v1/ggm/*` through the same `J` wrapper and the same offline cache | offline / flight mode shows the last saved copy with the banner (M4 test) | `data/ggm.dart`, `test/offline_test.dart` |
| 58 | Crash reports go to our own server (`POST /crash`), sanitised twice (app + server): no tokens, e-mails, URL queries or money-like numbers; one report per distinct crash per run; only a hash of the device id is stored | no third-party SDK, no personal or balance data leaves the phone | `core/crash.dart`, `paper_trading/ggm_crash.py` |
| 59 | Cold start: every screen's error state for network / 5xx / warming counts down 15 s and retries by itself (max 6 times), with a manual "Try again" | the free server sleeps; the owner should not have to tap repeatedly | `widgets/common.dart WakeRetryView` |
| 60 | Home widget gets two more lines (forward day + pass count, today's MAIN and LAB P&L separately); widget height 2 cells | M2; MAIN and LAB are never blended | `StatusWidget.kt`, `usability.widgetText` |
| 61 | Devices list shows last seen and marks a device not seen for 30 days as stale (revoke stays the existing control action) | M6 device hygiene | `GET /devices`, `DevicesScreen` |
