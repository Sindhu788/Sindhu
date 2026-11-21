# 17. Owner guide: roz, hafta, mahina

## 17.1 Roz (5 minute)

1. Web Home kholo: Edge card aur performance strip (Aaj). Upar laal line ho to padho.
2. Telegram dekho: raat ke alerts subah aate hain (quiet hours).
3. Forward test ka din: Home edge card ya app Lab tab.

## 17.2 Hafta (20 minute)

1. Alerts & Errors page: scan gaps, decay pause, breakers.
2. LAB wallets: "Trade kyun nahi liya" (7 din).
3. Itwaar ka backup hua? (Alerts page > Backup).
4. `python scripts/book_update_prompts.py` aur `python scripts/book_build.py` (kitab taaza).

## 17.3 Mahina (1 ghanta)

1. 1 tareekh ka Edge scoreboard padho (Telegram + web + PDF).
2. Restore drill ka nateeja (khud chalta hai; Alerts page par button bhi).
3. Koi naya idea ho to pehle pre-registration (Research > Pre-registration).
4. `D:\sindhu_keys` ka USB backup taaza karo.

## 17.4 Sirf owner ke kaam (OWNER_TODO)

| # | kaam | kyun |
|---|---|---|
| 1 | `D:\sindhu_keys` ka USB backup | ye kho gaya to app kabhi update nahi hogi |
| 2 | App asli phone par install aur test | abhi NOT VERIFIED |
| 3 | Google Drive for desktop | bade backups (APK) Drive par |
| 4 | Keep-awake ka faisla | paid plan (~$7) ya free ping |
| 5 | Deadline date | "is tareekh tak koi pass na ho to tareeqa badlo" (suggested 2027-08-15) |
| 6 | Firebase | push notifications |
| 7 | Play Store ($25 account) | internal testing |
| 8 | Web LAB live check | owner login se `tests/web_lab_e2e/run_ui.py` |

## 17.5 Jab kuch toote

| masla | pehla qadam |
|---|---|
| Dashboard nahi khulta | 1 minute ruko (server jaag raha); phir Render dashboard |
| Telegram chup | `/status`; jawab na aaye to server so raha / env |
| MAIN mein trade nahi | normal: NO_ELIGIBLE_STRATEGY |
| LAB form galti | field ke neeche likhi wajah padho |
| Phone kho gaya | `/devices`, `/revoke` |

## Khulasa (5 baatein)

1. Roz 5 minute: Home, Telegram, forward test ka din.
2. Hafta: alerts, LAB ki wajahein, backup.
3. Mahina: scoreboard, restore drill, pre-registration, keys backup.
4. Sirf owner ke kaam OWNER_TODO mein, sab se zaroori pehle.
5. MAIN ka chup rehna masla nahi, design hai.

## Common mistakes / FAQ

- **"Roz kuch badalna zaroori?"** Nahi; dekhna kaafi hai.
- **"Scoreboard nahi aaya?"** 1 tareekh 03:00 UTC ke baad, server jaaga ho to.
- **"Keys ka backup cloud par?"** Nahi; offline USB.
- **"Kitab kaise taaza?"** Do scripts (17.2).
- **"Kisi feature ko band karna ho?"** Feature flags (`grand_flags` ya `SINDHU_FLAG_<NAAM>`).
