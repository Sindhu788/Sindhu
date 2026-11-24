# SINDHU Part B: long video script (app tour)

Format: app-launch style tour, about 2.5 to 3 minutes (rendered 157 s; the 14-scene voice-over is about 320 words), 1920x1080, 30 fps. Voice: Hinglish (simple), captions burned in (English default, Hinglish option).
Rules for every scene: demo UI only (isolated demo data, or synthetic data clearly labelled "sample"), never real wallet numbers, never tokens or private URLs, no profit screenshots, no income promise, no advice. Every scene ends clean (no hover tooltips with private info).
Disclaimer card at start and end: "Paper trading research. Not financial advice. Results do not predict future results."

| # | Time | On screen (demo UI) | Voice-over (Hinglish) | Caption (EN) |
|---|---|---|---|---|
| 1 | 0:00-0:20 | Logo + title card, then login page | "SINDHU ek paper-trading research desk hai. Matlab yahan nakli paise se strategies ko parakha jata hai. Asli paisa nahi lagta." | SINDHU is a paper-trading research desk. No real money is used. |
| 2 | 0:20-0:50 | Login, then "Aaj ka haal" (Home) with sample data label | "Login ke baad pehla page 'Aaj ka haal'. Yahan saaf likha hai ki ye paper trading hai. Neeche ek line hai: ye advice nahi hai." | Home shows today's state. It is always labelled paper only. |
| 3 | 0:50-1:25 | Mission page | "Mission page ek reality check hai. Yahan dikhta hai ki chhote account par roz ka target kitna mushkil hota hai. Koi wada nahi, sirf hisaab." | The Mission page is a reality check, not a promise. |
| 4 | 1:25-2:05 | Chart page, tabs 1d/4h/1h | "Chart page par candles aur levels dikhte hain. Ye 'research view' hai: signal sirf record hote hain, order kabhi nahi lagta." | The chart is a research view. Signals are recorded, never traded. |
| 5 | 2:05-2:50 | Edge page, scorecard, pre-registration | "Edge page mein har idea ka scorecard hai. Test se pehle rules likh diye jaate hain, phir result aata hai. Zyada tar ideas fail hote hain, aur hum wo saaf likhte hain." | Rules are written before the test. Most ideas fail, and we say so. |
| 6 | 2:50-3:30 | Strategies + Results (PASS / FAIL / INCONCLUSIVE chips) | "Har strategy ka verdict: PASS, FAIL ya INCONCLUSIVE. Sirf pass hone wali hi aage jaa sakti hai, aur wo bhi gates ke baad." | Every strategy gets a verdict. FAIL means do not trust it. |
| 7 | 3:30-4:10 | Wallets page, MAIN vs research wallets | "Wallets page mein MAIN wallet alag hai aur research wallets alag. Research wallets experiment hain, unka paisa kabhi MAIN mein nahi milta." | MAIN and research wallets are separate. Research money never mixes with MAIN. |
| 8 | 4:10-4:45 | Research wallets page: Sab/Profit/Loss filter, old epochs | "Research wallets page par filter hai: sab, profit ya loss. Naya epoch shuru ho to purana data archive mein rehta hai. Kuch delete nahi hota." | Old history is archived, never deleted. |
| 9 | 4:45-5:20 | Lab bina fee page (sample data) | "Lab bina fee page par fee ke bina ka number aur fee ke saath ka shadow number, dono dikhte hain. Taaki fee ka asar chhupa na rahe." | Fee-free and with-fee numbers are shown side by side. |
| 10 | 5:20-5:50 | Limits page | "Limits page mein risk ki hadein hain. Code mein hard floor aur ceiling hai, usse bahar nahi ja sakte. Har badlav confirm ke baad aur log mein likha jata hai." | Hard limits live in code. Every change needs confirmation and is logged. |
| 11 | 5:50-6:25 | School page, mistakes, exams | "School page seekhne ke liye hai: concepts, exam, apni galtiyan. Yahan bhi koi tip nahi, sirf samajh." | School teaches concepts. No tips. |
| 12 | 6:25-6:55 | System page, alerts, kill switch | "System page par health, alerts aur Kill switch hai. Kuch ajeeb lage to ek button se sab rukta hai." | System health, alerts, and a kill switch. |
| 13 | 6:55-7:20 | Reports, Telegram report image (sample) | "Roz aur hafte ki report Telegram par aati hai. Sirf aapke private chat mein." | Daily and weekly reports go to a private chat. |
| 14 | 7:20-7:45 | Closing: logo, disclaimer card | "SINDHU ka maqsad hai sach dikhana, chahe result kharab hi kyun na ho. Paper trading research hai, advice nahi." | Honest research first. Paper trading, not advice. |

## Production notes
- Capture: Playwright on the demo/mirror UI (isolated data folder), 1920x1080, light theme; sample data seeded with obvious `DEMO-*` names.
- Voice: edge-tts (Hindi/English neural voice) if installable, else the existing Sia voice-over; normalise to -16 LUFS.
- Captions: SRT from this table, burned in with FFmpeg; English default, Hinglish option as a second file.
- QC (script): duration 2:00 to 4:00, 1080p, audio present, loudness -16 +/- 1.5 LUFS, forbidden-word scan on the caption text (no "guaranteed", "profit", "get rich", "signals for sale"), frames sampled and checked for the absence of URLs and token-like strings.
- Status of the render: v1 rendered (EN and Hinglish-caption versions, 157 s, 1080p30, -16 LUFS). A 7-8 minute deep version was NOT made.
