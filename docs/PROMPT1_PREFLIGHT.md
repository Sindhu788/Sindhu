# PROMPT 1: pre-flight findings (Step 0)

Written 2026-11-16 ~13:30 UTC (18:30 PKT). Read first: MASTER_PLAN_V4_STATE / V4_FINAL_REPORT / V3_STATE, OWNER_TODO, CARRY_OVER_AUDIT, HANDOVER/README (head). Paper trading only.

## 1. Git, tests, live service
| Check | Result | Evidence |
|---|---|---|
| Work branch | `masterplan/partA` in worktree `D:\sindhu_wtA`; HEAD before Prompt 1 = `b28b3a5` (X7 code) | `git log` |
| Deploy branch | Render service `srv-dabhrd8jo6nc739e08k0` auto-deploys **`codex/trading-intelligence`**, NOT `main` (`main` is at b2e790c, 13 commits behind; the gates H1-H7 were all deployed this way) | `list_deploys`: 9ac2dfe on codex/trading-intelligence, status live. **Deviation from the prompt's "deploy only from main"**: changing Render's branch is a Render setting, so it is left to the owner (OWNER_TODO). Prompt 1 will be deployed with the same gate procedure as H1-H7 (merge `--no-ff` into codex/trading-intelligence, tree diff empty, tests green on the exact commit). |
| Full test suite before Prompt 1 | clean copy `D:\sindhu_clean` at b28b3a5, 3 shards: shard 0 **1065 passed, 1 skipped** (29 min on a loaded laptop); other shards see section 6 | `/tmp/fullC_*.txt` |
| Live deploy | `dep-dboueu0ae00c73a76mug`, commit `9ac2dfe` (Gate H7), status **live** since 15:34 UTC 9 Nov | Render API |
| Last scans | 12:34 UTC 16 Nov "scan finished: complete, 10 coins, 0 errors, 225s"; 12:35 "complete, 10 coins, 0 errors, 23s"; 12:37 "... 22s"; 12:38 "... 22s" | Render logs |
| Memory | 241-269 MB over the last hour (limit 512 MB; alert level 450 MB) | Render metrics `memory_usage` |
| Known log noise | `[coingecko] top-coins fetch failed (HTTPError); using the last good list` (fallback works); pandas DeprecationWarning lines | Render logs |

## 2. Items still PARTIAL / BLOCKED (from MASTER_PLAN_V4_STATE and FINAL_REPORT: 32 DONE / 5 PARTIAL / 1 BLOCKED)
| ID | Status | Cause | What remains | Owner needed? |
|---|---|---|---|---|
| V3-S1 tiered scan | PARTIAL | armed-coins gate built, 0 differences in a 7-day BTC replay, only 3.7 % evaluations skipped; default OFF | `SINDHU_TIER_ARMING=1` on Render (Render env change = owner step); time saved NOT VERIFIED | yes |
| V3-UI | PARTIAL | MAIN_WALLET rows only on Cloud, local screens only showed empty states | check Home/Mission/Trades on the live site with the owner's login | yes (login) |
| U3 daily report | PARTIAL | no `OWNER_CHAT_ID` on Render, so no Telegram send | set `OWNER_CHAT_ID` (Render env) ; first 23:30 PKT run NOT VERIFIED | yes |
| A2 weekly backup | PARTIAL | script + restore test built, never run live | `cmdkey` credential step + `install_tasks.cmd` | yes |
| U6 live chart | PARTIAL | two untraced 404 console errors, OKX fallback not verified | trace later; cosmetic | no (small, deferred) |
| V3-C4 48 h soak | PARTIAL | monitor restarted after a crash (10 h gap); report possible only after ~10 Nov | run `tools/soak_report.py` (see section 3) | no |
| V3-C3 Postgres settings test | BLOCKED | needs a disposable test Postgres URL | owner supplies URL or accepts SQLite 50/50 only | yes |
(The state file lists 6 PARTIAL rows including U6/C4; the report's "5 PARTIAL" omits one of them. No row is failing.)

Uncommitted state: in the owner's main checkout `D:\sindhu` (branch codex/trading-intelligence) there are 2 modified docs, `.claude/launch.json`, a strategy `meta.json` and 6 untracked files (INVESTIGATION_REPORT.md, PROGRESS_CHECKPOINT.md, 3 `prepare_neon_*`/`verify_neon_*` scripts, "sindhu documentation 1.md"). They are the owner's old files, none belong to this plan, none were touched. In `D:\sindhu_wtA` everything of the X7 research is now committed (2c49591).

## 3. What was finished before step 2 (small and safe)
- **X7 (owner's "50 % win rate with 1:2" question)**: ran, committed `2c49591`. Pre-registered bar (win rate >= 50 %, avg win/avg loss >= 1.5, expectancy > 0) **NOT met** by any of 18 grid points: win rate 31-38 %, avg win/avg loss 2.0-3.0, expectancy +0.2 to +2.8 % per trade in-sample. Reading: 1:2 exits give about one win in three, not one in two, and the positive expectancy is in-sample, survivorship-biased, random-entry p-values 0.02-0.95: not ROBUST, lockbox still closed.
- Re-registered the 18 X7 tests (the register edit had been lost with an uncommitted checkout) and fixed a `%` in the summary text; no change to the test logic.
- Soak report: not run now (not needed for Prompt 1); stays in OWNER_TODO.
- Everything large or needing the owner is in `docs/OWNER_TODO.md` (section "Prompt 1 (16 Nov)").

## 4. Facts from the data review
See `docs/PROMPT1_FACTS.md` (re-run queries; 62 wallet trades not 61; 4 paused strategies not 3; 57/291 not 83/455; the rest confirmed). Root cause of "wallet kept trading at PF 0.14": the profit-factor pause is per strategy (needs 20 trades of ONE strategy) and the 62 trades are spread over 16 strategies (max 10); there was no wallet-level check.

## 5. Decisions taken without asking (safest option)
1. "Allowed by the existing validation rules" = ROBUST and FRAGILE. INSUFFICIENT_DATA and NOT VALIDATED are treated as not allowed (shadow). Only one strategy (FRAGILE, 1d Ichimoku) is eligible today.
2. Deploy branch stays `codex/trading-intelligence` (section 1).
3. Epoch-2 reset does not invent exit prices: epoch 2 starts when the 2 open epoch-1 positions have closed on their own stop/target; new entries are already blocked meanwhile.
4. Backup before the reset is a full copy of the three wallet tables into a Supabase schema `archive` (not exposed through the public API, no RLS or role change) plus a local JSON export.

## 6. Full-suite status at the end of pre-flight
Shard results on b28b3a5 are in section 1; the suite is re-run on the exact Prompt 1 commit before any push (see PROMPT1_FINAL_REPORT).
