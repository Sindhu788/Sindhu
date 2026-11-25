# UX review (V6 P17 Part B): login page only, time-boxed

Scope: what could be checked honestly in this run. View layer only (CSS); no logic, data or safety code was touched.
Checked in the built-in browser at 360 px (login page served from `sindhu_web/static`, sign-in panel opened). The signed-in web pages and the Android app were NOT reviewed
(the app has no emulator rig: P16 is blocked; the signed-in pages were not re-audited here). Everything below is therefore PARTIAL.

| # | Finding | Severity | Before | After | Status |
|---|---|---|---|---|---|
| 1 | Touch targets under 48 px: username/password fields 46, "Show" 38, "Password bhool gaye?" 40, header "Sign in" 42, close button 42 | medium | 46 / 38 / 40 / 42 / 42 px | fields 48, Show 44 (sits inside a 48 px field), lost 48, open 48, close 48 | FIXED in `sindhu_web/static/css/login.css` (measured for fields, Show, lost; open and close are hidden while the panel is open, so their new values are set in CSS but not re-measured) |
| 2 | Horizontal scroll at 360 px | high if present | none | none | OK |
| 3 | Reduced motion respected | medium | `prefers-reduced-motion` rule present | same | OK (rule exists; not tested with the setting on) |
| 4 | New dolphin mark readable at 34 px header and 60 px panel | low | S mark | dolphin, detail dropped at the small size | OK (looked at) |
| 5 | Contrast (WCAG AA) of body and button text on the dark login background | medium | not measured | not measured | UNVERIFIED (computed colours were read, ratios were not calculated) |
| 6 | 8-pt spacing grid, one type scale, colour tokens from the new brand | low | login uses its own cyan/ice theme, not the indigo/cream palette | unchanged | OPEN: the login page theme is the old cyan; moving it to the brand tokens is a design decision (owner), listed in OWNER_TODO |
| 7 | Hinglish text fit (the "lost password" note) | low | wraps inside the panel | same | OK at 360 px |
| 8 | Loading / empty / error / offline states, first-run flow, navigation clarity of the signed-in pages | - | - | - | NOT REVIEWED |

Tests before/after: login and brand tests (189) passed before the CSS change; re-run after: see FINAL_REPORT.
