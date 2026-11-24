# P5 summary: Android app v1.2.1 (status: PREPARED, not built, not released)

## Kya hua (Hinglish)
- Code tayyar: version `1.2.1+6`, naya logo pack (adaptive + monochrome + round icon, splash navy `#0B1F3A`), signing v1+v2+v3. Commit local branch `codex/master-run-P5`.
- **Build nahi hua.** Wajah (proof): Windows Application Control / Smart App Control is laptop par `D:\dev\flutter\bin\cache\dart-sdk\bin\dart.exe` ko chalne nahi deta (CodeIntegrity event 3077/3033, file NotSigned). Isko bypass karna security control todna hota, isliye maine nahi kiya. Java aur apksigner chalte hain, Flutter/Dart nahi.
- Project ka apna raasta pehle se hai: GitHub Actions (`.github/workflows/mobile.yml`, tag `mobile-v*`). Secrets repo mein pehle se set hain (4 naam). Tag push mujhe auto-mode ne roka (signed release trigger karta hai), isliye **ye ek step aapko karna hai**.

## Aapke liye (2 command)
```powershell
git -C D:\SINDHU_HUB\02_Worktrees\master-run-p5 push origin codex/master-run-P5
git -C D:\SINDHU_HUB\02_Worktrees\master-run-p5 push origin refs/tags/mobile-v1.2.1
```
Phir ~20 minute: GitHub > Actions > mobile > run `mobile-v1.2.1`. Green hone par:
```powershell
D:\dev\gh\bin\gh.exe run download --repo Sindhu788/Sindhu-cloud- --name sindhu-release-mobile-v1.2.1 --dir D:\sindhu_releases\1.2.1
```
APK `sindhu-mobile-v1.2.1.apk` ko phone par bhejo (Google Drive / USB / Telegram "Saved Messages" 50 MB se chhoti hi chalti hai, isliye Drive ya USB).

## Diagnosis v1.2.0 (evidence, dekha hua)
- Same cert fingerprint saare releases mein (0.2.0, 1.0.0, 1.1.0, 1.2.0): signature conflict ka kaaran nahi, jab tak phone par kisi aur key (debug/CI debug) ki APK na ho.
- v1.2.0 sirf APK Signature Scheme **v2** se signed (v1 aur v3 nahi): Android 7+ par theek, par kuch installers/purane phones strict hote hain. v1.2.1 mein v1+v2+v3 teeno on.
- versionCode 5, targetSdk 36, ABIs arm64-v8a/armeabi-v7a/x86_64.
- "App not installed" ka asli kaaran **UNVERIFIED** (phone ka exact error mujhe nahi mila). Sabse aam: (1) phone par pehle se alag key ki SINDHU app -> pehle uninstall karo; (2) storage kam; (3) Play Protect block -> "Install anyway"; (4) APK adhoori download. Dekho `INSTALL_HELP_HINGLISH.md`.
- Phone par install/launch test: UNVERIFIED (koi emulator/phone mere paas nahi chala).
