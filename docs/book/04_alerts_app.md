# 4. A: Alerts aur App (Android)

## 4.1 Alerts: system khud batata hai jab kuch galat ho

SINDHU ka sab se purana dard ye tha ke server chupke se ruk jata aur kisi ko pata nahi chalta. November mein ye badla.

### Heartbeat (har 10 minute)

Server har 10 minute mein apni jaanch karta hai (`paper_trading/m1_watch.py`). Chhe checks:

| check | kya dekhta hai |
|---|---|
| tracker | forward-test ka aaj ka record bana ya nahi |
| main | MAIN wallet aur engine theek hain |
| errors | naye ERROR logs |
| data | market data taaza hai |
| deploy | live commit wahi hai jo hona chahiye |
| security | koi table bina RLS ke to nahi |

Masla mile to Telegram par ek baar message aata hai, har 6 ghante yaad-dihani, aur theek hone par "fixed" message. Har alert teen
baatein batata hai: **kya hua, system kya kar raha hai, aur kya aapko kuch karna hai** (`plain_alert`).

### Quiet hours

Raat ko alerts na jagayein, isliye "quiet hours" (jaise 23:00 se 07:00 PKT). Is dauraan alerts qatar mein jama hote hain aur subah ek
saath aate hain. Telegram: `/quiet 23 7` ya `/quiet off`.

### Alerts & Errors page (GGM W8)

20 November se web par ek hi page par sab kuch: Telegram par gaye alerts, heartbeat ke masle (khule aur theek hue), data ki gadbad,
decay monitor ke pause, LAB circuit breakers, server ke sone ki wajah se chhoote scans (catch-up log), execution-quality alert aur
background job ki galtiyan. Har line ke saath seedhi zubaan mein "matlab". Filters se ek kism chun sakte hain. Isi page par
**restore drill** ka button bhi hai (Chapter 6).

**Asli misaal:** 19 Nov ko decay monitor ne do LAB strategies roki (live nateeje backtest se kaafi bure). Telegram par message aaya,
aur Alerts page par "LAB strategy ... auto-paused" ke saath wajah "CUSUM decay alarm" dikhi. Owner web par LAB wallet ke members
table se usay dobara chalu kar sakta hai (confirm ke baad).

## 4.2 App: SINDHU jeb mein

SINDHU ki Android app Flutter mein bani hai. Ye **pehle dekhne ke liye** hai: MAIN ko kabhi badal nahi sakti. Owner ke chand controls
(LAB pause/resume) fresh PIN ya fingerprint ke baad hi chalte hain.

![App Home (light, Hinglish)](R:1.1.0/screenshots/03_home_light_hinglish.png)

### Screens

| screen | kya dikhata hai |
|---|---|
| Splash | brand, server ko jagana (90 s tak), version check |
| Pairing | 6 digit code (Telegram `/pair` se), phone ka naam |
| Home | animated brain, system ki haalat, "trade kyun nahi", aaj ke cards, lights, mausam meter |
| Wallets / detail | MAIN + LAB cards, equity curve (zoom), khule aur band trades |
| Results / Group / Name-Code | MAIN cash mein kyun, verdicts, ST1..ST44 ke asli id |
| Lab | S-A-vt vs BTC, countdown 2027-02-15 tak, LAB-1..5 |
| Research hub | integrity, S43/S44, health cards, forward test, readiness, risk, ledger, compare |
| School | lessons, exams, units |
| System health, Alerts, Journal | server ki sehat, alerts, har event |
| Settings | zubaan, theme, app lock, updates, unpair |

### Release ka tareeqa

Laptop par Windows ka Smart App Control Flutter tools rokta hai, isliye **har build GitHub Actions par** hota hai. Release ke saath:
signed APK + AAB, `signature.txt` (apksigner verify), `SHA256SUMS.txt`. Phir file `D:\sindhu_releases\<version>\` mein.

| version | kya naya |
|---|---|
| 0.2.0 | pehli poori read-only app |
| 1.0.0 | LAB wallets, app lock (PIN + fingerprint), owner controls, update check |
| 1.1.0 | research hub, forward test, readiness, risk, summary + voice + PDF, widget, shortcuts, deep links |

### App lock

6 digit PIN + fingerprint. Cold start par, aur 60 second background ke baad lock. Galat PIN par lockout countdown. Owner action se
pehle hamesha dobara PIN / fingerprint.

![App lock](R:1.1.0/screenshots/20_app_lock_dark_english.png)

### Pairing aur devices

Telegram par `/pair` ek dafa ka 6 digit code deta hai. App code daalti hai, server ek device token deta hai (sirf uska hash database
mein). `/devices` se list, `/revoke` se band. Demo device kabhi owner nahi ban sakta.

**Asli misaal:** Grand plan mein ek test device (`ae777f08...`) bana kar revoke kiya gaya: uske baad access aur refresh dono 401 aaye
(verified).

## Khulasa (5 baatein)

1. Heartbeat har 10 minute chhe cheezein dekhta hai aur masle par Telegram karta hai.
2. Alerts & Errors page par sab alerts, errors, catch-ups aur breakers ek jagah.
3. App pehle dekhne ke liye; owner controls sirf fresh PIN / fingerprint ke baad.
4. App build sirf GitHub Actions par; har release signed aur SHA-256 ke saath.
5. Asli phone par haath se test abhi NOT VERIFIED hai (CI aur emulator par hua).

## Common mistakes / FAQ

- **"Alert raat ko kyun nahi aaya?"** Quiet hours on the; subah qatar se aayega.
- **"App mein MAIN kyun nahi badal sakte?"** Jaan-boojh kar. MAIN read-only hai.
- **"Laptop par app build kyun nahi hoti?"** Smart App Control; Windows security settings badalna mana hai, isliye cloud build.
- **"Pairing code kaam nahi karta?"** Code ek dafa ka aur thodi der ka hai; naya `/pair` lo.
- **"Phone kho jaye to?"** Telegram `/devices` dekho aur `/revoke <id>`.
