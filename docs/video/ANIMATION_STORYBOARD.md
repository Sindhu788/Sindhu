# Animation storyboard (P18): owner version + friends version, one source

Source of truth: `animation/scenes.yaml` (scene text, layout, motion) + `animation/names_owner.yaml` / `animation/names_friends.yaml` (real name -> neutral name).
Voice, burned-in captions, SRT and on-screen labels are all generated from those three files by `tools/animation/build.py`; nothing is edited by hand per version.
Facts come from the repo only (see "Fact sources"); nothing is invented.

## Look
Flat shapes in the brand palette (indigo `#1E2A5A`, cream `#F3E9D2`, terracotta `#C8553D`), Inter (open licence), boxes and arrows drawn with a small fixed wobble (seeded, so lines do not shimmer),
cubic ease-out entrances, one terracotta underline per title, nothing glowing, no particles, no stock footage. Captions are burned in; the dolphin mark sits small in the corner.

## Scenes (12, target 6-8 minutes per version, never above 10)
| # | id | What it shows | Fact source |
|---|---|---|---|
| 1 | intro | name, "research desk", practice mode only | OWNER_GUIDE.md |
| 2 | overview | data -> scanner -> strategies -> wallets -> 10 checks | PROJECT_DOCUMENTATION.md |
| 3 | data | public data, daily refresh, safe-stop + alert on stale data | docs/research/DAILY_DATA_STATUS.md, docs/RELIABILITY.md |
| 4 | scanner | one list, same input for each strategy, decision log with reasons | paper_decision_log, docs/book chapters |
| 5 | strategies | simple names, fixed stop/target, idea -> frozen config -> backtest | frozen configs rule (prompt 1) |
| 6 | wallets | one small wallet each, MAIN_WALLET read only, Lab without fees | P7 evidence |
| 7 | pipeline | pre-registration, freeze, walk-forward, lockbox (once), trial counter | docs/research/P9_RESULTS.md |
| 8 | checks | the ten checks, as listed in docs/book/23_research_batch_p9.md | same |
| 9 | result | "0 / 14 passed in the latest batch", older strategies also 0 | docs/research/P9_VERDICTS.json |
| 10 | automation | scheduled jobs, safe-stop, chat reports, daily backup, health checks | docs/RELIABILITY.md, tools/notify_telegram.py |
| 11 | tools | Claude Code skills, notifier, video-notes tool, test rigs | docs/MASTER_RUN/skills.json |
| 12 | close | "no edge proven yet" | FINAL_REPORT.md |

## Two versions
| | owner (private, never uploaded) | friends (shareable by the owner) |
|---|---|---|
| names | real: strategies, paper wallets, MAIN_WALLET, Telegram, BTC | Module A / C / D, "rules v1..vN", "the main box", "chat", "baseline" |
| numbers | `0 / 14` | `none` (kept generic) |
| footer | Paper-trading research. Not financial advice. | Practice research. Not advice. |
| scene count, layout, timing | identical | identical (scene length = the longer of the two voice tracks) |

## Voice
`en-IN-NeerjaNeural` through edge-tts (free). Hinglish is written in Roman script, so pronunciation of Hindi words by an English-Indian voice is UNVERIFIED until a human listens.
The vidIQ voiceover tool was not used (it would spend credits). Loudness is normalised to -16 LUFS over the whole track.
Caption timing is proportional to sentence length inside each scene's voice window (no word timestamps), so a caption can lead or lag the voice by a fraction of a second.

## Licence note
Remotion was NOT used: this laptop's Application Control blocks Node from starting browsers, so frames are drawn by an SVG page in headless Chromium (Python Playwright) and encoded with FFmpeg. No Remotion licence question arises.

## Fact sources and limits
Every number on screen (`0 / 14`, 0.30% cost sensitivity, 30 round trips, DSR 0.95, PBO 0.5, CPCV 60%) is copied from `docs/book/23_research_batch_p9.md` / `docs/research/P9_*`.
Not shown on purpose: any wallet balance, any token, any private URL, any real result figure other than pass counts.
