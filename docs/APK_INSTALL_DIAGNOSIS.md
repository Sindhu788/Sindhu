# APK "App not installed" diagnosis (NX N3.2, 21 Nov 2026)

Owner ke Xiaomi (Android 14) phone par v1.1.0 APK par "App not installed" aata hai. Yeh report laptop par APK files ko **sirf padh kar** (kuch chalaye bina) banayi gayi.
Tool: `scripts/pc/apk_inspect.py` (stdlib, read-only). Local `apksigner/aapt2` is machine par nahi hain.

## Nateeja (saboot)
| field | v0.2.0 | v1.0.0 | **v1.1.0** | **v1.2.0** | demo 1.0.0 |
|---|---|---|---|---|---|
| package | com.sindhuintelligent.sindhu | same | **same** | **same** | ...sindhu.**demo** |
| versionCode / Name | 2 / 0.2.0 | 3 / 1.0.0 | **4 / 1.1.0** | **5 / 1.2.0** | 1 / 1.0.0 |
| minSdk / targetSdk | 24 / 36 | 24 / 36 | 24 / 36 | 24 / 36 | 24 / 36 |
| native ABIs | arm64-v8a, armeabi-v7a, x86_64 | same | same | same | same |
| signing schemes | v2 | v2 | v2 | v2 | v2 |
| signing cert SHA-256 | 92:2C:42:81:...:F3:40:DD | same | **same** | **same** | same |
| zip check | ok | ok | ok | ok | - |
| size | - | - | 58,497,552 B | 58,891,780 B | - |

- Signing cert (v2 block se nikala) **darj upload-key fingerprint se bilkul mila** (`92:2C:42:81:FA:24:3D:FB:CC:62:AE:AB:B7:B8:BD:91:89:80:0A:43:44:27:41:AD:F9:5C:A1:27:7B:F3:40:DD`) har APK mein. Cert nikalna hua; signature ki cryptographic jaanch laptop par **NOT VERIFIED** (CI mein apksigner chali thi).
- Alignment: 12 `.so` files sab stored aur 16 KB aligned (0 misaligned). `extractNativeLibs=false`. Koi `testOnly`, `debuggable`, split-required ya bundle marker nahi. Universal APK AAB-split nahi hai (ek hi `classes.dex` + lib/ teeno ABI).
- v1 (JAR) signature nahi, sirf v2: minSdk 24 (Android 7.0) par v2 kaafi hai, Android 14 par bilkul theek.

**Isliye APK file khud theek lagti hai.** Build mein koi cheez nahi mili jo Android 14 par install roke. Isliye v1.2.1 release **SKIPPED-WITH-REASON** (kuch fix karne ko nahi mila). Agar phone par ye steps ke baad bhi na chale to exact error text bhejo, phir CI mein v1+v3 signing aur arm64-only APK banayenge.

## Sambhavit wajah (sab se zyada se kam), "App not installed" ke liye
1. **Phone par pehle se wahi package alag signature ke saath** (jaise Flutter debug build `flutter run`/debug APK, ya purani sideload). Android update ko rok deta hai. Test: Settings > Apps > SINDHU: agar dikhe to uninstall karke dobara install karo.
2. **Phone par versionCode isse bada** (debug/purana build) -> downgrade block. Same fix: pehle uninstall.
3. **Xiaomi Second Space / Dual apps / doosra user:** app doosre space mein pehle se hai. Dono jagah se uninstall.
4. **File poori nahi aayi:** size `58,497,552` bytes (v1.1.0) aur SHA-256 `06fda3cc...669dd0`. Phone par Files app mein size dekho; Drive/Telegram se download adhoora reh sakta hai.
5. **Install ka source:** "Install unknown apps" us app ke liye ON ho jis se file khol rahe ho (Files/Chrome/Drive). Xiaomi par "MIUI Optimization"/security scan bhi roke sakti hai: Settings > Additional settings > Developer options > "Install via USB"/"Turn on MIUI optimization" (agar dikhe).
6. **Storage kam** (install ke liye ~150 MB free) aur **Play Protect** ("Scan apps"): ek baar "Install anyway".
7. Koi build-side wajah: **nahi mili** (upar saboot).

## Owner ke steps (OWNER_TODO NX-3)
1. Phone: Settings > Apps > "SINDHU" dhoondo. Agar hai: uninstall (app sirf client hai, server par data safe).
2. Xiaomi: Settings > Apps > Dual apps aur Second Space mein bhi dekho.
3. APK ko dobara copy karo (USB cable ya Drive) -> Files app se kholo -> "Install unknown apps" allow -> Install.
4. Phir bhi fail ho to **error ka exact text** (screenshot) chat mein bhejo. Agar PC par adb ho: `adb install -r sindhu-mobile-v1.2.0.apk` exact wajah deta hai (e.g. INSTALL_FAILED_UPDATE_INCOMPATIBLE).
5. Install hone par bata do: tab `/app_version` ko 1.2.0 karenge (abhi **1.1.0** par hai, jaan-bujh kar).
