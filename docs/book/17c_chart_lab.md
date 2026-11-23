# Chart Lab: chart par concepts, sirf shadow mein

Chart Lab web dashboard ka naya page hai: **Advanced > Research > Chart Lab (shadow)**. Iska ek hi kaam hai: School ke pakke concepts ko band (closed) candles par dikhana, ek Hinglish checklist dena, kai coins ek saath scan karna aur jo signal bane use likh kar rakhna. **Koi order, koi paper trade, koi wallet nahi.** Page par hamesha likha rehta hai: *SHADOW - signals only, no trades*.

## Kyun banaya

School chart pehle se tha, lekin do sawal baaki the: (1) "abhi, is candle par, kya hai?" ek nazar mein, aur (2) "agar hum in signals ko likhte jaate to baad mein kya nikalta?". Dusre sawal ka jawab sirf waqt aur likhe hue record se milta hai. Isliye shadow log banaya: scanner jo signal dekhta hai wo `chartlab_shadow` table mein jata hai (RLS ON, public roles ko koi right nahi), aur baad mein target / stop / time-exit se uska result khud bhar jata hai.

## Page par kya hai

1. **Tabs 1d / 4h / 1h / 15m** aur coin chunne ka box. **Full screen** button. 360 px ke phone par bhi chalta hai: chart upar, checklist aur scanner neeche.
2. **Chart** (TradingView Lightweight Charts, Apache-2.0, chart ke neeche credit link). Overlays: sabse paas ke support/resistance levels, khuli Order Block aur Fair Value Gap zones (sirf paas ki 5-5), liquidity sweep aur candle pattern ke arrows.
3. **Checklist**: trend, S/R paas?, sweep, zone, candle pattern, aur "rule ka signal + fees ke baad RR 2 ya zyada". Neeche verdict: SIGNAL, WAIT ya KOI SIGNAL NAHI.
4. **Scanner**: pehle 8 coins ke 1h aur 4h. Ek coin fail ho to baaki chalte rehte hain.
5. **Shadow log**: signal, entry, stop, target, net RR, haal (open / target / stop / time / wait) aur R.

## Repaint kyun nahi hota (aur ek sach)

Detectors sirf band candles dekhte hain. Har annotation ka `confirmed_at` hota hai: jis candle ke close par wo pakka hua. Test: 900 candles mein se pehli 600 par chalaya, phir saari 900 par. Jo sweep, order block, FVG, candle pattern aur regime 600 par confirm ho chuke the, wo 900 par **bilkul wahi** mile (id, side, shuru, prices, confirmation). Signals ka entry, stop, target bhi nahi badla.

**Sach:** support/resistance levels ek cheez hain jo nahi tikti: har naye touch par levels dobara jodte (cluster hote) hain. Hamare test mein 26 mein se 3 levels baad ke run mein alag nikle. Isliye Chart Lab S/R ko sirf "abhi ke levels" ki tarah dikhata hai, history mein nahi, aur no-repaint ke daave mein S/R shamil nahi.

Signal ek candle late dikhta hai: entry candle (decision ke agli) bhi band honi chahiye. Ye jaan-boojh kar hai, look-ahead se bachne ke liye.

## Numbers ka matlab

* R = fees (0.1 % har side) aur slippage (0.05 % har side) ke **baad**.
* **30 se kam band signals = bahut kam**: page par warning aati hai. Pehle scan par 17 band signals the, jinmein win rate 17.6 % aur ausat -0.45 R tha: ye 30 se kam hain, to is se koi nateeja nahi nikalta.
* MAIN, LAB, forward test aur shadow ke numbers kabhi mix nahi hote.

## Flags aur rollback

| flag | default | matlab |
|---|---|---|
| `chartlab_shadow` | ON | page aur log |
| `chartlab_autoscan` | OFF | har ghante background scan (free server par network aur memory lagti hai) |

Band karne ke liye `SINDHU_FLAG_CHARTLAB_SHADOW=off`. Table hatana: `sql/nx_chartlab_rollback.sql` (sirf ye ek table). Ye page web demo mein nahi hai.

## Khulasa

Chart Lab ek dekhne aur likhne ka tool hai, kamai ka wada nahi. Pehle se likhe hue naye test (docs/research) ka jawab chahe "koi edge nahi" ho, shadow log tab bhi sach batata rahega ki chart ke signals fees ke baad kitna chalte hain.
