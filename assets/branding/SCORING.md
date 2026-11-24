# Logo scoring (0-5 per criterion, higher is better)

Measured by script: legibility at 48/24/16 px (share of the mark lost or filled in at that pixel size), one-colour ink coverage, contrast on 9 backgrounds,
path complexity. Judgement by the designer (stored with a reason in `scoring.json`): distinct from crypto logos, looks like a known brand, needs a second drawing.
No reverse-image search or trademark search was run (UNVERIFIED): the 'lookalike' scores are reasoning from the shape description only.

| criterion | D_dolphin | E_riverbend | F_ajrak |
|---|---|---|---|
| legible_48px | 4 | 5 | 5 |
| legible_24px | 3 | 5 | 2 |
| legible_16px | 2 | 4 | 2 |
| one_colour | 5 | 5 | 3 |
| light_dark_coloured_bg | 5 | 5 | 5 |
| distinct_from_crypto | 5 | 4 | 5 |
| simple_to_redraw | 1 | 4 | 2 |
| no_brand_lookalike | 4 | 2 | 3 |
| reveals_nothing | 5 | 5 | 5 |
| **total (of 45)** | **34** | **39** | **32** |

Ranking: E_riverbend > D_dolphin > F_ajrak. Winner by total score (ties: 16 px legibility, then lookalike score): **E_riverbend**.
Active logo (`assets/branding/ACTIVE`): **E_riverbend**.

## Measured detail

- **D_dolphin**: 48px lost 2.4% (full-detail drawing: 2.4%), 24px lost 9.5% (full-detail drawing: 27.1%), 16px lost 16.8% (full-detail drawing: 35.5%); one-colour ink coverage 13.8%; 9/9 backgrounds >= 3:1; 19 path commands + 5 shapes.
- **E_riverbend**: 48px lost 0.5% (full-detail drawing: 0.5%), 24px lost 1.4% (full-detail drawing: 1.4%), 16px lost 4.1% (full-detail drawing: 4.1%); one-colour ink coverage 15.5%; 9/9 backgrounds >= 3:1; 8 path commands + 4 shapes.
- **F_ajrak**: 48px lost 1.0% (full-detail drawing: 1.0%), 24px lost 10.8% (full-detail drawing: 13.3%), 16px lost 14.2% (full-detail drawing: 20.5%); one-colour ink coverage 49.3%; 9/9 backgrounds >= 3:1; 5 path commands + 9 shapes.

## Judgement notes

- **D_dolphin / distinct_from_crypto** (5): A river dolphin over one wave: an animal and water. No coin, chart, arrow, shield or letter.
- **D_dolphin / no_brand_lookalike** (4): Dolphin silhouettes exist in many logos (swim clubs, a few banks use leaping dolphins). This one has a very long thin beak, a hump back and a notched fluke over a single wave, unlike the common leaping pair. No reverse-image search run: UNVERIFIED.
- **D_dolphin / reveals_nothing** (5): Nothing about trading, crypto, finance or markets: a river animal.
- **D_dolphin / needs_second_drawing** (-1): Below 40 px the eye and the wave are dropped (detail=False): the solid dolphin silhouette is the small-size drawing.
- **E_riverbend / distinct_from_crypto** (4): Three joining strokes could be misread as a network or flow diagram; there is no coin, arrow or chart, and the bend stops it reading as a trident.
- **E_riverbend / no_brand_lookalike** (2): Honest visual review: it reads as a coral or a twig, a very common nature/wellness-brand shape, and as a generic confluence icon; it does not read as a river on its own. UNVERIFIED by search.
- **E_riverbend / reveals_nothing** (5): Only flowing lines; no price, chart or finance cue.
- **F_ajrak / distinct_from_crypto** (5): A block-print tile motif from Sindh textile; no finance cue.
- **F_ajrak / no_brand_lookalike** (3): Diamond-in-rounded-square tiles are used by several apps and a hotel chain; the disc rhythm differs, but it is generic. UNVERIFIED by search.
- **F_ajrak / reveals_nothing** (5): A textile pattern; nothing about markets.
- **F_ajrak / needs_second_drawing** (-1): The four corner discs close up at 16 px; detail=False drops them.
