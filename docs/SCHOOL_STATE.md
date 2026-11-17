# SCHOOL (Prompt 8) STATE (resume file)
Worktree D:\sindhu_s1, branch school/main (cut from grand/phase3 @86875f5). NEVER push to the Render branch until the grand run is merged and deployed first (same owner session: grand/phase3 is tested but not yet deployed).
Python: server/tests D:/sindhu_venv_stable/Scripts/python.exe. Research/exams D:/sindhu_venv_bt/Scripts/python.exe (BELOW_NORMAL, <= 3 workers).
Data (read-only): D:\sindhu_g1_run\dataroot. Run folder D:\sindhu_school_run (items, cache, logs). Local test server: D:\sindhu_g1_run\school_serve.py (isolated data dir, port 8431).

| Phase | Status | Notes |
|---|---|---|
| Worktree + state + preflight | DONE | docs/SCHOOL_PREFLIGHT.md |
| S1 concept engine | DONE | school/concepts.py + signals.py, 29 tests, docs/SCHOOL_CONCEPTS.md |
| S2 chart workbench | DONE (browser-tested locally, phone width ok; FPS NOT VERIFIED, cold API 3.6 s misses the 1.5 s goal) | docs/SCHOOL_PERF.md, docs/design/school/*.jpg |
| S3 exams | DONE: 14 units frozen, design + lockbox run once each: PASS 0 / FAIL 14 / INCONCLUSIVE 0 | docs/school/exam_*.json, summary_*.json |
| S4 teacher | DONE (API + page, marks only flag) | school_cards_v6.py, pages_school.js |
| S5 report cards + mistakes | DONE (design-period tags, suggestions only); monthly re-exam school/reexam.py + docs/SCHOOL_REEXAM.md | |
| S6 practice / job | DONE (API gates tested; nothing attached because no unit passed) | |
| S7 School home + explain | DONE (nav: Advanced > School) | |
| S8 tests + perf | DONE: 44 School tests + 50 UI/private-access tests pass; full suite re-run at S9 | |
| S9 integration + live verify | WAITING: deploy grand/phase3 first, then merge school/main, full suite, deploy, live check | |
| S10 local engine check | DONE: nothing running against production | |
