# 20. Branding: SINDHU ka logo aur cover (Master Run P4 + P11)

Is chapter mein: logo kaise chuna gaya, kyun, aur kahan lagaya gaya. Har claim ke saath saboot ki file. **Trademark search nahi hui (UNVERIFIED).**

## 20.1 Safar: tasveer se nishaan tak

| kab | kya hua | saboot |
|---|---|---|
| 24 Nov 2026 | 3 logo candidates haath se SVG mein bane (A "river S", B, C) | `assets/branding/alternatives/` |
| 24 Nov 2026 | har candidate ko 8 kasauti par number mile (naap + faisla) | `assets/branding/SCORING.md` |
| 24 Nov 2026 | jeetne wala: **A river S**, 34/40 (B aur C 33) | `assets/branding/scoring.json` |
| 24 Nov 2026 | login page par naya nishaan, "trading" shabd aur candles hata diye gaye | `sindhu_web/static/login.html` |
| 24 Nov 2026 | book ka naya cover (gold, 3 composition, naapi hui checklist) | `docs/book/cover/COVER_CHOICE.md` |

## 20.2 Features A to Z

- **Palette:** navy `#0B1F3A`, gold `#D9A441`, paper `#F5F1E8`. Gold navy par 7.3:1 contrast; gold kagaz par 2.0:1 (isliye mana).
- **Do roop:** bade size par S ke beech patli "nadi" ki cheer; 40 px se chhote par seedha solid S (taake detail ghum na jaye).
- **Pack (81 files):** SVG, PNG, Android adaptive icon (5 densities), notification icon, web favicon aur PWA icons, Telegram avatar, video watermark.
- **Misuse sheet:** kya mat karna (kheench kar bigaadna, gold ko safed par rakhna, rang badalna).
- **Cover:** front 2000x3000, back, spine, poora wrap 300 dpi, 3 mm bleed.

## 20.3 Ek asli example

Login page ka nishaan 34 px par chhota hota hai; wahan detail wala roop dhundhla ho jata hai. Test ne ye pakda: `detail_lost` naap ne 24 aur 16 px par cheer ka gap band hota dikhaya. Isi liye rule bana: detail sirf 40 px aur usse bade par.

## 20.4 Paanch baatein

1. Logo ko score se chuna, pasand se nahi.
2. Gold sirf navy par; kagaz par navy.
3. Chhote size ke liye alag (solid) roop.
4. Cover par koi trading ya Hinglish shabd nahi (script check karti hai).
5. Trademark search abhi baaki (owner ka kaam).

## Common mistakes / FAQ

- **"Logo app mein kab aayega?"** Android app P5 mein (tools install hone ke baad); web favicon P15 integration mein.
- **"Cover ka naam kyun badla?"** Company naam ek constant hai (`COMPANY` in `scripts/book_cover.py`); jab chaho badal do.
- **"Spine ki motai pakki hai?"** Nahi: kagaz ka andaza 0.0025 inch/page; press ka asli number alag ho sakta hai.
