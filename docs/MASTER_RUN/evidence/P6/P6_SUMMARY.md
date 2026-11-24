# P6 Home explainer + progress strip + scorecard re-test

Branch `codex/master-run-P6` (from P3). Nothing deployed, no database written.

1. "Why does MAIN_WALLET have 0 trades?" card: `paper_trading/home_explainer.py`, endpoint `GET /api/v6/ggm/why-idle` (owner only, read only), JS `S2.whyIdle` in `pages_home.js`. Last 3 days of MAIN_WALLET journal, 9 categories + OTHER, Hinglish + English, statement "MAIN_WALLET is intentionally idle until a strategy passes the checks." Counts sum to the events found; DB error -> NOT VERIFIED, no number.
2. Edge card: passing/total and forward day were already live (GGM R6); added "Aakhri scan" (engine last tick).
3. Progress strip: already live as GGM P1 (Aaj, Kal, 7 din, 15 din, 1 mahina). Added arrows for win %, PnL, RR vs the previous equal period, `books` label per row ("Shamil: ..."); MAIN / LAB / forward test stay separate; no combined balance (tested).
4. Scorecard re-test: `python -m research.ggm.scorecard` (data venv, existing reproducible script) re-run in 8 min 52 s on 24 Nov: 45 rows, 0 passing, 16 fee-killers. The numbers are identical to the stored 20 Nov scorecard: only the "generated" timestamp differs (so the two timestamp-only diffs were reverted); `docs/research/scorecard.csv` unchanged. Fees = max(engine cost, 0.10% + 0.05%) per side, i.e. before/after side by side in `docs/research/SCORECARD.md` and `scorecard.csv`; library = in-sample window 2025-11-01..2026-11-04, daily-allocation group has its own window; no re-optimisation, gates unchanged. Log: `scorecard_rerun.log`, time: `scorecard_time.txt`.
5. Tests: `tests/test_home_explainer.py` (19), plus `test_ggm.py`, `test_mobile_ggm.py`, `test_v2_login_and_assets.py` pass. UI checked at 1280 and 360 px with MOCK API answers (`ui_harness_mock.py`, `home_1280.png`, `home_360.png`): no JS errors, no horizontal overflow.

UNVERIFIED: real-data render on a dev server (needs login), live database numbers for the card, full suite not re-run, "before/after numbers" of the Home page beyond the screenshots. The task text said 0/44; the live scorecard says 0/45.
