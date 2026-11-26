# CI emulator gate (Android app)

Why: this laptop cannot build or run the app (Windows Application Control blocks the Dart tools; no virtualization). So the emulator test runs on
GitHub Actions. An emulator pass does **not** guarantee the owner's real phone (see the list at the end).

## What runs (workflow `.github/workflows/mobile.yml`)
| Job | When | What |
|---|---|---|
| `check` | every mobile push / tag | analyze, unit + widget tests (log kept), goldens, debug APK |
| `emulator-gate` | after `check` | matrix **before** (code of tag `mobile-v1.2.0`) and **after** (this commit). Debug build, Android 34 x86_64 emulator with KVM, demo server on the runner |
| `publish-evidence` | branch `codex/master-run-P5-ci` only | copies results + screenshots (no videos) to branch `codex/master-run-P5-ci-evidence` so the laptop can read them with plain `git fetch` |
| `release` | tag `mobile-v*` only | **needs `emulator-gate` green**; signs AAB + APK; neutral scan of the launcher label, native strings and splash |

Rules kept: no release secret is used or present in `emulator-gate` (debug build, no `key.properties`); the emulator has `-dns-server 127.0.0.1`
so no host name resolves and the production server cannot be reached; the app is built with `--dart-define=SINDHU_ENV=local`
(it talks to `http://10.0.2.2:8000`, the demo server `ci/emulator/mock_server.py`, which only serves the repo's own fixtures in `mobile/test/fixtures`);
the cleartext-allowing manifest (`ci/emulator/debug_manifest.xml`) is copied over the debug manifest **inside this job only**.
The emulator action is pinned by commit SHA (tag v2.37.0, SHA checked with `git ls-remote --tags ... v2.37.0^{}`).

## What the gate checks (`ci/emulator/gate.py`)
Scenario A (demo server up): install; first launch (screenshots at 1, 3, 5, 10 s); set app PIN; pairing screen; pair with the demo code; skip the welcome pages; Home from the demo server;
rotate; back button; kill + restart (still paired, PIN, Home); offline restart (network off + demo server stopped): saved data and the offline message.
Scenario B (server asleep: every answer is 503): fresh data, set PIN; pairing screen with a calm "server waking up" note.
Also: no crash / ANR **of the SINDHU app** (system apps are counted separately), and the in-app `SINDHU_GATE splash_end_ms` line must be <= 5000.
Limits: the splash is judged in-app (5 s). Screen reads use `uiautomator`, which takes several seconds on this emulator, so screen limits are 15 s; the first screen may take up to 120 s (debug JIT build).
Emulator: AOSP image (`target: default`, no Google services), error dialogs hidden, "not responding" boxes of system apps dismissed. Job limit 60 min, emulator step 40 min, gate deadline 20 min.

Output (artifact `emulator-gate-before|after`): `results.md/json`, `shots/*.png`, `contact_sheet.png`, `video/*.mp4` (screen recording segments),
`logcat_summary.txt` (secret-filtered; the raw log is deleted), `server_<label>.log` (method, path, status, time only).
The `before` leg is evidence only (`continue-on-error`): failing there is the finding. The `after` leg fails the job when any check fails, which blocks `release`.

## How to re-run
- Push to branch `codex/master-run-P5-ci` (paths `mobile/**`, `ci/emulator/**`, the workflow), or Actions -> `mobile` -> **Run workflow** (pick the branch). No tag is needed and none is created.
- Results: the run page (job summary), artifacts, or `git fetch origin codex/master-run-P5-ci-evidence` then `git show FETCH_HEAD:evidence/emulator-gate-after/results.md`.
- Release: only the owner pushes the tag `mobile-v*`. Nothing is copied to `D:\sindhu_releases` and nothing is announced as ready until the `after` leg is green.

## Minutes (private repository)
Free plan = 2,000 Linux minutes per month. One gate run is roughly: `check` ~12 min + two emulator legs ~20-25 min each (build ~8 min, boot ~3 min, flows ~8 min)
+ the existing `tests` pytest workflow on every push. Estimate 55-70 min per run; ~25 minutes if only the `after` leg runs (tag push). Cheapest setup already used: one API level,
no AVD snapshot cache, `before` leg skipped on tag pushes. If minutes run short, run the workflow manually instead of on every push.

## What an emulator cannot prove (UNVERIFIED-ON-REAL-PHONE)
- PIN fallback / fingerprint on the real phone (the emulator has no real fingerprint sensor).
- Push token / notifications (push is OFF in this build anyway).
- Xiaomi (MIUI/HyperOS) battery and auto-start rules that can kill or delay the app.
- The real secure-storage (Keystore) timing of the owner's phone, and the real internet / Render cold start.
- The signed release APK itself (the gate runs the DEBUG build; release uses obfuscation and signing).

## Result (26 Nov 2026)
Commit `a0b2457`: after leg PASS, before leg fails as expected (stuck on the splash). Report: `docs/MASTER_RUN/evidence/P16_CI/REPORT.md`.
