# How a SINDHU app release is made (Mobile P2)

Why in the cloud: Windows Smart App Control on the owner's laptop blocks Flutter's native build/test tools
(`gen_snapshot.exe`, `font-subset.exe`, `impellerc.exe`). We do NOT change Windows security, so tests and builds run on GitHub Actions.

## Pipeline: `.github/workflows/mobile.yml`
| trigger | what runs | secrets |
|---|---|---|
| push to `codex/trading-intelligence` touching `mobile/**` | `flutter analyze`, all tests except goldens, golden + screenshot images (artifact), debug APK (artifact, 7 days) | none |
| push of a tag `mobile-v*` | the same checks, then signed **release AAB** (Play) + signed **release APK** (phone), obfuscated, debug symbols split off, `apksigner` signature print, secret scan of the built files, `SHA256SUMS.txt` (artifact, 30 days) | 4 below |
Least privilege: `permissions: contents: read`. Every action is pinned to an exact commit SHA. Secrets are never echoed; the
keystore is written to the runner's temp folder and deleted in an `always()` step. Nothing is published anywhere.

## Secrets (repository secrets, names only)
| name | what it is |
|---|---|
| SINDHU_UPLOAD_KEYSTORE_B64 | base64 of `D:\sindhu_keys\sindhu-upload.jks` (the UPLOAD key; Play App Signing keeps the real app key) |
| SINDHU_KEYSTORE_PASSWORD | store password from `D:\sindhu_keys\key.properties` |
| SINDHU_KEY_PASSWORD | key password from the same file |
| SINDHU_KEY_ALIAS | key alias (`upload`) |
Upload-key certificate SHA-256 (public, safe to share): `92:2C:42:81:FA:24:3D:FB:CC:62:AE:AB:B7:B8:BD:91:89:80:0A:43:44:27:41:AD:F9:5C:A1:27:7B:F3:40:DD`

## Making a release (one command after a one-time `gh auth login`)
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File D:\sindhu_m2\scripts\m2_release.ps1 -Version 0.2.0
```
It sets the 4 secrets from `D:\sindhu_keys` (stdin only, temp file zero-wiped), pushes tag `mobile-v0.2.0`, watches the run,
downloads the files to `D:\sindhu_releases\0.2.0\`, checks every SHA-256 and compares the build's signing fingerprint with the
local upload key. Bump `version:` in `mobile/pubspec.yaml` (e.g. `0.2.1+3`) before each new release; the versionCode (+N) must grow.

## Rolling back
- Phone: install the previous APK from `D:\sindhu_releases\<old version>\` (Android allows it only with the same signing key; uninstall first if the versionCode is lower).
- Play (later): Play Console > release > halt rollout, then upload the older AAB with a HIGHER versionCode (Play never accepts a lower one).
- Server: the app only reads; a server rollback is a normal `git revert` on `codex/trading-intelligence`.

## Release 1.0.0 (Mobile P3, 20 Nov 2026)
Tag `mobile-v1.0.0` -> `c798d25`, run 44629022189 (check 13m17s + release 7m47s, both green, first try). Files in
`D:\sindhu_releases\1.0.0\`: APK 56,832,288 B (SHA-256 fb7282235c4b...367714a1a), AAB 56,010,042 B (SHA-256 c78688a03644...24a3378a83),
SHA256SUMS.txt OK on the laptop, apksigner "Verifies" (v2) on the laptop, certificate SHA-256 = the upload key above. New in the
workflow: the built manifest is checked for cleartext traffic. `/app_version` now says latest 1.0.0, min supported 0.1.0.
