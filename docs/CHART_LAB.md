# Chart Lab (SHADOW) - owner guide (Hinglish) - 21 Nov 2026

**SHADOW - signals only, no trades.** Chart Lab sirf dikhata aur likhta hai. Ye koi order, paper trade ya wallet nahi banata. MAIN aur LAB wallets ko nahi chhoota.

## Kahan hai
Web dashboard > **Advanced (More) > Research > Chart Lab (shadow)**. Sirf owner login par. Web demo mein nahi hai (demo alag app hai, uska is module se koi route nahi).

## Page par kya hai
1. **Tabs 1d / 4h / 1h / 15m** + coin chunne ka box + **Full screen** button. Phone (360 px) par bhi chalta hai: chart upar, checklist/scanner neeche.
2. **Chart** (TradingView Lightweight Charts 4.2.3, Apache-2.0; neeche attribution link hai). Sirf **band (closed) candles**. Overlays: nearest support/resistance, khuli Order Block (OB) aur Fair Value Gap (FVG) zones, liquidity sweep aur directional candle-pattern ke arrows.
3. **Checklist** (Hinglish): trend, S/R paas?, sweep, OB/FVG zone, candle pattern, aur "rule ka signal + fees ke baad RR >= 2". Verdict: `SIGNAL` / `WAIT` / `KOI SIGNAL NAHI`.
4. **Scanner**: pehle 8 coins x (1h, 4h). "Abhi scan" dabao; background mein chalta hai, page khud refresh leta hai.
5. **Shadow log**: scanner jo signal dekhta hai wo table `chartlab_shadow` mein likha jaata hai (RLS ON, koi public grant nahi). Baad mein outcome (target / stop / time) apne aap bhar jaata hai.

## Repaint kyun nahi hota
Detectors (School ke frozen concepts) sirf band candles dekhte hain. Har annotation ka `confirmed_at` hota hai (jis candle ke close par wo pakka hua). Test `tests/test_chartlab.py::test_no_repaint_*`: pehli 600 candles par chalaya, phir 900 par: sweep, OB, FVG, candle pattern aur regime ke jo annotations 600 par confirm ho chuke the, **bilkul wahi** (id, side, shuru, prices, confirmed_at) 900 par bhi mile. Signals ka entry/stop/target bhi nahi badla.
**Ek sach baat:** Support/Resistance levels har naye touch par dobara cluster hote hain, isliye pichhle din ke S/R ka level aaj thoda alag ban sakta hai. Isiliye Chart Lab S/R ko sirf **"abhi ke levels"** ki tarah dikhata hai (history mein nahi), aur S/R ko no-repaint test se bahar rakha hai.

## Signal ek candle late kyun
Signal ke liye "entry candle" (decision ke agli candle) bhi band honi chahiye, isliye signal decision candle ke ek candle baad dikhta hai. Ye jaan-boojh kar hai (look-ahead nahi).

## Numbers kaise padhein
* R = fees (0.1 % har side) aur slippage (0.05 % har side) ke **baad**.
* **30 se kam band signals = "bahut kam"**: warning dikhti hai, nateeja bharose layak nahi.
* MAIN / LAB / forward / shadow hamesha alag rakhe jaate hain: shadow ke numbers kisi wallet mein nahi jode jaate.

## Flags (Render > Environment ya `grand_flags`)
| Flag | Default | Matlab |
|---|---|---|
| `chartlab_shadow` | ON | page + shadow log (sirf padhna / likhna) |
| `chartlab_autoscan` | OFF | har ghante background scan free server par (network + memory lagti hai); ON karne se pehle docs/RELIABILITY.md padho |

Band karna: `SINDHU_FLAG_CHARTLAB_SHADOW=off`. Table hatana (rollback): `sql/nx_chartlab_rollback.sql`.

## Limits (imaandari se)
* Candles exchange se live aate hain (cloud ke paas history table nahi), isliye range exchange jitni deta hai utni (600 candles view, scan mein 500).
* Ye research tool hai, kamai ka daava nahi. Shadow log ke 30+ band signals aur forward din jama hone se pehle koi nateeja mat nikalo.
