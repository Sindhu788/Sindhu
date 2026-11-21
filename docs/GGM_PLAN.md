# GGM plan (Grand Grand Master, Phases 0-7)

Every item: ID, acceptance criteria (AC), dependencies (dep). Status lives in docs/GGM_STATE.md. PAPER ONLY. MAIN / tracker read-only.

## Phase 0
| ID | AC | dep |
|---|---|---|
| B0 | Baseline recorded (MAIN, tracker, LAB, RLS, grants, live commits, tests, app version, D: free) | - |
| B1 | This plan file | B0 |

## Phase 1 - edge research
| ID | AC | dep |
|---|---|---|
| R1 | Scorecard for 42 library + S43 + S44 + S-A-vt, before fees and after fees (max(engine cost, 0.10 % fee + 0.05 % slippage per side)); trades, win %, total PnL, avg RR, PF, max DD, Sharpe, vs BTC, DSR, PBO, verdict; sorted after fees; docs/research/SCORECARD.md + CSV + web page; states it never changes MAIN eligibility; test + spot-check | - |
| R2 | Fee-killer list (positive before, negative after), fee share, by timeframe | R1 |
| R3 | Longer history + 2nd exchange for majors in research tables (RLS ON, rollback), data-quality checks; never sealed fresh data | - |
| R4 | Web pre-registration form (owner), table + docs/preregistration/*.md, commit stamp before any run | - |
| R5 | Monthly Edge scoreboard (web, PDF, Telegram) on the 1st | R1, R6 |
| R6 | Edge status card web + app Home | R1 |
| R7 | Deadline setting: BLOCKED owner decision (suggest 2027-08-15) | - |

## Phase 2 - performance + trading features
| ID | AC | dep |
|---|---|---|
| P1 | Performance strip (Today, Yesterday, 7d, 15d, 1m): win %, net PnL after fees, RR, PF, trades, max DD, change vs previous period, vs BTC; rows MAIN / LAB (+per wallet) / forward test; <30 trades warning; web + app; SQL spot-check | - |
| T1 | Paper-vs-live tracker framework, flag OFF, "no live account" | - |
| T2 | Execution quality monitor (modelled vs observed slippage/fees) + deviation alert | - |
| T3 | Shadow "if real" log per LAB/forward-test trade (flag ON, read-only) | - |
| T4 | Trade replay chart (entry/exit markers, stop/target, reason) web + app | - |
| T5 | Strategy leaderboard 7/30/90 d after fees, warnings, "not a recommendation" | - |
| T6 | Risk-of-ruin Monte Carlo (P(50 % DD)) | - |
| T7 | Position size calculator (spot, risk default 1 %, max 2 %) | - |
| T8 | BTC buy-and-hold + monthly DCA benchmark lines on equity charts | - |
| T9 | Monthly returns heatmap + streaks (MAIN, each LAB, S-A-vt) | - |
| T10 | S-A-vt Telegram alert on position open/close/change | - |

## Phase 3 - web reliability
W1 catch-up after sleep + missing tracker row monitor; W2 keep-awake options doc + /health ping-ready (owner purchase/account BLOCKED);
W3 LAB live check (owner login BLOCKED; test-session part); W4 custom LAB exit profile applied live (tests); W5 custom LAB simulated short (flag OFF, funding cost);
W6 page audit + More menu mapping; W7 360 px fixes old pages; W8 Alerts & Errors page; W9 restore drill button + monthly run; W10 cold-start screen.

## Phase 4 - app
M1 LAB controls + custom LAB in app; M2 widget (forward-test day, edge, today PnL); M3 crash reports endpoint (sanitised, RLS); M4 offline CI test;
M5 view-first audit; M6 devices last seen; M7 new screens in app; M8 v1.2.0 signed release (CI) + /app_version; Play Store BLOCKED; M9 push BLOCKED.

## Phase 5 - local PC (no deletes)
L1 uncommitted files decision table (docs/PC_STATE.md); L2 worktree table + close script (not run); L3 venvs doc + requirements; L4 scheduled data refresh;
L5 overnight research runner -> ledger; L6 weekly backup script (Drive for desktop BLOCKED); L7 D: free-space warning; L8 docs/INDEX.md; L9 dev_local_server standard.

## Phase 6 - QA
Q1 security table; Q2 CI green (server, Flutter, Playwright); Q3 deploy + 10 min logs; Q4 MAIN/tracker identical; Q5 screenshots to D:\sindhu_releases\1.2.0\screenshots.

## Phase 7 - book
BK1 chapters (Hinglish, 250+ pages, handbook style, summaries + FAQ, failures, results, glossary, timeline, owner guide, roadmap, author note, appendix);
BK2 "Prompts ka safar" chapter from transcripts/git/docs + scripts/book_update_prompts.py; BK3 cover (find SINDHU_BOOK_COVER_FINAL.png or BLOCKED);
BK4 PDF build + QA (TOC links, >= 250 pages, images, secret scan) -> D:\sindhu\book\SINDHU_Book_v1.pdf.

## Phase 7 addendum (owner, 21 Nov) - book additions
| ID | AC | dep |
|---|---|---|
| B1 | Chapter "SINDHU ka safar - A se Z tak": full journey from first idea to today, every era, owner's decisions from evidence only, turning points, dark + light timeline, then-vs-now table; every date EXACT or ESTIMATED (+ method) | transcripts, git, docs |
| B2 | Chapter "Kaunsi language kahan use hui": languages/frameworks/libraries per part with plain reasons; MEASURED files + lines per language per part (exclude generated/vendored/build/data); charts; monthly code-size growth from git | repo |
| B3 | "Prompts ka safar" + per-prompt words, chars, lines, approx tokens (method stated), owner language vs prompt language, duration; totals, mean/median, 5 largest/smallest (titles), size-over-time and size-vs-time charts; exact vs estimated marked; no full prompt text | BK2 |
| B4 | "Owner ne kya socha" boxes at turning points (evidence only) + "Agar dobara shuru karun to..." lessons (labelled as derived) | B1 |
| B5 | B1 after author note, B2 after architecture chapter, B3 inside prompts chapter; TOC, glossary, timeline, book_update_prompts.py refreshes B2 + B3 weekly, BOOK_UPDATES.md; QA: TOC links, dark/light charts, secret scan 0, no other people's personal data, >= 250 pages; report in GGM_REPORT section 7 | B1-B4 |
