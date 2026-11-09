# Weekly checklist for the owner (about 15 minutes)

1. **Daily and weekly Telegram messages arrived?** Digest and weekly scorecard (docs/WEEKLY_SCORECARD.md; RUNBOOK section 13 explains each message). If none came for 2 days: check /health (Cloud may be asleep; UptimeRobot pinger, docs/PINGER_SETUP.md).
2. **UptimeRobot** shows the /health monitor up. Short gaps after a deploy are normal.
3. **System page** (after login): engine state, data quality, feed guard, limits, clock tiles. Any WARN or CRITICAL: RUNBOOK section 13 says what to do (limit alert X19, data delayed X03, shock pause X05).
4. **Supabase usage page** (owner login): database size against 500 MB, egress. The free plan has no automatic backups.
5. **Backup:** run `tools/backup_cloud.py` once a week (keeps the last 8); occasionally `tools/restore_test.py`. RUNBOOK sections 9 and 12.
6. **Render:** memory below about 450 MB (limit 512 MB), no restart loop, no "password authentication failed" in the logs.
7. **Paper wallet:** look at MAIN_WALLET P&L in percent, drawdown throttle state, open positions (max 4). Do not read profit as proof of an edge (docs/STRATEGIES_V3_SUMMARY.md: 0 ROBUST).
8. **Open owner items:** docs/OWNER_TODO.md, section "V4 owner tasks" (OWNER_CHAT_ID, password rotation, RLS decision, Windows tasks, old Render services, weekly backup). Repo private: DONE 8 Nov 2026.
9. **Weekly review by an assistant (optional):** paste docs/HANDOVER/PROMPT_4_WEEKLY_REVIEW.md into any coding assistant; it writes docs/WEEKLY_REVIEW_<date>.md and changes nothing.
10. **Forward test:** note anything new in docs/FORWARD_TEST_LOG.md; no conclusion before 2027-01-05.
