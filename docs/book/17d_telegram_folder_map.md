# Telegram delivery aur folder map

## Telegram se cheezein kaise aati hain

SINDHU owner ko Telegram par chhote Hinglish message bhejta hai (alert, heartbeat, report). Kitab ya report jaisi badi file bhi bheji ja sakti hai, lekin kuch niyam fix hain:

* Message sirf owner ki private chat mein jata hai.
* Document ki limit lagbhag **49 MB** rakhi hai. Isse badi file ho to sirf naam, size, SHA-256 aur path bheja jata hai.
* **Secret kabhi nahi**: token, password, key, connection string kisi message ya file mein nahi jate (kitab banate waqt bhi secret-pattern scan chalta hai).
* Agar is PC par Telegram ki credentials nahi hain, to message `D:\SINDHU_HUB\_outbox` mein line mein lag jata hai. Credentials milte hi `python scripts/tg_send.py --flush` sab bhej deta hai. Kuch gum nahi hota.
* Credentials ek chhoti file mein rehti hain (`C:\Users\<aap>\.sindhu\telegram.env`), repo mein nahi. Kaise banani hai: docs/OWNER_TODO.md, item NX-1.

Server ke andar ke alerts (scan fail, data stale, daily heartbeat, gap) Render ke Telegram settings se jaate hain, ye alag raasta hai.

## Folder map (D: drive)

Maine D: par ek naya "hub" folder banaya: `D:\SINDHU_HUB`. Isme asli folders ke **shortcuts (junction)** hain, taaki sab ek jagah dikhe. Asli folder apni jagah rehte hain. Naam `SINDHU_HUB` isliye hai kyunki Windows mein `D:\SINDHU` aur `D:\sindhu` ek hi folder hain (project ka repo), alag naam zaroori tha.

| hub folder | kya milta hai |
|---|---|
| 1_Code | repo aur worktrees ke shortcuts |
| 2_Releases | app ke APK / AAB, checksums (`D:\sindhu_releases`) |
| 3_Keys | **sirf ek README**; asli keystore `D:\sindhu_keys` mein hai aur USB par backup hona chahiye |
| 4_Data | research ka data (candles, archives) |
| 5_Backups | backup (nightly encrypted DB backup yahin aayega) |
| 6_Book | kitab aur cover (`cover` folder mein final cover PNG rakhna hai) |
| 7_Reports | reports |
| 8_Tools | tools aur venv |
| 9_Archive | purane test-run folders (sirf 2 move hue) aur logs |
| _outbox | Telegram ke pending message aur files |

Kya hua aur kya nahi:

* Kuch delete nahi hua. Sirf 2 purane test-run folders `9_Archive` mein gaye (kisi code ya scheduler ko unki zaroorat nahi thi), 40 shortcuts bane.
* Sab kuch wapas karne ke liye `scripts/pc/hub_undo.ps1` hai (pehle `-DryRun` se dekho).
* Poora naksha: `docs/FOLDER_MAP.md`. Har folder ka size aur class: `docs/FOLDER_INVENTORY.csv`. Purane git worktrees ki list jo band ho sakte hain: `docs/WORKTREES.md` (script ne kuch band nahi kiya).

## Aapko kya karna hai

1. `D:\sindhu_keys` ko USB par copy karo (keystore khoya to app update nahi hogi).
2. Final cover PNG `D:\SINDHU_HUB\6_Book\cover\SINDHU_BOOK_COVER_FINAL.png` par rakho; tab kitab dobara banegi.
3. Telegram credentials ki file banao (NX-1) taaki outbox ke message nikal jayen.
