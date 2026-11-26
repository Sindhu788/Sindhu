# APK fix + CI emulator gate: notes (state file: state_apk.json)

## Startup path before the fix (v1.2.0 / 1.2.1), everything before the first usable screen
1. `main()` awaits Hive cache open + SharedPreferences (no time limit).
2. `LockGate` covers the whole app until the lock controller has read secure storage (no time limit; blank cover if it never answers).
3. Splash `_start()`: `Api.wake()` loops /meta for up to 90 s; each try = connect 20 s + receive 45 s + 3 retries with 1/2/4 s backoff, so one try can take over a minute. Then reads the token store (no limit), then goes to /home or /pair.
4. Every request: `AuthInterceptor` awaits the token store (no limit).
5. Background at start: /app_version (update check), /flags, crash reporter (20 s).
Hypothesis: a free server that sleeps (Render) or is unreachable keeps the splash for minutes; secure storage that never answers would freeze it forever. Both are UNVERIFIED on the real phone; the emulator gate (scenario B = 503 server) is built to reproduce the first.

## Fix
`mobile/lib/core/startup.dart` (limits: network 8 s, storage 2 s, splash 3 s; `withDeadline`; `ServerStatus` background ping), splash no longer waits for the server, per-call timeout without retries for startup calls, bounded cache/lock/token reads, calm "server waking / offline" note on the pairing screen. Tests: `mobile/test/startup_test.dart`.

## Deviations from the prompt (honest list)
- Worktree was first created as master-run-p5-ci and then re-added at apk-ci (same branch); the old folder is detached and unused.
- Added `scripts/neutral_scan.py` + `config/neutral_lexicon.yaml` (copies from the integration branch, plus an `--only` flag) so the release job can scan the launcher label, native strings and splash.
- On the owner's explicit chat instruction ("tum karo sab kuch") the assistant pushed the phone-test tag `mobile-phonetest-v1.2.2` (signed APK, not gated). The official tag mobile-v1.2.1 was not touched. Nothing was copied to D:\sindhu_releases.

## Final result (26 Nov 2026)
Gate PASS on a0b2457. Root causes and limits: evidence/P16_CI/REPORT.md.

## Phone-test APK 1.2.3 (26 Nov 2026)
Tag `mobile-phonetest-v1.2.3` (commit `ea11896`). APK in `D:/SINDHU_HUB/14_PhoneTest/1.2.3/`; checksum matches; same signing certificate as 1.2.2. The signed APK was not run on any emulator or phone. The emulator gate result for `ea11896` was not published yet at 17:40 UTC.
A phone-test tag no longer reruns the emulator gate (the branch push of the same commit runs it).
Open fault (not fixed): the CI step "Verify signature" prints no signer lines into `signature.txt` and a failure there is hidden by the pipe (same step shape in the `release` job). Fix before relying on it for a release.

Update 18:27 UTC: still no gate evidence for `ea11896` after 2 hours: result UNKNOWN, reason unknown (Actions page not readable from here). `mobile/` differs from the gated `a0b2457` only in the version strings. Owner: open GitHub Actions and Billing.
