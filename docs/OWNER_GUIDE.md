# SINDHU Owner Guide (Hinglish)

English version: `docs/OWNER_GUIDE_EN.md`. Shabd samajh na aaye to `docs/GLOSSARY.md` dekho.
Yeh guide sirf **paper (nakli paisa) research** ke baare mein hai. Yeh koi salah (advice) nahi hai, aur koi kamai ka wada nahi.

---

## 1. SINDHU kya hai (3 line mein)

1. SINDHU ek **paper-trading research system** hai: asli paise ka koi order kabhi nahi jaata. Sab kuch nakli wallet par chalta hai.
2. Kaam ek hi hai: *kya koi strategy sach-much kaam karti hai?* Iska jawab hum sakht tests se dete hain, hope se nahi.
3. Abhi ka sach (honest): **koi bhi strategy ab tak proven edge nahi dikha paayi.** Isiliye MAIN_WALLET jaan-boojh kar **idle** (khali baitha) rehta hai. Yeh kharabi nahi hai, yeh safety hai.

## 2. Roz ka 3 minute ka routine

| Minute | Kya karna | Kahan |
|---|---|---|
| 1 | App/web kholo, **Aaj ka haal** (Home) dekho. Upar "Kyun idle?" card padho. | `#/home` |
| 2 | **System** page: sab kuch hara (green) hai? Koi **Alerts** to nahi? | `#/system`, `#/alerts` |
| 3 | Telegram Ops chat mein roz ki report aayi? (Nahi aayi to neeche section 9.) | Telegram |

Bas. Roz isse zyada kuch karne ki zaroorat nahi. Strategy badalna, numbers chhedna, "thoda sa tweak" karna **mana hai** (section 4).

## 3. Har page ka matlab

**Main menu**
- **Aaj ka haal (Home):** aaj ka summary. "Kyun idle?" card batata hai MAIN_WALLET trade kyun nahi le raha (jaise "long-only" ya "market regime"). Performance strip: 1d / 7d / 30d, arrow ke saath.
- **Mission:** wallet ka bada picture aur targets (paper).
- **Chart:** price chart (sirf dekhne ke liye).
- **Edge:** "kya koi edge hai?" ka scorecard. Yahan **Aakhri scan** time bhi dikhta hai.
- **System:** server zinda hai? data taaza hai? scan chal raha hai?
- **Settings:** safe settings. Yahan kuch badalna ho to pehle section 4 padho.

**Research**
- **Scorecard / Pre-registration / Edge scoreboard / Results / Backtests:** test ka record. *Pre-registration* matlab test **chalane se pehle** likh kar lock kiya gaya plan (taaki baad mein result ko "fit" na kiya ja sake).
- **Portfolio Lab, What-If, Chart Lab (shadow):** sirf dekhne aur seekhne ke liye; inka koi asar MAIN_WALLET par nahi.

**Wallets & trades**
- **Wallets, Wallet (detail), Trades, Leaderboard, Monthly heatmap:** nakli wallets ka haal.
- **Kyun nahi liya:** har rejected/shadow trade ki wajah (seedhe shabdon mein).
- **Strategies:** strategy list aur unka verdict.

**Tools**
- **Limits, Risk tools, Execution quality, Coin report, AI chart opinion:** sirf dekhne wale tools.
- **Asli paise meter:** "asli paise ke liye taiyaar?" ka meter. Jab tak yeh "nahi" kehta hai, asli paise ka sawal hi nahi.

**System & learning**
- **Alerts & Errors:** koi problem aaye to yahan dikhti hai (feed ruka, scan fail, data purana).
- **Reports, School:** purani reports aur seekhne ka section.

## 4. Kabhi mat chhuo (NEVER TOUCH)

1. `MAIN_WALLET` ki rows (database mein seedha kuch mat badlo).
2. **S-A-vt forward test** (2027-02-15 tak chalega): beech mein rokna ya config badalna = poora test bekaar.
3. Frozen configs aur "baseline md5" waali files.
4. 10-check gates (strategy ko pass karne ke 10 tests) ko dheela karna.
5. Cost assumption **0.15% har taraf (per side)**: kam karoge to result jhootha achha dikhega.
6. `D:\sindhu_keys` folder: kholna, copy ya upload nahi. Sirf USB backup (section 7).
7. `main` branch par seedha push, force-push, history badalna.
8. Render/Supabase production settings: ek waqt mein ek change, aur sirf jab pata ho kya kar rahe ho.
9. Koi bhi secret (token, password, key) chat, screenshot, git ya email mein **kabhi nahi**.

## 5. Numbers ka matlab (aur "no proven edge" sach)

- **Return %:** nakli wallet ka fayda/nuksan. Yeh future ka wada nahi.
- **Win rate:** kitne trade jeete. Akela yeh kuch nahi batata (chhote jeet, bade haar bhi ho sakte hain).
- **Drawdown:** peak se sabse bada girna. Dard yahi hai; return se zyada dhyan do.
- **Sharpe / PSR / DSR:** risk ke hisaab se return. **DSR** is baat ko bhi gin-ta hai ki humne *kitni strategies try ki*; zyada try = zyada bhagya ka chance, isliye bar ooncha.
- **Trial counter:** ab tak kitne tests chal chuke (`docs/research/TRIAL_COUNTER.json`, sirf badhta hai).
- **"Gross edge ≥ 2× cost":** fee ke baad bhi bacha hua fayda; yeh gate bhi pass karna zaroori hai.
- **"Too few trades" (30 se kam):** result **pass nahi** hai, bas "data kam".
- **"UNVERIFIED":** matlab saboot nahi mila; ise sach mat maano.

Seedhi baat: abhi tak **0 strategies pass**. Jab tak koi pass nahi hoti, MAIN_WALLET idle rehta hai. Yeh system ka sahi kaam hai.

## 6. Guest/demo logins badalna (rotate)

Demo site (sirf dekhne ke liye, empty data). Guest passwords sirf `D:\sindhu\.env.master` mein hain (section DEMO_GUESTS), kahin print nahi hote.

```powershell
D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu\scripts\demo_rotate_guests.py
```

Yeh 5 guest passwords naye bana kar `.env.master` mein likhta hai aur Render ke liye paste file (`render_demo_env_paste.txt`, git-ignored) banata hai. Phir Render dashboard mein sirf `DEMO_*` variables paste karo (steps: `docs/DEMO_DEPLOY_STEPS.md`). *(Yeh P2 branch par hai; merge ke baad main checkout mein milega.)*

## 7. Backup aur restore

**Kya sabse zaroori:** `D:\sindhu_keys` aur `D:\sindhu\.env.master` ka **USB backup**. Cloud par kabhi nahi.

**Database backup (roz raat, encrypted):**
```powershell
D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu\scripts\pc\db_backup.py backup
```
**Restore ka drill (asli data ko haath nahi lagata, sirf scratch schema mein check karta hai):**
```powershell
D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu\scripts\pc\db_backup.py drill
```
Output mein "mismatching counts: none" aana chahiye. Detail: `docs/BACKUP.md`, `docs/RELIABILITY.md`.
Restore sirf tab jab sach-much zaroorat ho, aur sirf pehle drill ke baad.

Har hafte: keys USB par, `D:\sindhu_releases` Google Drive par. D: ki jagah (free space) 5 GB se neeche na jaaye.

## 8. Telegram messages kaise padhein

- Har phase ke baad ek **Ops report** aati hai: `PROGRESS: NN% | Phase ... | time`.
- ✅ = ho gaya aur saboot hai. ⚠️ = adhoora / koi gap. ❌ = fail (ise bhi utna hi bada dikhaya jaata hai).
- **UNVERIFIED** likha ho to usko "pata nahi" samjho.
- Report mein kabhi token, password, URL-secret nahi hota; sirf naam hote hain.
- Agar Ops bot ka token abhi set nahi hai to messages `D:\SINDHU_HUB\_outbox` mein line mein lage rehte hain. Token set karne ke baad:
```powershell
D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu\tools\notify_telegram.py --flush
```
*(notifier P1 branch par hai.)*

## 9. Kuch toota to (emergency: koi phone number nahi, sirf steps)

1. **Home "kyun idle" bata raha hai, par app khali hai:** server so raha ho sakta hai (Render free plan). 1 minute ruko, page refresh karo.
2. **System page par red:** `#/alerts` kholo; alert ka naam `docs/RELIABILITY.md` mein dhundo, wahin fix likha hai.
3. **Scan nahi chal raha / "feed paused":** system khud rok deta hai (safe-stop). Data wapas theek ho to khud resume hota hai (2 fresh checks ke baad). Aapko kuch nahi karna.
4. **Login nahi ho raha:** `docs/OWNER_TODO.md` ka "Cloud login nahi ho raha" section.
5. **Koi secret galti se kahin chala gaya (chat, screenshot, git):** pehle us secret ko **revoke/rotate** karo (Telegram: BotFather `/revoke`; Supabase/Render: dashboard se naya banao). Phir `docs/OWNER_TODO.md` mein likho.
6. **Pata nahi kya karna hai:** kuch mat badlo. Sirf dekho. System paper par hai, rukne se nuksan nahi.

## 10. Is guide ka honest gap

- Yeh guide repo ke facts par based hai; Render/Cloudflare/Supabase dashboard ke screens maine live nahi dekhe (UNVERIFIED).
- Demo, Telegram, rotate-script wale commands woh branches par hain jo abhi merge nahi hue (P15 mein merge order milega).
