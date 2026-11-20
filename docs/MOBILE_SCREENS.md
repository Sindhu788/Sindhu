# SINDHU app screens (Mobile P2 + P3)

Every screen has: loading skeleton, empty state, error state with "Try again", offline state (saved data + "Offline" banner +
"Last updated"), pull-to-refresh, English + Hinglish strings (ARB), dark + light theme, TalkBack labels (charts have a text summary).
Data comes only from `/api/mobile/v1` (same builders as the web dashboard) and is cached on the phone (Hive) with its ETag.

| screen | purpose | data source | notes |
|---|---|---|---|
| Splash | brand + server wake-up (up to 90 s, progress bar) + app version check | `/meta` | opens Home on cached data if offline but paired |
| Pairing | 6-digit code on a big keypad, phone name | `POST /pair` | clear errors: wrong/used/expired, too many tries; success animation |
| Home (tab) | animated brain (pauses off-screen / reduced motion), system state, market gate, why no trades, today cards, latest events, alert badge | `/home`, `/system/health` | |
| Wallets (tab) | MAIN + LAB cards: cash, equity, P&L, open/closed, epoch | `/wallets` | |
| Wallet detail | equity curve (zoom/pan, 7D/1M/3M/ALL), stats, open positions, closed history, why signals were not taken | `/wallets/{id}` | tap a trade: bottom sheet |
| Results (tab) | why MAIN is in cash, verdict bar chart, strategy groups, best/worst | `/results` | every number shows its source |
| Group detail | strategies of one group with verdict, lockbox tries, MAIN eligibility | `/results` | |
| Name ↔ Code | ST1..STn to real ids | `/results` | |
| Lab (tab) | S-A-vt vs BTC buy-and-hold ($1,000 accounts), drawdown, in-market %, days recorded, backfilled days, countdown to 2027-02-15, honest caveat, P13 checklist | `/portfolio-lab` | |
| More (tab) | School, System health, Alerts, Journal, Settings, About | - | |
| School | today's lesson, verdict chart, units with verdicts | `/school` | server keeps it warm (~3 min cold build) |
| School unit | metrics + BTC/ETH candlestick (closed candles, zoom/pan) | `/school`, `/candles` | |
| System health | heartbeat, tracker, backup, fresh data, server version, cron, checks | `/system/health` | |
| Alerts | open first, then fixed ones, severity colours, times | `/alerts` | read-only |
| Journal | infinite scroll (latest 500), filters: event, MAIN wallet, UTC day; detail sheet with gates in simple words | `/journal` | |
| Settings | language, theme, block screenshots (FLAG_SECURE, default off), phone name, paired since, versions, privacy link, copy diagnostics (no secrets), unpair | `/me` | |
| About | name, publisher, version, open-source licenses | - | |
| **P3** LAB wallets | the five backtest-bucket research wallets: rule, members, paper equity, P&L, status chip (Active / Paused / Empty), overlap, ineligible count, snapshot id, research disclaimer | `/lab/wallets` | entry card at the top of the Lab tab |
| **P3** LAB wallet detail | members (backtest win %, trades, net R, signal status, paper trades), equity curve (zoom, tooltip), paged closed trades, pause / resume (owner control), disclaimer | `/lab/wallets/{id}`, `/equity`, `/trades` | empty wallet: "No eligible strategy", no pause button |
| **P3** App lock | 6-digit PIN pad, fingerprint button, lockout countdown; covers the whole app | phone only | cold start + 60 s background |
| **P3** Set PIN | choose + confirm a 6-digit PIN (first run, or Settings > Change PIN) | phone only | |
| **P3** Owner confirm sheet | fresh PIN / fingerprint before any owner action | phone only | then `/control/session` + `/control/action` |
| **P3** Update banner / Update needed | banner when a newer version exists; full screen only below `min_supported_version` | `/app_version` | max once per 6 h; never auto-installs |
| **P3** Settings additions | App lock (change PIN, fingerprint, lock now), Updates (this / latest / check now), Push (off until Firebase) | phone + `/app_version` | |
| **Grand** Research hub | entry list: integrity, pre-registered S43/S44, health cards, forward test, readiness, risk, ledger, compare | - | from Results (button + card) |
| **Grand** Research integrity | plain summary (DSR pass count, net positive after costs), library PBO, 42 rows sorted by Sharpe after R4 costs | `/research/integrity` | explain buttons |
| **Grand** Pre-registered S43 / S44 | verdict chip, Sharpe vs BTC, max DD, trades, every criterion with pass / fail | `/research/prereg` | |
| **Grand** Health cards + card | filter chips; card: why, DSR, fee drag, Sharpe, folds, gross/net, equity curve, last trades, frozen settings, ledger ids | `/research/health`, `/research/explorer/{id}` | read-only |
| **Grand** Forward test | progress ring (days left), S-A-vt vs BTC chart, returns, drawdowns | `/forward_test` | |
| **Grand** Readiness | READY count, per strategy checklist (expandable) | `/risk/readiness` | never enables money |
| **Grand** Risk & monitoring | weather meter, LAB breakers + MAIN shadow, decay monitor, portfolio (HRP), market data signals, data quality | `/risk/*` | |
| **Grand** Ledger | filter by kind, paged, commit / config / window / seed / survivorship per run, CSV / PDF export | `/research/experiments` | |
| **Grand** Compare | two pickers (MAIN, LAB-1..5, S43, S44), side-by-side table | `/compare` | |
| **Grand** Home additions | U1 "Aaj ka haal" card, U2 lights (expert or when something is wrong), U8 favourites, U22 weather meter, search + "Kya badla?" icons, Simple / Expert | `/today`, `/risk/regime` | tour on first run |
| **Grand** Search | strategies, wallets, trades, screens + offline glossary / help | `/search` | debounce 350 ms |
| **Grand** Kya badla? | events since the last open | `/changes` | |
| **Grand** Summary | daily / weekly text, Listen (on-device voice), PDF, CSV of LAB trades | `/summary/*`, `/export/*` | |
| **Grand** Quiet hours & alerts | quiet hours (PKT), decay / data alerts, LAB daily loss limit | `/alert_prefs` | |
| **Grand** Glossary / Help & FAQ | 18 terms, 9 questions, English + Hinglish, offline | phone only | |
| **Grand** Backup status | last backup, last restore drill | `/ops/backup` | |
| **Grand** Tour | 5 slides on first run (Help > show again) | phone only | |
| **Grand** Note sheet | tap a LAB trade: note + tags | `/notes` | |
| **Grand** Android extras | home-screen widget (status + days left), long-press shortcuts (Health, Lab, Journal), deep links `sindhu://app/PATH` | phone only | |
