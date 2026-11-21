# 8. G-L: Gates, Kill switch aur LAB wallets

## 8.1 Gates: MAIN ki hifazat

MAIN wallet ke aage ek qatar mein "gates" (F1-F8, Master Plan V4 / Prompt 1) khade hain. Har signal ko sab paar karne hote hain:

| gate | sawal |
|---|---|
| Validation | strategy ka verdict PASS hai? (abhi koi nahi) |
| Timeframe | 4h / 1d hai? |
| Coins | aaj ki allowed list mein? |
| Regime | BTC 200-din average ke upar, downtrend nahi? |
| Net RR | fees ke baad reward / risk >= 2? |
| Size | risk 1 % equity, ek position max 15 % |
| Daily loss | din ka nuksan had se upar to naye trade band |
| Wallet pause | profit factor 0.9 se neeche (20 trades ke baad) to ruk jao |

Limits page se gates sirf **sakht** kiye ja sakte hain, kabhi dheele nahi. Har badlav change-log mein.

### Epoch 2

16 Nov ko purana MAIN (epoch 1, 66 band trades) archive hua aur MAIN $100 se dobara shuru hua (epoch 2). Kuch delete nahi hua; purane
trades `MAIN_WALLET#E1` ke naam se rakhe gaye.

## 8.2 Kill switch

Ek button jo engine ko foran rokta hai (dashboard System page ya Telegram `/pause`). Koi automatic feature kabhi kill switch nahi dabata.
Wapas chalana: `/resume` ya Start button.

## 8.3 LAB wallets: experiment ki jagah

LAB = experiment. In strategies ne test pass nahi kiya; LAB ke nateeje kuch sabit nahi karte; MAIN par koi asar nahi. Phir bhi LAB
zaroori hai: ye dikhata hai ke backtest wale groups naye data par kaise chalte hain.

### Research groups (auto): LAB-1 se LAB-5

| wallet | rule | members (20 Nov) |
|---|---|---|
| LAB-1 | backtest win ratio >= 50 % | 2 |
| LAB-2 | 40 - 50 % | 9 |
| LAB-3 | 30 - 40 % | 14 |
| LAB-4 | < 30 % | 13 |
| LAB-5 | fees ke baad backtest net > 0 | 3 |

Membership ek frozen snapshot se (`LABSNAP-20261119214549-e012be`), kam se kam 50 backtest trades. Har wallet $100 se, members mein barabar
baanta. LAB sirf wahi research positions mirror karta hai jo engine pehle se kholta hai.

![LAB-2 detail (web)](R:web-lab-1.0.0/screenshots/desktop_05_lab2_detail.png)

### Custom LAB (aapke banaye)

Web Wallets page par form: naam (3-40, letters / numbers / - / _), balance 10-10000 USD, kam se kam 1 strategy (search wali checklist
mein verdict, win %, trades), exit profile. Zyada se zyada 10. Galti ho to usi field par Hinglish + English mein wajah.

**Asli misaal (form ka masla):** 18-20 Nov ko owner ne form 5 dafa bhara aur kuch nahi bana. Jaanch mein nikla ke request server tak
pahunchti thi magar validation 400 deti thi, aur wajah sirf 7 second ke chhote toast mein aati thi. Ab browser pehle hi check karta hai,
galti usi field ke neeche rehti hai, aur server galat field ka naam log karta hai.

### Pause / resume

| kya | kaise |
|---|---|
| Poora wallet | detail page par button; naye trades band, khule normal band |
| Ek strategy | members table mein Pause / Resume; sirf us wallet mein |
| Decay se ruki strategy | resume par wajah dikhti hai aur dobara confirm; ye pause saare LAB wallets se hatta hai |
| Archive (sirf custom) | soft: wallet chhupta hai, history kabhi delete nahi |

### Exit profiles aur shorts (GGM W4 / W5)

Custom LAB ka exit profile (breakeven 1R par, 50 % partial 1R par, trailing, time stop, cooldown) ab live paper trades par lagta hai
(har ~10 minute). Simulated shorts ek flag ke peeche hain (default OFF), borrow cost 0.03 % roz, label "simulated short (not spot)".

### "Trade kyun nahi liya"

Har chhoda gaya signal wajah ke saath likha jata hai: long-only, wallet full, cooldown, decay pause, regime gate, min size, waghera.
LAB detail page par pichle 7 din ki table, har wajah ka matlab.

## Khulasa (5 baatein)

1. MAIN ke gates sirf sakht ho sakte hain; MAIN sirf validated strategies se trade karta hai.
2. Epoch 2 ne MAIN ko $100 se dobara shuru kiya; purana data rakha gaya.
3. LAB-1..5 backtest groups hain; custom LAB owner banata hai; dono MAIN se alag.
4. Har pause, resume aur create audit hota hai aur Telegram par note jata hai.
5. "Trade kyun nahi liya" table har chhode signal ki wajah batati hai.

## Common mistakes / FAQ

- **"LAB plus hai to MAIN mein daal do?"** Nahi; MAIN mein sirf woh jo saare tests + forward test paas kare.
- **"Custom LAB ka naam mein space?"** Mana hai; `-` ya `_` use karein.
- **"Archive se trades mit jate hain?"** Nahi, soft archive hai.
- **"LAB-5 aur LAB-1 mein ek hi strategy?"** Ho sakta hai: LAB-5 net-positive ka group hai, doosre win-ratio ke.
- **"Kill switch kab dabayein?"** Jab engine mein kuch ajeeb ho; ye sirf rokta hai, kuch delete nahi karta.
