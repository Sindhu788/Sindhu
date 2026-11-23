# SINDHU app phone par kaise lagayein (Android) - version 1.1.0

Ye app sirf aapke liye hai, sirf dekhne ke liye (paper only: asli paisa nahi, koi order nahi).

## 1. APK file phone par lao
1. Laptop par folder kholo: `D:\sindhu_releases\1.1.0\`
   (agar 1.1.0 wala folder na ho to `D:\sindhu_releases\1.0.0\` wala APK use karo).
2. File `sindhu-mobile-v1.1.0.apk` ko phone par bhejo: USB cable, Google Drive (private) ya Bluetooth.
   WhatsApp se mat bhejo, kyunki wahan file badal sakti hai.
3. Chahein to check kar lo: `SHA256SUMS.txt` mein likha number aur file ka number ek jaisa hona chahiye.

## 2. Install karo
1. Phone par file manager mein APK par tap karo.
2. Android poochega "Is source se install ki ijazat do?". Us app (Files / Drive) ke liye **Allow** karo.
   Ye ijazat sirf usi app ke liye hoti hai.
3. **Install** dabao. Agar Google Play Protect warning de to "More details > Install anyway" dabao.
   App aapki apni key se signed hai; Play Store par abhi nahi hai.
4. Pehle se 0.2.0 laga hai? Seedha upar install ho jayega, data aur pairing qaim rahenge.
   Dono ek hi key se signed hain.
5. Install ke baad Settings mein jaa kar "unknown apps" wali ijazat **band** kar do. Is se security behtar rehti hai.

## 3. App kholo aur PIN rakho (naya)
1. App khulte hi kahegi **"6-digit PIN chuno"**. Koi 6 number chuno aur dobara likho.
   - Bank wala PIN mat rakhna.
   - PIN sirf is phone par rehta hai, hash ki shakal mein. Server ko kabhi nahi jata.
2. App har baar khulne par aur 60 second background ke baad PIN maangegi.
3. 5 baar galat PIN par 1 minute ka rukawat lagega. Har agli galti par yeh waqt double hota hai, zyada se zyada 30 minute.
4. Fingerprint chahiye to: **Aur > Settings > App lock > Fingerprint se kholo**. PIN phir bhi hamesha chalega.

## 4. Jodo (pair) - 6 number ka code Telegram se
1. Telegram par SINDHU bot ko `/pair` likho, ya web dashboard par **Settings > Mobile app > "Pair mobile app"** dabao.
   6 number ka code aayega. Yeh 5 minute chalta hai, aur sirf ek baar.
2. Phone par app kholo. Pehli baar server jaagne mein 90 second tak lag sakte hain ("Server jaag raha hai...").
3. Keypad par 6 number likho. "Jud gaya" aa jayega aur Home khul jayega.

## 5. Naye hisse (1.0.0)
- **Lab > 5 LAB research wallets:** purane backtest ke hisaab se strategies ke 5 groups, har ek $100 paper ka.
  Sirf research hai, future ka saboot nahi.
- Kisi LAB wallet ko roka ya chalaya ja sakta hai. Har baar app pehle tasdeeq maangti hai, phir PIN ya fingerprint.
  MAIN wallet ko phone se kabhi nahi chhua ja sakta.
- **Updates:** naya version aaye to upar ek patti dikhegi. Settings > Updates > "Updates check karo".
  App khud kuch download ya install nahi karti; naya APK isi tareeqe se lagao.
- **Push notifications:** abhi band hain (Firebase setup baaki hai). Telegram alerts pehle ki tarah aate rahenge.

## 6. Kaam ki baatein
- Zabaan: Aur > Settings > Zabaan > Hinglish / English.
- Phone kho jaye:
  - web Settings > Mobile app > **Revoke** karo, ya
  - Telegram par `/devices` likho, phir `/revoke <id>`.
  Phone fauran kuch nahi dekh payega.
- Abhi lock karna ho: Settings > App lock > **Abhi lock karo**.
- Screenshot band karna ho: Settings > "Screenshot band karo".
- Internet na ho to app aakhri save kiya hua data dikhati hai. Upar "Offline" likha aata hai.

## 6. Naye hisse (1.1.0)
- **Results > Research hub:** research ki imaandari (42 strategies), S43 / S44 ka nateeja (dono FAIL), har strategy ka health card, S-A-vt forward test (baaki din), readiness checklist, risk aur nigrani, experiments ledger, muqabla (compare).
- **Home:** "Aaj ka haal" card, market ka mausam (meter), pasandeeda screens (Badlo dabao), upar search aur "Kya badla?" ke buttons. Shuru mein Simple mode; Settings > Expert mode se sab kuch dikhega.
- **Har number ke saath ?** dabao to matlab (English + Hinglish). Aur > Lughat aur Aur > Madad aur sawal offline chalte hain.
- **Aur > Rozana / haftawar khulasa:** "Suno" se phone khud padh kar sunata hai (phone ki apni awaaz, internet nahi); PDF / CSV share.
- **Aur > Quiet hours aur alerts:** raat ko research alerts rok sakte ho (PKT).
- **Home-screen widget:** phone ki home screen par lamba dabao > Widgets > "SINDHU status".
- **App icon par lamba dabao:** Health, Lab, Journal seedhe khulte hain.
- LAB trade par tap: note aur tags likh sakte ho.
- Update ke baad pehli baar 5 slides ka tour aata hai (Madad se dobara dekh sakte ho).
