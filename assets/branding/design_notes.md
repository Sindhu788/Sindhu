# Design notes: how each logo is constructed (V6)

All three are drawn in code (`scripts/brand/logo_defs.py`) on a 1024 x 1024 grid. No raster image generation, no stock imagery, no text or letter in any mark.
Palette: indigo `#1E2A5A`, cream `#F3E9D2`, terracotta accent `#C8553D` (see BRAND_GUIDE.md). The old S monogram family (A_river_S, B_delta, C_negative_S) is retired
and kept in `alternatives/` for reference only.

## D. dolphin (Bhulan, the Indus river dolphin) - ACTIVE (owner choice, 25 Nov 2026)
- One closed body outline of 11 cubic segments: very long thin beak, small round forehead, low hump with a pointed dorsal fin, tapering tail stock, notched fluke.
  Beak tip at (112, 640), fluke tip at (972, 468); the shape is slightly arched, not symmetrical.
- Eye: a round cut-out (r 16) at (392, 592) through an SVG mask, so it works on any background.
- The hand-made touch: one wave stroke (width 40, round caps) under the body. It starts left of the beak and stops before the tail, so it is not centred and not a regular sine.
- Optical size: at 40 px and below the eye and the wave are dropped (`detail=False`): a solid silhouette.
- Honest review: the most characterful of the three, but the thin beak costs legibility at 16 px (score 2) and the outline needs 11 curves (hard to redraw by hand).

## E. river bend (highest score, not chosen)
- Four round-capped strokes of width 100. Three tributaries meet at (540, 560) (two) and (563, 651) (one, lower down), and one channel bends out to the lower right.
  Tributaries start at different heights (150, 210, 330) so the mark is asymmetric and does not read as a trident.
- Honest review: it scores best because it is simple and survives 16 px, but on sight it reads as a coral or a twig more than as a river. The owner may prefer D.

## F. ajrak tile
- Rounded square 800 wide at (112, 112), corner radius 190. Cut-outs (SVG mask): a diamond ring (stroke 44) with vertices at 262 / 762, a centre disc r 68, four corner discs r 34 at 330 / 694.
- Block-print rhythm of a Sindh textile. Corner discs are dropped at small sizes.
- Honest review: pleasant and neutral, but generic as a tile; at 16 px the ring and disc merge.

## Neutral check
No candidate contains a letter, candlestick, chart, arrow, coin, bull/bear, dollar or Bitcoin shape, robot, brain, circuit, glow or gradient. A test (`test_v6_marks_contain_no_letters_and_reveal_nothing`) rejects `<text>`, fonts and
any candidate whose "reveals nothing" score is below 5.

## Colour and contrast (WCAG 2.x)
Computed by `logo_defs.contrast`; `tests/test_brand_assets.py` re-checks them.

## Why the winner won
See `SCORING.md`: E 39, D 34, F 32. The owner chose D over the score winner E. Switch with `python scripts/brand/build_brand.py --use <id>`.
