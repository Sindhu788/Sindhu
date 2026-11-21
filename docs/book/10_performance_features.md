# 10. P: Performance dashboard aur trading features

GGM (20 Nov 2026) ne dashboard par "performance" ko seedha aur imaandar banaya. Teen usool har jagah:

1. **MAIN, LAB aur forward test hamesha alag rows.** Inhein jod kar ek "overall" number kabhi nahi banta.
2. **Har number fees ke baad.**
3. **30 se kam trades par warning:** "Data kam hai - nateeja bharosemand nahi".

## 10.1 Edge card (Home)

Ek line jo sab batati hai: `Pass strategies: 0/45 | Forward test: day X/90 | LAB (fees ke baad): +/-Y %`. Card se Scorecard ka button.

## 10.2 Performance strip (Home)

Periods: Aaj, Kal, 7 din, 15 din, 1 mahina. Har row (MAIN, LAB, Forward test) ke liye: net P&L fees ke baad, return %, trades, win %,
RR (avg jeet / avg haar), profit factor, max drawdown, pichle barabar period se farq (tir upar / neeche) aur BTC se farq. LAB row ke
andar har wallet alag.

| row | data | note |
|---|---|---|
| MAIN | `wallet_positions`, sirf current epoch | abhi 0 trades |
| LAB | `lab_trades` + custom `lab_positions` | per wallet bhi |
| Forward test | S-A-vt 1000 USD tracker ki equity | allocation: trades = rebalances |

BTC ka hisaab Kraken ke public daily candles se. "Aaj" ke liye daily data se BTC ka badlav pata nahi chalta, isliye wahan "--".

**Asli misaal (SQL spot-check):** test mein MAIN ke 7 din ka net P&L seedhi SQL (`SUM(pnl)` current epoch) se milaya gaya: barabar.

## 10.3 Das trading features (T1-T10)

| # | feature | kya karta hai | flag |
|---|---|---|---|
| T1 | Paper vs live | future asli account ko paper se milane ka dhancha; abhi "no live account" | OFF |
| T2 | Execution quality | har LAB fill: model (0.05 % slippage, 0.10 % fee) vs asal; had se zyada farq par alert | ON |
| T3 | Shadow "agar asli hota" | har band LAB trade ka asli-cost andaza (kam se kam 0.15 % har taraf) | ON |
| T4 | Trade replay | chart par entry / exit, stop / target, wajah | ON |
| T5 | Leaderboard | 7 / 30 / 90 din, fees ke baad; "salah nahi" | ON |
| T6 | Risk of ruin | Monte Carlo: 50 % girne ka imkaan | ON |
| T7 | Position size | account, risk % (1 default, 2 max), stop -> quantity; sirf spot | ON |
| T8 | Benchmarks | equity chart par BTC buy-and-hold aur mahana DCA | ON |
| T9 | Heatmap | har wallet ka mahina-war return + jeet / haar streaks | ON |
| T10 | S-A-vt alert | forward test ki position khule / band / badle to Telegram | ON |

### T6 ki misaal

Win 40 %, avg jeet 2R, avg haar 1R, risk 1 % per trade, 200 trades, 2,000 raaste: simulation batata hai kitne raaston mein 50 % gir
gaye. Risk 2 % karo to ye imkaan tezi se badhta hai. Ye "planning" hai, forecast nahi.

### T7 ki misaal

Account 1000, risk 1 %, entry 100, stop 95: quantity = 10 / 5 = 2 coins (notional 200). Stop bahut paas ho aur quantity account se zyada
ho jaye, to size account tak kaat di jaati hai (leverage nahi).

## 10.4 Monthly Edge scoreboard (R5)

Har mahine ki 1 tareekh ko ek page: pass strategies, forward test ka din aur BTC se farq, MAIN ka mahina, har LAB wallet ka mahina, nayi
pre-registrations aur faisle. Web par, PDF mein (bina extra library ke bani choti PDF) aur Telegram par.

## Khulasa (5 baatein)

1. Edge card ek line mein haalat batata hai.
2. Performance strip: 5 periods, 3 alag rows, sab fees ke baad.
3. T1-T10: monitoring aur planning ke tools; koi bhi order nahi lagata.
4. Kam data par warning hamesha.
5. Scoreboard har mahine khud banta hai.

## Common mistakes / FAQ

- **"MAIN + LAB jod kar total kyun nahi?"** Jodne se jhoota sukoon milta hai; dono ke usool alag hain.
- **"Leaderboard ki top strategy MAIN mein?"** Nahi; leaderboard sirf paper ka record hai.
- **"Risk of ruin 0 % aaya, to safe?"** Sirf us maane hue data ke liye; asli market alag ho sakti hai.
- **"Trade replay mein candles nahi?"** Exchange ne waqt par data nahi diya; details phir bhi dikhti hain.
- **"BTC benchmark line nahi dikhi?"** Curve 2 din se chhoti ho to line nahi banti.
