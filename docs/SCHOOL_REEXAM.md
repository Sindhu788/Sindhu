# School monthly re-exam (laptop)

The School exams were run once: design period 2025-11-01..2026-07-31, lockbox 2026-08-01..2026-11-04 (each frozen unit opened once; register in `docs/backtests/LOCKBOX_REGISTER.json`).
All 14 units FAILED. To keep testing without opening the lockbox again, `school/reexam.py` runs the SAME frozen units on candles that came AFTER 2026-11-04.

```
D:/sindhu_venv_bt/Scripts/python.exe -m school.reexam --min-days=30 --workers=2
```

* Needs at least 30 days of new candles in the local copy. Otherwise it prints `NOT ENOUGH NEW DATA` and exits with code 2 (checked: today the data ends 2026-11-04, so it refuses).
* Exit 3 = the concept config no longer matches the frozen hash: freeze a new unit first (a changed concept is a new unit).
* Output: `docs/school/reexam_<date>_<unit>.json` and `reexam_summary_<date>.json`. Same rules as the exams (>= 50 taken trades else INCONCLUSIVE, PF >= 1.2, expectancy > 0, above the 95th percentile of 400 random entries).
* A re-exam never grants a licence, never changes a status, never attaches a wallet. A FAIL only flags the unit `SHADOW` in the summary for the owner to look at.
* Runs at below-normal priority with 2 workers, hard cap 120 minutes (PARTIAL if exceeded).

Windows Task Scheduler (monthly, laptop on and plugged in; adjust paths):
```
schtasks /Create /SC MONTHLY /D 1 /ST 10:00 /TN "SINDHU School re-exam" /TR "D:\sindhu_venv_bt\Scripts\python.exe -m school.reexam --min-days=30" /F
```
Run it from the `D:\sindhu_s1` (or merged repo) folder: set "Start in" to the repo path. Nothing in this task touches the production database or Render.
