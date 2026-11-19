# SINDHU app phone par kaise lagayein (Android)

Ye app sirf aapke liye hai, sirf dekhne ke liye (paper only: asli paisa nahi, koi order nahi).

## 1. APK file phone par lao
1. Laptop par folder kholo: `D:\sindhu_releases\0.2.0\` (release banne ke baad yahan aata hai).
2. File `sindhu-mobile-v0.2.0.apk` ko phone par bhejo: USB cable, Google Drive (private) ya Bluetooth. WhatsApp se mat bhejo (file badal sakti hai).
3. Chahein to check karo: `SHA256SUMS.txt` mein jo number likha hai, wahi file ka hona chahiye.

## 2. Install karo
1. Phone par file manager mein APK par tap karo.
2. Android poochega "Is source se install ki ijazat do?": us app (Files / Drive) ke liye **Allow** karo. Ye ijazat sirf usi app ke liye hoti hai.
3. **Install** dabao. Google Play Protect warning de to "More details > Install anyway" (app aapke apne key se signed hai, Play par abhi nahi hai).
4. Install ke baad wapas Settings mein jaa kar woh "unknown apps" wali ijazat **band** kar do (behtar security).

## 3. Jodo (pair)
1. Laptop/phone browser par SINDHU web dashboard kholo, login karo.
2. **Settings > Mobile app > "Pair mobile app"** dabao. 6 number ka code aayega (5 minute, sirf ek baar).
3. Phone par SINDHU app kholo. Pehli baar server jaagne mein 90 second tak lag sakte hain ("Server jaag raha hai...").
4. Keypad par 6 number likho. "Jud gaya" aa jayega aur Home khul jayega.

## 4. Kaam ki baatein
- Zabaan: Aur > Settings > Zabaan > Hinglish / English.
- Phone kho jaye: web Settings > Mobile app > **Revoke**, ya Telegram par `/devices` phir `/revoke <id>`. Phone fauran kuch nahi dekh payega.
- Screenshot band karna ho: Settings > "Screenshot band karo".
- Internet na ho to app aakhri save kiya hua data dikhati hai (upar "Offline" likha aata hai).
