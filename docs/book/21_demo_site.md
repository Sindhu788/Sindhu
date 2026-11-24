# 21. Demo site: dikhane ke liye, asli data ke bina (Master Run P2)

**Status:** branch `codex/master-run-P2` par; Render par deploy owner karega. Is chapter mein jo likha hai wo design hai; asli test ginti P2 ki report mein dekho (`docs/MASTER_RUN/evidence/P2/`).

## 21.1 Safar
Pehle ek purana demo (`_archive/demo_web_v1/`) tha. Naye demo ka idea: **main wali hi UI**, khali data, sirf padhne ki ijazat.

## 21.2 Features A to Z
- Banner: "DEMO - sirf dekhne ke liye, real data/real paisa nahi".
- Har likhne wala request 403 deta hai ("Demo mode: read only").
- 5 guest login (guest1..guest5), 1 ghante ki session, 6th galat try par lockout. Password sirf `.env.master` mein.
- CSP bahar ki har call rokti hai; asli keys hon to demo start hi nahi hota.
- `/legacy` (purana dashboard) bhi usi tarah read-only.

## 21.3 Example
Koi guest "Strategy badlo" dabaye: server 403 deta hai aur kuch nahi badalta. Isi tarah dikhane wale ko dar nahi ke wo kuch bigaad dega.

## 21.4 Paanch baatein
1. Demo mein asli data nahi, asli secret nahi.
2. Sab likhna band (403).
3. Guest password badalne ki script: `scripts/demo_rotate_guests.py`.
4. Render settings ke steps `docs/DEMO_DEPLOY_STEPS.md` mein.
5. Deploy owner ka kaam, maine nahi kiya.

## Common mistakes / FAQ
- **"Demo mein mera real wallet dikhega?"** Nahi, data khali hai.
- **"Guest password kahan?"** Sirf `.env.master`; kahin print nahi hota.
