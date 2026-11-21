# 1. Shuruaat: ye kitab kis ke liye hai

## Mushannif ki taraf se (author note)

Ye kitab SINDHU ki poori kahani hai: ek aadmi ka sapna ke computer khud seekh kar crypto market mein faida dhoondhe, aur us sapne ko
imaandari se jaanchne ka 4 mahine ka safar. Is mein kamyabiyan bhi hain aur naakamiyan bhi. Sab se badi baat jo is kitab mein baar baar
aayegi: **abhi tak koi strategy ye sabit nahi kar saki ke woh fees ke baad munafa deti hai.** Ye bura nateeja nahi, ye *sach* nateeja hai.
Bahut se log galat backtest dekh kar asli paisa laga dete hain aur kho dete hain. SINDHU ne pehle sach dhoondha.

Ye kitab ek company handbook ki tarah likhi gayi hai: dostana, seedhi, aur har jagah saboot ke saath. Jahan koi baat sirf andaza hai,
wahan saaf likha hai "andaza". Jahan koi cheez check nahi hui, wahan likha hai "NOT VERIFIED".

Kitab Hinglish mein hai, kyunki SINDHU ka owner aur uski team isi zubaan mein sochte hain. Technical alfaaz (jaise *backtest*, *drawdown*,
*profit factor*) English mein hi rakhe gaye hain; unka matlab aakhri chapter "Glossary" mein hai.

## Kitab kaise padhein

| agar aap ... hain | to ye chapters pehle padhein |
|---|---|
| Owner (SINDHU ke maalik) | 2 (safar), 16 (sach nateeje), 18 (owner guide), 19 (roadmap) |
| Naye developer | 3 (SINDHU kya hai), 4 (languages), 5-14 (features A se Z), Appendix D (docs index), Appendix E (API) |
| Researcher / quant | 8 (edge research), 16 (nateeje), Appendix A (strategies) |
| Sirf kahani chahiye | 2 (safar), 15 (naakamiyan), 17 (prompts ka safar) |

Har chapter ke aakhir mein do cheezein hain:

1. **5 baaton ka khulasa** - agar jaldi ho to sirf ye padh lein.
2. **Common mistakes / FAQ** - wo sawal jo log aksar poochte hain, aur wo galtiyan jo hum ne khud ki.

Har feature chapter mein kam se kam ek **asli misaal** hai: asli tareekh, asli number, asli screen.

## Paisa: ek chhoti si zaroori baat

SINDHU **sirf paper trading** karta hai: nakli paisa, asli market prices. Is kitab mein jo bhi "munafa" ya "nuksan" likha hai, woh paper
ka hai. Is kitab mein koi baat investment ki salah nahi hai. Asli paisa lagane se pehle kisi licensed advisor se baat karein, aur
yaad rakhein ke backtest aur paper trading asli market ki guarantee nahi.

## Secrets ke baare mein

Is kitab mein kahin bhi koi password, token ya key nahi likhi. Jahan zaroori hai wahan sirf **variable ka naam** likha hai, jaise
`TELEGRAM_BOT_TOKEN` ya `DEMO_BRIDGE_SECRET`. Unki value kabhi kitab, chat ya git mein nahi aati. Build ke baad poori PDF ka
secret-scan hota hai (Chapter 17 ke aakhir mein tareeqa).

## Ek nazar mein: SINDHU aaj (20 Nov 2026)

| cheez | haal |
|---|---|
| Web dashboard | live (Render free plan), owner login ke saath |
| Android app | v1.1.0 signed (v1.2.0 ka kaam chal raha hai) |
| Demo app + demo website | dono bane; website live, guest login Telegram se |
| MAIN paper wallet | $100, epoch 2, 0 khule trades: koi strategy pass nahi, isliye MAIN intezar mein (ye design hai) |
| LAB wallets | 5 research groups (41 strategies) + custom LAB; fees ke baad thoda minus |
| Forward test | S-A-vt, 2027-02-15 tak, roz ka record |
| Strategies jo saare tests pass karti hain | **0 / 45** |
| Tests | ~3,700 server tests green |

## Khulasa (5 baatein)

1. Ye kitab SINDHU ka poora safar hai: jo bana, jo toota, aur jo seekha.
2. Sab se ahem sach: abhi tak 0/45 strategies fees ke baad edge sabit kar saki hain.
3. Sab kuch paper trading hai; koi asli paisa nahi, koi investment salah nahi.
4. Har number ke saath saboot; andaze aur NOT VERIFIED saaf likhe hain.
5. Secrets ki sirf variable names; values kahin nahi.

## Common mistakes / FAQ

- **"Kya SINDHU paisa kamata hai?"** Abhi nahi. Paper wallets bhi fees ke baad thoda minus hain. Chapter 16 dekhein.
- **"Agar backtest mein strategy plus thi to MAIN mein kyun nahi?"** Plus hona kaafi nahi; luck, overfitting aur fees ke tests bhi
  paas karne hote hain. Chapter 8.
- **"Kya ye kitab purani ho jayegi?"** Haan, project chal raha hai. Prompts wala chapter script se har hafte taaza hota hai.
- **"Hinglish kyun?"** Owner aur team isi mein sochte hain; technical shabd English mein rakhe.
- **"Kya main kitab ka koi number asli paisa lagane ke liye use karun?"** Nahi. Ye research aur paper trading ka record hai.
