# 9. M: MAIN wallet, Mission aur Mobile controls

## 9.1 MAIN wallet: asli paper wallet

MAIN wallet SINDHU ka sab se ahem hissa hai: yahi wo jagah hai jahan kabhi "asli" faisla hoga. Isliye is ke usool sab se sakht hain.

| cheez | 20 Nov 2026 |
|---|---|
| cash | $100.00 (paper) |
| epoch | 2 |
| khule / band trades (epoch 2) | 0 / 0 |
| state | NO_ELIGIBLE_STRATEGY |
| purane trades (epoch 1) | 66 band, archive mein |

### NO_ELIGIBLE_STRATEGY ka matlab

MAIN sirf un strategies se trade karta hai jo saare tests pass karein. Abhi 0 strategies pass hain, isliye trades nahi khul rahe. **Ye
design hai, bug nahi.** Web Wallets page aur app Home par ye baat seedhi zubaan mein likhi hai.

![Wallets page phone par (MAIN ka explainer)](R:web-lab-1.0.0/screenshots/mobile_01_wallets.png)

### MAIN ki hifazat ke usool

1. MAIN ke gates, epoch, positions aur cash read-only hain har naye feature ke liye.
2. Naya risk logic sirf LAB par chalta hai; MAIN ke liye sirf "shadow" numbers aur alert.
3. Har deploy se pehle aur baad MAIN ke positions ka md5 hash naapa jata hai. 20 Nov ko: `8a63edc1...` (pehle aur baad same).
4. LAB ya demo ki koi API MAIN par write kare to 403, aur wo koshish audit log mein.

**Asli misaal:** Web LAB deploy (20 Nov 09:03 UTC) se pehle aur baad MAIN: cash 100, epoch 2, 0 khule, wahi hash. Tracker ka hash bhi
wahi (`5d87d9da...`).

## 9.2 Mission: $3 roz

Owner ka sapna: $100 se $3 roz. Mission page batata hai ke paper wallet aaj kahan hai. P13 ne seedha hisaab bhi diya: S-A-vt ke backtest
(37 % saalana) par $3 roz ke liye lagbhag $3,441 chahiye; conservative 14 % par $8,533. **$100 par ye mumkin nahi**, aur pehle forward
test se guzarna zaroori hai. Is imaandar jawab ne mission ko "jaldi amiri" se "sach dhoondo" mein badla.

## 9.3 Mobile owner controls

| action | target | rule |
|---|---|---|
| `lab_pause` / `lab_resume` | LAB-1..LAB-5 | MAIN -> 403 |
| `lab_strategy_pause` / `lab_strategy_resume` | `LAB-x:<strategy id>` | decay wali ke liye `confirm_decay` |
| `device_revoke` | ek paired device | |
| `health_check` | - | checks + cache taaza |

Flow: fresh PIN / fingerprint -> 10 minute ka control token (sirf hash database mein) -> action + `Idempotency-Key`. Had: 5 actions /
10 minute. Har action (kamyab ya mana) audit + Telegram note (bina token, bina balance).

## Khulasa (5 baatein)

1. MAIN = $100 paper, epoch 2, sirf validated strategies; abhi koi nahi.
2. NO_ELIGIBLE_STRATEGY design hai, bug nahi.
3. Har deploy ke saath MAIN aur tracker ke hash ka saboot.
4. $3 roz ka mission $100 par mumkin nahi; pehle edge sabit karna.
5. Phone se sirf LAB ke controls; MAIN par hamesha 403.

## Common mistakes / FAQ

- **"MAIN ka balance badhao, zyada trade honge?"** Trades strategy ke pass hone se aate hain, balance se nahi.
- **"Epoch 1 ke trades gayab?"** Nahi; `MAIN_WALLET#E1` mein hain.
- **"Phone se MAIN pause?"** Nahi; kill switch dashboard / Telegram se.
- **"Control token kitni der?"** 10 minute, sirf usi phone ke liye.
- **"$3 roz kab?"** Jab koi strategy saare tests aur forward test paas kare, aur tab bhi kaafi capital chahiye.
