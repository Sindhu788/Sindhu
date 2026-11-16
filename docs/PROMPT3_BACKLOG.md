# Prompt 3 backlog (not done, ranked by value)

1. **Deploy** Prompt 3. Blocked: Prompt 1 and Prompt 2 are not deployed/verified on Render yet, and the full suite on this branch has to be green first.
2. **Design system on the other pages** (Part C order): Wallet and positions, Strategies/Results, Chart, remaining pages. Only the tokens (navy/electric blue, applies everywhere), Home and the Settings "Guest links" fix were done. Tables on those pages do not collapse to cards yet; they were not checked at 390 px.
3. **Login brain polish**: folds read as soft patches, not sharp gyri; no real bloom/depth-of-field pass (faked with point size); frame rate was not measured on a phone; success flash and no-WebGL frame were not looked at in a browser.
4. **One failing test to decide**: `tests/test_v2_login_and_assets.py::test_html_500_never_shows_a_traceback` (see final report). Not caused by Prompt 3 styling; needs a look at how Prompt 2's middleware handles a forced-valid session.
5. **Light theme**: the app opened in light theme on the dev server; the brain panel was built for dark and only spot-checked in light. Decide whether dark becomes the default.
6. **Page transitions and skeletons everywhere (E7)**: only the Home panel has skeletons; no shared page transition was added; charts were already lazy.
7. **Before/after screenshots** for Home and Settings from the script are blank in headless mode (see report); real-browser checks were done instead.
8. **4h history for ST-PB4H / ST-BR4H**: add 4h candles before 2025-11 to the dataset (owner/data task) so the two rules can be tested in a period when BTC was above its 200-day average.
9. **Shadow module live check**: `paper_trading/shadow_st4h.py` has unit tests only; watch the first Render day for `SHADOW_ST4H` journal rows and memory.
10. Navigation: 6 top-level items already (Aaj ka haal, Mission, Chart, Edge, System, Settings + Advanced); "Advanced" makes it 7 on desktop. Decide which to fold.
