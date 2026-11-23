# 11. R: Risk, monitoring aur reliability

## 11.1 LAB ke circuit breakers

LAB par (MAIN par nahi) teen breakers:

| breaker | kab | kya |
|---|---|---|
| Daily loss stop | din ka nuksan 5 % se zyada | us din naye trades band |
| Drawdown scaling | peak se 10 % neeche | size x0.5; 20 % par x0.25 |
| Emergency stop | owner `/lab_stop` | saare LAB entries band (`/lab_go` se wapas) |

MAIN ke liye yahi numbers sirf "shadow" mein ginte hain: "agar MAIN par hota to ye hota" ka alert, MAIN mein koi badlav nahi.

## 11.2 Decay monitor (CUSUM)

Har LAB strategy ke live paper nateeje uske backtest se milaye jaate hain. Agar lagatar kaafi bure (CUSUM > 5, kam se kam 20 trades), to
LAB mein us strategy ke naye trades ruk jaate hain aur Telegram par wajah aati hai. 19 Nov ko do strategies is tarah ruki.

## 11.3 Regime aur mausam

"Market weather" meter BTC ke trend aur volatility se batata hai: trend up, sideways, trend down, high vol. LAB ka regime gate flag ke
peeche hai (default OFF). MAIN ka apna regime gate hamesha ON.

## 11.4 Data quality

Har ghante BTC / ETH ke 1h bars check: missing bars, purana feed (> 2 ghante), ajeeb bar (high < low ya 15 % se zyada move). Masla ho to
alert aur Alerts page par entry.

## 11.5 Server ka sona aur catch-up (W1)

Free server sota hai to scans nahi hote. Ab:

- scans ke beech 25 minute se lamba farq "scan gap" ke tor par log hota hai aur alert jata hai;
- forward-test tracker ka chhoota din band candles se baad mein bhara jata hai (label "backfilled");
- paper engine purane signals dobara nahi chalata, kyunki us se MAIN / LAB mein trade der se, purani price par khulte (faisla GGM-D3).

Jagaye rakhne ke raaste `docs/KEEP_AWAKE.md` mein: paid plan (~$7 / mahina) ya free uptime ping; dono owner ke faisle.

## 11.6 Execution quality aur shadow costs

T2 aur T3 (Chapter 11) batate hain ke paper fills model ke mutabiq hain ya nahi, aur asli market mein costs kitne zyada hote.

**Asli misaal:** test mein ek LAB fill par slippage 0.05 % aur fee 0.10 % mile (model ke barabar, alert nahi); jab entry jaan-boojh kar
0.5 % door rakhi gayi to alert on hua.

## Khulasa (5 baatein)

1. Breakers sirf LAB par; MAIN ke liye sirf shadow alert.
2. Decay monitor kharab chalti strategy ko LAB mein rokta hai.
3. Data quality aur scan gaps alerts ke saath log hote hain.
4. Engine missed windows dobara nahi chalata; tracker apna din backfill karta hai.
5. Server jagaye rakhna owner ka faisla (paid plan ya ping).

## Common mistakes / FAQ

- **"Breaker ne MAIN roka?"** Nahi; MAIN par breakers shadow mein hain.
- **"Decay pause kaise hataun?"** LAB detail > members > Resume (wajah dekh kar confirm).
- **"Scan gap bura hai?"** Haan, us dauraan signal chhoot sakte hain; isliye keep-awake.
- **"Regime gate LAB par kyun OFF?"** LAB experiment hai; owner chahe to flag se on.
- **"Data quality alert ka matlab trade galat?"** Zaroori nahi; dekhne ka ishara hai.
