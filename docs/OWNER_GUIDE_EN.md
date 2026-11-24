# SINDHU Owner Guide (English)

Hinglish version: `docs/OWNER_GUIDE.md`. Unknown words: `docs/GLOSSARY.md`.
This guide covers **paper-trading research only**. It is not advice and promises no income.

## 1. What SINDHU is
1. A paper-trading research system. No real-money order is ever sent; everything runs on simulated wallets.
2. One job: find out whether any strategy really works, using strict tests rather than hope.
3. The honest state today: **no strategy has shown a proven edge.** MAIN_WALLET is therefore intentionally idle. That is the safety working, not a fault.

## 2. Daily routine (3 minutes)
1. Open the app/web **Home** page; read the "why idle" card (`#/home`).
2. Open **System** and **Alerts**: everything green, no new alert (`#/system`, `#/alerts`).
3. Check that the daily Ops report arrived in Telegram (if not, see section 8).
Nothing else is needed daily. Do not tweak strategies or numbers (section 4).

## 3. What each page means
- **Home:** today's summary, the "why idle" card, performance strip (1d / 7d / 30d with arrows).
- **Mission:** wallet overview (paper). **Chart:** price chart (view only). **Edge:** is there an edge? scorecard plus last scan time. **System:** is the server alive, data fresh, scan running. **Settings:** safe settings.
- **Research group:** Scorecard, Pre-registration (a plan locked *before* a test runs), Edge scoreboard, Results, Backtests, Portfolio Lab, What-If, Chart Lab (shadow). View/learn only; none of it touches MAIN_WALLET.
- **Wallets & trades:** Wallets, Wallet detail, Trades, Leaderboard, Monthly heatmap, "Kyun nahi liya" (why a trade was rejected), Strategies (verdicts).
- **Tools:** Limits, Risk tools, Execution quality, Coin report, AI chart opinion, "Asli paise meter" (a meter for real-money readiness; while it says no, real money is off the table).
- **System & learning:** Alerts & Errors, Reports, School.

## 4. Never touch
1. MAIN_WALLET rows (no direct database edits).
2. The S-A-vt forward test (runs to 2027-02-15): stopping it or changing its config voids it.
3. Frozen configs and md5-baselined files.
4. The 10-check gates: never loosen them.
5. The cost assumption of 0.15% per side: lowering it makes results look falsely good.
6. The `D:\sindhu_keys` folder: never open, copy or upload it (only a USB backup, section 7).
7. Pushing directly to `main`, force-push, history rewrites.
8. Render/Supabase production settings (one change at a time, and only if you know what it does).
9. Any secret (token, password, key) in chat, screenshots, git or email. Ever.

## 5. What the numbers mean
- **Return:** gain/loss of a simulated wallet; not a promise. **Win rate** alone says little. **Drawdown:** biggest fall from a peak; watch this more than return.
- **Sharpe / PSR / DSR:** risk-adjusted return. DSR also accounts for how many strategies were tried (more tries = easier to get lucky, so the bar is higher). **Trial counter:** `docs/research/TRIAL_COUNTER.json`, append-only.
- **Gross edge >= 2x cost:** the edge must survive fees and slippage. **Under 30 trades:** "too few trades", never a pass. **UNVERIFIED:** no proof; do not treat as true.
- Plain truth: **0 strategies pass** so far, so MAIN_WALLET stays idle.

## 6. Rotating guest/demo logins
Guest passwords live only in `D:\sindhu\.env.master` (section DEMO_GUESTS).
```powershell
D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu\scripts\demo_rotate_guests.py
```
It rewrites the 5 passwords and the git-ignored Render paste file; then paste only the `DEMO_*` variables in Render (`docs/DEMO_DEPLOY_STEPS.md`). This script lives on the P2 branch until merged.

## 7. Backup and restore
Most important: a **USB backup** of `D:\sindhu_keys` and `D:\sindhu\.env.master`. Never in the cloud.
```powershell
D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu\scripts\pc\db_backup.py backup
D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu\scripts\pc\db_backup.py drill
```
`drill` restores into a throw-away scratch schema and compares row counts (expect "mismatching counts: none"); it never touches live data. Details: `docs/BACKUP.md`, `docs/RELIABILITY.md`. Weekly: keys to USB, `D:\sindhu_releases` to Google Drive; keep D: free space above 5 GB.

## 8. Reading Telegram messages
- One Ops report per phase: `PROGRESS: NN% | Phase ... | time`. Checkmark = done with evidence; warning = partial or a gap; cross = failed (shown as prominently as successes).
- "UNVERIFIED" means "not known". Reports never contain tokens, passwords or secret URLs, only variable names.
- Until the Ops bot token is set, messages wait in `D:\SINDHU_HUB\_outbox`. After setting it:
```powershell
D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu\tools\notify_telegram.py --flush
```

## 9. When something breaks (no phone numbers, only steps)
1. App empty: the free server may be asleep. Wait a minute, refresh.
2. Red on System: open `#/alerts`, look the alert up in `docs/RELIABILITY.md`.
3. "Feed paused": the safe-stop did that on purpose; it resumes by itself after 2 fresh data checks.
4. Cannot log in: `docs/OWNER_TODO.md`, section "Cloud login nahi ho raha".
5. A secret leaked anywhere: revoke/rotate it first (BotFather `/revoke`, or new keys in the Supabase/Render dashboard), then note it in `docs/OWNER_TODO.md`.
6. Unsure: change nothing. The system is paper-only; waiting costs nothing.

## 10. Honest gaps
Dashboard screens of Render/Cloudflare/Supabase were not viewed live (UNVERIFIED). Demo, Telegram and rotate-script commands exist on branches not yet merged (merge order comes in P15).
