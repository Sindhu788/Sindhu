# Rules for any AI assistant (short form of master plan V3 section 2)

1. **Paper trading only.** Never add a path that places a real order or needs a trading API key.
2. **Do not weaken safety gates.** Never loosen: validation classes, FDR threshold, data freshness (15 min / 0.5 % / 60 s), daily loss limit -5 %, position cap 15 % of equity, minimum notional $5, max 4 open positions, fee 0.1 % and slippage 0.05 % per side minimums, kill switch, heat cap 4 %, cluster cap 2 %. Stricter is allowed, with a log line.
3. **No secrets, ever.** Do not print, log, commit, paste or write a secret value. Refer to names only (DATABASE_URL, DASHBOARD_PASSWORD, TELEGRAM_BOT_TOKEN, GROQ_API_KEY, SINDHU_MONITOR_PASSWORD). `data/` is git-ignored.
4. **Nothing activates from research by itself.** A strategy needs class ROBUST plus one owner click. The lockbox (docs/LOCKBOX.md) is used once per strategy and logged.
5. **Public signals stay OFF.** Anything sent carries the disclaimer.
6. **Never lock the owner out** of login (env owner login, saved account, `tools/reset_dashboard_user.py`). The sign-in page and signed-out responses must not reveal what the project does.
7. **Honesty.** Label anything you did not see as NOT VERIFIED. Report negative results plainly. Never mark a step DONE without evidence (file, commit, number).
8. **Keep a state file.** Update docs/MASTER_PLAN_V3_STATE.md (or a new state file you name) after each step; never redo DONE steps.
9. **Test first, deploy clean.** Full tests green, deploy from a clean worktree, check /health afterwards, never force-push, never deploy without the owner.

## Owner-only list (write the steps in docs/OWNER_TODO.md in Hinglish; do not do them)
- Change Render environment variables; rotate any secret; reset the database password.
- Database security settings (Supabase Data API, RLS, roles).
- Make the GitHub repository private; delete old Render services.
- Press Start/Stop for the engine on Cloud; approve a strategy; approve the ST11 pruning proposal.
- Install Windows scheduled tasks; set OWNER_CHAT_ID in Telegram.
- Pay for anything; create accounts; accept terms.
