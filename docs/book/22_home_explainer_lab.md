# 22. Home par "kyun idle?" aur performance strip (Master Run P6)

## 22.1 Safar
Owner ko Home par sawal tha: "MAIN_WALLET mein 0 trades kyun?" Jawab pehle sirf logs mein tha. P6 ne use Home par ek card bana diya.

## 22.2 Features A to Z
- **Card "Why does MAIN_WALLET have 0 trades?":** pichhle 3 din ki journal wajahen ginta hai (long-only, auto-paused, market regime, safety brake ...). Ginti hamesha poori jodti hai; anjaan wajah `OTHER` mein jaati hai.
- Agar journal padhi na jaye to likhta hai **NOT VERIFIED**, koi number nahi dikhata.
- **Edge card:** ab "Aakhri scan" ka waqt bhi dikhata hai.
- **Strip:** Aaj, Kal, 7 din, 15 din, 1 mahina; Win %, PnL, RR ke saath arrow (pichhle barabar period se). MAIN, LAB aur forward test alag rows hain; kahin mila-jula balance nahi.
- Endpoint: `GET /api/v6/ggm/why-idle` (sirf owner, sirf padhna).

## 22.3 Example
Teen din mein 40 candidates aaye; 25 "long-only" ki wajah se, 10 "market regime" se, 5 "OTHER". Card teeno ginti dikhata hai: 25 + 10 + 5 = 40.

## 22.4 Paanch baatein
1. Idle hona kharabi nahi, safety hai.
2. Wajah ki ginti hamesha poori jodti hai.
3. Journal na padh payein to "NOT VERIFIED".
4. Scorecard dobara chalane par wahi nateeje (0/45 pass).
5. Browser mein card sirf mock data se dekha gaya (UNVERIFIED asli data par).

## Common mistakes / FAQ
- **"Card kyun khali?"** Demo mein fixtures dobara banane padte hain: `python scripts/demo/gen_empty_fixtures.py` (merge ke baad).
- **"Lab wallets kahan?"** Research wallets (P7) abhi baaki hain; ye chapter unke baad badhega.
