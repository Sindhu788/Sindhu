# Book cover: taglines, checklist, choice

Company name is the constant `COMPANY` in `scripts/book_cover.py` (now "SINDHU Intelligent Systems"). Gold variant of the owner's liked "idea 2": navy `#0B1F3A`, gold `#D9A441`, paper `#F5F1E8`, P4 logo mark, Inter (open licence). Text is fully English and never names the activity the project studies.

## Tagline options (3)
1. **Measure first. Believe later.** (chosen: short, honest, says what the project does, no jargon)
2. Evidence before belief.
3. Research with the receipts.

## Checklist (measured by the script, 1 point each, 6 max)
| check | rule |
|---|---|
| thumbnail legible | largest text cap height >= 9 px when the front is shown 200 px wide |
| contrast | gold on navy and paper on navy >= 4.5:1 (gold 7.3, paper ~14.7) |
| print-safe margins | every text glyph box >= 6 mm inside the trim edge (spine: 6 mm from top/bottom) |
| balanced weight | centroid of the gold pixels within 12 % (x) / 15 % (y) of the front centre |
| bleed | 3 mm bleed filled with navy (corner pixels checked) |
| language | English only, none of: trad, crypto, bitcoin, profit, signal, invest, income, wallet

## Scores
| variant | composition | score | gold centroid (x, y) | cap height at 200 px |
|---|---|---|---|---|
| v1 | monogram: centred mark, tracked title, hairline frame | 6/6 | [0.5, 0.373] | 19.0 px |
| v2 | typographic: huge thin title, vertical bar, small mark | 5/6 | [0.318, 0.49] | 26.0 px |
| v3 | horizon: oversized cropped mark, title top-left | 5/6 | [0.715, 0.723] | 19.0 px |

**Chosen: v1** (highest score). Spine 19.1 mm for 301 pages (recomputed from the real page count at build time: `python scripts/book_cover.py --pages N`), wrap 3897 x 2771 px at 300 dpi, trim 6 x 9 in, bleed 3 mm.

## Files
`front_chosen.png`, `front_v1/v2/v3_2000x3000.png`, `back_chosen.png`, `spine_chosen.png`, `cover_wrap_300dpi.png`, `cover_wrap_print.pdf`, `variants_sheet.png`, `cover_info.json`.

## Not verified
Paper thickness (0.0025 in/page) is an assumption: the printer's spec decides the real spine. No print proof was made. ISBN/barcode area is not reserved.
