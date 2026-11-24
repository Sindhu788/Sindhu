# YT_WATCH: turn a YouTube video into honest research notes

Tool: `tools/yt_research.py` (no AI guesswork: plain keyword rules; no secrets; nothing is traded or uploaded).

## Use
```powershell
D:\sindhu_venv_stable\Scripts\python.exe tools\yt_research.py https://www.youtube.com/watch?v=<ID> --append-candidates
D:\sindhu_venv_stable\Scripts\python.exe tools\yt_research.py <ID> --transcript-file D:\path\transcript.vtt   # when captions cannot be fetched
```
Output: `docs/research/video_ideas/<ID>.md` (and `docs/research/video_ideas/CANDIDATES.md` with `--append-candidates`).

## What the note contains
1. **Claims heard** (percentages, "guaranteed", "win rate"...): always labelled "unverified, not a result".
2. **Strategy ideas** as a table: testable as stated (has an exact rule and numbers)? Already tested in SINDHU (NX-1, P9, strategy library)? Evidence file.
3. **Coverage, stated honestly:** share of caption text analysed, and share of the video's length that has captions. Partial coverage = missing ideas, not "no ideas".
4. **New candidates** go to NEXT_IDEAS (candidate only; a pre-registration must be written and frozen before any test; never added to a frozen pre-registration).

## Rules
- Public captions only (yt-dlp). No captions -> the tool stops with exit code 3 and says so. It never transcribes audio by guessing.
- A video claim is never a result. Only a pre-registered, counted test can create evidence.
- The idea table maps to what already failed (chart-zone concepts, scalping) so we do not re-test them.

## Status (24 Nov 2026)
- Unit tests with 2 fixture transcripts (a trend video in VTT, a chart-zone video in JSON3): `tests/test_yt_research.py` (5 tests).
- **Real videos: BLOCKED on this laptop.** `Xc_gLDARbqs` and `TvoQr6ObjnU` (only ~5 % read in earlier sessions) could not be fetched: YouTube connections are reset from this machine for yt-dlp (`ConnectionResetError 10054`, curl status 000) and the in-app browser refused the page. Nothing was guessed. To finish: run the command above from a network that reaches YouTube, or give a transcript file with `--transcript-file`.
- Whisper/audio transcription is deliberately not used (guessing risk).
