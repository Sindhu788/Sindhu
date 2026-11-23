# SINDHU app - UI review kit (v1.0.0)

Har screen ki 4 tasveerein hain: dark / light x English / Hinglish. Yeh CI ne live API ke data samples se banayi hain.
Folder: `D:\sindhu_releases\1.0.0\screenshots\`. File ka naam: `NN_screen_theme_lang.png`,
jaise `18_lab_wallets_dark_english.png`. Inhe dekho aur neeche wali feedback table bhar do. Design ko jaldi badalne ka tareeqa
`docs/MOBILE_DESIGN_SYSTEM.md` ke section "How to restyle quickly" mein hai.

| NN | screen | what it shows | screenshot (dark, English) |
|---|---|---|---|
| 01 | Splash | logo, "server is waking" progress (free server can take up to 90 s) | `01_splash_dark_english.png` |
| 02 | Pairing | 6-digit keypad to join the phone with a code from Telegram `/pair` or web Settings | `02_pairing_dark_english.png` |
| 03 | Home | animated SINDHU brain, system state, market gate (BTC vs daily average), why no trades, today, latest events, alert badge | `03_home_dark_english.png` |
| 04 | Wallets | MAIN (and older LAB) wallet cards: cash, equity, P&L, open/closed | `04_wallets_dark_english.png` |
| 05 | Wallet detail | equity curve with zoom and 7D/1M/3M/ALL, stats, positions, history | `05_wallet_detail_dark_english.png` |
| 06 | Results | why MAIN is in cash, verdict chart, strategy groups | `06_results_dark_english.png` |
| 07 | Results group | strategies of one group with verdicts | `07_results_group_dark_english.png` |
| 08 | Name / code | simple names to strategy ids | `08_name_code_dark_english.png` |
| 09 | Lab | S-A-vt forward test vs BTC, drawdown, countdown to 2027-02-15, entry card for the 5 LAB wallets | `09_lab_dark_english.png` |
| 10 | More | menu: School, Health, Alerts, Journal, Settings, About | `10_more_dark_english.png` |
| 11 | School | today's lesson, verdict chart, units | `11_school_dark_english.png` |
| 12 | School unit | metrics + BTC/ETH candles | `12_school_unit_dark_english.png` |
| 13 | Health | heartbeat, tracker, backup, data, cron, checks | `13_health_dark_english.png` |
| 14 | Alerts | open alerts first, then fixed ones | `14_alerts_dark_english.png` |
| 15 | Journal | wallet journal with filters | `15_journal_dark_english.png` |
| 16 | Settings | language, theme, screenshot block, app lock, updates, push status, device, unpair | `16_settings_dark_english.png` |
| 17 | About | name, publisher, version, licenses | `17_about_dark_english.png` |
| 18 | LAB wallets (new) | 5 research wallets: rule, members, paper equity, P&L, status, disclaimer | `18_lab_wallets_dark_english.png` |
| 19 | LAB wallet detail (new) | members with backtest numbers + signal status, equity curve, pause button, trades | `19_lab_wallet_detail_dark_english.png` |
| 20 | App lock (new) | PIN pad (fingerprint button when switched on) | `20_app_lock_dark_english.png` |
| 21 | Set PIN (new) | first-run PIN choice | `21_set_pin_dark_english.png` |
| 22 | Update needed (new) | shown only when this app is older than the oldest supported version | `22_update_needed_dark_english.png` |

Not in screenshots (they only appear on an action): the owner-confirm PIN sheet, the pause/resume confirmation dialog, the update
banner at the top (shown when a newer version exists), lockout countdown text.

## Aapka feedback (yahan likho, phir mujhe bata do)
Priority: 1 = zaroori, 2 = achha hoga, 3 = kabhi bhi.

| Screen (NN) | What I don't like / kya pasand nahi | What I want instead / kya chahiye | Priority (1-3) |
|---|---|---|---|
| | | | |
| | | | |
| | | | |
| | | | |
| | | | |

## v1.1.0 screens (Grand plan) - `D:\sindhu_releases\1.1.0\screenshots\` (148 files: 37 screens x dark/light x English/Hinglish)
| # | screen | kya dekhna hai | aapka feedback |
|---|---|---|---|
| 03 | Home (naya) | "Aaj ka haal" card, favourites, market weather meter; Simple mode | |
| 23 | Research hub | 8 entries saaf hain? | |
| 24 | Research integrity | seedhi baat wala card samajh aata hai? | |
| 25 | S43 / S44 | FAIL saaf dikhta hai? criteria list | |
| 26 | Health card | chart, folds, last trades | |
| 27 | Forward test | ring (din baaki), S-A-vt vs BTC chart | |
| 28 | Readiness | checklist | |
| 29 | Risk & monitoring | meter, breakers, decay, portfolio | |
| 30 | Ledger | | |
| 31 | Compare | table padhne mein aasan? | |
| 32 | Summary | Suno / PDF buttons | |
| 33 | Quiet hours | | |
| 34-35 | Glossary, Help | Hinglish theek hai? | |
| 36 | Tour | 5 slides | |
| 37 | Backup | | |
Note: screenshots test data (fixtures) se bane hain; live numbers alag ho sakte hain.
