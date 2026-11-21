# Book updates (append every user-visible change: date, feature, one line what/why)

| date (UTC) | feature | what / why |
|---|---|---|
| 2026-11-18 | Heartbeat + alerts | The server now checks itself every 10 minutes (tracker record, MAIN wallet, new errors, fresh data, deploy) and tells the owner on Telegram once, with a reminder every 6 hours and a "fixed" message. Why: a sleeping or broken server must never silently lose forward-test days. |
| 2026-11-18 | Missed-day backfill | If a shadow-tracker day is missed it is filled from closed candles with the unchanged live code and marked backfilled. Why: keep the 90-day evidence complete and honest. |
| 2026-11-18 | Sealed fresh data | From 2026-11-05 the server stores new closed candles that research code cannot read until the owner unseals them with a registered pre-registration. Why: a future lockbox that nobody has peeked at. |
| 2026-11-18 | Backups | Weekly and on-demand backup with checksums and a dry-run restore check. Why: free hosting has no safety net. |
| 2026-11-18 | Mobile API v1 + pairing | Read-only API for the owner's Android app; a phone is paired with a 5-minute one-time code and can be revoked from the web or Telegram. Why: look at SINDHU from the phone without opening the dashboard. |
| 2026-11-19 | Tracker data fix | The S-A-vt shadow tracker never wrote a record: the cloud server is in the US and api.binance.com refuses US addresses. It now reads the identical Binance spot candles from Binance's public data host (data-api.binance.vision). Why: the 90-day forward test needs its daily records. |
| 2026-11-19 | Privacy page | Public /privacy page (needed for Google Play): owner-only app, no ads, no data selling, paper only. |
| 2026-11-19 | Database lock-down | Supabase's public Data API could read every table (even login sessions). Row Level Security is now on for all 78 tables and the public roles have no rights; the app itself is unaffected. Why: close a real security hole. |
| 2026-11-19 | Full phone app (read-only) | Home with the animated SINDHU brain, Wallets, Results, Portfolio Lab, School, Health, Alerts, Journal, Settings, About; English + Hinglish; dark + light; works offline with saved data. Why: see everything from the phone. |
| 2026-11-19 | Charts | Equity, tracker vs BTC, drawdown, verdict bars and price candles with touch, zoom and 7D/1M/3M/ALL. |
| 2026-11-19 | Cloud build pipeline | Tests and signed releases run on GitHub Actions because the laptop's Smart App Control blocks Flutter's tools. |
| 2026-11-20 | App screenshots | 17 screens in English and Hinglish (34 images) in docs/book_assets/mobile/, made by the cloud test run with the live data samples. |
| 2026-11-20 | Five LAB research wallets | 42 existing strategies sorted by their stored out-of-sample backtest into five paper groups (high / mid / low-mid / low win rate, and "backtest profitable"), each with 100 USD paper money. They copy the research engine's own trades. Why: watch whether past backtest groups mean anything on new data - with the honest note that most strategies failed robustness checks. |
| 2026-11-20 | Owner controls from the phone | Only three safe actions: pause/resume a LAB wallet, revoke a phone, run a health check. MAIN can never be touched from the phone; every action needs a fresh PIN, is rate-limited, logged and reported on Telegram. |
| 2026-11-20 | App lock | 6-digit PIN (stored only as a hash) + optional fingerprint; locks on start and after one minute in the background. |
| 2026-11-20 | Update check | The app tells the owner when a newer version exists (no auto-install). |
| 2026-11-20 | Market gate text fixed | Home now shows the real BTC daily-average reading instead of repeating the system state. |
| 2026-11-20 | Research integrity | All 42 library strategies re-checked for luck (deflated Sharpe), overfitting (PBO), walk-forward and stricter costs: none passes. Why: honest numbers before any idea of real money. |
| 2026-11-20 | Pre-registered S43 / S44 | Two new strategy ideas were written down before testing and run once: both FAILED. Why: shows the process works even when the answer is "no". |
| 2026-11-20 | Risk + monitoring | LAB wallets got brakes (daily loss stop, drawdown sizing, decay pause, emergency stop); MAIN gets the same numbers as alerts only. |
| 2026-11-20 | App 1.1.0 | Research hub, forward-test countdown, readiness checklist, market weather, explain buttons, glossary, voice summary, widget, shortcuts. |
| 2026-11-20 | Demo app | "SINDHU Intelligence": an offline showcase with sample data and 1-hour guest codes, for friends and teachers. |
| 2026-11-20 | Demo website | "SINDHU Intelligence" website with owner-issued guest logins (Telegram /guest_new), sample data only, strict security and full isolation from the real system. |
| 2026-11-20 | Web LAB wallets | The web Wallets page shows MAIN, the five research groups LAB-1..LAB-5 and custom LAB wallets; a detail page per LAB wallet (members, open and closed trades, equity + drawdown, why-not-taken); per-strategy pause/resume; the create form explains every input error. Why: LAB results were only on the phone and the form failed silently. |
| 2026-11-21 | SINDHU book v1 | 287-page Hinglish handbook (PDF + markdown in docs/book/): journey A-Z, languages, features A-Z, failures, honest results (0/45), 35 prompts with size stats, owner guide, roadmap, glossary, appendices; weekly refresh via scripts/book_update_prompts.py + book_build.py. Why: one honest record of what was built and learned. |
