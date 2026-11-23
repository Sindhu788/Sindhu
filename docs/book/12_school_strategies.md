# 12. S: School aur Strategies

## 12.1 SINDHU School: system khud seekhe, owner bhi seekhe

School (17 Nov 2026) ek seekhne ki jagah hai: market ke concepts (regime, support / resistance, liquidity sweep, order block, FVG,
candle patterns) ko alag alag "units" bana kar imtihaan liya jata hai. Har unit ke liye:

- concept engine (bina look-ahead, 29 tests),
- chart workbench (50 coins, 15m / 1h / 4h / 1d, layers, replay),
- exam: frozen units, random entries aur buy-and-hold se muqabla,
- teacher mode, report cards, galtiyon ki list (sirf suggestions).

### School ka nateeja (lockbox 2026-08-01 .. 11-04, market upar: BTC +28 %)

| unit | 1h | 4h |
|---|---|---|
| regime | FAIL | FAIL |
| support / resistance | FAIL | FAIL |
| sweep | FAIL | FAIL |
| order block | FAIL | FAIL |
| FVG | FAIL | FAIL |
| candles | FAIL | FAIL |
| combo (LAB experiment) | FAIL | FAIL |

**PASS 0, FAIL 14.** Kisi market condition (upar / neeche / sideways) mein koi unit pass nahi hua, isliye koi "licence" nahi mila.

**Asli misaal:** support / resistance 4h ne 100 % random entries ko haraya, phir bhi paisa khoya. Kyun? Same stops ke saath random entries
bhi 0.3 % round-trip costs ke baad haarti hain. "Random se behtar" hona kaafi nahi; fees ke baad plus hona zaroori hai.

![School screen (app)](R:1.1.0/screenshots/11_school_light_hinglish.png)

## 12.2 Strategies: library ek nazar mein

SINDHU ki library mein 42 "manual build" strategies hain (documents / videos se rules nikaal kar haath se banayi gayi), 2 nayi shadow
strategies (ST-PB4H, ST-BR4H), aur 3 research strategies (S43, S44, S-A-vt). Is kitab mein strategies sirf **seedhe naam** aur group se
dikhti hain; poora naam aur code Appendix A mein.

### Groups (library, fees ke baad, 2025-11-01 .. 2026-11-04)

| group | kitni | fees se pehle plus | fees ke baad plus | sab se achi (baad) | sab se buri (baad) |
|---|---|---|---|---|---|
| Ichimoku | 7 | 4 | 3 | +3.21 % | -63.57 % |
| Liquidity sweep | 10 | 2 | 0 | -13.79 % | -59.34 % |
| FVG / Order block / SMC | 10 | 6 | 0 | -2.30 % | -55.68 % |
| Breakout / range | 6 | 2 | 0 | -14.73 % | -54.30 % |
| Reversal patterns | 6 | 3 | 0 | -8.07 % | -54.71 % |
| Trend / MA / zones | 3 | 2 | 0 | -3.11 % | -45.14 % |

### Har group ka ek-line faisla

- **Ichimoku:** sab se kam bura group; trailing-stop wale variants fees ke baad thode plus, magar DSR bahut neeche aur trades kam. *INCONCLUSIVE / FAIL.*
- **Liquidity sweep:** chhote timeframe, hazaron trades; fees ne sab kha liya. *FAIL.*
- **FVG / Order block / SMC:** 6 fees se pehle plus the, ek bhi baad mein nahi. *FAIL.*
- **Breakout / range:** breakouts aksar jhoote, aur costs upar se. *FAIL.*
- **Reversal patterns:** palatne ke andaze par trade; fees ke baad minus. *FAIL.*
- **Trend / MA / zones:** kam trades, chhota nuksan, edge nahi. *FAIL / INCONCLUSIVE.*

### Nayi aur research strategies

| naam | kya | verdict |
|---|---|---|
| ST-PB4H (trend pullback, 4h) | shadow strategy, Prompt 3 | lockbox FAIL, shadow mein |
| ST-BR4H (breakout + retest, 4h) | shadow strategy, Prompt 3 | lockbox FAIL, shadow mein |
| S43 | pre-registered allocation idea (Grand plan) | FAIL (BTC se peeche, DSR / PBO fail) |
| S44 | pre-registered allocation idea (Grand plan) | FAIL |
| S-A-vt | momentum + volatility target allocation | P13 ROBUST; forward test 2027-02-15 tak |

### Short names (ST1, ST2 ...)

Dashboard aur app par strategies ke chhote naam ST1 .. ST44 hain (`strategy_short_names.json`). Ek baar diya hua naam kabhi nahi badalta.
Name <-> Code screen (app) aur Appendix A mein poori list.

## Khulasa (5 baatein)

1. School ne 7 concepts ke 14 units jaanche: 0 pass.
2. Random se behtar hona kaafi nahi; fees ke baad plus hona chahiye.
3. Library ke 6 groups mein sirf Ichimoku ke 3 variants fees ke baad thode plus, wo bhi tests mein fail.
4. Nayi strategies pehle shadow / pre-registration se guzarti hain.
5. Strategy ke chhote naam kabhi nahi badalte; poori list Appendix A.

## Common mistakes / FAQ

- **"FVG ya order block mashhoor hain, phir fail kyun?"** Mashhoor hona edge nahi; is data aur in costs par fail.
- **"Ichimoku plus hai, MAIN mein kyun nahi?"** DSR aur walk-forward fail; trades kam.
- **"School ki galtiyon wali list se strategy theek ho jayegi?"** Design data mein bhi koi suggestion unit ko plus nahi bana saka.
- **"Strategy ka naam ST22 kyun?"** Chhota stable naam; asli naam Appendix A mein.
- **"Kya nayi strategies add ho sakti hain?"** Haan, pehle pre-registration (Chapter 8) se.
