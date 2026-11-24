# Logo scoring (0-5 per criterion, higher is better)

Measured by script: legibility at 48/24/16 px (share of the mark lost or filled in at that pixel size), one-colour ink coverage, contrast on 9 backgrounds,
path complexity. Judgement by the designer (stored with a reason in `scoring.json`): distinct from crypto logos, looks like a known brand, needs a second drawing.
No reverse-image search or trademark search was run (UNVERIFIED): the 'lookalike' scores are reasoning from the shape description only.

| criterion | A_river_S | B_delta | C_negative_S |
|---|---|---|---|
| legible_48px | 5 | 5 | 5 |
| legible_24px | 5 | 5 | 5 |
| legible_16px | 3 | 4 | 4 |
| one_colour | 5 | 5 | 3 |
| light_dark_coloured_bg | 5 | 5 | 5 |
| distinct_from_crypto | 4 | 3 | 3 |
| simple_to_redraw | 3 | 4 | 5 |
| no_brand_lookalike | 4 | 2 | 3 |
| **total (of 40)** | **34** | **33** | **33** |

Ranking: A_river_S > C_negative_S > B_delta. Winner by total score (ties: 16 px legibility, then lookalike score): **A_river_S**.
Active logo (`assets/branding/ACTIVE`): **A_river_S**.

## Measured detail

- **A_river_S**: 48px lost 0.7% (full-detail drawing: 0.7%), 24px lost 1.4% (full-detail drawing: 34.3%), 16px lost 5.7% (full-detail drawing: 100.2%); one-colour ink coverage 15.4%; 9/9 backgrounds >= 3:1; 6 path commands + 4 shapes.
- **B_delta**: 48px lost 0.6% (full-detail drawing: 0.6%), 24px lost 1.5% (full-detail drawing: 1.5%), 16px lost 4.8% (full-detail drawing: 4.8%); one-colour ink coverage 14.7%; 9/9 backgrounds >= 3:1; 6 path commands + 3 shapes.
- **C_negative_S**: 48px lost 0.0% (full-detail drawing: 0.0%), 24px lost 0.8% (full-detail drawing: 0.8%), 16px lost 2.5% (full-detail drawing: 2.5%); one-colour ink coverage 45.2%; 9/9 backgrounds >= 3:1; 3 path commands + 4 shapes.

## Judgement notes

- **A_river_S / distinct_from_crypto** (4): An S monogram with a river split; no coin, diamond, hex, bar-stack or letter-in-circle that crypto marks use. Nearest cousin: inline/double-line S lettering (generic typography), not a known crypto mark.
- **A_river_S / no_brand_lookalike** (4): Shape description: single S, two half-turns, split along the middle. No famous brand uses exactly this; some fintech S marks are S-in-circle. Close-ish: none found by description (no reverse-image search run: UNVERIFIED).
- **A_river_S / needs_second_drawing** (-1): Needs a solid-S small-size variant below 40 px (the split is under 1 px at 24 and 16 px).
- **B_delta / distinct_from_crypto** (3): Three strokes meeting in one stem reads as a trident / the Greek letter psi. No crypto coin looks like this, but the shape is generic.
- **B_delta / no_brand_lookalike** (2): Trident / psi shapes are used by many brands (tridents of sea, sport and car marks, psi symbols). FLAG: close to known trident-style marks; needs a real trademark search before any use.
- **C_negative_S / distinct_from_crypto** (3): Rounded square app-tile with a letter is the most common app-icon pattern; crypto wallets use it too, though none with this S.
- **C_negative_S / no_brand_lookalike** (3): Rounded square + S cut-out is generic; several apps use a plain S tile (UNVERIFIED which). Looks like a template rather than something ours.
