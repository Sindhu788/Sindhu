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
