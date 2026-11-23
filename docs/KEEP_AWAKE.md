# Server ko jaga rakhna (GGM W2)

Render ka free plan 15 minute khaali rehne par server ko sula deta hai. Jaagne mein 20-60 second lagte hain, aur sote waqt scans nahi hote.
Ab ye gaps "Alerts & Errors" page par dikhte hain (W1). Forward-test tracker ka chhoota din apne aap backfill hota hai; paper engine purane
signals dobara nahi chalata (warna MAIN/LAB mein trade der se, purani price par khulte).

## Teen raaste

| raasta | kharcha | kya chahiye | haal |
|---|---|---|---|
| (a) Render paid plan (Starter) | lag bhag $7 / mahina | owner ka card + Render dashboard mein plan badalna | **BLOCKED (owner purchase)** |
| (b) Free uptime ping (jaise cron-job.org) | $0 | owner ka cron-job.org account | **BLOCKED (owner account)** |
| (c) GitHub Actions har 10 minute | private repo par Actions minutes khatam hote hain (2000 free min / mahina; har 10 min = 4320 runs / mahina) | - | **nahi karenge** |

Mashwara: forward test (2027-02-15 tak) zaroori hai, isliye (a) sabse bharosemand hai. Agar paisa nahi lagana to (b).

## (a) Render paid plan - click by click
1. https://dashboard.render.com kholo aur login karo.
2. Service `sindhu-cloud-1` kholo.
3. Upar "Settings" > "Instance Type" > "Starter" chuno > "Save". Card maangega.
4. Kuch nahi badalta: wahi code, wahi database. Server ab nahi soyega.

## (b) cron-job.org - click by click
1. https://cron-job.org par free account banao (apna email, apna password).
2. "Create cronjob".
3. Title: `sindhu ping`. URL: `https://sindhu-cloud-1.onrender.com/health`.
4. Schedule: "Every 10 minutes". Save.
5. Ye sirf `/health` kholta hai: koi login nahi, koi data nahi. `/health` chhota jawab deta hai (status), koi secret nahi.

## /health ping ke liye theek hai
- Login nahi chahiye (security middleware ka exempt path), jawab chhota JSON, database ko bhaari query nahi.
- Ping se server jaga rehta hai; free plan mein mahine ke 750 instance-hours hain, ek service ke liye kaafi.
