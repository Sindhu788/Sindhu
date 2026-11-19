# MOBILE P2 state (resume file)

Worktree `D:\sindhu_m2`, branch `mobile2/main`; deploy = merge into `D:\sindhu_h1`, push `codex/trading-intelligence` (never main).
Long jobs: Terminal-panel tabs. Push helper (github.com is flaky here): `scripts/m2_push_retry.ps1`.

## Preflight (2026-11-19)
- Live commit 019d503. MAIN_WALLET: cash 100.00, epoch 2, 0 open, 66 closed. (End: identical.)
- Baseline Python suite: **3553 passed, 4 skipped, 0 failed**. Flutter baseline (P1 app): 2/2.

## Parts
| part | status | note |
|---|---|---|
| A release pipeline | **BLOCKED (gh login)** | gh 2.105.0 installed (checksum ok). Device login failed 3x: GitHub's token endpoint timed out on this network. Workflow + one-command release script ready (`scripts/m2_release.ps1`). |
| B RLS lock-down | **DONE, live verified** | 78/78 RLS on, 0 anon grants, advisor ERROR gone, app writes fine, rollback SQL ready |
| C architecture | DONE | Riverpod, go_router (5-tab shell), dio + Auth/Retry interceptors, ETag + Hive offline cache, error model, ARB EN/Hinglish, isolates for big JSON |
| D screens | DONE (code) | 17 screens, all states; NOT run on a device in P2 (see G/H) |
| E charts | DONE (code) | fl_chart line/bar/candlestick, zoom/pan, tooltips, range chips, TalkBack summary |
| F polish/a11y | DONE (code) | tokens, haptics, skeletons, 1.3x font clamp, 360 dp layout tests |
| G app security | DONE (code) | secure storage, refresh + re-pair, HTTPS only, no pinning (decision 18), FLAG_SECURE toggle, release R8 + obfuscate; APK secret scan runs in CI |
| H performance | NOT VERIFIED | needs a built app; local builds blocked by Smart App Control |
| I tests | PARTIAL | server: P1+P2 mobile tests 41/41 x3; full suite see below. Flutter tests written (unit, API, every screen, goldens, screenshots) but run only in CI (results need gh login) |
| J server + live verify | DONE | deploys a14ab93 + 1a3a76f live; all mobile endpoints 401/200 verified; test devices revoked |
| K docs/screenshots | PARTIAL | docs done; screenshots are produced by CI (artifact) and need gh to download |

## Blockers found (not changeable by me)
1. Windows Smart App Control (now fully ON) blocks Flutter's `gen_snapshot`, `font-subset` and `impellerc`: no local flutter test/build. Decision: CI.
2. github.com token endpoint times out from this network: gh login fails; pushes eventually succeed with retries.
