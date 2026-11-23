# NX plan (next master prompt, started 21 Nov 2026)

PAPER ONLY. Branch: codex/trading-intelligence (never main). MAIN wallet and S-A-vt tracker read-only.
Work in `D:\sindhu_m2`; deploy through `D:\sindhu_h1`. Status lives in `docs/NX_STATE.md`.

| ID | item | acceptance | depends |
|---|---|---|---|
| N1 | send book to Telegram | Telegram ok (message id) or outbox ready + owner steps | - |
| N2.1-N2.8 | organise D: (no deletes) | inventory CSV, hub folder + junctions, SAFE-ARCHIVE moves + manifest + UNDO dry-run, WORKTREES.md, FOLDER_MAP.md, verification | N1 |
| N3.1 | docs/book push + deploy check | pushed, /health 200, 10 min clean logs, hashes identical | - |
| N3.2 | APK diagnosis v1.1.0 + v1.2.0 | package, versions, SDK, ABIs, signing schemes, cert vs recorded, alignment, ranked causes | - |
| N3.3 | fix + release v1.2.1 if cause is ours | signed APK/AAB, SHA-256, verify | N3.2 |
| N3.4 | /app_version stays 1.1.0 until owner confirms | revert 1.2.0 -> 1.1.0, BLOCKED-WAITING | - |
| N3.5 | release screenshots (web 1280/360) | files in D:\sindhu_releases\1.2.0\screenshots | - |
| N3.6 | book PDF recheck | pages, TOC links, secret scan | - |
| N4.1-N4.7 | daily/weekly research prep | data fixed, PROTOCOL_V2, pre-registration BEFORE runs, registered runs, track-record table, deadline BLOCKED | N3 |
| N5.1-N5.5 | reliability | catch-up tests, scan trigger endpoint, backup script, safe-stop tests, heartbeat | N3 |
| N6.1-N6.6 | Chart Lab (web, shadow) | page, overlays, checklist, scanner, shadow log table (RLS), tests | N5 |
| N7.1-N7.5 | docs + book | research docs, book chapters, QA | N4-N6 |
| N8 | QA, security, final report | suite green, PASS/FAIL table, NX_REPORT.md, Telegram | all |

Rules recap: retry max 3 different fixes then FAILED; never weaken tests; scan every diff for secrets before push;
after each server push check deploy, /health, 10 min logs, MAIN/tracker hashes; metrics after fees unless labelled.
