# APK startup fix + CI emulator gate: report (26 Nov 2026)

**Result: the emulator gate PASSED for commit `a0b2457`** (run https://github.com/Sindhu788/Sindhu/actions/runs/45843219295).
**An emulator pass does not guarantee that the app works on the owner's real phone.** Nothing has been released, nothing was copied to `D:\sindhu_releases`, no release tag was pushed.

Evidence in this folder: `contact_sheet.png`, `results_before.md`, `results_after.md`. Full evidence: branch `codex/master-run-P5-ci-evidence`. Screen recordings and the build log are in the run's artifacts `emulator-gate-before` / `emulator-gate-after` (kept 14 days). The recordings were not opened from this laptop: UNVERIFIED.

## Before / after (same emulator: Android 34 x86_64, AOSP image, debug build, demo server only)

| Check | Before (v1.2.0 code) | After (`a0b2457`) |
|---|---|---|
| install | pass | pass |
| first launch reaches the PIN screen | FAIL: still on the splash after 120 s | pass, 17.9 s from tap |
| set PIN, pairing screen | FAIL (never reached) | pass, 5.2 s screen read |
| pair, Home on demo data only | not reached | pass (demo server log has the Home request) |
| rotate / back button | not reached | pass / pass |
| kill and restart: still paired, PIN, Home | not reached | pass, 8.9 s from the PIN screen |
| offline restart: saved data + offline message | not reached | pass, message 3.1 s after Home |
| sleeping server (503): splash ends, pairing, calm "waking up" note | FAIL (never reached) | pass |
| crash / ANR of the SINDHU app | 0 lines | 0 lines |
| splash end measured inside the app | no line (old code) | 3.6, 2.9, 2.1, 3.2 s (gate limit 5 s) |

## Root cause

**Splash hang: REPRODUCED on the emulator, UNCONFIRMED on the owner's phone.** In the before leg `main()` calls `getApplicationSupportDirectory()`; `path_provider_android` 2.3.1 (with `jni` 1.2.0) throws
`java.lang.ClassNotFoundException: Didn't find class "Landroid/content/Context;"`. The error is not caught, `runApp` is never reached, so the native splash stays forever.
Fix: `path_provider_android` pinned to 2.2.23 in `mobile/pubspec.yaml`, the cache open is wrapped in a deadline, startup network calls give up after 8 s, the splash no longer waits for the server.

**Two more faults the gate found after that (both fixed, unit tests added):**
1. A slow secure storage: the splash gave up on the token after 2 s and left a paired phone on the pairing screen. It now keeps waiting and opens Home when the storage answers.
2. Same cause in the PIN lock: after 3 s it assumed there was no PIN and showed "Choose a 6-digit PIN" after every restart. It now waits (covered, logo shown) up to 20 s, and a new PIN never overwrites a stored one.

Unit and widget tests: all passed in the `check` job. Analyzer: passed (info-level notes only). `scripts/neutral_scan.py`: exit 0 (image OCR skipped, no engine). Branding assets were not changed by this work.

## Honest limits of this gate

- The build is DEBUG (JIT) on a 2-CPU runner. From tap to first screen takes about 17 s there; this was not measured on a phone with a release build.
- Target "splash at most 3 s": in-app values were 2.1 to 3.6 s, so two of four launches were above 3 s (all under the 5 s fail limit).
- Screen checks use a 15 s limit, not 5 s, because one screen read on the emulator takes several seconds. The 5 s limit applies to the in-app splash measurement.
- The gate needed several corrections of its own before it could judge the app (system dialogs, keypad labels, welcome pages, timeouts). The final run is the only fully green one and has run once, so flakiness is UNVERIFIED.
- The signed release APK itself was not tested.

## UNVERIFIED ON A REAL PHONE
- PIN fallback and fingerprint.
- Push token and notifications (push is off in this build).
- Xiaomi (MIUI / HyperOS) battery and auto-start rules.
- Real secure-storage timing, real internet and Render cold start.
- Whether the owner's phone was failing for the same reason as the emulator.
- The signed, obfuscated release build.

## Observation for the owner (not changed)
The app's own texts on the pairing screen and welcome pages say "Paper only: no real money, no orders" and "A paper-trading research system". The neutral scan covers the launcher label, native strings, splash and web pre-login pages, not these in-app texts. If the pairing screen should be neutral too, that is a small follow-up.

## Owner steps
1. Say whether a new phone-test APK should be built (the 1.2.2 phone-test APK does **not** contain these fixes; do not use it).
2. Install it on the phone and report: does it get past the logo, pair, and still open after closing and reopening?
3. Only then push the release tag yourself.
4. Check GitHub -> Settings -> Billing: this work used many Actions runs (rough estimate 600 to 900 of the 2,000 free minutes per month; UNVERIFIED).
