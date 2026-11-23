# 7. E-F: Edge research aur Forward test

## 7.1 Edge kya hai

**Edge** = aisa faida jo sirf kismat se na ho aur fees ke baad bhi bache. SINDHU mein kisi strategy ko "edge wali" kehne ke liye ye
saare imtihaan paas karne hote hain:

| imtihaan | sawal | had |
|---|---|---|
| Fees ke baad munafa | kya costs ke baad bhi plus? | net > 0 aur Sharpe > BTC buy-and-hold |
| DSR (Deflated Sharpe) | itni strategies try ki, kya ye sirf "sab se lucky" to nahi? | DSR >= 0.95 (har trial gina) |
| PBO | best chuni hui strategy naye data par kitni dafa neeche gir jaati hai? | < 0.5 |
| Walk-forward | waqt ke alag hisson mein bhi chalti hai? | >= 60 % folds plus |
| Sample | kaafi trades? | >= 100 trades (allocation: >= 30 rebalances) |
| Drawdown | BTC se bura girna to nahi? | max DD BTC se bura nahi |
| Forward test | naye, ankhe data par paper mein | 90 din |

### DSR, aasan alfaaz mein

Agar aap 70 sikke uchhaalein, to koi ek sikka lagatar 6 dafa "heads" de sakta hai. Iska matlab ye nahi ke wo sikka jaadu ka hai. DSR
yahi hisaab karta hai: jitni zyada strategies try ki, utna bada Sharpe chahiye "kismat nahi" sabit karne ke liye. SINDHU mein 70
configs kabhi try hue the; isliye bar ooncha hai.

### PBO, aasan alfaaz mein

42 strategies ko 16 hisson mein baanto, 12,870 tareeqon se. Har dafa: purane hisse mein best wali chuno, aur dekho naye hisse mein wo
median se neeche to nahi. Library ka PBO 0.000 nikla: **matlab chunaav stable hai, munafa nahi**. Ranking fees ki wajah se hai (kam trade
karne wali kam haarti hain), magar sab se achi bhi paisa khoti hai.

## 7.2 Scorecard (GGM R1)

Har strategy ek table mein: fees se pehle aur baad, trades, win %, avg RR, PF, max DD, Sharpe, BTC se farq, DSR, PBO, verdict.
Web: Research > Scorecard. File: `docs/research/SCORECARD.md`. Ye report **kabhi MAIN eligibility nahi badalti.**

| group | strategies | pass |
|---|---|---|
| 42 library strategies | 42 | 0 |
| S43, S44 (pre-registered) | 2 | 0 |
| S-A-vt (forward test) | 1 | 0 (forward test poora hone tak) |
| **kul** | **45** | **0** |

**Asli misaal (spot-check):** scorecard ke 42 library rows ke trade counts aur gross totals grand integrity report se 42/42 bilkul
milte hain (test `tests/test_ggm.py`).

## 7.3 Fee-killers (GGM R2)

16 strategies fees se pehle plus thin aur baad mein minus. Timeframe ke hisaab se (library):

| TF | strategies | plus (pehle) | plus (baad) |
|---|---|---|---|
| 1m | 1 | 0 | 0 |
| 5m | 10 | 1 | 0 |
| 15m | 14 | 7 | 1 |
| 1h | 13 | 9 | 1 |
| 4h | 2 | 1 | 0 |
| 1d | 2 | 1 | 1 |

Sabaq: chhota timeframe = zyada trades = zyada fees. Agle research ka rukh 4h / 1d.

## 7.4 Pre-registration (GGM R4)

Naya idea test karne se **pehle** web par form bharo: hypothesis, rules, coins, timeframe, data window, costs, pass criteria (standard bar
pehle se bhara). Save karte hi record hamesha ke liye lock: deployed commit + rules ka SHA-256. Run sirf us id aur hash ke saath ho sakta
hai; hash na mile to run mana. Isse "data dekh kar rules badalna" mumkin nahi rehta.

## 7.5 Forward test: S-A-vt

S-A-vt ek *allocation* strategy hai: har hafte sab se mazboot 2 coins (60 din momentum), 40 % volatility target, aur BTC trend filter.
P13 research mein verdict **ROBUST** aaya: 2018 ke lockbox mein CAGR 13.7 % aur max DD -19.4 %, jab BTC -22.3 % aur -70 % par tha. Ye
risk kam karti hai. Asli imtihaan: **90 din ka paper forward test, 2027-02-15 tak.**

| cheez | kahan |
|---|---|
| roz ka record | `p13_shadow` table (keys SAVT, SA, BTCBH; 100 aur 1000 USD) |
| chhoota din | band candles se backfill, "backfilled" label ke saath |
| alert | position khule / band / badle to Telegram (GGM T10), din mein ek dafa |
| app / web | Lab tab, forward test dashboard, Home ka edge card |

**Usool:** forward test read-only hai. Koi page, button ya naya feature use badal nahi sakta. Har deploy ke baad tracker ka hash check
hota hai.

## Khulasa (5 baatein)

1. Edge = fees ke baad, kismat ke baad, naye data par bhi faida.
2. DSR luck ka hisaab karta hai, PBO chunaav ki stability, walk-forward waqt ki.
3. Scorecard: 0/45 pass; ye report MAIN ko kabhi nahi badalti.
4. Pre-registration: rules pehle lock, phir data.
5. S-A-vt ka 90 din ka forward test 2027-02-15 tak chalega, bina chhede.

## Common mistakes / FAQ

- **"Sharpe achha hai to DSR fail kyun?"** Bahut trials ke baad ek achha Sharpe kismat bhi ho sakta hai.
- **"PBO 0 matlab perfect?"** Nahi; sirf chunaav stable hai. Munafa alag sawal hai.
- **"S-A-vt ROBUST hai to MAIN mein kyun nahi?"** Forward test poora hona baaki hai.
- **"Pre-registration mein galti ho gayi?"** Edit nahi hoti; nayi banao jo purani ka id `supersedes` mein likhe.
- **"Sealed data kab khulega?"** Sirf jab owner ek pre-registration ke saath unseal kare.
