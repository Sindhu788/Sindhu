# Web LAB wallets: final report (Hinglish)

## 1. Form ka asli masla
Form "kuch nahi karta" lagta tha, magar request asal mein server tak pahunchti thi. Render ke app log mein 5 baar `POST /api/v5/wallets` dikhta hai
(18 Nov 02:30, 02:30, 02:39, 07:45 aur 20 Nov 02:45 UTC), aur har baar jawab **400 Bad Request** tha. Matlab login aur CSRF token theek the, magar
server ki validation ne input mana kar diya: naam, balance, strategy ya exit profile mein se kisi field par. Wajah sirf 7 second ke ek chhote toast
mein aati thi. Field laal nahi hota tha, browser pehle check nahi karta tha, aur server reason log nahi karta tha, isliye lagta tha kuch hua hi nahi.
Render ke HTTP request view mein shayad isliye POST nazar nahi aaya. Owner ne kaunsa field galat bhara tha, ye ab pata nahi chal sakta
(reason kabhi log nahi hua), isliye ye NOT VERIFIED hai.

Doosra, alag masla: LAB-1..5 `lab_wallets` table mein hain, magar web page sirf `wallets` table padhta tha. Isliye page par "Kul wallets: 1" aur
"Abhi koi LAB wallet nahi" dikhta tha.

**Fix:**
- Browser request bhejne se pehle har field check karta hai.
- Galti usi field ke neeche aur upar ek error box mein likhi rehti hai (Hinglish + English).
- Server `{field, hi, en}` lautata hai aur log mein sirf field ka naam likhta hai.
- Native multi-select ki jagah ab checklist hai: search, "Sab chuno" aur "Clear" ke saath.
- Page ab dono LAB systems padhta hai.

## 2. Haal (Part 1-6)
| part | haal | saboot |
|---|---|---|
| 1 Diagnose | DONE | Render logs (5 x 400); isolated local server par Playwright (1280 + 360): POST 200, 0 console/CSP errors; `docs/WEB_LAB_STATE.md` |
| 2 Create + validation + picker + pause/resume/archive | DONE | `paper_trading/lab_web.py`: 3-40 chars, letters/numbers/-/_, MAIN aur LAB-1..5 naam reserved, naam unique, balance 10-10000, kam se kam 1 strategy, max 10 custom LAB. Audit `config_change_log` + Telegram note. Rate limit: 5 create, 30 writes per 10 min. Archive soft hai. Custom LAB routing par per-strategy pause aur shared LAB gate lagte hain |
| 3 Web sections + detail page | DONE (local), live NOT VERIFIED | `pages_labw.js`: MAIN + NO_ELIGIBLE explainer, LAB-1..5, custom LAB, sahi total, detail page (members + pause/resume, khule/band trades, CSV, equity + drawdown, why-not 7 din, disclaimer) |
| 4 API | DONE | `/api/v5/lab/*` dono app files mein registered. Live par bina login 401. MAIN par write -> 403 + audit (test). Phone par `lab_strategy_pause/resume` |
| 5 Tests | PARTIAL | `tests/test_web_lab.py`: 26 passed. Poora suite local: 3738 passed. CI tests run 44707299998 green. Playwright `tests/web_lab_e2e/run_ui.py` local par 58/58 PASS (desktop + mobile). **Live dashboard par Playwright: BLOCKED**, kyunki owner password chahiye (main nahi daal sakta) |
| 6 Deploy + verify + docs | DONE | Deploy `bda93fc` live 09:03:51 UTC, /health 200, logs clean (sirf purani coingecko fallback line). Docs: LAB_WALLETS.md (web section), OWNER_TODO, BOOK_UPDATES, CHANGELOG. 16 screenshots `D:\sindhu_releases\web-lab-1.0.0\screenshots\` mein (local isolated server, test data) |

## 3. LAB-1..5: SQL (live, 09:05 UTC)
| wallet | members | khule | band | realised P&L (fees ke baad) | fees | jeet | aakhri hourly equity |
|---|---|---|---|---|---|---|---|
| LAB-1 | 2 | 2 | 3 | +0.1859 | 0.0920 | 3/3 | 99.97 |
| LAB-2 | 9 | 6 | 8 | -0.4424 | 0.0669 | 2/8 | 99.46 |
| LAB-3 | 14 | 1 | 3 | +0.0078 | 0.0243 | 2/3 | 99.99 |
| LAB-4 | 13 | 0 | 6 | -0.5249 | 0.0528 | 0/6 | 99.48 |
| LAB-5 | 3 | 0 | 0 | 0 | 0 | - | 100.00 |

Members 2/9/14/13/3 hain, jaise prompt mein the. Page ye numbers usi SQL query aur usi function (`lab_buckets.wallet_numbers`) se banata hai.
Ye baat tests se pakki hai: card members == SQL members, aur trades/fees API == DB.

**Live page ko in numbers se aankh se milana NOT VERIFIED hai**, kyunki owner login chahiye. Equity mein khule trades ki abhi ki price bhi judti hai,
isliye page par equity upar ke snapshot se thoda alag ho sakti hai.

## 4. Custom LAB wallet 4 qadam mein
1. Web > Wallets > "Naya LAB wallet". Warning padho.
2. Naam (jaise `test-4h`, space nahi) aur balance (10-10000) bharo.
3. List mein strategies dhoondo aur tick karo (kam se kam 1). Har line par verdict, win % aur backtest trades dikhte hain.
4. "LAB wallet banao" > "Haan, banao". Hara message aur naya card aata hai. Card dabao to detail page khulta hai.

## 5. MAIN aur forward test: pehle vs baad
| | pehle (08:40 UTC) | baad (09:05 / 09:15 UTC) |
|---|---|---|
| MAIN | cash 100.00000000, epoch 2, 0 open, wallet_positions md5 8a63edc1 | wahi, wahi md5 |
| S-A-vt tracker | 12 rows, 19 Nov tak md5 5d87d9da | wahi |
| LAB members | 2/9/14/13/3 | wahi |
| `wallets` table | 1 row (MAIN) | 1 row (koi test wallet live par nahi bana) |
| RLS | 93/93, grants 0 | 93/93, grants 0 (nayi table nahi) |

## 6. NOT VERIFIED aur risks
- **Live Playwright aur live page vs SQL:** BLOCKED, owner password chahiye. Owner chahein to khud chala sakte hain:
  `LAB_E2E_USER` / `LAB_E2E_PASS` set karo, phir `python tests/web_lab_e2e/run_ui.py https://sindhu-cloud-1.onrender.com out`.
  Script ek test wallet banata hai aur use archive kar deta hai.
- **Live par test LAB wallet:** isi wajah se main ne live par koi test wallet nahi banaya, isliye hatane ko bhi kuch nahi hai.
- **Purane 5 failures ka field:** owner ka kaunsa field galat tha, ye pata nahi chal sakta.
- **Decay resume:** decay monitor ki roki strategy resume karne se woh SAARE LAB wallets mein chalu ho jati hai (decay list ek hi hai).
  UI ye baat confirm se pehle batata hai.
- **Custom LAB sirf long leta hai:** research groups shorts bhi mirror karte hain.
- **Purane "why-not" records nahi hain:** research groups ke liye why-not-taken record isi deploy se shuru hua, isliye pehle 7 din mein kam dikhega.
- **Equity curve gap:** research groups ki equity curve hourly snapshot se aati hai. Server soya ho to beech mein gap reh sakta hai.
