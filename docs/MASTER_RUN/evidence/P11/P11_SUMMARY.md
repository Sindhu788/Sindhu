# P11 summary: book update + cover (partial)

Status: **PARTIAL**. Branch `codex/master-run-P11` (from P4).

- Cover: 3 variants, v1 chosen (6/6 measured checks), rebuilt with the real page count **349 pages** (spine 22.2 mm, 6x9 in, 3 mm bleed). Checked by script measurements only; **not** checked against a real printer template (UNVERIFIED).
- New chapters 20 (branding), 21 (demo site), 22 (home explainer), 23 (P9 research results: 0 of 14 pass), 24 (video system). Chapters 20-24 were missing from the build order; fixed in `scripts/book_build.py`.
- PDF rebuilt: 349 pages, 34/34 TOC links, 189 images, 0 broken images. PDF is git-ignored; copy at `D:\sindhu\book\SINDHU_Book_v1.pdf` and `docs/book/SINDHU_Book_v1.pdf` (21.8 MB).
- Build's secret scan listed 4 "hits": all are the APK and AAB SHA-256 checksums in `GGM_PLACEHOLDERS.md` / Appendix F, not secrets (checked).
- Weekly updater `scripts/book_weekly_update.py` + tests from the earlier P11 commit.
- Not done: no print proof; no human proofreading; chapter 23 uses P9 numbers as of 24 Nov (the cross-check section of P9 may still change); weekly update not scheduled (owner decides).

## Update (24 Nov, evening): chapter 16 rewritten
- `docs/book/16_prompts_ka_safar.md` ab poori prompt history hai: Daur A (Jul-9 Oct, git se), Daur B (Codex, 10 Oct-2 Nov), Daur C (Claude Code, 3-24 Nov): 367 owner prompts, har ek ka "Aapne" aur "Jawab" ka sar, plus purani 35 bade prompts ki detail kahani. Pehle P11 ke weekly updater ne chapter ka body hata diya tha (sirf weekly block bacha tha): ye regression theek ki.
- Source: Claude Code transcripts (`~/.claude/projects/D--sindhu`) aur Codex thread history (`~/.codex`, sirf user/agent messages padhe; auth/secret files nahi). Private cheezein (naam, phone, email) chapter mein nahi.
- Limits (UNVERIFIED): outputs summaries hain, shabdash nahi; 12 Jul-9 Oct ke prompts ka text mojood nahi; kuch entries lagataar chhote messages jodkar likhi hain; proofreading nahi hui.
- PDF 349 pages. Build ke secret scan mein 2 "hits" Appendix F ke public APK/AAB SHA-256 hain (secret nahi, pehle se).
