# Google Play plan (prepared, NOT submitted)

Checked 2026-11-18 against official pages:
- Target API: "Starting August 31 2026: New apps and app updates must target Android 16 (API level 36) or higher" (developer.android.com/google/play/requirements/target-sdk). The app targets/compiles **API 36**; minSdk 24.
- New personal developer accounts (created after 13 Nov 2023): a **closed test with at least 12 testers opted in for 14 continuous days** before production access can be requested (support.google.com/googleplay/android-developer/answer/14151465).

## Owner steps (in order)
1. Create the Play Console developer account yourself (one-time fee; identity verification). I do not sign up or pay.
2. Back up the upload keystore (see OWNER_TODO): losing it = you cannot update the app.
3. Create the app in Play Console: name SINDHU, default language English, App (not game), Free.
4. Internal testing first (you only), then a closed test with 12+ testers for 14 days (family/friends phones; they just install and keep it).
5. Fill the forms below, upload the release AAB, submit for review only when you decide.

## Store listing draft (English)
- **Short description (80):** Private research dashboard for paper-trading experiments. Read only.
- **Full description:** SINDHU is a private, owner-only research companion. It shows the results of the owner's paper-trading (simulated) experiments: system health, simulated wallets, research verdicts and a learning section. It cannot trade, has no exchange connection, holds no money and gives no financial advice. A phone is paired with a one-time code from the owner's own dashboard. Languages: English and Hinglish.
- **Category:** Education (second choice: Tools). Not Finance: there is no financial service.
- **Contact e-mail:** owner adds one (shown publicly).
- **Privacy policy URL:** https://sindhu-cloud-1.onrender.com/privacy (public, no login).
- **Graphics:** icon 512 (from `mobile/assets/brand/icon_full.png`), feature graphic 1024x500 (`feature_graphic.png`), 2-8 phone screenshots.
- **Screenshot list:** splash, pairing, connected/health; in Prompt 2: home, wallets, Portfolio Lab, School. Use DEMO mode so no real numbers appear.

## Data safety answers (draft)
- Data collected: **Device or other IDs: No.** App activity: the server logs which screen was loaded (app functionality, not shared, not for ads). User-entered: device name (app functionality).
- Data shared with third parties: **No.** Sold: **No.** Encrypted in transit: **Yes (HTTPS).** Deletion: owner can revoke and delete the device record.
- No location, contacts, photos, health, financial account, messages, ads ID.

## Content rating / policy notes
- IARC questionnaire: no violence, no user content sharing, no gambling, no real-money features -> expected "Everyone".
- Financial features declaration (Play asks every app): **none** (no trading, loans, crypto wallet, exchange or payments). The app only displays research numbers marked PAPER.
- Crypto policy: Play rules for crypto exchanges/wallets need licences; they do not apply because the app offers no exchange, wallet, mining or token sale. Keep all wording "paper / simulated / research" and never suggest profits. No "investment advice" language.
- Ads: none. Target audience: 18+ (owner only).
- App access for reviewers: Play requires working sign-in details. Use **demo mode**: set `SINDHU_MOBILE_DEMO=on` and `SINDHU_MOBILE_DEMO_CODE` on Render only during review; give the reviewer the demo code in Play Console "App access". The demo device sees synthetic data only. Turn demo off after approval.

## Build
- Release build: `flutter build appbundle --release` (R8 minify + resource shrink on, no debug logging). versionCode/versionName from `pubspec.yaml` (`0.1.0+1`).
- Signing: `mobile/android/key.properties` (git-ignored) points to the upload keystore OUTSIDE the repo. Play App Signing keeps the real app key.

## Release build: where it can run (found 2026-11-19)
- On this laptop the **debug APK builds**, but the **release AAB is blocked by Windows Application Control (Smart App Control)**: it refuses Flutter's unsigned release tools `gen_snapshot.exe` and `font-subset.exe`. I did not change that security setting.
- Option A (recommended, no laptop change): GitHub Actions workflow `.github/workflows/mobile-release.yml`, MANUAL only. Add repository secrets `UPLOAD_KEYSTORE_B64` (base64 of `D:\sindhu_keys\sindhu-upload.jks`) and `UPLOAD_KEYSTORE_PASSWORD`, then Actions > "mobile release" > Run workflow. The AAB appears as a 7-day artifact. Nothing is published.
- Option B: you decide whether to allow those two Flutter tools in Windows Security (your choice; I will not do it).

## Mobile P3 update (20 Nov 2026) - still NOT submitted
- Version 1.0.0 (build 3), same app id `com.sindhuintelligent.sindhu`, same upload key.
- New permission: `USE_BIOMETRIC` (from local_auth, for the optional fingerprint unlock). Declare it as "app functionality / security".
- Data safety form: unchanged. The PIN and fingerprint never leave the phone; no new data is collected or shared. Owner controls send
  only the action name and target (e.g. "lab_pause LAB-4") to the owner's own server.
- Owner actions exist (pause/resume a LAB research wallet, revoke a device, health check). For review, the demo mode still shows
  only synthetic data and cannot open a control session (demo devices are not owners).
- Push notifications are off (no Firebase), so no notification permission prompt yet.
- Nothing was uploaded to Play. Submission stays an owner decision.
