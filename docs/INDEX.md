# SINDHU docs index (GGM L8, 20 Nov 2026)

One line per document, grouped by topic. Paper trading only everywhere. "STATE" files are resume files of one prompt; "REPORT" files are its
final report. Folders: `backtests/` (frozen configs, results JSON), `research/` (scorecard, data quality), `preregistration/` (exported
pre-registrations), `book/` + `book_assets/` (the SINDHU book), `school/`, `strategies_v3/`, `strategies_v4/`, `strategy_v2/`, `HANDOVER/`,
`design/`, `ui/`, `qa_screens/`, `samples/`, `templates/`.

## Start here (owner)
| doc | what it is |
|---|---|
| OWNER_TODO.md | Only what truly needs the owner, most important first |
| FOLDER_MAP.md | D: drive map after the FD consolidation: hub `D:\SINDHU_HUB` with 13 folders, what every folder is |
| FOLDER_COMPAT.md / FD_MOVES.csv / FOLDER_MOVES.csv | The 25 hidden compat junctions, every FD move (files, bytes, method); UNDO: `scripts/fd/hub_undo_fd.ps1` (dry run first) |
| FOLDER_INVENTORY.csv / FOLDER_JUNCTIONS.csv | NX-era inventory and the OLD (deleted 22 Nov) hub's junction list: history only; `scripts/pc/hub_undo.ps1` is obsolete |
| DELETED_FOLDERS_REPORT.md | Which folders went to the Recycle Bin (21-22 Nov), evidence level, guard advice |
| DAILY_DATA_ROOT_CAUSE.md | Why `research_candles_daily` ends on 2026-11-04 (sealed by design) and where the live data is |
| FD_PLAN.md / FD_STATE.md / FD_REPORT.md | FD task plan, resume state, final report |
| WORKTREES.md | All git worktrees: branch, ahead/behind, uncommitted, safe-to-close |
| NX_PLAN.md / NX_STATE.md | Next master plan (NX) and its resume file |
| OWNER_ONE_PAGE_HINGLISH.md | One page: how to run SINDHU without Claude |
| INSTALL_ON_PHONE.md | Install the Android app (v1.1.0) |
| RUNBOOK.md | Symptom -> check -> fix, copy-paste |
| PC_STATE.md | This PC: uncommitted files, worktrees, venvs, scheduled jobs, backups, safe UI testing |
| VENVS.md | The two Python environments on this PC and which to use |
| KEEP_AWAKE.md | Keep the free Render server awake (paid plan / uptime ping) |
| SLEEP_GUIDE_HINGLISH.md | Laptop sleep guide |
| WEEKLY_REVIEW.md | 15-minute Monday routine |
| SINDHU_PROJECT_HISTORY_HINGLISH.md | Full project history in Hinglish |
| HANDOVER_PACK.md | Handover for any AI assistant or human |

## Current plan (GGM, 20 Nov 2026)
| doc | what it is |
|---|---|
| GGM_PLAN.md | Grand Grand Master plan: every item, acceptance criteria |
| GGM_STATE.md | GGM resume file with evidence per item |
| WEB_PAGES.md | Web page audit, groups, old -> new mapping, 360 px check |
| research/SCORECARD.md | Strategy scorecard before / after fees, fee-killers (report only) |
| research/DATA_QUALITY.md | Bitstamp / Coinbase daily history quality (cut-off 2026-11-04) |
| research/RESEARCH_BRIEF_2026-11-21.md | NX research brief, what is UNVERIFIED, decisions, daily/weekly rhythm |
| research/PROTOCOL_V2.md, PREREG_NX.md, TRIAL_COUNTER.json, DAILY_DATA_STATUS.md | NX protocol, pre-registration, trial counter (N=87), forward daily data |
| RELIABILITY.md | Sleep/wake behaviour, external scan trigger, heartbeat, safe-stop tests, nightly encrypted backup |
| CHART_LAB.md | Chart Lab (SHADOW) owner guide |
| NX_PLAN.md, NX_STATE.md | NX plan and resume state |

## Research, backtests, pre-registrations
| doc | what it is |
|---|---|
| RESEARCH_INTEGRITY_REPORT.md | DSR, PBO, walk-forward, cost floor for 42 strategies + S43/S44 |
| RESEARCH_DECISIONS.md | Numbered research decisions |
| EDGE_RESEARCH_REPORT.md | GRAND2 Part D edge research on older data |
| BACKTEST_RULES.md | Permanent backtest rules |
| BACKTEST_PROTOCOL.md / BACKTEST_RESULTS.md | Day 5 protocol and results |
| BACKTEST_RESULTS_PROMPT4.md | ST-PB4H / ST-BR4H on 1 year of 1m data |
| BACKTEST_ALL_RESULTS.md | Grand Phase 1 all results |
| WALK_FORWARD_RESULTS.md | Walk-forward results |
| LOCKBOX.md | Lockbox rules (fixed 8 Nov) |
| SURVIVORSHIP.md | Survivorship-bias check |
| BENCHMARK_PREREGISTRATION_V2.md | Benchmark pre-registration V2 |
| STRATEGY_PREREG_ST_PB4H_ST_BR4H.md | Pre-registration of ST-PB4H / ST-BR4H |
| STRATEGY_V2_REPORT.md | Two pre-registered daily trend strategies |
| STRATEGIES_V3_SUMMARY.md | ST1-ST10 summary (development window) |
| STRATEGY_FORENSICS.md | Strategy forensics (analysis only) |
| ST11_PRUNING_PROPOSAL.md | Library pruning proposal (analysis only) |
| NEW_STRATEGY_HOWTO.md | How to test a new idea safely |
| P12_PREREG.md, P12_RESULTS.md, P12_DATA_REPORT.md, P12_FINAL_REPORT.md, P12_PREFLIGHT.md, P12_STATE.md | P12 low-turnover research |
| P13_PREREG.md, P13_RESULTS.md, P13_DATA_REPORT.md, P13_FINAL_REPORT.md, P13_STATE.md | P13: S-A-vt deep validation (ROBUST) |
| S_A_VT_SPEC.md | S-A-vt specification (frozen config) |
| FORWARD_TEST_PROTOCOL.md, FORWARD_TEST_LOG.md, FORWARD_TEST_EPOCH2.md | Forward test protocol, log, MAIN epoch 2 |
| FRESH_DATA.md | Sealed fresh data (from 2026-11-05) |
| DATA_PLAN.md, DATA_QUALITY.md | Day 5 1-minute dataset plan and quality |
| DRIFT_REPORT.md | Backtest vs live drift |
| GO_LIVE_CRITERIA.md | Go-live readiness (shadow only) |
| PIPELINE.md | Strategy pipeline: how a strategy earns a place |

## Wallets, LAB, trading features
| doc | what it is |
|---|---|
| LAB_WALLETS.md | LAB-1..5 research groups + custom LAB (web how-to) |
| WEB_LAB_REPORT.md, WEB_LAB_STATE.md | Web LAB wallets report / state |
| PHASE1_REPORT.md, PHASE2_REPORT.md, PHASE3_REPORT.md | Grand phases: library backtest, What-If, wallets + limits |
| CONFIG_V4.md | All V4 numbers in one file |
| PROMPT1_COIN_UNIVERSE.md | MAIN coin allowlist |

## Web, demo, app
| doc | what it is |
|---|---|
| WEB_DEMO.md, WEB_DEMO_REPORT.md, WEB_DEMO_STATE.md | Demo website |
| DEMO.md | Neutral offline demo app |
| MOBILE_API.md, MOBILE_SCREENS.md, MOBILE_DESIGN_SYSTEM.md, MOBILE_SECURITY.md, MOBILE_RELEASE.md, MOBILE_DECISIONS.md | App API, screens, design, security, release, decisions |
| MOBILE_P1_STATE.md, MOBILE_P2_STATE.md, MOBILE_P3_STATE.md, MOBILE_P3_REPORT.md | Mobile prompts state / report |
| PLAY_STORE_PLAN.md | Google Play plan (not submitted) |
| UI_REVIEW.md | App UI review kit |
| PRIVATE_ACCESS.md | Private login, guest links |
| DASHBOARD_QA.md | Dashboard QA (Playwright) |
| SCHOOL_CONCEPTS.md, SCHOOL_PERF.md, SCHOOL_REEXAM.md, SCHOOL_FINAL_REPORT.md, SCHOOL_PREFLIGHT.md, SCHOOL_STATE.md | SINDHU School |

## Operations, security, database
| doc | what it is |
|---|---|
| BACKUP.md | Backups |
| ROLLBACK.md | Going back to a known-good version |
| SECURITY_RLS.md | Supabase RLS lock-down (applied 19 Nov) |
| RLS_PLAN.md | RLS plan (historic) |
| SECURITY_REVIEW.md, SECURITY_CHECKS_V3.md | Security reviews |
| SECRETS_ROTATION.md | Secrets rotation guide (owner rotates) |
| RENDER_ENV_CHANGES.md | Render environment changes log |
| CRON_SETUP.md, PINGER_SETUP.md | Daily jobs / external pinger (older notes; see KEEP_AWAKE.md) |
| OWNER_ALERTS_SETUP.md | Private Telegram alerts setup |
| DB_LATENCY_FINDINGS.md, DB_LATENCY_SUPABASE.md, R7_POSTGRES_SETTINGS_TEST.md | Database latency and settings tests |
| CAPACITY.md, MEMORY_PROFILE_V2.md, SCAN_PROFILE.md, PROFILE_LOCAL.md, S1_TIERED_REPLAY.md | Capacity, memory, scan profiling |
| PARITY.md, PARITY_CANDLES.md | Local vs Cloud parity |
| SOAK_REPORT.md, SOAK_V3.md | Soak tests |
| SIGNAL_QUALITY.md | Signal quality and delivery |
| TEST_REGISTER.md | Test register |
| SETTINGS_TEST_REPORT.md | Settings tests |

## Plans, reports, history (by prompt)
| doc | what it is |
|---|---|
| GRAND_PLAN.md, GRAND_PLAN_STATE.md, GRAND_PLAN_REPORT.md | Grand Master Plan (Phases 0-5) |
| GRAND_PREFLIGHT.md, GRAND_STATE.md, GRAND_FINAL_REPORT.md | GRAND 5-6-7 |
| GRAND2_PREFLIGHT.md, GRAND2_STATE.md, GRAND2_FINAL_REPORT.md | GRAND 9-10-11 |
| MASTER_PLAN.md, MASTER_PLAN_ALL.md, MASTER_PLAN_BASELINE.md, MASTER_PLAN_RESULTS.md, MASTER_PLAN_STATE.md, MASTER_PLAN_FINAL_REPORT.md | Master plan V1 |
| MASTER_PLAN_V2*.md | Master plan V2 (plan, baseline, state, final report) |
| MASTER_PLAN_V3*.md | Master plan V3 (parts, audit, baseline, results, state, final report) |
| MASTER_PLAN_V4.md, MASTER_PLAN_V4_STATE.md, MASTER_PLAN_V4_FINAL_REPORT.md | Master plan V4 |
| PROMPT1_*.md, PROMPT2_*.md, PROMPT3_*.md, PROMPT4_*.md | Prompts 1-4 (facts, preflight, what-if, state, final reports, backlog) |
| TASK_LOGIN_V3_REPORT.md, TASK_LOGIN_V3_STATE.md | Login V3 task |
| DAY3_BASELINE.md ... DAY7_BASELINE.md, DAY7_FINAL_REPORT.md, FINAL_MASTER_PROMPT_CLOSEOUT.md | Day 3-8 baselines and closeout |
| PROGRESS_CHECKPOINT.md | Day 8 progress checkpoint |
| FULL_A_TO_Z_AUDIT_AND_UPDATE_REPORT.md | Full A-to-Z audit |
| INVESTIGATION_REPORT.md | Read-only investigation (3 Nov) |
| PERFORMANCE_RECONCILIATION.md | Performance reconciliation (3 Nov) |
| CARRY_OVER_AUDIT.md, CODEX_CLEANUP.md | Carry-over audit, Codex branch cleanup |
| Z1_VERIFICATION.md | Z1 verification evidence |
| DECISIONS.md, OWNER_DECISIONS.md | Decisions log, owner decisions pack |
| DEFINITION_OF_DONE.md | "Stable SINDHU" definition |
| PROJECT_REVIEW.md | 30-point project review |
| FIX_LOG.md | Fix log |
| SCORECARD_2026-11-03.md, WEEKLY_SCORECARD.md | Early weekly scorecards |
| LIVE_FEED_PLAN.md | Live candle feed plan (design only) |
| BOOK_UPDATES.md | Book updates log (every user-visible change) |
| PORTFOLIO_README.md, PORTFOLIO_STORY.md, PROMO_PLAN.md | Portfolio summary, honest story, promo plan |

# SINDHU docs index (this branch)

- [Web QA report](webqa/WEB_QA_REPORT.md) / [HTML](webqa/WEB_QA_REPORT.html) - 2026-11-21 web QA (local + live read-only)
- [WQ state](webqa/WQ_STATE.md), [WQ plan](WQ_PLAN.md)
- [Owner TODO](OWNER_TODO.md) - Telegram setup, blocked items

## MASTER RUN (V5) additions
- [FD plan V5](FD_PLAN_V5.md), [FD inventory](FD_INVENTORY.md), [FD manifest](FD_MANIFEST.csv), [Environments](ENVIRONMENTS.md), [Dev local server](DEV_LOCAL_SERVER.md)
- [Brand pack (P4)](../assets/branding/BRAND_GUIDE.md), [Logo scoring](../assets/branding/SCORING.md), [Design notes](../assets/branding/design_notes.md)
- [Telegram Ops](TELEGRAM_OPS.md), [Demo deploy steps](DEMO_DEPLOY_STEPS.md), [Master run progress](MASTER_RUN/PROGRESS.md)
- [Owner guide (Hinglish)](OWNER_GUIDE.md), [Owner guide (English)](OWNER_GUIDE_EN.md), [Glossary](GLOSSARY.md), [Reliability kit](RELIABILITY.md) (section 7)
