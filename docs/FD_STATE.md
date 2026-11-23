# FD state (resume file)

**NEXT STEP:** WAIT for the owner to type "continue" (Phase 0.1: other Claude sessions are open). Then Phase 2 (restore hub files from Recycle Bin by COPY, build the new hub layout, moves), then Phase 3, Phase 4. Phase 1 (read-only) is DONE.

## Items
| ID | status | evidence |
|---|---|---|
| P0.1 guard | DONE (hold active) | Process list (names/times only): exactly one Claude Code CLI process (this session, started 11:48 PKT); Codex app node processes (OpenAI, 08:48 and 10:01) with no sindhu in their command lines; no sindhu python/node running. But two OTHER Claude sessions of this project are open and written to in the last minutes: `93a89578` (video skill / "hermes" chat, not SINDHU files) and `9e87ac05` (Web QA session, last written 12:54). Rule says: read-only until the owner types "continue" |
| P0.2 baseline | DONE | `docs/fd/raw/baseline_before.txt` (21 worktrees: dirty counts sindhu 10, g1 15, m1 2, m2 1, merge 66, runtime/old 1, rest 0), `docs/fd/raw/baseline_inventory_before.csv` (47 folders, 73.7 GB, sindhu_keys not walked); D: free 28.1 GB. MAIN/tracker hashes 8a63edc1.../5d87d9da... (last verified 22 Nov 05:16 UTC) |
| FINDING | NEW | `D:\SINDHU_HUB` no longer exists: Recycle Bin shows it deleted 22 Nov 11:40:33 PKT (69 MB). All 40 junction targets still exist (checked). Hub files (README, outbox, logs, book copy, 2 archived test folders) sit in the Recycle Bin `$RYEU2MA`; to be COPIED back in Phase 2 (not purged) |
| 1A | DONE | `docs/DELETED_FOLDERS_REPORT.md`: 4 folders; went through the Recycle Bin; no Claude/Codex command found at those times; actor UNKNOWN; hypothesis (Explorer + junctions) LIKELY, untested |
| 1B | DONE | `docs/DAILY_DATA_ROOT_CAUSE.md`: not broken, sealed by design (CHECK + CUTOFF_DAY + sync skip); `research_candles_daily_fwd` is current to 2026-11-21, 238 rows, gap 0 |
| 2 | NOT STARTED (hold) | |
| 3 | NOT STARTED (hold) | |
| 4 | NOT STARTED | |

Scripts added (read-only): `scripts/fd/scan_transcripts.py`, `scripts/fd/window_calls.py`. Raw outputs in `docs/fd/raw/` (git-ignored).
