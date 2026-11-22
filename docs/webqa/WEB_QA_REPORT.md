# SINDHU Web QA Report (WQ + WQ-2) — 2026-11-21
Branch: codex/trading-intelligence (kabhi main par nahi, push nahi hua). Paper only. Not financial advice.
Jo maine khud dekha wahi VERIFIED hai. Baaki NOT VERIFIED / BLOCKED likha hai.

> **Pehle ki galti sudhaari:** Update 2 mein maine likha tha ki bahut bada number, 300-akshar ka naam aur emoji/`<b>` naam "reject" hue. Ye **galat** tha (3-challenge limit ki wajah se mujhe sahi dikh nahi raha tha). Naye test mein ye teeno **ban gaye** — neeche sahi result hai.

## ⚠️ Bugs jo owner ko turant dekhne chahiye
1. **Live `/` = 404 "Not found"** — teacher ko toota hua site dikhega. (live)
2. **Double-click "Start Challenge" = 2 challenge ban jaate hain**, aur isse "max 3" ki limit bhi toot jaati hai (list mein 4 dikhe).
3. **Target galat ho to bhi challenge ban jaata hai:** target khaali → "$1000 → $0 … Ahead of pace"; target start se kam ($1000 → $500) → "Ahead of pace". Galat hisaab dikhta hai.
4. **Form unstable:** page apne aap refresh hota hai, form button DOM se hat jaata hai, typing beech mein reset ho sakti hai; limit (3) lagne par form gayab ho jaata hai.
5. CRITICAL: **koi nahi mila.** MAIN wallet aur tracker ka md5 baseline se bilkul same hai.

## 1. Scores (/10)
| Area | Score | Wajah |
|---|---|---|
| Teacher impression | 5 | Live login sundar hai par SINDHU kya hai likha nahi; live `/` 404. |
| New user ease | 6 | Local par welcome tour, Hinglish explain-notes accha; par forms ke galat-input checks kamzor, UI mein Logout button nahi. |
| Correctness of numbers | 4 (adhoora) | Galat target par "Ahead of pace"; `$1e+21` jaisa ganda format. Charts/screen-vs-API compare NOT VERIFIED (local DB khaali). NaN/undefined kahin nahi mila. |
| Mobile (360px) | 8 | 35 pages par overflow nahi; ~15% elements < 44px. |
| Light/dark | 8 | Dono mode mein 70 page-loads saaf. |
| Safety basics | 7 | API bina login 401, cookie HttpOnly, live par CSP/XFO; local par headers nahi, live par HSTS nahi dikha. |

## 2. Count (page-level + Challenge/Practice/Paper checks)
✅ ~190 (70 dark + 70 light page-loads, 9 Paper Trading tabs, login, keyboard, md5, headers…) | ⚠️ 14 | ❌ 3 (live 404, double-click duplicate, galat target accepted) | 🔘 0 | ⏭️ 6 danger buttons | ❓ baaki (neeche "NOT tested")

## 3. Teacher ne kya dekha (live, `https://sindhu-cloud-1.onrender.com`)
- `/` → plain "Not found" (404), title khaali, favicon nahi. ❌
- `/login` → animated sphere + "Sign in", "Show" toggle, "Password bhool gaye?" link. Koi tagline, koi "paper trading / no real money / not financial advice" label nahi. ⚠️
- Load: browser mein ~7–9 s (cold start alag); /health 0.6–0.8 s.
- Impress: look, security headers (CSP, X-Frame-Options, nosniff, referrer-policy, permissions-policy).
- Confuse: pehli screen par kuch samajh nahi aata; "AUTHORIZED ACCESS ONLY".
- Doubt: root 404; neeche build-id jaisa text.
- Mobile 360: login par overflow nahi.
- Live par login/writing nahi kiya (read-only rule), isliye andar ke pages live par ❓.

## 4. Naye user ka safar (LOCAL isolated server; QA-TEST naam; app ke Archive button se cleanup)
Prompt ka "wallet" is branch mein **Challenge Mode** (label, start $, target $) ke roop mein hai. Practice Mode ek hypothetical-trade evaluator hai; Paper Trading engine/settings alag.
**Challenge Mode (VERIFIED, exact message):**
| Input | Kya hua | Normal insaan samjhega? |
|---|---|---|
| Sab khaali | Screen par "Could not start challenge" + kaccha `{"detail":"start_amount must be positive"}` | ⚠️ raw JSON dikha; theek se likho: "Start amount daalo" |
| Start/Target 0 ya negative | Browser ka "Value must be greater than or equal to 0.01." ; challenge nahi bana | ✅ |
| Letters | Number field mein type hi nahi hote | ✅ |
| Target khaali (start 1000) | **Ban gaya**: "$1000 → $0 … Ahead of pace" | ❌ |
| Target < start (1000 → 500) | **Ban gaya**: "Ahead of pace" | ❌ |
| Bahut bada (1e21 → 1e30) | **Ban gaya**, "$1e+21 → $1e+30" dikha | ⚠️ ganda format, koi upper limit nahi |
| 300-akshar ka naam | **Ban gaya** (308 akshar saved) | ⚠️ koi length limit nahi; lamba text se sideways scrollbar (~1036px window par dikha) |
| Naam `QA-TEST-🚀<b>x</b>` | Ban gaya; `<b>` ko text ki tarah dikhaya (escape hua), emoji theek | ✅ (XSS nahi) |
| Same naam do baar | Dono ban gaye | ⚠️ |
| Double-click Save | **2 challenge ban gaye**, limit 3 bhi toot gayi (list mein 4) | ❌ |
| 3 challenge ke baad | "Maximum 3 active challenges reached -- archive one to start another." likha aata hai, par form gayab (aur ye line scroll mein neeche) | ⚠️ |
| Back beech form mein | Bhara hua naam/start khaali ho gaya | ⚠️ (chhota) |
| Refresh | Form khaali, hash same | ✅/⚠️ |
Steps to repeat (double-click bug): Challenge Mode kholo → label `QA-TEST-x`, start 1000, target 2000 → "Start Challenge" par fast double-click → 2 same challenge. Expected: ek hi. Fix: pehli click par button disable karo / server par duplicate roko.
Steps (target bug): start 1000, target khaali ya 500 → Start. Expected: error "Target start se bada hona chahiye". Fix: server aur form dono mein `target > start` check.
**Practice Mode:** "Strategy" dropdown mein "No strategies yet" jabki CEO page "75 saved" dikhata hai → ⚠️ (andar ka data alag source se?). Isliye Evaluate kabhi chala nahi; har galat input par ek hi message "Pick a strategy and enter a valid entry price and stop-loss." (✅ friendly, par specific nahi). Naya trade nahi khula.
**Paper Trading:** 9 tabs (Overview, Groups, Live Positions, Recent Decisions, Analytics, Challenge, Portfolio & Risk, Trade History, Settings) ✅ sab khulte hain, NaN/undefined nahi. Settings (25 inputs) ko maine **badla nahi** (safety-gate ke paas hai) ⏭️.
Cleanup: sab QA-TEST challenges app ke Archive se archive; list = 0. (Local isolated DB, production nahi.)

## 5. Page-by-page (35 hash routes + 9 Paper tabs)
Dark 1280, dark 360, light 1280, light 360 — sab pages: ✅ koi 500, koi console error (sirf local par favicon 404), koi NaN, koi sideways overflow. Evidence: `docs/webqa/RESULTS.jsonl`, local screenshots (gitignored). Kuch pages bahut der se render: paper_trading ~17 s, compare ~14 s, ceo ~11 s, home ~6 s (khaali local DB par). ⚠️
Buttons: har page ke har button ko maine nahi dabaya ❓ (35 pages x ~50 buttons). Dabaye/test kiye: Challenge form, Archive, Practice Evaluate, 9 Paper tabs, tour Skip, theme toggle, Tab-key walk.
⏭️ Jaan-boojh kar nahi: Start Engine, Stop Engine, Run One Tick Now, Scan This Coin Now, Reset Balance, 🛑 EMERGENCY STOP (Kill switch), Settings save, cloud-sync import.

## 6. Top problems (severity ke hisaab se)
1. ❌ Live `/` 404.
2. ❌ Double-click duplicate + cap bypass (Challenge).
3. ❌ Target khaali/kam accept, galat "Ahead of pace".
4. ⚠️ Form auto-refresh se reset / form gayab.
5. ⚠️ Slow render (11–17 s) kuch pages par.
6. ⚠️ UI mein **Logout button nahi** (sirf `/api/auth/logout` hai). Logout ke baad API 401 ✅, par Back dabane par dashboard ka khaali shell dikhta hai (data nahi, par login par redirect nahi).
7. ⚠️ Raw JSON error text "Could not start challenge {detail…}".
8. ⚠️ Koi upper limit nahi: 1e21 amount, 300-akshar naam; `$1e+21` format.
9. ⚠️ Same naam duplicate allowed.
10. ⚠️ Live login par "SINDHU kya hai" + paper-trading disclaimer nahi.
11. ⚠️ Practice Mode "No strategies yet" vs CEO "75 saved".
12. ⚠️ Local par security headers nahi; live par HSTS nahi.
13. ⚠️ Mobile par ~15% tap targets < 44px; search box par focus ring nahi; bell button ka label badge number ("1") ban jaata hai.
14. ⚠️ Safe-start fresh DB par tables nahi banata → har API 500 (setup message chahiye).
15. ⚠️ Local `/static/index.html` bina login 200 (sirf shell).

## 7. Number mismatches
Screen-vs-API 3-number compare + charts + range buttons: **NOT VERIFIED** — local DB mein koi trade/balance nahi (sab $0), isliye chart khaali. Jo maine API se match kiya: Challenge list ke naam/count (screen = API) ✅, "Current: $1000" start ke barabar ✅.

## 8. Mobile / dark / light / speed
Mobile 360: koi overflow nahi. Light aur dark dono saaf. Keyboard: Tab order sahi (sidebar → menu → pages), focus ring dikhta hai (sirf search box par nahi), `lang="en"`, images mein alt, inputs ke labels ✅. **Offline test (VERIFIED, 22 Nov):** network band karke page badla → screen par "Failed" aaya, par upar ka badge phir bhi "online" dikhata raha ⚠️ (jhoota bharosa; offline hone par badge badalna chahiye). **Session expiry beech page mein (VERIFIED):** cookie hata di → 6 sec tak page wahi raha, "OK / online" dikhta raha, na login par bheja, na koi message ⚠️. Slow-network throttle aur rapid-click: ❓. Tour (6-step) har fresh load par fir aata hai (⚠️ chhota).

## 9. Security basics (read-only)
| Check | Result |
|---|---|
| API bina token (/api/nav, /home, /paper-trading/*, /settings) | PASS 401 local+live |
| Unknown API / 404 page | PASS (stack trace nahi) |
| Cookie flags | PARTIAL: HttpOnly + SameSite=lax; Secure live par NOT VERIFIED |
| Logout → API 401 | PASS |
| `<b>` naam escape (XSS) | PASS |
| CSP / X-Frame-Options | live PASS, local FAIL |
| nosniff / referrer / permissions-policy | live PASS |
| HSTS | live FAIL (dikha nahi) |
| app.js mein secrets | PASS |
| Guest/demo owner pages tak nahi pahunch sakta | NOT VERIFIED (guest account nahi mila) |
| Wrong-password rate limit | NOT VERIFIED |

## 10. NOT tested aur kyun
Live par login/writing (read-only rule + test user nahi) • har button (sirf upar likhe wale) • charts/range/tooltip/zoom + numbers vs API (khaali DB) • slow-network throttle / rapid-click • Settings edit • guest/demo web • APK/Flutter (scope se bahar) • live ka teacher-navigation login ke andar.

## 11. QA-TEST items aur cleanup
Sirf local isolated server (temp DB) par ~12 QA-TEST challenges bane; sab app ke **Archive** se archive, active = 0. Production/Supabase par kuch nahi banaya, kuch delete nahi kiya.

## 12. Baseline vs after (read-only SELECT, 2026-11-21)
| Item | Baseline (GGM_STATE) | Ab | Result |
|---|---|---|---|
| MAIN wallet_positions md5 | 8a63edc101a2311a7948351a8bff81fc (66 rows, 0 open) | 8a63edc101a2311a7948351a8bff81fc (66 rows, 0 open) | ✅ same |
| S-A-vt tracker rows ≤ 2026-11-19 md5 | 5d87d9daa61222f606d38c36be0715bf (6 rows) | 5d87d9daa61222f606d38c36be0715bf (6 rows) | ✅ same |
| Tracker total | 12 rows (20 Nov) | 18 rows (last 21 Nov) | tracker khud roz 6 rows jodta hai ✅ |
| LAB trade count | — | NOT VERIFIED |
Method: `md5(string_agg(row::text,'|' order by id))` (wallet_positions) aur `order by day,key` (p13_shadow) — pehle se likhe baseline se milaya (ye hi formula match hua). Maine sirf SELECT chalaye. MAIN cash 100/epoch 2 alag se ❓.

## 13. Delivery
Telegram BLOCKED (token/chat id nahi); exact steps `docs/OWNER_TODO.md` mein. Short summary text + report zip (5.5 KB, HTML) `D:\SINDHU_HUB\_outbox` mein queue hain (queued 22 Nov 08:42); credentials aate hi `tg_send.py --flush` se chale jaayenge. Local server ab band kar sakte ho; test data sirf temp folder mein.
