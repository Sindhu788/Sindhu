# 14. Naakamiyan: jo toota, aur us se kya seekha

Ye chapter jaan-boojh kar kitab ke beech mein hai. Kamyabi ki kahani bina naakami ke adhoori hai. Har line ke saath saboot ki file.

## 14.1 Technical naakamiyan

| # | kab | kya hua | asli wajah | sabaq | saboot |
|---|---|---|---|---|---|
| 1 | Jul 2026 | backtest ke lagbhag har result negative | engine ke chhote bugs | look-ahead aur PnL proof tests | `docs/SINDHU_PROJECT_HISTORY_HINGLISH.md` |
| 2 | Sep 2026 | cloud par settings save nahi | `/api/settings` cloud app mein register hi nahi | har naya router dono app files mein + test | `docs/FULL_A_TO_Z_AUDIT_AND_UPDATE_REPORT.md` |
| 3 | Sep 2026 | tests ne asli 11 GB DB copy karke C: bhar di | test isolation mein config path patch nahi | `test_db` fixture har jagah | history doc |
| 4 | Oct-Nov 2026 | Codex ke badlav ke baad signals ruk gaye | naya folder, env aur code ka mel nahi | pehle read-only investigation, phir recovery branch | `docs/INVESTIGATION_REPORT.md` |
| 5 | 3 Nov | cloud par candles 7 din purane | OKX sirf ~300 candles deta hai | data ki umar har scan mein log | `docs/PARITY.md` |
| 6 | 3-4 Nov | cloud scans poore nahi hote the | free plan ki memory aur waqt | profiler se naapa, phir chhota universe | `docs/SCAN_PROFILE.md` |
| 7 | 5 Nov | Day 5 prompt beech mein kat gaya | lamba paste adhoora pahuncha | baaki steps khud nahi gadhe | prompt 9 (Chapter 17) |
| 8 | 6 Nov | Cloud 6 Nov 17:32 UTC se band | Neon database quota khatam | Supabase par shift | `docs/MASTER_PLAN_V2_FINAL_REPORT.md` |
| 9 | 18 Nov | Portfolio Lab live par 404 | route cloud app mein register nahi | wahi sabaq #2 dobara | `docs/P13_FINAL_REPORT.md` |
| 10 | 18-20 Nov | LAB wallet form "kuch nahi karta" | 400 validation, wajah sirf 7 s toast mein | galti usi field par, server log | `docs/WEB_LAB_REPORT.md` |

## 14.2 Research naakamiyan (sab se ahem)

| # | kya | nateeja |
|---|---|---|
| 1 | "Confidence %" | dikhaya ~75.8 %, asli jeet ~18 % (Sep 2026) |
| 2 | 42 library strategies ka lockbox | PASS 0, FAIL 38, INCONCLUSIVE 4 |
| 3 | DSR (luck test) | 0 / 42 |
| 4 | Nayi strategies ST-PB4H, ST-BR4H | lockbox FAIL, shadow |
| 5 | School ke 14 units | 0 pass |
| 6 | Exit profiles (What-If) | NOT_BETTER |
| 7 | S43, S44 (pre-registered) | dono FAIL |
| 8 | Scorecard (45 strategies) | **0 / 45 pass** |

## 14.3 "0 strategies pass" ki khoj

Ye ek din ki khoj nahi thi. Har mahine ek nayi parat khuli:

1. **Sep:** confidence % jhoota nikla.
2. **Nov 4-5:** strategy forensics: strategies kamzor kyun.
3. **Nov 17:** lockbox: 0 PASS.
4. **Nov 19:** DSR / PBO / walk-forward: 0 / 42; S43 / S44 FAIL.
5. **Nov 20:** fees se pehle 19 / 42 plus, baad mein 3 / 42; 16 fee-killers.

Is khoj ki wajah se rules sakht hue: MAIN sirf validated strategies, gates sirf sakht ho sakte hain, pehle pre-registration, aur research
kabhi MAIN eligibility nahi badalti.

## 14.4 Jo abhi tak NOT VERIFIED hai

- App ka asli phone par haath se test (CI aur emulator par hua).
- Push notifications (Firebase owner ke paas).
- Web LAB pages ka live walk-through owner login ke saath.
- Live Lighthouse (demo website; sirf CI ke local server par).

## Khulasa (5 baatein)

1. Sab se zyada dohrayi galti: cloud app mein naya route register na karna.
2. Sab se mehngi galti: free database quota khatam hona (cloud band).
3. Sab se ahem sach: 0 / 45 strategies pass.
4. Har naakami ne ek naya test ya usool chhoda.
5. Jo check nahi hua wo NOT VERIFIED likha hai, chhupaya nahi.

## Common mistakes / FAQ

- **"Itni naakamiyan, project bekaar?"** Nahi; system ne sach dikhaya aur paisa bachaya.
- **"Ek hi galti do dafa kyun?"** Router wali; ab test hai jo har naye router ko dono apps mein dhoondhta hai.
- **"Confidence % ab sahi hai?"** Calibration ke baad asli jeet ke qareeb; phir bhi probability ki guarantee nahi.
- **"Kya naakami chhupayi gayi?"** Nahi; har report mein NOT VERIFIED / FAILED alag.
- **"Agla qadam?"** Chapter 19 (roadmap).
