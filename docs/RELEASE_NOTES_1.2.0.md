# SINDHU app 1.2.0 (build 5) - draft

Paper trading research only. No real money, no orders.

## New
- Home: **Edge status** card (pass strategies 0/45, forward-test day, LAB after fees) and a **Performance strip** (Today, Yesterday, 7 / 15 days,
  1 month) with MAIN, LAB and the forward test as separate rows; "Data kam hai" when fewer than 30 trades.
- Research: **Scorecard** (every strategy before and after fees, report only), **Leaderboard** (7 / 30 / 90 days, not advice),
  **Monthly heatmap** with win / loss streaks.
- LAB: **Custom LAB wallets** (list, detail, create with a searchable strategy checklist) and **per-strategy pause / resume** inside any LAB
  wallet (owner PIN / fingerprint; a decay-paused strategy asks twice).
- **Trade replay**: candles with entry, exit, stop and target and the reason text.
- More: **Alerts & Errors** (every alert, error, catch-up, decay and breaker event with a plain explanation) and **Paired devices** with last seen.
- Home-screen widget: forward-test day + pass count, today's paper P&L (MAIN and LAB separate).
- Server asleep (free plan): screens wait and retry by themselves with a countdown.
- Crash reports to SINDHU's own server only, cleaned of tokens, e-mails and money numbers.

## Same as before
App lock, pairing, offline cache, read-only MAIN, research hub, LAB research groups, update check.

## Known limits
Push notifications still need the owner's Firebase setup. Not tested on a real phone by the builder (CI only).
