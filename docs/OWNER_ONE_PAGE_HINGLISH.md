# SINDHU: Claude ke bina kaise chalao (ek page)

**Yaad rakho:** yeh sirf PAPER TRADING hai. Koi real paisa nahi lagta, koi real order nahi jata.

## Roz 2 minute
1. Phone par kholo: https://sindhu-cloud-1.onrender.com/health. Ab yeh sirf `{"status":"ok"}` dikhata hai (privacy, Login V3) - itna dikhe to server zinda hai.
2. Detail chahiye: pehle dashboard mein login karo, phir https://sindhu-cloud-1.onrender.com/health/details kholo (ab bina login ke nahi khulta).
   - `engine_running` = `true` hona chahiye.
   - `trading` = `enabled` hona chahiye.
   - `self_check.ok` = `true`.
   - `candles.stale` = 0 ya chhota number.
3. Dashboard (login) → **Home** = MAIN_WALLET: balance, aaj ka P&L, open trades, system health.
4. UptimeRobot app/website: monitor **Up** (green) ho.

## Hafte mein ek baar (Monday)
- Dashboard → Home → "Last 5 wallet events" padho.
- Laptop par `D:\sindhu_backups\BACKUP_LOG.md` kholo: is hafte ki line mein `restore exit 0` ho.
- Agar tasks install kiye hain: `D:\sindhu_runtime\tasks\logs\` mein koi "error" to nahi.

## Alert ka matlab
| Alert / dikhe | Matlab | Kya karo |
|---|---|---|
| Banner: **KILL SWITCH ON** | Naye trade band (purane trade apne stop/target ke saath chalte rahenge) | Theek lage to banner mein **Resume** → confirm |
| Home: "Daily loss limit hit" | Wallet aaj 5% se zyada neeche gaya, aaj naya trade nahi | Kuch nahi; agle UTC din khud reset |
| "Data purana" (laal dot) | Exchange se taaza candle nahi aayi | 15 min ruko; zyada der rahe to Render logs dekho |
| `trading: disabled_config_error` | Koi setting galat save hui, naye trade band | Dashboard → Settings mein galat value theek karo |
| "strategy auto-paused for the wallet" | Strategy 20+ trade ke baad lagatar haar rahi thi | Kuch nahi zaroori; research book chalta rahega |

## Cloud band / so raha ho
1. `/health` 1 minute tak jawab na de → free plan so gaya. 1–2 minute mein jaag jata hai (UptimeRobot har 5 min jagata hai).
2. 10 minute tak bhi nahi → https://dashboard.render.com → Sindhu-cloud--1 → **Logs** → laal "Error" lines dekho.
3. Deploy ke baad kharab hua → `docs/ROLLBACK.md` (Render → Events → pichla Live deploy → Rollback).

## Laptop wala app (local)
- Chalao: `D:\sindhu_runtime\start_local.cmd` (double-click). Window mein dots aate hain (pehli baar ~1 minute), phir likha aata hai
  **"SINDHU running at http://127.0.0.1:8420"** aur browser khud khul jata hai. Window khuli rakho; band karoge to app band.
- Agar nahi chala: window mein **"SINDHU did NOT start. Reason: ..."** saaf shabdon mein likha hoga (jaise port busy, package missing).
  Wahi reason padho; aksar `D:\sindhu_runtime\stop_local.cmd` chala kar dobara start karna kaafi hai.
- Laptop wala app hamesha laptop ka apna database (SQLite) use karta hai, Neon ka nahi - Neon band ho tab bhi khulta hai.
- Band: `D:\sindhu_runtime\stop_local.cmd`. Browser: http://127.0.0.1:8420.
- Laptop on hote hi khud chale: `ops\windows_tasks\install_tasks.cmd` ek baar chalao (task "Local app at logon").
- Sleep: Settings → System → Power → "When plugged in, put my device to sleep after" = **Never** (jab SINDHU chalana ho).
  Lid band karne par bhi chale: Control Panel → Power Options → "Choose what closing the lid does" → plugged in = **Do nothing**.

## Login nahi ho raha
- Username `owner` + Render par set `DASHBOARD_PASSWORD` se login karo (Render -> Environment se set/badlo, phir 2-3 min ruko).
- Password bhool gaye: **login page par ab koi "forgot password" nahi hai** (jaan-boojh kar, taaki bahar wale ko kuch pata na chale).
  Reset sirf laptop se: `D:\sindhu_venv_stable\Scripts\python.exe -m tools.reset_dashboard_user --list` (username), phir
  `--reset <naam>` (naya password). Cloud ke liye `--cloud` bhi lagao. Poori steps: docs/OWNER_TODO.md.

## Kill switch (emergency)
Dashboard ke upar banner mein laal **Kill switch** button → "Stop new entries" → confirm. Wapas: **Resume** → confirm.
Telegram se bhi (sirf tumhari private chat se, agar `OWNER_CHAT_ID` set hai): `/pause` aur `/resume`.

## Kabhi mat karo
- Real exchange ki trading API key kahin mat daalo.
- `SINDHU_PUBLIC_SIGNALS` tab tak mat lagao jab tak koi strategy ROBUST na ho aur forward test pass na kare.
- Tokens ya password kisi chat ya screenshot mein mat bhejo.

## Naya dashboard (V2)
- **Login:** username `owner` + Render ka `DASHBOARD_PASSWORD`, ya purana account. 3 galat try ke baad thoda rukna padta hai.
  12 ghante use na karo to dobara login. Password reset sirf laptop CLI se (upar "Login nahi ho raha" dekho).
- **Pages:** Home (wallet, equity, aaj ka P&L), Trades (open, band, journal, skip), Strategies (badge + wallet status), Backtests
  (verdict ka matlab + charts), Settings (har setting ka range; risk barhane par pehle poochta hai), System (server ki sehat).
- **Purana dashboard:** menu "More / Legacy" ya seedha `/legacy`. Kuch bhi delete nahi hua.
- **System page kaise padho:** Trading `enabled` = theek. Memory 450 MB se kam = theek. "Database round trip" ~47 ms (Oregon -> Ohio).
  "Data purana" zyada ho to scanner abhi us coin tak nahi pahuncha; agar ghanton tak zyada rahe to mujhe batao.
- Keyboard: Ctrl+K se koi bhi page/coin/strategy kholo; `?` se shortcuts.

## Naya login (Login V3, 7 Nov 2026)
- Pehli baar (har browser session mein ek baar) ~6 second ka intro: neeli chamakti "core" sphere, neeche start-up lines, phir
  bada **SINDHU**, "Core online" aur **Enter ->** button (Enter key bhi chalti hai). "Skip intro" se seedha login.
- Phir sphere side mein (phone par upar) chali jati hai aur login card aata hai: "Restricted system", Username, Password (Show/Hide),
  Caps Lock warning, "Sign in". Galat password par hamesha ek hi message: "Incorrect username or password."
- Login page par trading, coin, wallet, market waghaira ka koi zikr nahi - bahar wale ko pata nahi chalta yeh kya system hai.
- Animation kam karni ho (Windows Settings -> Accessibility -> Visual effects -> Animation effects OFF): intro nahi aata, sphere ruki hui.
- Login: `owner` + Render ka `DASHBOARD_PASSWORD`, ya saved account - dono pehle jaise chalte hain.
