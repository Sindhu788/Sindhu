# P13 summary: Videos (partial)

Status: **PARTIAL**. Branch `codex/master-run-P13` (from P4).

| Item | Status | Evidence |
|---|---|---|
| Part A merged video (Sia VO + HyperFrames) | normalised/verified earlier (SINDHU_PartA_v3_final.mp4) | see earlier run notes; not re-verified in this pass |
| Part B long video script | DONE (script only) | docs/video/SCRIPT_LONG.md (14 scenes) |
| Part B render | DONE v1: 157 s, 1920x1080 30 fps, -16.0 LUFS (ffprobe + ebur128), EN and Hinglish-caption versions; screens from demo UI, looked at: no tokens/URLs/real numbers | D:\SINDHU_HUB\13_Videos\Videos\SINDHU_PartB_v1_en.mp4 (sha256 0183fe07...) and _hing.mp4 (d6bb8457...); tools/long_video/. Not a 7-8 min deep tour; voice not listened to by a human |
| Reels pipeline + QC | DONE | tools/reels/{pipeline,qc}.py, tests/test_reels_qc.py (5 pass) |
| 3 sample Reels | DONE, QC pass | all 1080x1920, 30 fps, 82-88 s, -16.1 to -16.2 LUFS (qc.py output) |
| 12-idea calendar | DONE | docs/reels/CALENDAR.md |
| Manim 2D / 3D scenes | NOT USED | visuals are typographic scene cards with slow zoom; manim install did not finish (UNVERIFIED) |
| Reel CTA link | omitted | PROMO_TELEGRAM_LINK empty (owner item) |
| Upload | manual by owner | no upload bot |

Output folder: `D:\SINDHU_HUB\13_Videos\Reels\ready\` (mp4 + caption file each). Voice: edge-tts en-IN-NeerjaNeural (text of the public scripts goes to Microsoft's TTS service; no private data).
Not checked: a human listen for pronunciation quality; Instagram's own re-encoding; captions are burned in English only (Hinglish caption file not made).
