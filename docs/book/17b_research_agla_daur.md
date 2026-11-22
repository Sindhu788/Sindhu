# Research ka agla daur: protocol, rozana / haftawar plan, nateeje

Ye chapter batata hai ki ab SINDHU mein research kaise hota hai, kyun hota hai, roz aur har hafte kya chalta hai, aur pehle bade run ka nateeja kya aaya. Sab kuch **paper** hai; koi asli paisa nahi, koi trading salah nahi.

## Pehle ek sach (kyun itni sakhti)

Chhote traders ke baare mein jo studies mashhoor hain (Brazil ke day-traders, EU ke CFD accounts, crypto-app users) unmein zyada log nuksaan mein bataye jaate hain. Ye numbers mere dekhe hue nahi hain: owner ke diye hue brief se aaye hain, isliye **UNVERIFIED** hain (`docs/research/RESEARCH_BRIEF_2026-11-21.md`). Jo hum khud dekh chuke hain wo ye hai: hamari library ki 45 strategies mein se **0** ne fees ke baad test paas kiya. Isliye agla daur "aur naye pattern" nahi, balki "kam, saaf, pehle se likhe hue test" hai.

## Protocol (pehle likho, phir chalao)

* **Pre-registration:** variants, tareeka aur paas hone ki shart run se *pehle* `docs/research/PREREG_NX.md` mein likhi gayi; uska hash file mein hai aur runner har baar hash check karta hai. Badla to run rukega.
* **Trial counter N = 87:** jitne ideas pehle aazmaaye gaye, un sab ko giniye. Har naya idea counter badhata hai, aur har "Deflated Sharpe" is ginti se ghataya jata hai (zyada koshish = zyada tukka-sanyog ka khatra).
* **Eligibility:** ek round trip par gross edge kam se kam **0.60 %** (cost 0.30 % ka 2 guna). Isse kam ho to strategy ginti mein hi nahi aati.
* **CPCV + PBO:** data ko tukdon mein baanta, har tukda alag test; PBO (overfit ka andaaza) 16 splits aur 15 series par.
* **1,000 random-timing runs:** wahi trade-count, magar entry ka waqt random. Agar random timing bhi utna hi kamaye to rule mein koi edge nahi.
* **Lockbox (2017-08-17 se 2019-12-31):** ek baar khulta hai, guard file `NX_LOCKBOX_OPENED.json` ke saath. Do baar nahi.
* **Main window:** 2020-01-01 se 2026-10-31. **Sealed fresh window:** 2026-11-05 ke baad ka data abhi band hai; forward table `research_candles_daily_fwd` sirf jama karti hai.
* **Fees:** har side 0.1 % + 0.05 % slippage. Bina label ke koi number fees se pehle ka nahi.

## Roz aur har hafte kya chalta hai

**Roz (khud):** tracker ka record (00:02 UTC), forward daily candles ka jama hona, subah 08:00 PKT heartbeat message, gap / stale alert, aur (flag ON hone par) 5-minute scan trigger. Raat ko 03:30 par encrypted DB backup (PC par).

**Har hafte (owner, 10 minute):** Edge scoreboard padhna; Chart Lab shadow log ka summary (kitne band signal, fees ke baad R); heartbeat ka record. Kuch tune nahi karna.

**Har mahine:** scoreboard 1 tareekh ko khud aata hai; naya idea pre-register karne se pehle `TRIAL_COUNTER.json` dekho.

**Kabhi nahi:** result dekh kar tune karna, sealed fresh window jaldi kholna, ya paper ke nateejon par asli paisa lagana.

## Forward test ka matlab

S-A-vt tracker 2027-02-15 tak chalta hai. Itne kam samay mein Sharpe 1 jaisi edge ko 95 % bharose se ginna mumkin nahi (standard hisaab: kai saal chahiye; ye number UNVERIFIED). Isliye ye test sirf ye dekhta hai ki **execution aur cost sach mein model jaise hain ya nahi**. Edge ka fair faisla ke liye owner ko ek deadline tareekh chunni hai (sujhav: 2027-08-15, `docs/OWNER_TODO.md`).

## Jo abhi nahi banaya

Crypto-context filters (funding rate, BTC dominance): saaf free history nahi mili, to inhe banaya nahi. Ye "future test" hai, chhoda nahi gaya.

## Pehle run ka nateeja

6 pre-registered variants (P1 se P6, daily trend / momentum jaise simple rules) 2020-01-01 se 2026-10-31 par, fees ke baad (0.15 % har side), exactly waise chalaye gaye jaise pehle likha tha. Poori table: `docs/research/NX_RESULTS.md`.

| variant | total | Sharpe | sabse bada girna (maxDD) | lockbox (2017-2019) | 10 mein se kitni shart paas |
|---|---|---|---|---|---|
| P1 | 143.6 % | 0.66 | -35.6 % | -7.4 % | 5 |
| P2 | 196.0 % | 0.90 | -26.8 % | -1.2 % | 6 |
| P3 | 275.0 % | 0.86 | -40.6 % | +12.6 % | 6 |
| P4 | 2108.2 % | 0.97 | -74.2 % | -37.5 % | 6 |
| P5 | 124.9 % | 0.62 | -35.1 % | -7.4 % | 5 |
| P6 | 155.1 % | 0.81 | -28.0 % | +18.3 % | 6 |
| BTC khareed kar rakho | 973.7 % | 0.89 | -76.6 % | 0.0 % | (benchmark) |

**Seedha jawab: koi bhi variant saari 10 shartein paas nahi kar paya.** Paas hone ke liye dusri cheezon ke saath ye bhi chahiye tha: Deflated Sharpe 0.95 ya zyada (sabka 0.2 se 0.52 raha), PBO 0.5 se kam (aaya **0.63**, yani overfit ka khatra bada), aur Sharpe random-timing ke 95 percentile se upar (sabse achha P4 ka 83 percentile). Total mein sirf P4 (2108 %) BTC khareed kar rakhne (973.7 %) se aage tha, magar bahut bade risk par (neeche dekho). Baaki sab BTC se peeche rahe. Jo variants kam girte hain (P2, P6: -27 % / -28 % ke aas-paas, BTC ke -76.6 % ke muqable) unka fayda zyada tar kam girna hai, zyada kamana nahi: ye wahi baat hai jo research brief mein "trend following ka asli fayda" kahi gayi thi (UNVERIFIED claim).

Lockbox (2017-08-17 se 2019-12-31) sirf ek baar khola gaya: P3 (+12.6 %) aur P6 (+18.3 %) positive, baaki negative ya barabar (BTC us window mein 0.0 %). Lockbox kisi variant ko "bacha" nahi sakta, kyunki baaki 3 shartein pehle hi fail thi; ye sirf ek aur sachchi jaanch thi.

Do baatein jo dhyan se padhni hain: (1) P4 ka 2108 % sirf ek bade saal (2021: +865 %) ka nateeja hai, aur uska girna -74 % tha, lockbox -37.5 %. (2) P3 ek "continuous" rule hai (trade count 1), isliye uska "gross edge per trip" wali shart us par lagti hi nahi. Sab kuch **fees ke baad** hai; 2 guna cost par bhi total positive raha, magar ye "edge hai" ka saboot nahi.

**Is chapter ka nateeja:** retail costs par in simple rules mein koi pakki, statistically bharose-layak edge nahi mili. Yahi aapka sabse kimti nateeja hai: bina asli paisa lagaye pata chal gaya. Natural agla kadam: kuch nahi badalna; forward test (to 2027-02-15) execution check karega, aur lambi deadline par faisla padha jayega.

## Ek aur ginti: kitne saal ka record chahiye?

Agar asli Sharpe 1 ho to use zero se alag saabit karne ko lagbhag 2.7 saal chahiye; 0.5 ho to lagbhag 10.8 saal; 2 ho to lagbhag 0.7 saal (95 % bharosa, sabse kam andaza; table `docs/research/MIN_TRACK_RECORD.md`). 90 din ka forward test iske liye bahut chhota hai.

## Run ki kahani (imaandari se)

Pehla run beech mein gayab ho gaya (context restart). Doosra run PC restart ke saath band ho gaya. Teesra run poora hua (lagbhag 65 minute). Random-timing wala hissa pehle ek-ek karke ghanton ka tha; use kai processes mein baanta (wahi hisaab, wahi seed, test mein serial ke barabar nikla). Koi number dekh kar rule nahi badla.
