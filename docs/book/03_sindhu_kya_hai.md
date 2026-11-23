# 3. SINDHU kya hai: ek nazar mein poora system

![SINDHU ka architecture](assets/architecture_light.svg)

## Ek paragraph mein

SINDHU ek **crypto research aur paper-trading system** hai. Ye strategies ko purane data par jaanchta hai (backtest), unhein nakli paise
se asli market prices par chalata hai (paper trading), sakht tests se pata lagata hai ke kisi strategy mein asli faida (edge) hai ya
sirf kismat, aur sab kuch ek web dashboard, ek Android app aur Telegram bot par dikhata hai. Asli paisa kabhi nahi lagta.

## Hisse (components)

| hissa | kya karta hai | kahan chalta hai |
|---|---|---|
| Cloud server (FastAPI) | scans, paper wallets, API, web dashboard | Render (free plan), `cloud_runtime/app.py` |
| Database | wallets, trades, research, settings | Supabase Postgres (har table par RLS ON) |
| Paper engine | har scan mein coins dekhta hai, research positions kholta hai | server ke andar |
| MAIN wallet | asli paper wallet: sirf validated strategies, sakht gates | `paper_trading/wallet.py` |
| LAB wallets | experiment wallets: research groups (LAB-1..5) aur custom LAB | `lab_buckets.py`, `multi_wallet.py` |
| Forward-test tracker | S-A-vt ka roz ka record (2027-02-15 tak) | `p13_shadow` table |
| Research lab | backtests, lockbox, DSR, PBO, walk-forward, scorecard | laptop (`research/`) + nateeje `docs/` mein |
| Web dashboard | owner ka control room | browser, login ke saath |
| Android app | read-first app, app lock, widgets | Flutter; build sirf GitHub Actions par |
| Telegram bot | alerts, status, guest codes, owner panel | server se |
| Demo app + demo website | doston ko dikhane ke liye; sirf sample data | alag app / alag Render service |

## Ek trade ka safar (misaal)

Maan lein 19 Nov ko ETH/USDT par ek strategy ka signal bana:

1. **Scan:** server har kuch minute mein 10 coins ke closed candles dekhta hai (OKX ka public data).
2. **Research position:** strategy ka signal aaya to engine ek *research position* kholta hai (ye sirf record hai).
3. **MAIN ka faisla:** MAIN wallet gates chalata hai: kya strategy validated hai? timeframe allowed? regime theek? Abhi 0 strategies
   validated hain, isliye MAIN "NO_ELIGIBLE_STRATEGY" kehta hai aur trade nahi leta. Ye design hai.
4. **LAB mirror:** agar ye strategy kisi LAB wallet ki member hai, to LAB apne paise se wahi trade mirror karta hai: slippage 0.05 % aur
   fee 0.10 % har taraf ke saath. Agar LAB nahi leta to wajah `lab_journal` mein likhi jaati hai ("Trade kyun nahi liya").
5. **Band hona:** research position band hui to LAB ka mirror bhi band; P&L fees ke baad.
6. **Dikhna:** web Wallets page, app aur Telegram par; Home ki performance strip mein MAIN, LAB aur forward test **alag** rows mein.

## Teen sunehre usool

1. **Paper only.** Order lagane ka koi code nahi, exchange ki koi key nahi.
2. **MAIN ko koi nahi chhoota.** MAIN ke gates, epoch aur positions read-only hain. Naya risk logic sirf LAB par; MAIN ke liye sirf
   "shadow" (alert).
3. **Pehle rules, phir data.** Har nayi strategy ke rules pre-register hote hain (commit + SHA-256), phir data chalta hai.

## Data kahan se aata hai

| data | source | note |
|---|---|---|
| Live candles (scan) | OKX public API | Render se Binance / Bybit block |
| BTC benchmark (dashboard) | Kraken public daily candles | 6 ghante cache |
| Research history | Binance archive (laptop), Bitstamp, Coinbase | research sirf 2026-11-04 tak |
| Sealed fresh data | server 2026-11-05 se khud jama karta hai | research nahi padh sakti (future lockbox) |

## Settings aur secrets

Server ke saare secrets Render ke environment variables mein hain. Is kitab mein sirf naam: `DATABASE_URL`, `TELEGRAM_BOT_TOKEN`,
`OWNER_CHAT_ID`, `DEMO_BRIDGE_SECRET`, `SINDHU_ENTRY_TOKEN`, `SINDHU_ENTRY_CODE`. Feature flags `grand_flags` table ya
`SINDHU_FLAG_<NAAM>` env se on/off hote hain; har naya feature flag ke peeche aata hai.

## Khulasa (5 baatein)

1. SINDHU = research + paper trading + dashboard + app + Telegram; asli paisa nahi.
2. Server Render par, database Supabase par (RLS har table par ON).
3. MAIN sirf validated strategies se trade karta hai; abhi koi validated nahi, isliye MAIN intezar mein.
4. LAB wallets experiment hain; har chhoda gaya trade ki wajah likhi jaati hai.
5. Research ke liye data 2026-11-04 par rukta hai; uske baad ka data sealed hai.

## Common mistakes / FAQ

- **"MAIN trade kyun nahi kar raha, kya bug hai?"** Nahi. 0 strategies validated hain; MAIN design ke mutabiq intezar karta hai.
- **"LAB aur MAIN ka paisa milta hai?"** Kabhi nahi. Alag tables, alag cash.
- **"AI trade ka faisla karta hai?"** Nahi. AI sirf strategy documents samajhne aur chart par raye dene mein; faisla rules karte hain.
- **"Server so kyun jata hai?"** Free plan; Chapter 12 aur `docs/KEEP_AWAKE.md`.
- **"Kya laptop zaroori hai?"** Live system cloud par hai; laptop research aur builds ke liye.
