# P11 summary: book update + cover (partial)

Status: **PARTIAL**. Branch `codex/master-run-P11` (from P4).

- Cover: 3 variants, v1 chosen (6/6 measured checks), rebuilt with the real page count **283 pages** (spine 18.0 mm, 6x9 in, 3 mm bleed). Checked by script measurements only; **not** checked against a real printer template (UNVERIFIED).
- New chapters 20 (branding), 21 (demo site), 22 (home explainer), 23 (P9 research results: 0 of 14 pass), 24 (video system). Chapters 20-24 were missing from the build order; fixed in `scripts/book_build.py`.
- PDF rebuilt: 283 pages, 34/34 TOC links, 183 images, 0 broken images. PDF is git-ignored; copy at `D:\sindhu\book\SINDHU_Book_v1.pdf` and `docs/book/SINDHU_Book_v1.pdf` (21.8 MB).
- Build's secret scan listed 4 "hits": all are the APK and AAB SHA-256 checksums in `GGM_PLACEHOLDERS.md` / Appendix F, not secrets (checked).
- Weekly updater `scripts/book_weekly_update.py` + tests from the earlier P11 commit.
- Not done: no print proof; no human proofreading; chapter 23 uses P9 numbers as of 24 Nov (the cross-check section of P9 may still change); weekly update not scheduled (owner decides).
