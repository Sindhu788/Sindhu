# MASTER RUN V6: final report (updated 25 Nov 2026; V5 sections kept where unchanged)

Paper trading research only. No advice, no income claim. Nothing in this report was deployed, merged into `codex/trading-intelligence`, or pushed to `main`.
Statuses are honest: DONE / PARTIAL / BLOCKED / SKIPPED. UNVERIFIED means there is no proof.

## 1. Short version (Hinglish)
- **Kya bana:** logo + login page, Home par "kyun idle" card, research wallets + Lab bina fee, reliability tests, owner guide, 14 naye research idea ka test, kitab (283 page), 3 Reels, long video, YouTube-watch tool, Ops Telegram notifier.
- **Kya fail hua / nahi hua:** research mein 14 mein se **0 pass**. Android app (P5): code tayyar, build GitHub Actions par (tag push aapko karna hai; laptop par Flutter ko security policy block karti hai). P14 optional features skip.
- **Aapko kya karna hai:** `docs/OWNER_TODO.md` ke upar wali priority list; merge aur deploy sirf aap karenge.

## 2. Phases
| Phase | Status | Branch / commit | Evidence | Owner action |
|---|---|---|---|---|
| P0 baseline | DONE | `codex/master-run` 7a1bd6c | `docs/MASTER_RUN/baseline.json` | none |
| P1 Ops Telegram notifier | PARTIAL: outbox mode (no Ops bot token yet), 26 tests | `codex/master-run-P1` a815321 | docs + tests | create Ops bot token, put in `.env.master` |
| P2 demo mirror finish | DONE WITH GAPS (4080 passed after /legacy; DOM parity only 33 of 132 views identical, Lighthouse login 40/100/96/54) | `codex/master-run-P2` ac0d7e1 | `evidence/P2/P2_SUMMARY.md` | Render demo settings |
| P3 folders + daily data | DONE (0 moves; consolidation was already done 22 Nov; daily data sealed by design, stale since 2026-11-04) | `codex/master-run-P3` 834232e | `evidence/P3/P3_SUMMARY.md` | unseal decision |
| P4 brand (V6 rebuild) | DONE WITH GAPS: S monogram retired; 3 neutral candidates (E river-bend 39, D dolphin 34, F ajrak 32); **owner chose D dolphin**; palette indigo/cream/terracotta; brand tests 39 pass; no trademark/reverse-image search | `codex/master-run-integration` bc3e688, 530a4b2 | `assets/branding/SCORING.md`, `contact_sheet.png` | trademark search |
| P5 Android v1.2.1 (REOPENED by V6: must use the new dolphin pack and pass P16 emulator gate, which is blocked) | **PREPARED, not built**: code ready (1.2.1+6, new logo pack, v1+v2+v3 signing). Local build impossible: Windows Application Control blocks `dart.exe` (event 3077). Build runs on GitHub Actions via tag `mobile-v1.2.1` (secrets already set); tag push needs the owner | `codex/master-run-P5` defbf47 (local tag `mobile-v1.2.1` not pushed) | `evidence/P5/P5_SUMMARY.md`, `INSTALL_HELP_HINGLISH.md` | run the 2 push commands in P5_SUMMARY, then download the APK |
| P6 Home explainer + strip | DONE (shown with mock data only) | `codex/master-run-P6` 9efec97 | `evidence/P6/P6_SUMMARY.md` | none |
| P7 research wallets + Lab bina fee | PARTIAL: engine, store, API, pages, 27 tests; scanner hook not wired; Postgres untested | `codex/master-run-P7` 8690b5a | `evidence/P7/P7_SUMMARY.md`, `docs/P7_RESEARCH_WALLETS.md` | run `p7_apply_dev.py` on a DB copy first; decide production |
| P8 reliability + web QA | DONE with gaps (kit not executed, no real outage test, duplicate pages not merged) | `codex/master-run-P8` 5166682 | `evidence/P8/P8_SUMMARY.md` | Cloudflare/pg_cron/Healthchecks |
| P9 edge research batch | DONE: **0 of 14 pass**; best A1_30 8/10; lockbox not pristine; vectorbt UNVERIFIED | `codex/master-run-P9` 36c5e77 | `docs/research/P9_RESULTS.md`, `P9_VERDICT_NARRATIVE.md`, `CROSSCHECK_P9.md` | none (rule: change approach if nothing passes by 2027-02-15) |
| P10 owner guide | DONE | `codex/master-run-P10` f7a1899 | `docs/OWNER_GUIDE.md`, `GLOSSARY.md` | read priority list |
| P11 book + cover | PARTIAL: 283-page PDF, cover v1 with real page count; no print proof, no proofreading | `codex/master-run-P11` 10b5695 | `evidence/P11/P11_SUMMARY.md` | proofread; printer template check |
| P12 YouTube-watch tool | PARTIAL: tool + tests done; real video runs BLOCKED (YouTube unreachable from this laptop) | `codex/master-run-P12` 5ab5104 | `docs/skills/YT_WATCH.md` | run on a network that reaches YouTube |
| P13 videos | PARTIAL: Part A merged (-16 LUFS), Part B v1 (157 s), 3 Reels pass QC, calendar; no Manim/3D; no CTA link | `codex/master-run-P13` 66a75ce | `evidence/P13/P13_SUMMARY.md` | set `PROMO_TELEGRAM_LINK`; listen to the voice; upload manually |
| P14 optional features | SKIPPED (reasons in evidence) | none | `evidence/P14/P14_SUMMARY.md` | optional |
| P15 integration | see section 3 | `codex/master-run-integration` | `evidence/P15/` | merge/deploy yourself |
| P16 mobile test rig | **BLOCKED on owner**: CPU virtualization off / WHPX unreadable, 22 GB free on D:, no Java/adb/Flutter; nothing installed | `codex/master-run-integration` 25ad637 | `evidence/P16/PREFLIGHT.md` | BIOS VT-x/AMD-V + Windows Hypervisor Platform |
| P17 neutral audit + UX | PARTIAL: lexicon (60 words EN + Hinglish), `scripts/neutral_scan.py`, 7 tests; web pre-login surfaces and cover PDF text clean; login logo/favicon now dolphin; APK, OCR and UX review not done | `codex/master-run-integration` 25ad637 | `evidence/P17/neutral_scan_surfaces.json` | none yet |
| P18 two animations | DONE WITH GAPS: owner + friends MP4 (1920x1080, 30 fps, 206 s each, duration diff 0.0 s), friends lexicon hits none; shorter than 6-8 min target; OCR, audio transcript, human watch UNVERIFIED | `codex/master-run-integration` f29d7b4, 12feb16 | `evidence/P18/qc.md`, `docs/video/ANIMATION_STORYBOARD.md` | watch both once; share only friends |

## 3. Integration and regression (P15)
- Integration branch `codex/master-run-integration` = deployed line `origin/codex/trading-intelligence` (97ad7a4) + all 13 phase branches. Only conflicts: bookkeeping docs (CHANGELOG, OWNER_TODO, PROGRESS, state.json); OWNER_TODO and CHANGELOG were merged as a union, PROGRESS/state take the latest. No code conflicts.
- Files touched vs the deployed line (modified, not new): `.gitignore`, `cloud_runtime/app.py`, `paper_trading/ggm.py` (display fields only), `scripts/book_build.py`, `sindhu_web/api/ggm.py`, `assets.py`, `server.py`, `login.css`, `login.html`, and 5 JS pages. **No change** to wallet, gates, limits, risk, config, frozen config, S-A-vt tracker or cost assumptions (checked with `git diff --name-only` against the sensitive paths).
- V6 re-run (25 Nov, integration HEAD 12feb16 plus FINAL_REPORT edit): **4095 passed, 4 skipped, 0 failed** (889 s), +15 tests vs the V5 run (neutral scan 7, animation content 6, brand 2). No failures, no regressions.
- V5 run: **4080 passed, 4 skipped, 0 failed** (3858 s, log `int_full_tests.log`; 248,698 warnings, mostly Pydantic/pandas deprecations).
- MAIN_WALLET and S-A-vt: the repo-level check above shows no code or config change. The database-level hashes (MAIN wallet row md5 etc.) were **not re-read** (no production database access in this run, by design): UNVERIFIED at DB level. The P7 test proves the epoch script leaves MAIN rows byte-identical on a copy.
- md5-baselined files: the original list lives in older state docs and was not reconstructed: UNVERIFIED.
- Secrets: gitleaks on the commit range (deployed line .. integration): 3 findings, all reviewed, all fake fixtures or a doc example (`.gitleaksignore`, history untouched); after that, 0. Working-tree scan lists about 41 matches in older test files, archived tests and `.env.example` (pre-existing, not individually inspected: UNVERIFIED that every one is a fake). `git ls-files` shows only `.env.example` as an env file; no `*.pem`, `*.key`, keystore. `D:\sindhu_keys` was never read.
- `.env.master` ACL: not re-checked in this pass: UNVERIFIED.

## 4. Honest research verdict
Twenty candidates have now been tested under pre-registered rules (NX 6, P9 14). None passed all 10 checks. The best (A1_30) looked good (+1550 %, Sharpe 1.22, drawdown -47 %) but cannot be told apart from luck given 101 trials counted (DSR 0.74, PBO 0.53) and it made nothing in 2025-2026. MAIN_WALLET stays idle by design. The S-A-vt forward test continues to 2027-02-15 unchanged.

## 5. Merge order and owner commands (NOT executed)
Safest: review and merge the integration branch only after the full-suite result above is green.
```
git fetch origin
git checkout codex/trading-intelligence      # your normal deploy line (not main)
git merge --no-ff codex/master-run-integration
```
Or merge phase branches one by one in this order: master-run, P1, P2, P3, P4, P6, P8, P10, P9, P7, P11, P13, P12.
- Render deploy needed for: P4 (login logo), P6 (Home card), P7 (new pages/API), P8 (web fixes). Nothing else needs a deploy.
- Migrations: P7 `migrations/2026_11_24_p7_research_wallets.sql` only on a DB copy first via `scripts/p7_apply_dev.py`. Not run anywhere.
- After merge: regenerate demo fixtures (`python scripts/demo/gen_empty_fixtures.py`).

## 6. Time
Per-phase wall time was not tracked with a clock; only git commit times exist (mixed time zones): UNVERIFIED. The run ran on 24 Nov 2026 across several hours, with the P9 main stage alone taking about 2 hours (7471 s).
