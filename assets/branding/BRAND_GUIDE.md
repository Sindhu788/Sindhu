# SINDHU brand guide

The active logo is named in `assets/branding/ACTIVE` (one line, a candidate id). To change it:

```powershell
python scripts/brand/build_brand.py --use B_delta     # or A_river_S, C_negative_S; rewrites ACTIVE and rebuilds the whole pack
```

## Colours
| role | name | hex | use |
|---|---|---|---|
| primary | Deep navy | `#0B1F3A` | backgrounds, the mark on light surfaces, text |
| accent | Warm gold | `#D9A441` | the mark on navy, one highlight per screen |
| neutral | Paper | `#F5F1E8` | light backgrounds |

Contrast (WCAG): gold on navy about 7.3:1 (passes AA and AAA for graphics and large text); navy on paper about 14:1; gold on paper about 2:1 (too low: never put gold on paper, use navy). One colour only: the mark is never a gradient and never two colours.
Monochrome: black or white (`svg/mark_mono_black.svg`, `svg/mark_mono_white.svg`).

## Clear space and minimum size
- Clear space on every side: half the mark height.
- Minimum size: 16 px (favicon, uses the solid variant), 24 dp notification (solid, white on transparent), 48 px for the version with the river split.

## Fonts (open licences only)
UI and headings: **Inter** (SIL Open Font License). Long text, book: **Source Serif 4** (SIL OFL). No font is embedded in a logo file; the marks contain no text. If a wordmark is needed, set "SINDHU" in Inter SemiBold, letter-spacing 0.12 em, navy or gold.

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
