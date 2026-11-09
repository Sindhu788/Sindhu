# CONFIG_V4 — ek file, saare V4 numbers (master plan V4 D5)

**File:** `config/sindhu_v4.json` (repo mein, git ke saath deploy hoti hai). Doosri jagah rakhni ho to env `SINDHU_CONFIG_V4=<path>`.
**Loader:** `paper_trading/config_v4.py` (`config_v4.get(key)`, `config_v4.status()`).

## Asool (rules)
- File na ho, kharab JSON ho, ya object na ho → **sab code defaults** (bilkul pehle jaisa; test se proof).
- Ghalat type ya range se bahar → us key ka default.
- **Risk wali values sirf SAKHT ho sakti hain.** Dheeli value → reject, default use, `config_change_log` mein `looser_rejected` likha jata hai.
- Jo value default se alag ho (accept ya reject), ek baar config change log mein (`v4.<key>`) likhi jati hai. Koi secret nahi (sirf numbers).
- File badlo → agle istemal par naya value (restart zaroori nahi; Cloud par file git deploy se aati hai).
- MAIN_WALLET ke `DEFAULTS` (wallet.py) is file se **nahi** badalte.

## Keys (default → kis taraf sakht)
| Key | Default | Sakht taraf / range |
|---|---|---|
| mission_target_usd | 3.0 | kam (0.5–3.0): target jaldi pura → entries jaldi band |
| daily_report_hour_pkt / _minute_pkt | 23 / 30 | neutral (0–23 / 0–59) |
| weekly_report_weekday_utc / _hour_utc | 6 (Itwar) / 18 | neutral |
| x2_cooldown_mult / _min_s / _max_s | 6 / 3600 / 86400 | zyada |
| x4_top_n | 20 | kam (5–20) |
| x4_pump_pct | 40 | kam (10–40) |
| x4_thin_24h_usd | 20,000,000 | zyada |
| x5_risk_factor | 0.5 | kam (0.1–0.5) |
| x5_pause_checks | 3 | kam (1–3) |
| x5_worse_fraction | 0.8 | zyada (0.8–1.0) |
| x6_size_factor | 0.5 | kam (0.1–0.5) |
| x6_min_liq_1m_usd | 5000 | zyada |
| d1_funding_block | 0.0005 (0.05%) | kam (0.00005–0.0005) |
| ops_mem_alert_pct / ops_db_alert_pct | 80 (= 360 MB of 450) | kam (50–80): alert pehle |
| coingecko_fail_backoff_s | 900 | neutral (60–3600) |

## Kaise badlein
1. `config/sindhu_v4.json` mein sirf woh key badlo (baaki waise hi rehne do).
2. Laptop par check: `python -c "from paper_trading import config_v4; print(config_v4.status())"` → `problems` khali hona chahiye.
3. Commit + deploy. Dheeli value dalo ge to woh chupchap default par rahegi aur `problems` mein dikhegi.

Note: Aaj ka haal page ka "mission_target_usd" (sindhu_web/api/aaj_v4.py, doosre agent ki file) abhi bhi code default dikhata hai; Mission page aur wallet file wali value use karte hain.
