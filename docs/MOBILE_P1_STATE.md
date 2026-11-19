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
- After tests (mobile1/main): **3547 passed, 4 skipped, 0 failed** (+27 new in tests/test_mobile_p1.py).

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
| G toolchain/app | IN PROGRESS | flutter test pass; debug/release build running; emulator image downloading |
| H Play groundwork | DONE (prepared) | keystore made, /privacy, PLAY_STORE_PLAN.md; nothing submitted |
| I tests | DONE | see counts above |
| J deploy | PENDING | waiting for first live tracker record before restart |
| K docs/report | IN PROGRESS | |
