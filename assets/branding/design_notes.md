# Design notes: how each logo is constructed

All three are drawn in code (`scripts/brand/logo_defs.py`) on a 1024 x 1024 grid. No raster image generation, no stock or copied imagery, no text in any mark.
Palette: primary deep navy `#0B1F3A`, accent warm gold `#D9A441`, neutral paper `#F5F1E8`.

## A. river S (ACTIVE if `ACTIVE` says so)
- Centre line: two half-turns of radius **136** stacked on the grid centre. Upper circle centre (512, 376), lower circle centre (512, 648). The two arcs meet at (512, 512) with the same horizontal tangent, so the join is smooth.
- The upper arc starts at -12 degrees and the lower arc ends at 168 degrees (a 180-degree rotation of each other), so the mark is point-symmetric.
- Stroke: **148** units, round caps and round joins everywhere (one cap rule).
- The "two parallel river strokes": the same centre line, trimmed (-62 to 118 degrees), is cut out of the stroke with a **36**-unit round-capped gap. It leaves a solid head and tail and splits the middle into two parallel strokes (an Indus channel splitting around a bar). The gap is a real transparent cut-out (SVG mask), so it works on any background.
- Optical size: below 40 px the gap would be under one pixel, so small sizes (notification, 16/24/32 px favicon) use the solid S (`detail=False`). Same outline, no split.

## B. delta
- Three strokes, width **96**, round caps. Left and right strokes are cubic curves from (232, 240) and (792, 240) that meet the stem at (512, 812); the centre stroke is a straight line from (512, 330) to (512, 812).
- Reads as a river delta, but also as a trident or the Greek letter psi (see scoring, lookalike flag).

## C. negative-space S
- Rounded square **800** units wide at (112, 112), corner radius **212**.
- S centre line: same construction as A with radius **112**, stroke **116**, cut out of the tile with an SVG mask (the background shows through).

## Colour and contrast (WCAG 2.x)
Computed by `logo_defs.contrast`; tests in `tests/test_brand_assets.py` re-check them.

## Why the winner won
See `SCORING.md`. The margin between the winner and the runners-up is small (34 vs 33); the owner can switch the logo with one line (see BRAND_GUIDE.md).
