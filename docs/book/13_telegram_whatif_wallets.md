# 13. T-W: Telegram, What-If aur Wallets / Limits

## 13.1 Telegram bot

Telegram SINDHU ka sab se tez rasta hai: alerts, status, aur owner ke chand kaam. Bot ka token sirf server ke env mein
(`TELEGRAM_BOT_TOKEN`); owner ki private chat `OWNER_CHAT_ID` se pehchani jaati hai.

| command | kaam |
|---|---|
| `/status` | engine, khule trades, balance, kill switch |
| `/pause`, `/resume` | engine roko / chalao |
| `/panel` | buttons: Status, Report, Health, LAB pause / resume |
| `/quiet 23 7`, `/quiet off` | raat ke alerts qatar mein |
| `/lab_stop`, `/lab_go` | LAB emergency stop |
| `/pair`, `/devices`, `/revoke` | phone pairing |
| `/guest_new`, `/guest_list`, `/guest_extend`, `/guest_revoke`, `/guest_revoke_all` | web demo guests |
| `/guest_code`, `/guest_code_list`, `/guest_code_extend`, `/guest_code_revoke` | offline demo app codes |
| `/challenge`, `/mychallenges`, `/report`, `/menu` | challenges (sirf tracking) aur reports |
| `/test` | saaf label wala nakli signal (format check) |

### Signals ka usool

Public channel par sirf high-confidence signals, aur losing group ke signals kabhi nahi. September mein pata chala tha ke "confidence %"
asli jeet se mel nahi khata tha; uske baad calibration laga. MAIN ke edge sabit hone tak signal sirf research / paper ka record hain.

**Asli misaal:** web LAB par strategy pause karte hi Telegram note: "SINDHU LAB (paper): strategy ... paused in LAB-2. MAIN unchanged."

## 13.2 What-If aur exit profiles

What-If page (Grand 5-6-7) poochta hai: "agar exits alag hote to?" - breakeven 1R par, 50 % partial 1R par, trailing stop, time stop,
cooldown. Sab purane trades par dobara chala kar fees ke baad nateeja.

| profile | rule |
|---|---|
| none | strategy ke apne exits |
| breakeven_at_1R | +1R par stop entry par |
| partial_50_at_1R | +1R par aadha band |
| trail_atr_after_1R | +1R ke baad trailing stop |
| time_stop_6_bars | 6 bars mein 0.5R progress nahi to band |
| cooldown_6_bars | haar ke baad usi coin par 6 bars intezar |
| min_net_rr_2 | fees ke baad RR >= 2 hi lo |

Exit-rule study ka lockbox verdict: **NOT_BETTER** (koi profile saaf behtar nahi). Isliye MAIN apne exits par rehta hai; profiles sirf
custom LAB mein (20 Nov se live paper trades par bhi).

## 13.3 Wallets aur Limits

Wallets page (Chapter 9) par MAIN, LAB-1..5 aur custom LAB. Limits page par har wallet ki had:

| limit | LAB range | default |
|---|---|---|
| risk per trade | 0.05 - 2 % | 1 % |
| ek position ka size | 5 - 25 % | 15 % |
| max khule trades | 1 - 8 | 4 |
| daily loss | 1 - 10 % | 5 % |
| min net RR | 1.5 - 10 | 2 |
| fee / slippage per side | >= 0.10 % / >= 0.05 % | 0.10 / 0.05 |

MAIN mein limits sirf sakht ho sakti hain, dheeli kabhi nahi; har badlav confirm ke baad change-log mein aur agle scan se lagta hai.

![Wallet detail (app)](R:1.1.0/screenshots/05_wallet_detail_light_hinglish.png)

## Khulasa (5 baatein)

1. Telegram par status, panel, quiet hours, pairing aur demo guests.
2. Losing group ke signals public nahi jaate.
3. What-If ne dikhaya ke koi exit profile saaf behtar nahi (NOT_BETTER).
4. Exit profiles sirf custom LAB mein, ab live paper trades par bhi.
5. Limits ki hard ranges code mein; MAIN mein sirf sakht karna mumkin.

## Common mistakes / FAQ

- **"Bot jawab nahi deta?"** Server so raha ho sakta hai; 1 minute baad dobara.
- **"Guest ka link kisi aur ko de diya?"** `/guest_revoke <user>`; 60 second mein band.
- **"Trailing stop MAIN par kyun nahi?"** Study NOT_BETTER; MAIN sirf sabit cheezein leta hai.
- **"Limit 2 % se upar kyun nahi?"** Hard ceiling; ek trade ka bada risk account ko jaldi gira deta hai.
- **"Limits ka badlav foran?"** Agle scan se; khule trades par asar nahi.
