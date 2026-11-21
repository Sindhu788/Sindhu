# 5. B-C: Backtesting, Backups aur Cloud

## 5.1 Backtesting: purane data par imtihaan

Backtest ka matlab: strategy ke rules purane candles par chalao aur dekho kya hota. SINDHU ka backtest engine July 2026 se bana aur
bahut baar theek hua, kyunki chhoti galtiyan bade jhooth paida karti hain.

### Lockbox: data ka woh hissa jo pehle nahi dekha

Har strategy ke data ke do hisse hote hain:

| hissa | kaam |
|---|---|
| Design (in-sample) | rules banana aur samajhna |
| Lockbox (out-of-sample) | ek dafa ka final imtihaan; config pehle freeze (`config_hash`) |

Lockbox khulne se pehle `LOCKBOX_REGISTER.json` mein entry hoti hai. Ek strategy ka lockbox dobara khole to woh "naya trial" ginta hai
(DSR mein jud jata hai). Isse "jab tak pass na ho, dobara chalao" wali beimaani band hoti hai.

### Costs: sab se zaroori sach

SINDHU ka standard: **har taraf 0.10 % fee + 0.05 % slippage** (kam se kam). Research mein aur sakht model bhi hai (R4): coin ki
liquidity aur volatility ke hisaab se cost, kabhi 0.15 % har taraf se kam nahi.

**Asli misaal:** "Ichimoku 15m Indicator-Exit" strategy fees se pehle +6.24 % thi. Fees ke baad -62.31 %. Fees ne us ke gross munafe ka
16 guna kha liya (Chapter 16).

### Look-ahead se bachao

Backtest mein future ka data galti se use ho jaye (look-ahead), to har strategy jeeti hui lagti hai. Isliye: sirf *closed* candles,
proof tests, aur multi-timeframe data ka sahi alignment.

## 5.2 Backups aur restore drill

| kya | kab |
|---|---|
| Backup | har hafte (Itwaar 01:00 UTC ke baad) + jab chahein |
| Restore drill | har mahine ki 1 tareekh (02:00 UTC ke baad) + web button |

Restore drill: aakhri backup ko kholo, har table ka SHA-256 check karo, ek alag scratch database mein load karo aur rows gino. **Live
data ko kuch nahi hota.** Nateeja Telegram par aur Alerts page par.

**Asli misaal:** 20 Nov se Alerts page par "Restore drill abhi chalao" button hai. Button confirm maangta hai aur 10 minute mein ek hi
dafa chalta hai.

## 5.3 Cloud: Render + Supabase

### Kyun cloud

Laptop band ho to bhi scans chalne chahiye. Isliye September 2026 mein halka cloud runner (`cloud_runtime/app.py`) bana. Ye poore app ka
chhota hissa hai: sirf zaroori routers.

### Sabaq jo cloud ne sikhaye

| masla | hal |
|---|---|
| Render ka disk har restart par saaf | settings aur state Postgres mein |
| Cloud app mein router register nahi | naya feature = dono app files (`cloud_runtime/app.py` + `sindhu_web/server.py`) mein register; test |
| Binance / Bybit block (451) | OKX |
| OKX sirf ~300 candles deta hai | candle history ka hisaab us limit ke mutabiq |
| Neon database quota khatam (6 Nov) | Supabase Postgres par shift |
| Free plan so jata hai | catch-up log, tracker backfill, keep-awake options (`docs/KEEP_AWAKE.md`) |

### Deploy ka usool

Har server push ke baad: Render deploy live, `/health` 200, 10 minute saaf logs, aur MAIN + tracker ke hash pehle jaise. Warna foran
wapas (revert). Branch sirf `codex/trading-intelligence`; `main` ko koi haath nahi lagata.

### Database ki hifazat

Supabase mein har table par Row Level Security (RLS) ON, aur `anon` / `authenticated` roles ko koi grant nahi. Nayi table = migration +
tested rollback SQL. 20 Nov ko 93/93 tables RLS ON thin.

## Khulasa (5 baatein)

1. Backtest ka asli imtihaan lockbox hai, aur har dobara koshish ek trial ginti hai.
2. Fees aur slippage nateeja badal dete hain; standard 0.10 % + 0.05 % har taraf.
3. Backup har hafte, restore drill har mahine, live data ko chhooe baghair.
4. Cloud = Render (server) + Supabase (database, RLS ON).
5. Har deploy ke baad health, logs aur MAIN hash ki jaanch; galat ho to revert.

## Common mistakes / FAQ

- **"Backtest plus hai to strategy achi hai?"** Zaroori nahi; fees, lockbox aur luck tests dekhein.
- **"Lockbox dobara khol sakte hain?"** Khol sakte hain, magar wo naya trial ginta hai aur DSR sakht ho jata hai.
- **"Backup kahan hai?"** Database ki apni table mein (compressed + checksums); Backup status Alerts page par.
- **"Server kyun so jata hai?"** Render free plan; paid plan ya uptime ping owner ka faisla.
- **"`main` branch par push?"** Kabhi nahi.
