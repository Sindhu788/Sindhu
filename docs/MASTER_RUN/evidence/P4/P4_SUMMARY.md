# P4 Brand: professional logo system

Branch `codex/master-run-P4` (from `codex/master-run-P3`). Code: `scripts/brand/logo_defs.py` (geometry), `scripts/brand/build_brand.py` (scoring + pack). Pack: `assets/branding/`.

- 3 hand-built vector candidates on a 1024 grid (A river S, B delta, C negative-space S). No raster generation, no text in marks, no banned clichés. Construction numbers: `assets/branding/design_notes.md`.
- Scoring (8 criteria x 0-5): A 34, B 33, C 33 of 40. Winner **A_river_S** by 1 point (narrow; ties are decided by 16 px legibility, then lookalike). Active file: `assets/branding/ACTIVE`; switch with `python scripts/brand/build_brand.py --use <id>`.
- Measured (script): share of the mark lost or filled in at 48/24/16 px, ink coverage, contrast on 9 backgrounds, path complexity. Judged (stored with reasons): crypto distinctness, brand lookalike, needs a second drawing.
- Pack: SVG master + mono SVGs, PNG 1024/512/192/96/48, Android adaptive layers (108 dp, mark inside 66 dp circle, monochrome layer), legacy and round launcher icons, notification icon (white on transparent), Play 512, splash, favicon set + ico, PWA (+maskable), apple-touch-icon, Telegram avatar 640, social avatars, video watermark, BRAND_GUIDE.md, misuse_examples.png, contact_sheet.png, SCORING.md/json.
- Tests: `tests/test_brand_assets.py` 36 passed (contrast, sizes, safe zone, white-on-transparent notification, no text/script in SVG, scoring consistency).

Honest limits (UNVERIFIED):
- No reverse-image or trademark search was run; the lookalike scores are reasoning from shape descriptions. B_delta is flagged close to trident/psi marks.
- A needs a solid small-size variant (< 40 px); scored accordingly (-1 on simplicity).
- Not viewed on a real phone launcher or in Android Studio's icon preview (no Android tooling installed).
- Logo is NOT applied yet to the Android app, web favicon, book or videos: that is P5, P11, P13. Existing icons (`demo_web/static/icon.svg`, `mobile/assets/brand/*`) were not touched.
- Telegram: contact sheet, chosen logo and scoring table queued in the outbox (no Ops bot token).
