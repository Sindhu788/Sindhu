# 15. Sach nateeje: trading aur research ka imaandar hisaab

## 15.1 Ek line mein

**45 strategies mein se 0 saare tests pass karti hain.** Paper wallets bhi fees ke baad thode minus hain. Is waqt SINDHU ke paas koi sabit
edge nahi.

## 15.2 Scorecard ka khulasa (`docs/research/SCORECARD.md`)

| group | window | strategies | pass |
|---|---|---|---|
| Library (42) | 2025-11-01 .. 2026-11-04, multi-coin | 42 | 0 |
| S43, S44 | 2019-08-01 .. 2026-10-30, daily | 2 | 0 |
| S-A-vt | 2018-03-06 .. 2026-10-31, daily | 1 | 0 (forward test baaki) |

### Fees ka asar (library)

| | plus strategies |
|---|---|
| fees se pehle | 19 / 42 |
| fees ke baad (0.10 % + 0.05 % har taraf, ya engine ki zyada cost) | 3 / 42 |

Top 3 (fees ke baad): Ichimoku 15m trailing (+3.21 %), Ichimoku 1d indicator-exit (+1.07 %), Ichimoku 1h trailing (+0.19 %). Teeno ka DSR
0.01 - 0.03: luck se alag nahi.

Sab se buri 3: Ichimoku 5m indicator-exit (-63.57 %), Ichimoku 15m indicator-exit (-62.31 %), Liquidity Sweep + Engulfing (loose)
(-59.34 %). Sab chhote timeframe par, hazaron trades.

### Daily strategies

| | fees se pehle | fees ke baad | max DD | Sharpe | BTC se farq | DSR |
|---|---|---|---|---|---|---|
| S-A-vt | +1692.6 % | +1472.2 % | -35.8 % | 1.21 | +897.8 % | 0.88 |
| S43 | +135.2 % | +68.2 % | -73.8 % | 0.44 | -598.2 % | 0.15 |
| S44 | +53.5 % | +35.7 % | -11.4 % | 0.48 | -630.6 % | 0.18 |

S-A-vt ka backtest bahut acha dikhta hai, magar DSR 0.88 (0.95 se kam) aur ye purana data hai. Isi liye forward test.

## 15.3 Paper wallets (20 Nov 2026, SQL)

| wallet | members | khule | band | realised P&L (fees ke baad) |
|---|---|---|---|---|
| MAIN | - | 0 | 0 (epoch 2) | 0 |
| LAB-1 | 2 | 2 | 3 | +0.19 |
| LAB-2 | 9 | 6 | 8 | -0.44 |
| LAB-3 | 14 | 1 | 3 | +0.01 |
| LAB-4 | 13 | 0 | 6 | -0.52 |
| LAB-5 | 3 | 0 | 0 | 0 |

LAB ka kul realised: -0.80 USD (23 trades). Ye bahut kam data hai: "Data kam hai - nateeja bharosemand nahi".

## 15.4 Kyun 0 pass

1. **Fees.** Chhote timeframe par itne trades ke fees munafa kha jaati hain.
2. **Luck ka hisaab.** 70 configs try hue; ek do ka achha Sharpe kismat bhi ho sakta hai (DSR).
3. **Waqt ke saath na chalna.** Walk-forward folds mein koi strategy 60 % folds mein plus nahi.
4. **Market ka mizaaj.** Lockbox ke dauraan market upar gaya; buy-and-hold ko harana mushkil.
5. **Rules dheele nahi kiye.** Nateeja achha dikhane ke liye koi gate ya cost kam nahi ki.

## 15.5 Ye kyun achi khabar hai

Agar ye tests na hote, to backtest ke 19 plus strategies dekh kar asli paisa lag jata aur fees ke baad doob jata. SINDHU ne paisa
lagane se pehle sach dikhaya.

## 15.6 Asli paisa (chhota disclaimer)

SINDHU paper trading system hai. Is kitab ka koi number investment salah nahi. Asli paisa sirf tab socha ja sakta hai jab koi strategy
saare tests + 90 din ka forward test paas kare, phir 3 mahine paper, aur shuru mein bahut chhoti raqam - aur ye faisla owner ka aur kisi
licensed advisor ki salah ke saath.

## Khulasa (5 baatein)

1. 0 / 45 pass; koi sabit edge nahi.
2. Fees se pehle 19 / 42 plus, baad mein 3 / 42, aur wo bhi luck test mein fail.
3. S-A-vt sab se umeed wali, forward test 2027-02-15 tak.
4. Paper wallets ka data abhi bahut kam.
5. Sakht tests ne paisa bachaya.

## Common mistakes / FAQ

- **"S-A-vt +1472 %, to abhi lagao?"** Nahi; backtest hai, DSR 0.88, forward test baaki.
- **"3 strategies plus hain to?"** Luck test (DSR ~0.01) mein fail.
- **"LAB minus hai, band karo?"** LAB experiment hai; data jama karna hi kaam hai.
- **"Kab tak koshish?"** Owner ek deadline tay kare (suggested 2027-08-15; Chapter 19).
- **"Fees kam wala exchange?"** Research ka minimum 0.10 % + 0.05 % hi rahega; kam fees ka faida alag se sabit karna hoga.
