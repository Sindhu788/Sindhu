# MOBILE P1 state (resume file)

Worktree `D:\sindhu_m1`, branch `mobile1/main` (from a1aafbd). Deploy = merge into `D:\sindhu_h1` and push to `codex/trading-intelligence`. NEVER main.
Toolchain: `D:\dev` (jdk17, flutter 3.50.0, android-sdk). Upload keystore: `D:\sindhu_keys` (outside repo). Long jobs run in Terminal-panel tabs (Claude background jobs die when a session ends).

## Preflight (2026-11-18)
- Branch codex/trading-intelligence = a1aafbd (origin same). Live deploy a1aafbd (P13).
- Local SINDHU engine OFF: no local server/engine process (only pytest was running). Render is the only runner.
- Shadow tracker: daemon thread in the Render process (90 s after start, then every 30 min; once per UTC day after 00:02). Cannot run while Render free sleeps. Supabase `p13_shadow` had 0 rows (first record due 2026-11-19).
- Supabase extensions: no pg_cron / pg_net (owner step in docs/CRON_SETUP.md).
- MAIN_WALLET before: cash 100.00, epoch 2, 0 open, 66 closed.
- Baseline tests (deploy worktree a1aafbd): **3520 passed, 4 skipped, 0 failed** (66 min).
- After tests (mobile1/main, commit with ETag fix): **3552 passed, 4 skipped, 0 failed** (tests/test_mobile_p1.py: 33 tests incl. the last slow-screen change, run separately).

## Parts
| part | status | note |
|---|---|---|
| 0 preflight | DONE | |
| A heartbeat/alerts/backfill/health | DONE (code+tests) | in-process thread + /internal endpoints; cron needs owner secret |
| B fresh data + seal | DONE (code+tests) | live first rows: see J |
| C backup + restore check | DONE (code+tests) | Storage bucket needs owner keys |
| D mobile API v1 | DONE (code+tests) | |
| E pairing/device auth | DONE (code+tests) | web Settings > Mobile app, Telegram /devices /revoke |
| F brand/design | DONE | mobile/assets/brand, Inter bundled, tokens |
| G toolchain/app | DONE (release AAB BLOCKED locally) | flutter doctor: Android toolchain OK (SDK 36, JDK 17, emulator 37.2). Debug APK built, installed on emulator, paired with live server, /me + /system/health shown. Release AAB blocked by Windows Application Control (owner decision); manual GitHub Actions workflow prepared |
| H Play groundwork | DONE (prepared) | keystore made, /privacy, PLAY_STORE_PLAN.md; nothing submitted |
| I tests | DONE | see counts above |
| J deploy | DONE | b750dd6 -> 0bdf749 -> 84a7e56 -> aa917e5 (live) |
| K docs/report | DONE | |

## Found and fixed during P1
- P13 shadow tracker had NEVER recorded: Render is in Oregon (US) and api.binance.com answers 451 to US addresses; the error was swallowed. Now reads identical Binance spot candles from data-api.binance.vision (verified identical). First live record 2026-11-19 00:53 UTC.
- ETag behind Render's gzip proxy became weak (W/"..."): fixed, live 304 verified.
- School builder takes ~3 min cold on the free server: slow screens are now never computed inside a request (stale-while-refresh, "warming" answer).

## Live verification (2026-11-19 UTC)
see final report table in the chat; MAIN after: cash 100.00, epoch 2, 0 open, 66 closed (unchanged).
| check | result | status |
|---|---|---|
| new routes in cloud_runtime/app.py, live | /api/mobile/v1/* 401 without token; /meta 200; unknown 404 | VERIFIED |
| 200 with paired test device | all 12 GET endpoints 200 (emulator + curl device) | VERIFIED |
| /privacy public | 200, noindex header | VERIFIED |
| heartbeat + health | tick every 10 min, 5/5 checks OK, 0 open alerts | VERIFIED |
| fresh data first rows + seal | 70/75 coins, 6,860 candles, 0 conflicts; seal = code + test (no live unseal attempt) | VERIFIED (seal by test) |
| backup + restore check | initial backup 25 tables 540 KB, gzip sha256 + size match in DB; full restore dry-run tested locally | VERIFIED (live checksum), restore dry-run by test |
| ETag 304 live | 304 | VERIFIED |
| new ERROR logs | heartbeat error check = OK (no new ERROR lines); Render log viewer not used (workspace choice is the owner's) | PARTLY VERIFIED |
| MAIN unchanged | cash 100.00, epoch 2, 0 open, 66 closed | VERIFIED |
| test devices revoked | both revoked, old token 401 | VERIFIED |
| web Settings > Mobile app page | JS syntax + asset tests pass; not clicked live (needs your login) | NOT VERIFIED live |
| Telegram alerts actually delivered | depends on OWNER_CHAT_ID / bot; not observed | NOT VERIFIED |
