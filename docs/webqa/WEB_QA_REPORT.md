# SINDHU Web QA Report (WQ) — 2026-11-21
Branch: codex/trading-intelligence. Paper only. Not financial advice.

**Honesty note:** Ye run poora nahi hua. Jo maine khud dekha wahi VERIFIED hai; baaki NOT VERIFIED / BLOCKED hai.

## 1. Ek line mein result (score /10, sirf jitna dekha)
| Area | Score | Wajah |
|---|---|---|
| Teacher impression | 5/10 | Live login page sundar hai (3D sphere) par ek line nahi batati SINDHU kya hai; live `/` par seedha plain "Not found" 404. |
| New user ease | NOT VERIFIED | Wallet journey nahi chali. Local par pehli baar "Welcome" tour aata hai (accha). |
| Correctness of numbers | NOT VERIFIED | Local DB khaali tha; screen-vs-API compare nahi hua. 35 pages par NaN/undefined/Infinity nahi mila. |
| Mobile (360px) | 8/10 | 35 pages par sideways overflow nahi; ~15% clickable elements 44px se chhote. |
| Safety basics | 7/10 | Bina login API 401, cookie HttpOnly, live par CSP + X-Frame-Options; local par security headers nahi; live par HSTS nahi dikha. |

## 2. Count (page-level, element-level nahi)
✅ 70 page-loads (35 pages x desktop/mobile) bina 500/NaN/overflow | ⚠️ 8 | ❌ 1 | 🔘 0 | ⏭️ danger buttons (jaan-boojh kar) | ❓ baaki sab

## 3. Teacher ne kya dekha (live site, pehli visit)
- `https://sindhu-cloud-1.onrender.com/` → plain "Not found" (HTTP 404), title khaali, favicon nahi. ❌
- `/login` → animated sphere + "Sign in"; koi tagline, koi "paper trading / no real money" label nahi. ⚠️
- Login page browser mein ~7–9 s mein load hua (cold start alag note; /health 0.6–0.8 s).
- Impress: look and feel, security headers, password "Show" toggle, "Password bhool gaye?" link.
- Confuse: pehli screen par kuch samajh nahi aata; "AUTHORIZED ACCESS ONLY" bina context.
- Doubt: root par 404; neeche build-id jaisa text dikhta hai.
- Mobile 360px: login page par overflow nahi.

## 4. Naye user ka safar — NOT VERIFIED
Prompt ka "wallet basic→advanced" flow is branch mein us naam se nahi hai (Paper Trading, Challenge Mode, Practice Mode hain). Inke create-forms maine nahi chalaye. Koi QA-TEST wallet nahi bana.
Local login (VERIFIED): khaali fields → "Please fill out this field"; galat password → "Incorrect username or password."; sahi login → dashboard. Logout / back-button / refresh test nahi kiya.

## 5. Page-by-page (local, isolated, khaali DB; sirf page load, buttons nahi dabaye)
35 pages — ceo, home, compare, backtesting, backtest_history, pipeline_history, web_sourced_strategies, knowledge, market, data, strategies, sindhu_strategy, knowledge_compiler, ai_center, clarification_center, paper_trading, telegram_dashboard, signal_tracker, challenge_mode, external_signals, practice_mode, risk_department, strategy_lifecycle, evolution, evolution_history, self_learning, strategy_lab, reports, memory_core, control_center, live_logs, project_status, incidents, settings, configuration_panel → ✅ load, koi 500, koi console error, koi NaN.
Raw: `raw/sweep.json`, screenshots `raw/d_*.png` / `raw/m_*.png`. `how_to_trade` aur `concepts` (external pages) ❓ nahi kholay.

## 6. Top problems
1. ❌ Live `/` = 404 "Not found". Fix: root par landing ya redirect /login. Evidence `raw/live_status.txt`, `raw/live_d_root.png`.
2. ⚠️ Slow content render (khaali local DB): paper_trading ~17 s, compare ~14 s, ceo ~11 s, home ~6 s; strategy_lifecycle 15 s tak khaali. Repeat: `#paper_trading` kholo, #content text aane tak time naapo. Fix: loader/skeleton, kam parallel calls.
3. ⚠️ Live login par "SINDHU kya hai" + "paper trading / no real money" disclaimer nahi.
4. ⚠️ Local server par CSP / X-Frame-Options / nosniff nahi (live par hain).
5. ⚠️ Live par HSTS header nahi dikha.
6. ⚠️ Mobile: ~15% interactive elements < 44px.
7. ⚠️ Local `/static/index.html` bina login 200 (sirf shell; data API 401). Live par 404.
8. ⚠️ Safe-start mode fresh DB par tables nahi banata → har API 500. Fix: "setup needed" friendly message.

## 7. Number mismatches — NOT VERIFIED (khaali DB)

## 8. Mobile / dark / light / speed
Mobile overflow nahi. Dark default dikha; light mode test nahi ❓.

## 9. Security basics
| Check | Result |
|---|---|
| API bina token (/api/nav, /home, /paper-trading/*, /settings) | PASS 401 local + live |
| Unknown API path | PASS (no stack trace) |
| Login cookie flags | PARTIAL: HttpOnly + SameSite=lax; Secure live par NOT VERIFIED |
| CSP / X-Frame-Options | live PASS, local FAIL |
| nosniff, referrer-policy, permissions-policy | live PASS |
| HSTS | live FAIL (nahi dikha) |
| Secrets in app.js | PASS (koi literal key nahi) |
| Guest cannot reach owner pages / other users' data | NOT VERIFIED |
| Wrong-password rate limit | NOT VERIFIED |

## 10. NOT tested aur kyun
- Wallet create/edit/validation/advanced, charts/range buttons, har button click, offline/throttle, light mode, keyboard/a11y, logout/back-button: time/context khatam.
- Live site par login/writing: jaan-boojh kar nahi (read-only rule).
- ⏭️ Skipped-on-purpose: Kill switch, reset-balance, delete/wipe, run-tick-now, cloud-sync import, deploy.
- MAIN_WALLET / tracker md5: BLOCKED — INDEX.md, GGM_STATE.md, NX_STATE.md is checkout mein nahi; mera local server production se juda hi nahi.
- Telegram: notify.py / tg_send.py is checkout mein nahi → BLOCKED.
- APK/Flutter: scope se bahar.

## 11. QA-TEST wallets: koi nahi bana. Local test data sirf temp folder mein; QA login `.env.qa` (gitignored) mein.

## 12. Baseline vs after: MAIN md5 / tracker md5 / LAB count — NOT VERIFIED (production touch nahi hua, par proof nahi).

---
## Update 2 — Challenge Mode (wallet jaisa form: label, start $, target $), LOCAL isolated server only
Ye "wallet" ka sabse nazdeeki feature hai. Maine khud chalaya (VERIFIED):
- ✅ Basic: `QA-TEST-20261121-1`, $1000 → $2000 ban gaya, list mein dikha, "7 days left", "Current: $1000 (0%)", koi NaN nahi. Samjhane wala Hinglish note bhi hai ("koi guarantee nahi").
- ✅ Letters number field mein type hi nahi hote (browser rok deta hai, min 0.01).
- ✅ Empty, zero, negative, bahut bada number, 300-char naam, emoji/`<b>` wala naam: koi challenge nahi bana (reject hue). Exact error message maine capture nahi kiya ❓.
- ⚠️ Target < start (start $1000, target $500) ban gaya aur "Ahead of pace" dikhaya — galat. Fix: target > start check.
- ⚠️ Same naam (`QA-TEST-20261121-1`) do baar ban gaya (duplicate allowed). Fix: duplicate warning ya unique naam.
- ⚠️ Max 3 challenges ke baad form chup-chaap gayab ho jaata hai; sirf upar "up to 3" likha hai, form ki jagah koi "limit reached" message nahi mila.
- ⚠️ Page auto-refresh se form ka button DOM se hat jaata hai (click "not stable") — typing ke beech form reset ho sakta hai. Hans-click (double-click) test aur refresh-during-save ❓ clean nahi hua.
Cleanup: app ke apne **Archive** button se 3 QA-TEST challenges archive kiye; list ab khaali (0). Kuch delete SQL nahi chali.
Naye issues top list mein jodo: #9 target<start accepted (⚠️), #10 duplicate name (⚠️), #11 limit-reached message nahi (⚠️).
Abhi bhi NOT VERIFIED: Practice Mode / Paper Trading forms, chart range buttons, light mode, keyboard/a11y, har button, logout/back-button, MAIN/tracker md5, Telegram.
