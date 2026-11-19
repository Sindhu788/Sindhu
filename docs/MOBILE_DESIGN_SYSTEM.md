# SINDHU app design system

**Name:** SINDHU. **Publisher text:** SINDHU Intelligent Systems.
**Icon:** original artwork, a glowing constellation shaped like an "S" (the "mind" mark from the book cover concept). No coins, candles or charts. Source script: `mobile/tool/make_brand.py` (Pillow). Files in `mobile/assets/brand/`:
`icon_full.png` (legacy/store 1024), `icon_foreground.png` + `icon_background.png` (Android adaptive icon, artwork inside the inner 66% safe zone), `icon_monochrome.png` (Android 13 themed icon), `splash.png` (transparent mark), `feature_graphic.png` (Play 1024x500).

## Colour tokens (dark first)
| token | dark | light |
|---|---|---|
| background | #120A24 (near-black violet) | #FAF7FF |
| surface | #1B1233 | #FFFFFF |
| surfaceHigh | #261A47 | #F0E9FF |
| primary (violet) | #8B5CF6 | #6D3FE0 |
| accent (soft pink) | #F48FBE | #D6568F |
| text | #E9E4F5 | #1B1233 |
| textMuted | #A79CC4 | #5E5480 |
| good / warn / bad | #4ADE80 / #FBBF24 / #F87171 | #16A34A / #D97706 / #DC2626 |
Contrast: text on background and surface is above 7:1 in both themes; muted text above 4.5:1.

## Type and layout
Font **Inter** (SIL Open Font License), bundled in `mobile/assets/fonts/` (no network fetch). Sizes 12/14/16/20/28; line height 1.4. Spacing scale 4/8/12/16/24. Corner radius 14. Minimum tap target 48 dp. Cards on surface colour, no heavy shadows.

## Language
English and Hinglish with an in-app toggle (Settings, remembered on the phone). Every string lives in `mobile/lib/l10n/strings.dart` (`en` and `hi` maps); no hard-coded text in widgets. Numbers use paper-only wording ("nakli paise / paper").

## Rules
Paper-only banner text on money screens. No trading imagery. Dark theme default, follows the system when the owner picks "Auto".
