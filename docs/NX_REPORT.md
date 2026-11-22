# NX final report (21 Nov 2026)

PAPER ONLY. Branch codex/trading-intelligence. Nothing here is investment advice. Status words: DONE / PARTIAL / BLOCKED / FAILED / NOT VERIFIED / SKIPPED-WITH-REASON. VERIFIED = I observed it myself. Source of truth per item: `docs/NX_STATE.md`.

## 1. Summary
Overall: about 90 % of the NX prompt is DONE and verified by me; the rest is BLOCKED on the owner (Telegram credentials, cover PNG, scheduler accounts, DB URL, deadline date, phone test) or NOT VERIFIED (list in section 10). Research answer in one line: **no pre-registered variant passed all 10 criteria; no edge was found at retail costs.** Full server suite: **3828 passed, 5 skipped, 0 failed** (1 h 19 min, `D:\SINDHU_HUB\9_Archive\pytest_full_n8.log`). Book: 301 pages. Three deploys verified clean. Two incidents disclosed: deleted D: folders (NX-6) and a process I stopped by mistake (NX-7). The PC restart on 22 Nov 08:30 local killed background jobs; I re-ran the research (run 3) with the same protocol.

## 2. Items (ID, status, evidence)
| ID | status | evidence |
|---|---|---|
| N1 Telegram book | BLOCKED (outbox ready) | no `TELEGRAM_BOT_TOKEN` / `OWNER_CHAT_ID` on this PC; book + short Hinglish message queued in `D:\SINDHU_HUB\_outbox`; steps in OWNER_TODO NX-1; flush: `python scripts/tg_send.py --flush` |
| N2 organise D: | DONE | `D:\SINDHU_HUB` + 40 junctions, 2 archive moves, 0 deletes by me, UNDO script dry-run lists 42 steps; map in `docs/FOLDER_MAP.md` |
| N3.1 push + deploy | DONE | docs push deploys verified (see section 5) |
| N3.2 APK diagnosis | DONE | 5 APKs inspected (package, versionCode, SDK, ABIs, v2 signature, cert, alignment): no build cause found; `docs/APK_INSTALL_DIAGNOSIS.md`. Signature validity locally NOT VERIFIED (no apksigner; CI ran it) |
| N3.3 v1.2.1 | SKIPPED-WITH-REASON | no cause in the build; needs the exact error text from the phone (OWNER_TODO NX-3) |
| N3.4 `/app_version` | BLOCKED-WAITING | live latest = 1.1.0 (verified after the N5 deploy); stays until the owner confirms an install |
| N3.5 screenshots | PARTIAL | 14 web screenshots; app screenshots NOT VERIFIED (no emulator job) |
| N3.6 book recheck | DONE | see section 6 |
| N4.1 forward daily data | DONE | `research_candles_daily_fwd` (RLS, rollback SQL), 5 tests |
| N4.2 data | DONE (reused) | old archives reused; BTC dominance not built (no clean free history) |
| N4.3 / N4.4 protocol + prereg | DONE | PREREG_NX committed before any run (hash-checked), trial counter N = 87 |
| N4.5 registered runs | DONE | main window run once as registered (run 3, 3907 s), lockbox opened once (guard file `NX_LOCKBOX_OPENED.json`), report `docs/research/NX_RESULTS.md` + `NX_VERDICTS.json`; run 1 vanished and run 2 died with a PC restart (no numbers had been used); tests/test_nx_run.py 8 passed incl. parallel == serial random timing |
| N4.6 track-record table | DONE | `docs/research/MIN_TRACK_RECORD.md` (Sharpe 1 needs about 2.7 years at 95 %); Edge scoreboard text says the S-A-vt test to 2027-02-15 checks execution and cost realism only |
| N4.7 deadline date | BLOCKED | owner picks a date (suggested 2027-08-15), OWNER_TODO |
| N5 reliability | DONE (unit level) | 14 tests; scan trigger flag OFF until a scheduler is set up (NX-4); backup selftest ok, live backup + restore drill NOT VERIFIED (NX-5); no real outage induced |
| N6 Chart Lab (shadow) | DONE | owner-only page, no-repaint tests, shadow log (RLS), Playwright 4 views; real-phone check NOT VERIFIED |
| N7 docs + book | PARTIAL | chapters added: Research ka agla daur (17b), Chart Lab (17c), Telegram delivery aur folder map (17d), glossary +8 terms; research brief + `docs/INDEX.md` + `docs/BOOK_UPDATES.md` updated; no personal names found in the book (grep). Cover BLOCKED: owner must place `SINDHU_BOOK_COVER_FINAL.png` in `D:\SINDHU_HUB\6_Book\cover\`; until then the built-in English-only cover is used |
| N8 QA + security | PARTIAL | full suite green (above); security table section 4; Chart Lab Playwright (1280/360 x dark/light) was run earlier in N6, not re-run as a full-site sweep; Flutter CI NOT VERIFIED |

## 3. Research result (plain words)
Six variants (P1-P6), 2020-01-01 to 2026-10-31, after fees 0.15 % per side, trial counter N = 87, run exactly as pre-registered (commit 9b63829, SHA-256 `ad0782eb...`). Details: `docs/research/NX_RESULTS.md`.

* **No variant passed all 10 criteria** (5 or 6 of 10 each). Every one failed: Deflated Sharpe >= 0.95 (they were 0.20-0.52), PBO < 0.5 (it was **0.63**, a high overfitting risk), and Sharpe above the 95th percentile of random timing (best P4 at 83rd).
* Only P4 beat BTC buy-and-hold on total (2108 % vs 973.7 %), with a -74 % maximum drawdown, one huge year (2021: +865 %) and -37.5 % in the lockbox. The others trailed BTC; P2 and P6 fell much less (-27 % / -28 % vs -76.6 %), which is the typical benefit of trend following, not extra profit.
* Lockbox (2017-08-17..2019-12-31, opened once): P3 +12.6 %, P6 +18.3 %, P2 -1.2 %, P1 / P5 -7.4 %, P4 -37.5 %. It did not rescue anyone because three other criteria had already failed.
* With 2x costs totals stayed positive, which is not evidence of an edge.
* Plain conclusion: **no edge at retail costs found in these simple rules.** Nothing changes in MAIN or any official verdict. Fewer than 30 trades warning: P3 is a continuous rule (1 trip), so its per-trip criterion is not applicable.
* Honest caveats: external research numbers in the brief are UNVERIFIED (I did not re-read the papers); BTC dominance / funding filters were not built (no clean free history).

## 4. Security PASS / FAIL
| check | result | evidence |
|---|---|---|
| Auth on new endpoints | PASS | `/api/chartlab/*` all call `owner_only`; test: guests get 403 on all four (tests/test_chartlab.py); `/internal/nx/scan-trigger` needs the cron secret header (>= 32 chars), neutral 404 otherwise (live anonymous call = 404) |
| Owner-only writes | PASS | the only writes are the Chart Lab scan/log (owner-only) and the shadow table; MAIN / LAB / tracker tables untouched (hashes identical after every deploy) |
| Rate limits on new endpoints | PARTIAL | owner-only + 5-minute slot idempotency (trigger) + cached scanner; no new per-IP limiter added |
| No secrets in responses / logs | PASS (code + sampled logs) | Render error logs 0 lines in every window; secret-pattern scan of diffs before each push |
| No secrets in APK / web bundles | PASS | scan of 5 APKs and the web bundle: 0 hits |
| RLS on every table | PASS | 97 of 97 tables RLS ON (live query) |
| Anon read test (live) | PASS | anon key against a table: denied 42501 |
| Dependency scan | PASS | pip-audit: 0 known vulnerabilities |
| Git-history secret scan | PASS | 2 pattern hits = a test placeholder string in `tests/test_overnight_quality.py`, not a real secret |
| No security changes to Windows | PASS | none made |

## 5. Deploy checks (every server push)
| deploy | live | /health | error logs (10+ min) | MAIN hash | tracker hash |
|---|---|---|---|---|---|
| N5 b842d39 | 14:13 UTC | 200 | 0 | 8a63edc1... same | 5d87d9da... same |
| N6 4ed0fd5 | 14:57 UTC | 200 | 0 (14:57-15:09) | same | same |
| docs 704e7f6 | 15:12 UTC | 200 | 0 (15:12-15:24) | same | same |
| results 401fe6e (22 Nov) | 05:05 UTC | 200 at 05:16 | 0 (05:03-05:16) | 8a63edc1... same | 5d87d9da... same |

## 6. Release files and book
Release 1.2.0 (`D:\sindhu_releases\1.2.0`): APK 58,891,780 B, SHA-256 `c71552170663eb72120da93be13a964319925fa4ad91248fb3630e4bd406077e`; AAB 57,861,674 B, SHA-256 `e8cf348316d1f3601d91493d8b972500125e518c02955a4da14139714833069e`. Signing certificate SHA-256 `92:2C:42:81:...:F3:40:DD` = recorded upload key (read from the file; signature check by apksigner ran on CI, NOT VERIFIED here). Over the 49 MB Telegram limit, so Telegram gets name, size, SHA-256, path only.
Book (`docs/book/SINDHU_Book_v1.pdf`, also `D:\sindhu\book\`): **301 pages**, 22,120,539 B, SHA-256 `fe579cf258b25e9a49128ee8d3ec6275e1e9cefe4fbfaa6bf4226d7ade0fad59`; PDF opens (pypdf), 264 bookmarks, 29 TOC links all with a target, secret/e-mail pattern hits 0 (the QA json lists the APK/AAB SHA-256 checksums as "long hex" matches: they are public checksums, not secrets), cover text English only, 188 images, 0 broken. Dark appendix diagrams are part of the build; a page-by-page dark/light visual review was NOT done. Under 49 MB: goes to Telegram as a file once credentials exist (queued in the outbox).

## 7. Folder map before / after
Before: loose folders directly on D: (50 folders, 75.5 GB walked, `docs/FOLDER_INVENTORY.csv`). After: same folders in place + hub `D:\SINDHU_HUB` (1_Code, 2_Releases, 3_Keys, 4_Data, 5_Backups, 6_Book, 7_Reports, 8_Tools, 9_Archive, _outbox) with 40 junctions; 2 old test-run folders moved into 9_Archive. Free space 29.1 GB -> 28.8 GB. Incidents: three folders were deleted from D: by something other than me and I copied them back (NX-6); I also stopped one Python process that may have been another session's (NX-7).

## 8. Time
The plan did not fix per-phase hour estimates, so I cannot honestly compare. Wall clock: N1-N6 about 17:30-20:15 PKT; N4.5 needed a restart (first run vanished) and the random-timing stage was parallelised (same seed, same maths, test added) to finish in hours, not about 8 h.

## 9. Owner checklist (most important first)
1. Copy `D:\sindhu_keys` to a USB stick (lose the keystore = no more app updates).
2. Choose the cover: put `SINDHU_BOOK_COVER_FINAL.png` in `D:\SINDHU_HUB\6_Book\cover\` and tell me to rebuild.
3. Install the 1.2.0 app on the phone; if it fails, send the exact error text (NX-3).
4. Telegram credentials file (NX-1) so the outbox can be flushed.
5. Create the Cloudflare (cron) and Healthchecks accounts (NX-4); then the scan-trigger flag can go ON.
6. Pick the research deadline date (suggested 2027-08-15).
7. Decide the Render plan (free sleeps; always-on is about 7 USD per month, UNVERIFIED price).
8. Database URL for the nightly backup + restore drill (NX-5).
9. Check the deleted-folders note (NX-6) and the process note (NX-7).
10. Later: Firebase, Play Store.

## 10. NOT VERIFIED (all)
Live Telegram delivery; live backup and restore drill; a real outage's safe-stop behaviour; app screenshots; apksigner on this PC; phone cold-start screens; Chart Lab on a real phone; Flutter CI status for this phase (no gh / token, private repo); `chartlab_shadow` table in production (created on first use); every external number in the research brief.
