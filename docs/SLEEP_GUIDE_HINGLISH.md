# SINDHU laptop sleep guide (1 page)

Laptop sleep local jobs ka sabse bada khatra hai: sleep mein scan, candle download aur Telegram band ho jate hain.

## Kayi din chalane ke liye power settings (Windows)
1. Charger hamesha laga rakho.
2. Settings -> System -> Power & battery -> Screen, sleep & hibernate timeouts: **Plugged in: Sleep = Never** (screen band hone do, koi dikkat nahi).
3. Power mode: **Best performance**.
4. Control Panel -> Power Options -> "Choose what closing the lid does": **Plugged in = Do nothing**. Lid band karne par sleep nahi hoga.
5. Windows Update ke baad restart ho sakta hai: Settings -> Windows Update -> Active hours set karo.
6. Bhaari apps (browser tabs, chat apps) band rakho; D: par 20 GB khali rakho.
(Yeh settings tum khud badlo; Claude Windows settings nahi chheda.)

## Zinda hai ya nahi, kaise dekhein
- Terminal/server.log ki saaf line: "SINDHU is running on port 8420" aur scan lines (time badhta rehna chahiye).
- Browser: http://localhost:8420 -> **System** page: scan ka last time pichle 2-3 minute ke andar hona chahiye.
- Task Manager mein python.exe chal raha ho.

## Restart kaise karein
- Pehle purani copy band karo: `D:\sindhu_runtime\stop_local.cmd`
- Phir **start_local.cmd** par double-click (auto-restart chahiye to `start_supervised.cmd`). Do baar mat chalao: doosri copy khud mana kar deti hai.
- Logon par apne aap chalne ke liye installer ek baar chalao (owner step): `D:\sindhu_clean\ops\windows_tasks\install_tasks.cmd`

## Sleep ke baad kya hota hai
Agla scan candles ko sirf kami wale hisse tak incremental fetch se bharta hai (poora dobara download nahi), aur same coin+direction ki entry 60 minute ke duplicate guard se dobara nahi khulti. Test: tests/test_resume_after_gap.py.
