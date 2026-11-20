# Mobile security (simple words)

| danger | what we do |
|---|---|
| **Stolen phone** | Tokens sit in Android Keystore (flutter_secure_storage). Revoke the phone from web Settings > Mobile app or Telegram `/revoke <id>`: it stops working at once. The app is read-only, so even a thief cannot change anything (and nothing here can trade: paper only). |
| **Leaked token** | Access token lives 1 hour. Only SHA-256 hashes are stored on the server; tokens are never logged. Refresh tokens rotate on every use; if an old one is used again the device is revoked automatically (theft signal) and you get a Telegram message. |
| **Brute force** | Pairing code: 6 digits, valid 5 minutes, one use, burnt after 5 wrong tries, only one code valid at a time. 10 bad codes/tokens from one IP in 10 min lock that IP for 15 min + Telegram alert. Per-device 120/min and per-IP 240/min limits. Tokens are 256-bit random, so guessing is impossible. |
| **Replay** | Single-use pairing code, short access token, rotating refresh token, HTTPS only. |
| **Server mix-up** | Demo devices see only synthetic data and never run the real builders. The app cannot reach admin endpoints (those need the owner's web session + X-Sindhu-Token). |

Audit: table `mobile_audit` (device, endpoint, time, status; no payloads).
Existing private access (entry link, access code, guest links, QA link, neutral 404, noindex) is untouched. The only exceptions are `/api/mobile/v1/*` (own bearer token), `/internal/*` (own secret header, neutral 404 otherwise) and `/privacy` (public, Google Play needs it). Unknown paths under them still give the neutral 404.
Secret NAMES only: SINDHU_CRON_SECRET, SINDHU_MOBILE_DEMO, SINDHU_MOBILE_DEMO_CODE, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, SINDHU_EXPECTED_COMMIT.
Demo mode (Play review): off unless `SINDHU_MOBILE_DEMO=on` and `SINDHU_MOBILE_DEMO_CODE` (8+ characters) are both set on Render. Turn it off after review.

## Mobile P3 (20 Nov 2026): owner controls and app lock

| danger | what we do |
|---|---|
| **Phone controls MAIN by mistake or attack** | Server allow-list: only pause/resume of LAB-1..LAB-5, revoke a device, run a health check. MAIN_WALLET (or any other target) -> 403 `main_forbidden`, audited, Telegram note. No order code exists anywhere. |
| **Stolen unlocked phone** | App lock: 6-digit PIN (salted, 20 000-round HMAC-SHA256 hash in Android Keystore storage, never plain text, never logged), optional fingerprint, locks on start and after 60 s in the background. 5 wrong PINs -> 1 min pause, doubling up to 30 min; the counter survives an app restart. Every owner action needs a FRESH PIN/fingerprint even when the app is open. |
| **Stolen control token** | Lives 10 minutes, bound to one device, only its SHA-256 hash is stored, one live token per device. |
| **Double tap / replay** | `Idempotency-Key` header: the same key returns the first answer and runs nothing again (24 h). |
| **Hammering** | 5 control actions per 10 minutes per device -> 429 (audited, Telegram note). |

Honest limit: the server cannot check the PIN itself (it never leaves the phone). `/control/session` trusts the app's fresh re-check
plus a valid device token from the owner's paired phone. A thief would need the unlocked phone AND the PIN.

Secret NAMES added: SINDHU_PUSH_ENABLED, SINDHU_FCM_PROJECT_ID (push stays off until the owner sets up Firebase).

## Security audit (Part G, 20 Nov 2026) - evidence from the live server unless marked
| check | result | evidence |
|---|---|---|
| no token -> 401 (lab, control, push) | PASS | live curl 21:49 UTC: /lab/wallets 401, /control/session 401 |
| bad / junk bearer -> 401 | PASS | live: `Bearer abc'--` -> 401 |
| revoked / expired device token -> 401 | PASS | see Part J (test device revoked, then 401); unit test `test_control_revoke_device_and_demo_is_not_owner` |
| control action without control token -> 403 | PASS | live 21:51 UTC: 403 `control_token_invalid` |
| expired control token / other device's token -> 403 | PASS | unit tests (`test_control_expired_token_and_wrong_device`) |
| non-allow-listed action -> 403 | PASS | live: `delete_wallet` -> 403 `action_not_allowed` |
| MAIN target -> 403 + audit | PASS | live: `lab_pause MAIN_WALLET` -> 403 `main_forbidden`; mobile_audit row `control:lab_pause:MAIN_WALLET 403` |
| rate limit -> 429 | PASS | live: 6th action in 10 min -> 429; audit row 429 |
| injection-style inputs | PASS | live: `/lab/wallets/LAB-1' OR 1=1--` 403, `LAB-1;DROP TABLE wallets` 404, `../../wallets` 404, `%00` 400, `trades?page=1;DROP` 422, `page=-5` clamped (200), junk JSON body 403. All SQL is parameterised (`?` placeholders); LAB ids must match `^LAB-[1-5]$`, device ids `^[0-9a-f]{12}$` |
| no secrets in API answers | PASS | captured live answers (test/fixtures/lab_*.json, app_version.json): 0 hits for token/secret/password; the `mask()` filter removes such keys |
| no secrets in Render logs | PASS | Render log search 21:00-22:06 UTC for eyJ, Bearer, postgres://, sb_secret, service_role, control_token, access_token, refresh_token, BEGIN PRIVATE: 0 hits |
| RLS on every table | PASS | SQL: 86/86 public tables RLS on, 0 anon/authenticated grants |
| anon key cannot read / write | PASS | live REST with the publishable key: 86/86 tables -> 401 (42501 permission denied); insert into lab_wallets -> 401 |
| CORS and headers | PASS (unchanged) | `cloud_runtime/app.py` not changed in P3 (diff 0). Headers: x-frame-options DENY, nosniff, referrer no-referrer, Cache-Control private/no-store. CORS allows `*` since 2026-09-01: bearer-token API, no cookies sent, so no new risk; listed as a risk to tighten later |
| control token hashed at rest | PASS | SQL: mobile_control_tokens.token_hash = 64 hex chars; unit test checks the raw token is absent |
| APK: no secrets inside | see release | release workflow scans the AAB + APK (`mobile.yml`, Part H) |
| APK: HTTPS only, no cleartext | see release | no `usesCleartextTraffic` in any manifest, targetSdk 36 (cleartext off by default); release workflow now dumps the built manifest and fails if cleartext is allowed |
| screenshot block toggle | PASS (code) / NOT VERIFIED on a phone | MainActivity channel `sindhu/secure` unchanged apart from FlutterFragmentActivity |
| app lock cannot be bypassed by back / deep link | PASS (widget tests) / NOT VERIFIED on a phone | LockGate covers the whole router (no touch, no TalkBack, own Overlay); tests: back button keeps the lock screen, covered content not hit-testable |

## Grand plan audit (Q1, 2026-11-20) - PASS / FAIL per check
| # | check | result | evidence |
|---|---|---|---|
| 1 | Auth on every new endpoint (26 GET + 2 POST) | PASS | `tests/test_grand_risk.py::test_every_endpoint_needs_auth` (no token -> 401, bad token -> 401 for all 25 paths) |
| 2 | Demo-scope devices cannot read research / export / notes | PASS | `test_demo_scope_forbidden` (403 demo_forbidden; only /flags allowed) |
| 3 | Rate limits on new endpoints | PASS | same `authed()` as mobile_v1: per-IP 240/min, per-device 120/min, IP lockout after bad tokens |
| 4 | Injection inputs: bad ids, path tricks, SQL-like search, bad note refs / tags, bad prefs | PASS | `test_bad_ids_and_injection`, `test_notes_validation_and_roundtrip`, `test_alert_prefs_validation`; all SQL uses bound parameters |
| 5 | CSV injection in exports | PASS | cells starting with = + - @ are prefixed with ' (`test_csv_export_is_injection_safe`) |
| 6 | No secrets in API answers | PASS | `mask()` drops keys like token/secret/hash/url from every envelope; ledger shows `config_id` instead of `config_hash` |
| 7 | No secrets in the APK | PASS (release CI) | release job string-scan for private keys, store passwords, cron secret, live keys, postgres URLs; demo APK also scanned for server addresses |
| 8 | No secrets in logs | PASS | Render logs 2026-11-19 23:00 -> 2026-11-20 01:42 UTC (all Grand deploys + the live token test): 0 hits for JWT, Bearer, postgres URLs, sb_secret, service_role, access_token (first try at 01:00 got a 503 from the log API; re-run at 01:42) |
| 9 | RLS on all tables | PASS | 91 / 91 public tables RLS on, anon/authenticated grants 0 (SQL, 2026-11-20) |
| 10 | Live anon read test | PASS | publishable key against all 91 tables: 91 x HTTP 401, 0 readable |
| 11 | Demo isolation | PASS | `tests/test_grand_telegram_demo.py` (no INTERNET permission, no server address, no HTTP package, own app id) + demo release job `aapt2` manifest check |
| 12 | Guest expiry / revocation | PASS (with documented limit) | codes expire (tests); tampered / too-long codes refused; offline codes cannot be revoked early (docs/DEMO.md) |
| 13 | Dependency vulnerabilities | PASS | OSV database: 84 pinned Python packages -> 0 known vulnerabilities; 106 Dart/Flutter packages (app + demo) -> 0 |
| 14 | Secret scan of git history | PASS | 669,945 added diff lines, 10 patterns (JWT, private keys, DB URLs with password, live keys, AWS, Telegram, GitHub, Google, Slack): 1 hit = a fake fixture in `tests/test_overnight_quality.py` (redaction test), no real secret |
| 15 | LAB-only risk actions, MAIN shadow | PASS | `test_main_shadow_never_writes`, `test_decay_pauses_lab_only_and_alerts_main` (MAIN fingerprint unchanged) |
| 16 | Telegram owner-only | PASS | new commands and panel buttons from another chat return nothing and change nothing (`test_panel_buttons_and_lab_confirm`, `test_guest_commands_via_telegram`) |
