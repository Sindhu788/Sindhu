# Delete hue folders ki report (FD 1A, 22 Nov 2026)

Sirf padha gaya (read-only). Kisi par ilzaam nahi: jahan saboot nahi, wahan "UNKNOWN" likha hai.

## Kitne folders, kab, kya hua
Pehle 3 batae gaye the (NX-6). Ab **4** nikle, kyunki aaj ek aur delete mila.

| # | folder | delete hone ka waqt (PKT) | size | wapas aaya? | andar ka saaman poora? |
|---|---|---|---|---|---|
| 1 | `D:\sindhu_research_data` | 21 Nov 19:18:50 | 2 MB | Haan, maine Recycle Bin se **copy** karke wapas rakha (NX-6) | 15 files, 2.4 MB, purani ginti se match |
| 2 | `D:\sindhu_releases\1.2.0` | 21 Nov 19:21:06 | 194 MB | Haan (copy) | APK, AAB, hash files, screenshots wapas |
| 3 | `D:\sindhu_releases` | 21 Nov 19:23:15 | 431 MB | Haan (copy) | 411 files / 625 MB, inventory se match |
| 4 | `D:\SINDHU_HUB` (naya) | **22 Nov 11:40:33** | 69 MB | **Abhi nahi.** Recycle Bin mein poora padha hai (`$RYEU2MA`) | Andar: README, outbox (14 files), 9_Archive (13 files, mere logs + 2 purane test folders), 6_Book (kitab PDF), `2_Releases` junction |

Check kiya (read-only): hub ke **40 shortcuts (junctions)** ke saare 40 asli folders abhi D: par maujood hain. Yani is baar asli data nahi gaya, sirf hub folder ke apne files Recycle Bin mein hain. Un files ko wapas laana (copy) Phase 2 mein hoga.

## Kisne / kis cheez ne delete kiya?

### Jo PROVEN hai
* Chaaron folder **Recycle Bin se hoke** gaye (Bin ki metadata files mein original path aur waqt likha hai). `Remove-Item`, `rm`, `rmdir`, `shutil.rmtree`, `git clean` Recycle Bin istemal **nahi** karte (seedha mita dete hain). Is liye ye in commands ka kaam nahi dikhta. Ye Windows Shell ka delete hai (Explorer ya koi GUI app jo Shell API chalaye).
* **Claude Code ke 4 session transcripts** (is project ke saare jo 21 Nov 12:00 ke baad chale) padhe: in teeno paths par koi delete/move command un waqton par nahi mila (21 Nov 19:18-19:23 mein mera session test aur code likh raha tha; 22 Nov 11:30-11:45 mein kisi bhi session ne **koi command nahi** chalaya). Doosre sessions ke delete sirf apni temp files (`t.js`, playwright cache) par the.
* **Codex app** ke session logs (`.codex\sessions`, 21 aur 22 Nov) mein in paths ya delete commands ka koi zikr nahi.
* PowerShell history mein in paths par koi delete command nahi. Task Scheduler mein sirf "SINDHU research data refresh" hai (ye delete nahi karta). Storage Sense chalu hai magar sirf temp files saaf karta hai (Recycle Bin / Downloads wali settings khali).

### Jo LIKELY hai (pakka nahi)
* Aaj (22 Nov) 11:40:33 par hub Recycle Bin gaya, aur usi minute Claude app ke processes (11:40:35 se 11:44) dobara shuru hue. Ye sirf waqt ka mel hai, koi saboot nahi ki app ne delete kiya. Us waqt (11:30-11:45) kisi Claude session ne koi command nahi chalaya (transcripts mein 0 events), isliye app ka "command" to nahi tha.
* 21 Nov ke teen deletes ek hi hub ke shortcuts ke targets the (`2_Releases` -> sindhu_releases, data wala shortcut -> sindhu_research_data). Aap ne pehle Explorer mein "40 Interrupted Actions" ka dialog dekha tha; hub mein theek **40** junctions banaye the. Matlab sabse mumkin hai ki hub ya uske shortcuts ko Explorer mein delete karne ki koshish hui, aur Explorer ne shortcut ke peeche ka asli folder bhi Recycle Bin bhej diya. Ye ek hypothesis hai: Windows ka exact behaviour maine yahan test nahi kiya (kuch delete karke dekhna mana hai).

### Jo UNKNOWN hai
* Delete **kis insaan / app** ne kiya: UNKNOWN. Evidence level: **UNKNOWN** (actor), **PROVEN** (Recycle Bin se hua, aur mere ya kisi Claude session ke command se nahi).

## Mera apna hissa (imaandari se)
* Hub (`D:\SINDHU_HUB`) maine banaya tha, 40 junctions ke saath. Ye design ab risky nikla: junction wala folder Explorer mein delete karna asli folder tak pahunch sakta hai.
* NX-7: maine ek Python process galti se band kar diya tha (is investigation se alag, magar logged).

## Aage ke liye bachav (guard)
1. Hub mein **junction se asli folder dikhane ki jagah asli folders rakhna** (is baar aisa hi hoga). Sirf `D:\sindhu_keys` ke liye koi junction nahi: sirf README, taaki galti se keystore tak delete na pahunche.
2. Hub ke andar `DELETE_MAT_KARO.txt` aur README: "Is folder ko Explorer mein delete mat karo; kuch hatana ho to pehle batao".
3. Ek waqt mein ek hi Claude Code session chalao (do session ek hi project mein abhi bhi khule hain).
4. Repo ka code scan kiya (72 jagah delete jaisi calls, `docs/fd/raw/delete_code_scan.txt`): tests apna temp folder (`tempfile.mkdtemp`) hi mitate hain; `profile_scan.py --fresh` sirf `D:/sindhu_runtime/prof_data` mitata hai; baaki sab apni backup/lock/tmp files. **Koi code in 4 folders ko nahi chhuta.** `close_safe_worktrees.ps1` aur `hub_undo.ps1` sirf owner ke haath se chalte hain aur chale nahi.
5. Recycle Bin ka size limit hai: bade folder (jaise 75 GB ka poora hub) delete hone par seedha mit sakte hain. Isliye hub ko kabhi Explorer se delete mat karna.
