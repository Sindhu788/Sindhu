# 6. D: Dashboard (web) aur Demo

## 6.1 Web dashboard: owner ka control room

Dashboard browser mein chalta hai, owner login ke baad. Upar hamesha likha hota hai **"PAPER TRADING - asli paisa nahi"**, aur UTC + PKT
dono time.

![Web Wallets page](R:web-lab-1.0.0/screenshots/desktop_01_wallets.png)

### Main menu

| page | kaam |
|---|---|
| Aaj ka haal (Home) | engine, aaj ke scans / signals / trades, edge card, performance strip, aaj ki report |
| Mission | $3 roz ka paper goal kitna door |
| Chart | live public price chart (sirf dekhna) |
| Edge | strategies ke edge ke saaf labels (TOO EARLY, NO EDGE DEMONSTRATED ...) |
| System | server, data feed, errors, kill switch |
| Settings | security, links, options |

### Advanced (groups mein)

20 Nov se Advanced pages chaar groups mein hain: **Research** (scorecard, pre-registration, scoreboard, results, backtests, Portfolio Lab,
What-If), **Wallets & trades** (wallets, wallet detail, trades, leaderboard, heatmap, kyun nahi liya, strategies), **Tools** (limits,
risk tools, execution quality, asli paise meter, coin report, AI chart opinion) aur **System & learning** (alerts, reports, school). Koi
page hataya nahi gaya; purane 36 pages `/legacy` par ab bhi chalte hain.

### Login aur private access

Login core-sphere design ke saath. Session cookie HttpOnly, aur har write (POST) ke saath `X-Sindhu-Token` header (CSRF se bachao).
Ek private entry link (`SINDHU_ENTRY_TOKEN`) aur code (`SINDHU_ENTRY_CODE`) ka option bhi hai; guest sirf guest view dekh sakta hai,
har owner API par 403.

### Phone par

Har page 360 px (phone) par check hota hai (`tests/web_lab_e2e/check_360.py`): koi cheez screen se bahar nahi nikalni chahiye. 20 Nov
ko 32/32 pages pass (Home ki performance strip theek karne ke baad).

### Server jaag raha hai

Free server so jaye to pehli request 20-60 second leti hai. Ab page khud 15 second ke countdown ke saath dobara koshish karta hai
("Server jaag raha hai...") - chhe dafa tak.

## 6.2 Demo: doston ko dikhane ke liye

Asli dashboard private hai. Doston, teachers ya kisi interview mein SINDHU ka design dikhana ho to **do demo** hain. Dono mein sirf
*sample data* hai, aur trading ka koi lafz nahi (Cell, Experiment, Score, Pattern, Event jaise neutral alfaaz).

### Demo app (offline)

| cheez | haal |
|---|---|
| naam | SINDHU Intelligence (`com.sindhuintelligent.sindhu.demo`) |
| internet | APK mein INTERNET permission hi nahi (release job check karta hai) |
| data | seed 20261120 se bana sample data; har phone par same |
| guest code | Telegram `/guest_code` (1 ghanta default, 72 max); app offline check karti hai |
| had | offline code jaldi revoke nahi ho sakta; isliye chhote codes |

### Demo website

| cheez | haal |
|---|---|
| link | `https://sindhu-intelligence-demo.onrender.com` |
| login | Telegram `/guest_new` (1-72 ghante): username + password; bcrypt (cost 12) |
| alag-thalag | browser sirf demo server se baat karta hai; demo server asli server se sirf ek tang bridge (`{valid, expires_at}`) |
| security | CSP, HSTS, CSRF, rate limit 5/min, lockout, noindex |
| revoke | `/guest_revoke <user>`: 60 second ke andar session khatam (live: 48 s) |

![Demo website (desktop)](R:web-demo-1.0.0/screenshots/04_home_desktop.jpg)

**Asli misaal:** 20 Nov 04:12 UTC par test guest `guest-verify01` ko revoke kiya; 48 second mein uska session khatam hua aur dobara
login par 401 aaya.

## Khulasa (5 baatein)

1. Dashboard ke 6 main pages; Advanced 4 groups mein; purane pages `/legacy` par.
2. Har write CSRF token ke saath; guest ko owner API par 403.
3. Har page phone width par check hota hai.
4. Do demo: offline app aur website; dono sirf sample data, neutral alfaaz.
5. Website guest Telegram se banta hai aur ek minute ke andar revoke ho sakta hai.

## Common mistakes / FAQ

- **"Demo mein asli numbers kyun nahi?"** Jaan-boojh kar. Demo kabhi asli data nahi dikhata.
- **"Guest ka password bhool gaye?"** Naya `/guest_new`; purana `/guest_revoke`.
- **"Purana page kahan gaya?"** Advanced > "Purane pages", ya `/legacy#<id>`.
- **"Page bahut der se khula?"** Server so raha tha; page khud dobara koshish karta hai.
- **"Demo app ka code dobara use ho sakta hai?"** Haan, expiry tak; isliye 1 ghante ka rakhein.
