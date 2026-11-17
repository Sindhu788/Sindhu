# GRAND 9-10-11 final report (paper trading only, 18 Nov 2026)

Branch `grand2/main` (tip 7163817 + final docs). Deployed to `codex/trading-intelligence` as 1dc426d (never main).
Verification words: VERIFIED = I measured it myself; NOT VERIFIED = could not be measured here.

## Per part
| Part | Status | Evidence |
|---|---|---|
| M1 Owner-generated read-only QA link (hashed, expiring, masked, logged, revocable) | DONE | 10 tests; live anonymous g2 endpoints return 401 (VERIFIED) |
| M2 Mobile overhaul | DONE | 0 of 26 pages overflow horizontally at 360, 390, 768, 1280 (VERIFIED, headless Chrome). 430 px not run. FPS NOT VERIFIED |
| M3 School chart sheet + candle cache + prewarm | DONE | cold uncached coin 2.7 s, prewarmed BTC/ETH about 1.0 s (n=1, busy CPU) |
| M4 Screenshots + viewport smoke test | DONE | `docs/design/mobile/`, `tests/test_viewport_smoke.py` |
| S1-S4 Strategy audit | DONE | ST23 Ichimoku moved FRAGILE to FAILED; 0 strategies MAIN-eligible so MAIN stays in cash by design |
| S5 Phase 1 summary | DONE | see table below |
| F (E, F, A, B, C, D, G, H) | DONE | Telegram /wallets /aaj /pause /resume (confirm step), real-money meter, traffic light, why-not-taken, trade replay, coin card allow/block, probation sizing, equity change marks; 14 tests |
| I Hinglish explain on every page | DONE | `details.sc-explain` box on every page via shell.js |
| D Edge research on older data | DONE | `docs/EDGE_RESEARCH_REPORT.md` |
| AI chart image + daily report | DONE (code), NOT VERIFIED with a real key | key only from env `GEMINI_API_KEY` / `GROQ_API_KEY`, daily cap 20, owner-only, image re-encoded, 10 tests |
| FINAL live QA click-through | NOT VERIFIED | no `.qa_link.local` was provided, and I never log in with a password |

Full test suite on the tip: 1664 + 1839 passed, 0 failed (VERIFIED).
Deploy 1dc426d: status live, anonymous `/api/g2/ai/*` and `/api/g2/aaj` give 401, 0 ERROR logs after deploy, MAIN_WALLET has 0 positions (all VERIFIED).
Local error sweep: only school_exams had a JS error; it was fixed with a null guard (re-sweep result in the state file). The backtests page 404 on `/api/backtesting/strategies` is local only and pre-existing.

## Strategy table (42 library strategies, 2100 jobs = 42 x 50 coins, all finished)
Lockbox 2026-08-01 .. 2026-11-04, costs on, random-entry benchmark, at least 50 trades needed.
- PASS 0, FAIL 38, INCONCLUSIVE 4 (fewer than 50 trades), NOT TESTABLE: coin RNDRUSDT (42 jobs, no data).
- 38 strategies had 50+ lockbox trades; only 1 had PF above 1.0 (Ichimoku 1d, PF 1.174), and it failed the random-entry and expectancy rules, so it is FAILED.
- Honest caveat: the verdicts come from lockbox attempt 1, which was opened while the run was partly done (26 to 27 of 49 coins for 41 strategies). The lockbox guard refuses a second opening of the same frozen config (rule R5), and I did not bypass it. Whole-year numbers on all 49 coins are in `docs/backtests/results/`.

## Edge answer (Part D)
No proven edge. E1 FAIL, E2 FAIL, E3 (daily 55-day breakout long) passed only in the 2023-25 bull run (PF 2.10, 172 trades) and is a LAB forward-test candidate only. No bear-market evidence exists. Nothing was promoted; MAIN is long-only and in cash.

## Hard rules check
MAIN_WALLET untouched (epoch 2, cash $100, 0 trades). Prompt 1 gates F1-F8 and Prompt 2 private access kept. New flags default OFF. No secret was printed or committed. Paper only.

## Owner actions
1. Settings: generate the QA link, paste it into `.qa_link.local` (git-ignored), revoke it after QA.
2. Render env: `OWNER_CHAT_ID`, and `GEMINI_API_KEY` (or `GROQ_API_KEY`) for the AI page. Optional `SINDHU_AI_DAILY_CAP`.
3. Open the PR `main...codex/trading-intelligence` only to review; do not merge to main without reading it.
4. Decide if a changed, pre-frozen idea deserves lockbox attempt 2 (see docs/OWNER_TODO.md).

## What is left
Live logged-in click-through (needs the QA link), real-key AI test, Telegram test on the live bot, FPS measurement, 430 px width check.
