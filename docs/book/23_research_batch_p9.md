# 23. Research batch P9: 14 naye idea, 0 pass (24 Nov 2026)

## 23.1 Safar
NX ke baad sawal tha: kya BTC ka seedha trend, "zyada der hold", ya macro/funding filters se koi asli edge milta hai? Master Run P9 mein 14 naye idea test hue. Pehle rules likhe gaye aur lock kiye gaye (pre-registration, SHA-256 `1ed27ad2...`), phir ek hi baar run chala. Run mein lagbhag 2 ghante lage.

## 23.2 Features A to Z
- **Pre-registration guard:** runner tab tak nahi chalta jab tak rules file wahi na ho jo commit mein likhi thi.
- **10 checks:** fees ke baad net profit aur BTC se behtar Sharpe; DSR >= 0.95; PBO < 0.5; CPCV mein 60% paths positive; kam se kam 30 round trips; drawdown BTC se bura nahi; gross edge >= 2x cost; random timing ke 95th percentile se upar; 0.30% fee par bhi net positive; lockbox net positive.
- **Trial counter:** ab tak 101 trials gine gaye; jitne zyada idea, utna ooncha bar.
- **Cross-check:** doosre tools (vectorbt, quantstats, backtrader) se ek chhota milan; jahan install/chalna adhoora raha wahan likha hai UNVERIFIED.
- **Edge scoreboard:** mahine ka ek page jo saaf likhta hai "0 pass, MAIN idle".

## 23.3 Example
Sabse achha candidate A1_30 (BTC ka 30 din ka trend) tha: 10 mein se 8 checks pass, fees ke baad kul +1550%, Sharpe 1.22, drawdown -47% (BTC rakhne par -77%). Phir bhi FAIL, kyunki DSR 0.74 (chahiye 0.95) aur PBO 0.53 (chahiye 0.5 se kam). Matlab: achha dikhta hai, par itne idea try karne ke baad "kismat" se alag nahi kaha ja sakta. 2025 aur 2026 mein usne kuch nahi kamaya.

## 23.4 Paanch baatein
1. 14 mein se 0 pass. Ye nateeja saaf likha gaya, chhupaya nahi.
2. Zyadatar candidates ka Sharpe bull market mein aata hai aur bear mein ghatta hai: ye zyada tar crypto ke upar jaane ka asar hai.
3. Teen candidates ke 30 se kam round trips the: itne kam par koi dawa nahi.
4. Lockbox purana data hai aur pehle khul chuka tha, isliye woh kamzor saboot hai; lockbox mein BTC buy-and-hold ka number galat (0%) chhapa, use mat maaniye (UNVERIFIED, wajah dhoondhni baaki).
5. Aage ka rasta: S-A-vt forward test 15 Feb 2027 tak chalta rahega; koi naya idea tab hi jayega jab naye data par dobara pre-register hoga.

## Common mistakes / FAQ
- **"8/10 matlab lagbhag pass?"** Nahi. Rule hai ki saare 10 chahiye; 8/10 phir bhi FAIL hai.
- **"Agar re-run karein to trial badhega?"** Wahi stage dobara chalane se trial nahi badhta; naya idea jodne se badhta hai.
- **"Kya ye paisa kamane ka tareeqa hai?"** Nahi. Ye paper research hai, advice ya wada nahi.
