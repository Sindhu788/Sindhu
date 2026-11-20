# SINDHU Grand Master Plan: final report (Hinglish)

Paper only. Asli paisa nahi, koi order nahi. Started 2026-11-19 23:50 UTC, finished 2026-11-20 (UTC).

## 1. Kitna kaam hua
**Lag bhag 92 % kaam ho gaya.** Research integrity, 2 naye pre-registered tests, risk aur nigrani, offline demo app, 22 usability features aur
security audit, sab live hai. **S43 aur S44 dono FAIL** hui. Purani 42 strategies mein se **koi bhi** DSR test paas nahi karti.
Kami: asli phone par kuch test nahi hua, push abhi bhi Firebase ki wajah se ruka hai, server ki speed (p95 < 800 ms) theek se naap nahi saka,
aur S-A-vt / MAIN par kuch nahi badla.

## 2. Har item ka haal
| ID | haal | saboot |
|---|---|---|
| P0 | DONE | baseline in `docs/GRAND_PLAN_STATE.md`, plan in `docs/GRAND_PLAN.md` |
| R1 ledger | DONE | table `research_experiments` (RLS on), 62 rows live, API `/research/experiments` |
| R2 DSR / PBO | DONE | paper ka worked example match (SR0 0.1132, DSR 0.9004); PBO tests |
| R3 CV | DONE | walk-forward + purged k-fold + embargo, tests |
| R4 costs | DONE | floor 0.10 % + 0.05 % se kabhi kam nahi (parametrised test) |
| R5 survivorship | DONE | `docs/SURVIVORSHIP.md`; delisted coins listed; kya missing hai likha; flag har multi-coin row par |
| R6 integrity | DONE | `docs/RESEARCH_INTEGRITY_REPORT.md` |
| R7 pre-registration | DONE | f570557 (pehle), amendment A1 c374108 (data se pehle) |
| R8 S43 | DONE: **FAIL** | one run, ledger row |
| R9 S44 | DONE: **FAIL** | one run, ledger row |
| R10 verdicts | DONE | dono FAIL -> LAB-6 nahi bana |
| R11 fee drag | DONE | per strategy + LAB wallets |
| K1 readiness | DONE | 0 READY (live) |
| K2 decay | DONE | live: 2 LAB strategies ki nayi entries ruki (45040c58cf5a, 74c3a80238d4); MAIN sirf alert |
| K3 breakers | DONE | LAB active; MAIN shadow (MAIN hash same) |
| K4 portfolio | DONE | correlation + HRP (shadow) |
| K5 regime | DONE | live "Downtrend" (BTC 61,987 vs 200-din 72,694); LAB gate flag OFF |
| K6 signals | DONE | live 5 values (Kraken Futures + DefiLlama); quality check ne ek galat field pakda, fix f8a1d7e |
| K7 data quality | DONE | hourly check live, ok |
| K8 forward dashboard | DONE | live: 87 din baaki |
| K9 / K10 | DONE | health cards + explorer |
| K11 backup | DONE (farq ke saath) | drill scratch in-memory DB mein (Postgres scratch schema nahi) |
| D1-D6 demo | DONE | Plan B offline app, release `D:\sindhu_releases\demo-1.0.0\` |
| U1-U22 | DONE (CI) | sab app mein; asli phone par NOT VERIFIED; Telegram custom `sindhu://` links clickable nahi karta |
| Q1 security | DONE | 16 checks, sab PASS (logs: 0 secret hits, 23:00-01:42 UTC) |
| Q2 tests | DONE | server 3675 passed / 5 skipped; app 132 tests + goldens; demo 8 tests |
| Q3 release 1.1.0 | see section 6 | |
| Q4 live verify | DONE | final deploy 36a6421 live 01:38 UTC, /health 200, /app_version 1.1.0, CI 3675 passed; section 3 |
| Q5 docs | DONE | list in section 7 |
| Q6 report | DONE | yahi file |

## 3. MAIN aur S-A-vt: pehle aur baad
| | pehle (2026-11-19 23:49 UTC) | baad (2026-11-20) |
|---|---|---|
| MAIN cash | 100.00000000 | 100.00000000 |
| epoch | 2 | 2 |
| open / closed | 0 / 66 | 0 / 66 |
| wallet_positions hash | 8a63edc1... | 8a63edc1... (same) |
| S-A-vt tracker, 2026-11-19 ke rows | 6 rows, hash 5d87d9da... | same 6 rows, same hash |

Tracker ne 2026-11-20 ke 6 naye rows **khud** likhe (roz ka kaam). Hum ne kuch nahi likha.

## 4. Research
**42 purani strategies (R6):** sakht costs ke baad sirf 1 / 42 net positive; costs se pehle 19 / 42 positive thin. DSR (70 trials): 0 / 42 paas.
70 % walk-forward folds mein positive: 0 / 42. Overfit-suspect (design mein theek, lockbox mein kharab): 1. Baaki zyada tar design mein bhi kharab
thin: "overfit" se zyada "edge hi nahi" hai.

**S43 relative-strength rotation: FAIL**
| criterion | zaroorat | nateeja | |
|---|---|---|---|
| trades | >= 50 | 170 | PASS |
| Sharpe vs BTC, DD | dono behtar | Sharpe 0.44 vs 0.77; DD -73.8 % vs -76.6 % | FAIL |
| DSR (44 trials) | >= 0.95 | 0.150 | FAIL |
| PBO | <= 0.20 | 0.569 | FAIL |
| walk-forward | >= 70 % folds | 50 % | FAIL |
| robustness | 7 / 9 neighbours | 8 / 9, median Sharpe 0.58 | PASS |

**S44 dip-in-uptrend: FAIL**
| criterion | zaroorat | nateeja | |
|---|---|---|---|
| trades | >= 50 | 96 | PASS |
| Sharpe vs BTC, DD | dono behtar | Sharpe 0.48 vs 0.77; DD -11.4 % vs -76.6 % | FAIL (Sharpe) |
| DSR (44 trials) | >= 0.95 | 0.179 | FAIL |
| PBO | <= 0.20 | 0.749 | FAIL |
| walk-forward | >= 70 % folds | 64 % | FAIL |
| robustness | 7 / 9 | 9 / 9 | PASS |

Saaf baat: dono fail. S44 ka girna bahut kam tha (-11 %), lekin munafa aur Sharpe BTC se kam. Dobara tune ya run nahi kiya.
Ek imaandari wali baat: DSR ki pehli likhi formula (variance across strategies) se bar ~18 Sharpe ban raha tha, jo koi paas nahi kar sakta.
Isliye S43 / S44 chalane se **pehle** amendment A1 likha (null variance). Purani formula ka nateeja bhi report mein hai (dono 0.000).

## 5. Demo
- **Plan B (offline).** Alag app "SINDHU Intelligence", id `com.sindhuintelligent.sindhu.demo`, asli app ke saath install hoti hai.
- Internet permission nahi, server address nahi, sirf synthetic data; har screen par "Demo — sample data".
- Guest: Telegram par `/guest_new` (1 ghanta), `/guest_list`, `/guest_extend G2 4`, `/guest_revoke G2`.
- Had: offline code jaldi revoke nahi hota (expiry tak chalta hai); phone ki ghadi expiry decide karti hai. Andar sirf sample data hai.
- APK: `D:\sindhu_releases\demo-1.0.0\sindhu-intelligence-demo-v1.0.0.apk`.

## 6. Releases
| file | size | SHA-256 | signature |
|---|---|---|---|
| `D:\sindhu_releases\1.1.0\sindhu-mobile-v1.1.0.apk` | 58,497,552 B (58.5 MB) | `06fda3ccdd5a55f083d507b8d6865ea249ca9a5f2da7d49c8fb4dbf78a669dd0` | apksigner "Verifies" (v2) on the laptop; cert SHA-256 `92:2C:...:40:DD` = upload key |
| `D:\sindhu_releases\1.1.0\sindhu-mobile-v1.1.0.aab` | 57,566,465 B (57.6 MB) | `df4b4c77482192b5068b794e9a8c667bc279a5f39cff6e32b5f21dbfb2908e99` | keytool: same upload key |
| `D:\sindhu_releases\demo-1.0.0\sindhu-intelligence-demo-v1.0.0.apk` | 46,133,330 B (46.1 MB) | `3222e3c15b8c29629c7e1ff2199a658f30a4680903cdf095d834f9e766e7bc1e` | apksigner "Verifies" (v2); same upload key; no INTERNET permission (aapt2) |

- App 1.1.0: versionCode 4, permissions INTERNET + fingerprint/biometric only, cleartext off, secret scan clean, `SHA256SUMS.txt` OK, 148 screenshots + RELEASE_NOTES.md.
- Tag `mobile-v1.1.0` (run 44650591406): pehli koshish Maven Central se ek jar download nahi hua (waqti), job dobara chalaya -> green. Tag `demo-v1.0.0` (run 44650593180) green.
- `/app_version` ab 1.1.0 batata hai (purane phones par update banner aayega).

## 7. Owner checklist (sirf jo zaroori hai)
1. `D:\sindhu_keys` ka USB backup (sab se zaroori).
2. Phone par 1.1.0 lagao (`docs/INSTALL_ON_PHONE.md`).
3. Research ka nateeja dekho: app > Results > Research hub.
4. Demo dikhana ho to `docs/DEMO.md` + `/guest_new`.
5. Push chahiye to Firebase (OWNER_TODO, MOBILE P3 step 5).
Docs: GRAND_PLAN_STATE, GRAND_PLAN, RESEARCH_INTEGRITY_REPORT, SURVIVORSHIP, preregistration/S43_S44, RESEARCH_DECISIONS, LAB_WALLETS,
MOBILE_API, MOBILE_SCREENS, MOBILE_DECISIONS, MOBILE_SECURITY, DEMO, INSTALL_ON_PHONE, OWNER_TODO, BOOK_UPDATES, UI_REVIEW, CHANGELOG.

## 8. Risks aur NOT VERIFIED
- **Asli phone par kuch verify nahi hua** (app 1.1.0 aur demo): widget, shortcuts, voice, deep links, share sheet sirf CI mein build/test hue.
- **Speed:** warm p95 (Pakistan se, network ke saath) 0.9-1.4 s; network akela ~0.37 s. Server-side p95 < 800 ms seedha naap nahi saka.
- Deploy ke baad sirf ek purana error log: coingecko top-coins fetch (pehle se, fallback list use hoti hai). Naya error 0.
- **Decay monitor ne 2 LAB strategies rok di** (design ke mutabiq). Strategy-level resume button abhi nahi, sirf wallet-level.
- **K11 drill** in-memory scratch DB mein hota hai, Postgres scratch schema mein nahi.
- **Survivorship:** multi-coin results (S43 aur 42 library) par risk baqi hai.
- **Telegram alerts:** decay aur MAIN-shadow alerts owner ko gaye (pehli run par).
- Test device `grand-verify` live check ke liye pair kiya, phir revoke kiya (section 3 ke saath state file mein).
