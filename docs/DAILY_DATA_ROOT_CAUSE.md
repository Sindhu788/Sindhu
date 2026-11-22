# research_candles_daily 2026-11-04 par kyun ruka hai (FD 1B, 22 Nov 2026)

Sirf padha gaya (live SQL SELECT + code). Kuch badla nahi.

## Seedha jawab
**Kuch toot nahi hai. Table jaan-boojh kar 2026-11-04 par band hai (by design).** Iske teen taale hain, teeno code mein likhe hain:
1. `research/ggm/history.py`: `CUTOFF_DAY = 2026-11-04`.
2. `paper_trading/ggm_history_sync.py`: har `day > CUTOFF_DAY` wali row skip karta hai, aur series "complete" maani jaati hai jab uska aakhri din cut-off ho.
3. Database: `research_candles_daily` par `CHECK (day <= '2026-11-04')` (`sql/ggm.sql`). Yani 2026-11-05 ya baad ki row us table mein likhi hi nahi ja sakti.

Wajah: 2026-11-05 se aage ka data **sealed fresh window** hai. Research code use dekh nahi sakta, taaki lockbox aur forward test ke nateeje saaf rahen (PREREG_NX, PROTOCOL_V2).

## Naya data kahan ja raha hai (live SQL, 22 Nov)
| table | rows | pehla din | aakhri din | symbols | haal |
|---|---|---|---|---|---|
| `research_candles_daily` | 43,424 | 2011-08-18 | **2026-11-04** | 7 | band (design), 14 rows/din (7 coins x 2 exchange) last 16 din mein koi gap nahi |
| `research_candles_daily_fwd` | 238 | 2026-11-05 | **2026-11-21** | 7 | **chal raha hai**: 17 din x 14 rows = 238, gap 0; 05 Nov se 20 Nov ek saath backfill (21 Nov 13:50 UTC), 21 Nov ki row 22 Nov 00:05 UTC par aayi |

`research_candles_daily_fwd` ko `paper_trading/ggm_daily_fwd.py` bharta hai (roz ek baar, GGM tick, flag `ggm_daily_forward`, sirf band din, Bitstamp + Coinbase). Render ke error logs mein is job ka koi error nahi mila (21 Nov 12:00 UTC se 26 error lines, sab CoinGecko ki; niche "Alag note").

## Duplicates / gaps / outliers
* Gaps: `research_candles_daily` ke aakhri 16 din (20 Oct se 04 Nov): har din 14 rows. `_fwd`: 17 din x 14 = 238, ek bhi din ya symbol kam nahi.
* Duplicates: dono tables ki key (exchange, symbol, day) hai, isliye duplicate ho hi nahi sakta.
* Outlier check: `ggm_daily_fwd` ka apna quality check (gap, 0/negative price, 50 % se bada close-to-close jump, exchanges mein 3 % se zyada farak) roz chalta hai; aaj tak koi alert nahi aaya.

## Isse kya fark padta hai
* "Table purani hai" **galat alarm** hai. Research jaan-boojh kar sirf 2026-11-04 tak ka data padhta hai.
* Agar table ko aage badhana hai to teen cheezein tod'ni padengi (CHECK constraint, `CUTOFF_DAY`, sync ka skip). Isse sealed window khulta hai aur pehle se likhi pre-registration toot'ti hai. Ye faisla owner ka hai (research ke result nahi badalne chahiye).

## Mera nateeja aur Phase 3 ke liye sujhav (safest option)
* **Backfill nahi** `research_candles_daily` mein (seal na tute). Uski jagah `research_candles_daily_fwd` (jo sahi, taaza aur gap-free hai) ko "maintained table" maana jaye.
* Phase 3 mein karna: (a) stale alert/health flag ko live test karna aur health page par flag dikhana, (b) ek flag-wala read-only loader (default OFF) jo dono tables jodta hai sirf tab jab owner ne "unseal" ka registered step diya ho, (c) docs aur tests.
* NOT VERIFIED: `market_candles_fresh` (sealed, maine kabhi nahi padha).

## Alag note (daily data se nahi juda)
Render ke error-level logs (21 Nov 12:00 UTC se ab tak, 26 lines) mein **sirf** `[coingecko] top-coins fetch failed (HTTPError); using the last good list` hai, har ~30 min mein ek (suppress hoke). Ye naya nahi hai: 21 Nov 12:40 UTC se barabar chal raha hai, yani mere NX deploys se pehle ka. Non-fatal (purani list use hoti hai). Wajah NOT VERIFIED (shayad CoinGecko ki rate limit). Daily data ya sealed table se koi lena-dena nahi. Phase 3 ke deploy check mein isko "pehle se maujood" maanunga, naya error nahi.

## Phase 3: kya fix kiya (22 Nov 2026) - seal ko chhue bina
| kya | kahan | status |
|---|---|---|
| Stale warning: sabse naya din 2 din se purana ho to owner banner par `daily_data_stale` (Hinglish, paper only) | `paper_trading/ops_checks.py` (cloud mode) + `ggm_daily_fwd.stale_warning`, flag `fd_daily_stale_warning` ON (read-only) | tests/test_fd_daily.py: fresh = no warning, simulated stale (newest 4 din purana) = warning, flag off = chup |
| Health page: `/api/system/health` mein `research_daily` {live_table, newest_day, age_days, stale, sealed_table_last_day, note} | `paper_trading/m1_watch.py` | test: health dikhata hai `stale: true` |
| Roz ka Telegram alert (pehle se tha): ek baar roz, `ggm_daily_fwd.maybe_start` | wahi | tests/test_ggm_daily_fwd.py `test_stale_alert_once_per_day` |
| Sealed-safe reader `ggm_daily_fwd.read_maintained(day_from, day_to)`: hamesha purani table (<= 2026-11-04); `_fwd` ki rows tabhi jab flag `fd_read_forward_daily` ON **aur** registered unseal (`SINDHU_FRESH_UNSEAL=1` + `docs/backtests/FRESH_UNSEAL.json` ka sahi hash) | `paper_trading/ggm_daily_fwd.py` (research code isse abhi nahi bulata; guard test pass) | flag default **OFF**; 3 tests: default sealed, flag ON par bhi sealed jab unseal nahi, flag ON + unseal = union bina overlap |
| Backfill `research_candles_daily` mein | **nahi kiya** (jaan-boojh kar) | `_fwd` pehle se 2026-11-21 tak poora (17 din x 14 rows, gap 0, duplicate 0; key (exchange, symbol, day) hai) |

Naya sabse aakhri din (live): `research_candles_daily_fwd` = 2026-11-21; `research_candles_daily` = 2026-11-04 (design).
Koi frozen config, official verdict, MAIN wallet, tracker, `market_candles_fresh` nahi chhua.
