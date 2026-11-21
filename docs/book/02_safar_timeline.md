# 2. SINDHU ka safar - A se Z tak

![SINDHU ka safar (timeline)](assets/journey_light.svg)

Ye chapter poori kahani hai: pehle khayal se le kar 20 November 2026 tak. Har tareekh ke saath likha hai ke wo **EXACT** hai (commit ya
transcript ka timestamp) ya **ESTIMATED** (andaza, aur kaise). Owner ki soch sirf unke apne likhe messages, master plans aur docs se li gayi
hai; jahan saboot nahi mila wahan saaf likha hai "saboot nahi mila". Koi jazbaat ya irada gadha nahi gaya.

## 2.1 Pehla khayal: kyun shuru hua

SINDHU 2.0 documentation (4 Sep 2026, EXACT: commit) ke mutabiq SINDHU "ek akele bande (CEO) ne, part-time, Claude Code ke saath milkar"
banaya: koi team nahi, koi funding nahi, ek laptop aur baad mein ek free cloud server. Project ka "north star" code ke andar likha hai:

> "AI is only a temporary teacher. SINDHU must become independent after learning." (`ai_integration/__init__.py`)

Maqsad paisa tha. 20 Nov 2026 ko owner ne khud likha (transcript, EXACT): unka asli plan trading se paisa kamana tha, aur wo ab tak nahi hua.
Mission page par goal "$3 roz (paper)" likha hai.

> **Owner ne kya socha (saboot: transcript 9 Nov 2026, 15:39 UTC)** - Owner ne ek aisi strategy maangi jis se "50 plus win ratio, 1:2
> ratio ke saath roz signals" aayen, aur saath likha ke abhi ka haal "bilkul sahi nahi". Isi se Prompt 3 ki do 1:2 strategies bani.

### Socha kya tha, bana kya

| socha tha (evidence) | bana kya (20 Nov 2026) |
|---|---|
| khud seekhne wala trading bot jo roz signal de | research lab jo har idea ko sakht imtihaan se guzarta hai |
| 50 %+ win, 1:2 RR, roz munafa | 0 / 45 strategies pass; paper wallets fees ke baad thode minus |
| AI se strategies samajhna | AI sirf import mein; faisla hamesha rules |
| laptop par chalta bot | Render server + Supabase + Android app + do demo |
| Telegram par signals | Telegram par alerts, status, guests; public signals sirf high-confidence |

## 2.2 Shuru ke tajurbe (Alpha Signal Bot, Colab)

**Saboot nahi mila.** "Alpha Signal Bot" naam ka koi file, commit ya doc is PC (D:, Downloads, Documents, Desktop, transcripts) par nahi mila.
"Colab" sirf ek jagah aata hai: `BACKTESTING_MASTER_SPEC.md` mein ek idea ke tor par ke SINDHU ka backtest kisi "reference implementation
(jaise Colab backtest)" se milaya jaye. Is se pehle ka koi bot ya pipeline yahan likha nahi ja sakta.

## 2.3 SINDHU 1.0: backtesting engine aur dashboard (July 2026)

| tareekh | kya | kism |
|---|---|---|
| 12 Jul | pehla commit: "SINDHU trading bot after backtesting hang / lesson-veto / history fixes" | EXACT (commit) |
| 13-14 Jul | automation pipeline, candle cache, "SINDHU CEO" command center | EXACT |
| 19 Jul | Evolution engine, strategy generator, mobile-responsive dashboard | EXACT |
| 20-24 Jul | backtest ke wo bugs jo lagbhag har nateeja negative dikhate the; master spec (20 requirements) | EXACT |
| 26-30 Jul | paper trading groups, self-learning, Feature Control Center, Telegram signals (Wilson gate) | EXACT |

Pehla commit hi "fixes" ka tha, matlab kaam 12 July se pehle shuru ho chuka tha (ESTIMATED: kitna pehle, iska saboot nahi).

## 2.4 August 2026: AI import, Telegram, pehla audit

AI ke zariye strategy documents se rules nikaalna (multi-pass extraction, Incomplete Lock), Challenge mode, Strategy Wizard / Lab, Roman
Urdu clarification. **19 Aug: Full System Audit** (PDF, 9 pages, EXACT: report date): dashboard-wide hang bug aur live paper trading mein
stop-loss ka ek safety gap pakda gaya.

## 2.5 SINDHU 2.0 aur cloud (September 2026)

| tareekh | kya | kism |
|---|---|---|
| 1 Sep | halka cloud runner (pehle Railway ke liye, phir Render) | EXACT |
| 4 Sep | Grand feature expansion (~110 features), Self-Learning engine, **SINDHU 2.0 documentation** | EXACT |
| 7 Sep | Binance 451 geo-block -> Bybit | EXACT |
| 8 Sep | 89 page System Report (features, database, strategies, results) | EXACT (report date) |
| 9 Sep | trades ka crash fix (numpy values Postgres mein) | EXACT |
| 16-17 Sep | A-to-Z audit; confidence % ka sach (75.8 % dikhaya, asli jeet 18 %) | EXACT |

> **Turning point 1: confidence % ka sach (17 Sep 2026).** Hath se bana "confidence" kabhi asli nateejon se check nahi hua tha. Calibration
> ke baad dikhaya jane wala number 75.8 % se 36.3 % par aaya (asli jeet 18 % ke qareeb). Yahin se usool bana: **pehle naapo, phir maano.**

## 2.6 October 2026: Codex ka daur aur database ka band hona

October mein sirf 26 commits (EXACT). **10 Oct ka Master Audit** (PDF, Roman Urdu, EXACT) ke mutabiq cloud database **5 Oct ko expire** ho
gayi thi aur 8 Oct ke logs mein app startup fail hota dikha; 8 code defects aur 4 operations findings. Isi daur mein code ek alag tool
(Codex) se badla gaya; 2 Nov ke pehle prompt ke background mein likha hai ke uske baad cheezein toot gayi aur signals galat ya gayab the.

## 2.7 Recovery (2-5 Nov 2026)

| tareekh | kya | kism |
|---|---|---|
| 2 Nov 19:26 UTC | read-only investigation (Prompt 1) | EXACT (transcript) |
| 3 Nov | recovery branch, signals ki asli wajah: OKX ka ~300 candle limit | EXACT |
| 3-5 Nov | Day 2-7 "grand master" prompts: stabilise, scan speed, forensics, data platform | EXACT |

> **Owner ne kya socha (3 Nov 2026, transcript)** - Owner ne poocha ke project mein kya missing aur galat hai, aur "tum meri jagah hoti to
> kya karti", bullet points mein. Jawab mein pehle signals ke env vars aur Telegram filter aaye.

## 2.8 Master plans aur nayi database (5-16 Nov 2026)

Owner ne apni likhi plan files (MASTER_PLAN, V2, V3, ALL, V4) attach kar ke kaam diya (EXACT: transcripts). 6 Nov ko **MAIN_WALLET** bana:
$100 ka "asli jaisa" paper wallet, risk 1 %, max 4 positions, fees + slippage, long-only, daily loss limit (EXACT: commit 759cb5b). Usi
din Neon database quota khatam hua aur cloud 6 Nov 17:32 UTC se band hua (EXACT: report). 7 Nov tak **Supabase** par shift (EXACT: commit
371ccb4: "Supabase round trip ~20 ms").

> **Owner ne kya socha (8 Nov 2026, transcript; English message ka khulasa)** - Settings jaise faislon mein sab se safe option khud chuno
> aur owner se mat poochho; aur koi test ya deploy chal raha ho to beech mein khaali mat baitho. Ye do baatein baad ke har prompt ka usool bani.

16 Nov: **epoch 2** - purana MAIN archive aur $100 se nayi shuruaat, saath mein loss rokne wale gates F1-F8 (EXACT: Prompt 1 report).

## 2.9 Login, nayi strategies aur lockbox (16-17 Nov 2026)

Private login (entry link + code), core-sphere login design (owner ne 9 Nov ko kaha tha: naam upar, beech mein sirf "core"), do nayi 1:2
strategies (ST-PB4H, ST-BR4H), backtest framework aur Results page. 17 Nov: 42 library strategies ka lockbox: **PASS 0, FAIL 38,
INCONCLUSIVE 4** (EXACT: Grand report). School (14 units): 0 pass.

> **Turning point 2: lockbox (17 Nov 2026).** Pehli dafa saari library ek hi imaandar imtihaan se guzri, aur koi pass nahi hui.

## 2.10 Research engine: P12 aur P13 (18 Nov 2026)

P12: kam-kharch, kam trade wali strategies ka research; rules pehle freeze, 75 coins ka archive (0 checksum mismatch). P13: S-A-vt ki gehri
jaanch, verdict ROBUST (drawdown kam), aur **roz ka shadow tracker** jo forward test ban gaya (2027-02-15 tak) (EXACT: commit 72605a8).

## 2.11 Mobile app (18-19 Nov 2026)

> **Owner ne kya socha (19 Nov 2026, transcript)** - Laptop par tests Windows scanning ki wajah se bahut dheere the. Owner ne likha ke
> security settings ya Defender ko **mat badlo**, aur poora suite GitHub Actions par chalao. Isi se usool bana: Flutter build sirf cloud mein.

Mobile P1 (heartbeat, sealed fresh data, backups), P2 (poori read-only app, signed releases), P3 (v1.0.0, LAB-1..5, app lock, owner
controls). LAB-1..5 ka commit 463ce5a (EXACT; 19 Nov UTC).

## 2.12 Grand plan, demos, web LAB (19-20 Nov 2026)

| tareekh | kya | kism |
|---|---|---|
| 19-20 Nov | Grand plan: DSR / PBO / walk-forward; S43 aur S44 pre-registered aur FAIL; app v1.1.0 | EXACT |
| 20 Nov | offline demo app (commit 519ac0a), demo website (8255d03), web LAB pages | EXACT |
| 20 Nov | GGM: scorecard 0 / 45, fee-killers, performance strip, 10 trading features, ye kitab | EXACT |

> **Turning point 3: "0 strategies pass" (19-20 Nov 2026).** DSR mein 0 / 42, S43 / S44 FAIL, aur scorecard mein 0 / 45. Fees se pehle
> 19 / 42 plus thin, baad mein 3 / 42.

> **Owner ne kya socha (20 Nov 2026, transcript)** - Owner ne likha ke SINDHU local, web aur app ban gaya, magar asli plan, trading se paisa,
> ab tak nahi hua; aur poocha ke kya karna chahiye, kya chhoot gaya, kya upgrade ho. Jawab mein research par focus aur features kam karne ki
> salah aayi, aur usi se GGM prompt bana.

## 2.13 Tab aur ab

| | Jul 2026 (shuruaat) | Sep 2026 (2.0) | 20 Nov 2026 |
|---|---|---|---|
| kahan chalta | laptop | laptop + Render | Render + Supabase + Android + demos |
| database | SQLite | SQLite + cloud Postgres | Supabase Postgres (93 tables, sab RLS ON) |
| strategies | import + backtest | library + evolution | 42 + 2 shadow + 3 research; scorecard 0 / 45 |
| paper wallet | har strategy ki book | groups | MAIN ($100, sirf validated) + LAB-1..5 + custom LAB |
| sach ka paimana | backtest nateeja | confidence % | lockbox, DSR, PBO, walk-forward, forward test |
| tests | shuruaat | ~2,200 | ~3,740 |
| commits | 1 | 237 | 818 |

## 2.14 Sabaq

1. **Pehle naapo, phir maano** (confidence % ka sach).
2. **Fees sab se bada dushman** (16 fee-killers).
3. **Pehle rules, phir data** (pre-registration, lockbox register).
4. **MAIN ko koi nahi chhoota** (gates sirf sakht, risk logic sirf LAB par).
5. **Cloud mein naya route = dono app files mein** (do dafa toota).

### Agar dobara shuru karun to... (saboot se nikale sabaq; owner ke apne alfaaz nahi)

- Pehle hi din costs (0.10 % + 0.05 %) aur lockbox ke saath backtest.
- Chhote timeframe se pehle 4h / 1d.
- Har strategy idea ke liye pehle pre-registration.
- Free database / free server ki hadon ka plan shuru se (backup, keep-awake).
- Ek hi tool se code badalna, aur har badlav ke baad tests.

## Khulasa (5 baatein)

1. SINDHU ek bande ka part-time project hai jo paisa kamane ke khayal se shuru hua.
2. July-September: engine, AI import, Telegram, cloud; October: database aur Codex ke masle.
3. November: recovery, MAIN wallet, Supabase, lockbox, research, app, demos.
4. Teen bade mod: confidence % ka sach, lockbox, aur 0 / 45.
5. Aaj SINDHU ek imaandar research lab hai; paisa abhi sabit nahi.

## Common mistakes / FAQ

- **"Alpha Signal Bot kahan hai?"** Is PC par koi saboot nahi mila; isliye kitab mein nahi.
- **"Kya tareekhein pakki hain?"** Jahan EXACT likha hai wahan commit / transcript; baaki andaza.
- **"Owner ki soch kahan se?"** Sirf unke apne messages aur plan files se, chhote iqtibas.
- **"SINDHU 2.0 kya tha?"** 4 Sep 2026 ki poori documentation aur ~110 features ka daur.
- **"Kya kahani khatam?"** Nahi; forward test 2027-02-15 tak.
