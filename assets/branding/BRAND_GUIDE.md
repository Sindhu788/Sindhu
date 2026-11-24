> V6 (25 Nov 2026): the S monogram was retired. The mark contains no letter and says nothing about trading, crypto or markets. The earlier pack is archived in `alternatives/v5_*`.

# SINDHU brand guide

The active logo is named in `assets/branding/ACTIVE` (one line, a candidate id). To change it:

```powershell
python scripts/brand/build_brand.py --use D_dolphin     # or E_riverbend, F_ajrak; rewrites ACTIVE and rebuilds the whole pack
```

## Colours
| role | name | hex | use |
|---|---|---|---|
| primary | Deep indigo | `#1E2A5A` | backgrounds, the mark on light surfaces, text |
| mark | Cream | `#F3E9D2` | the mark on indigo (file names still say `gold` for compatibility) |
| accent | Terracotta | `#C8553D` | one highlight per screen, links, small marks (never body text on indigo) |
| book only | Gold | `#D9A441` | book cover (P11), not the app |
| neutral | Warm white | `#FBF7EE` | light backgrounds |

Contrast (WCAG): cream on indigo about 11:1 (AA and AAA); indigo on warm white about 13:1; cream on warm white about 1.1:1 (never: use indigo). One colour only: the mark is never a gradient and never two colours.
Monochrome: black or white (`svg/mark_mono_black.svg`, `svg/mark_mono_white.svg`).

## Clear space and minimum size
- Clear space on every side: half the mark height.
- Minimum size: 16 px (favicon, uses the solid variant), 24 dp notification (solid, white on transparent), 48 px for the version with the eye and wave detail.

## Fonts (open licences only)
UI and headings: **Inter** (SIL Open Font License). Long text, book: **Source Serif 4** (SIL OFL). No font is embedded in a logo file; the marks contain no text. If a wordmark is needed, set "SINDHU" in Inter SemiBold, letter-spacing 0.12 em, indigo or cream.

## Where each file goes
| file | destination |
|---|---|
| `svg/logo_master.svg` | master, rounded-square lockup (print, docs) |
| `svg/icon_full_bleed.svg`, `png/icon_{1024,512,192,96,48}.png` | square icon |
| `svg/mark_*.svg` | mark only (gold, navy, black, white) |
| `android/res/mipmap-*/ic_launcher_{foreground,background,monochrome}.png`, `mipmap-anydpi-v26/*.xml`, `values/ic_launcher_background.xml` | Android adaptive icon (108 dp layers, mark inside the 66 dp safe circle; monochrome layer for Android 13 themed icons) |
| `android/res/mipmap-*/ic_launcher{,_round}.png` | legacy launcher icons (48 dp) |
| `android/res/drawable-*/ic_stat_sindhu.png` | notification icon: white on transparent, 24 dp |
| `android/play_store_icon_512.png` | Play Store listing icon (512 x 512) |
| `android/splash_logo_960.png`, `splash_background.txt` | splash logo and background colour |
| `web/favicon.svg`, `favicon.ico`, `favicon-{16,32,48}.png`, `apple-touch-icon.png`, `icon-{192,512}.png`, `icon-maskable-512.png`, `site.webmanifest`, `head_snippet.html` | website and PWA |
| `social/telegram_bot_avatar_640.png` | upload by hand in BotFather (`/setuserpic`) |
| `social/social_avatar_{400,1080}.png` | social profiles (circle-safe) |
| `social/video_watermark_white_512.png` | corner watermark for videos (white, 60 % opacity) |

## Do not
See `misuse_examples.png`: no stretching, rotating, off-brand colours, glow or shadow, low-contrast backgrounds, busy patterns, crowding, gradients. No robots, brains, circuits, neon, sparkles, coins, bulls, bears, candlesticks or Bitcoin symbols anywhere in the brand.

## Status
The new logo has NOT yet been applied to the Android app, the web app or the book: P5 (Android + favicon), P11 (book cover) and P13 (video watermark) use this pack. Reverse-image and trademark search: not done (UNVERIFIED), do it before any commercial use.
