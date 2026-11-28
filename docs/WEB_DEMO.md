# SINDHU demo website

**Link:** https://sindhu-intelligence-demo.onrender.com

## Hinglish (seedhi baat)
- Yeh ek alag website hai jo dikhne mein **asli site jaisi** hai: wahi sign-in page, andar wahi layout. Andar **koi data nahi**:
  har box khali (`--`) hai, trading ka koi lafz nahi, asli system ka kuch nahi. Andar upar "DEMO — koi data nahi" likha hota hai.
- **Guest ko access dena (3 qadam):**
  1. Telegram par bot ko likho: `/guest_new` (1 ghanta) ya `/guest_new 3` (3 ghante, zyada se zyada 72).
  2. Bot link, username aur password bhejega. Yeh guest ko bhej do.
  3. Guest link kholta hai, login karta hai. Jab woh login kare, aapko Telegram par "Guest ... logged in" aata hai.
- **Band karna:** `/guest_revoke <username>` (60 second ke andar session khatam), sab ke liye `/guest_revoke_all`.
  Waqt badhana: `/guest_extend <username> <ghante>`. List: `/guest_list`.
- Ek waqt mein zyada se zyada **5 active guests**.
- Free server so jata hai: pehli baar kholne par 30-60 second lag sakte hain.
- Purane Android demo codes ab `/guest_code`, `/guest_code_list`, `/guest_code_extend`, `/guest_code_revoke` se bante hain.

## What guests can see
The sign-in page is the main site's own: `login.html`, `login.css`, `login.js` and `core_sphere.js` are byte-for-byte copies (a test
checks this). Inside: the main site's shell (sidebar, top bar, phone tabs, theme switch) with the pages Aaj ka haal, Mission, Chart,
Edge, System, Settings and Advanced. Every box is empty; there are no data routes at all. Guests see the minutes left and can log out.
The styles (`tokens.css`, `ds.css`) are copies with comments removed and two colour names changed. After a design change on the main
site, copy the files again.

## How isolation works
```
browser ──HTTPS──> demo server (sindhu-intelligence-demo, free Render service, folder demo_web/)
                     │  serves the pages (no data), keeps its own session cookie
                     └──server-to-server, shared secret──> real server: POST /api/demo-bridge/verify | /session-check
                                                            answers ONLY {valid, expires_at}
```
- The browser only ever talks to the demo server (CSP `connect-src 'self'`; verified: the live login page makes 5 requests, all to the
  demo host). The real server address is a server-side environment variable, never sent to the browser.
- The demo server has **no** database key, no Telegram token, no production data. Its only secret is `DEMO_BRIDGE_SECRET`, which can only
  ask "is this guest valid?".
- Guests live in the real database (`demo_guests`, `demo_guest_events`, RLS on, no anon rights). Passwords are random
  (3 words + 3 digits), stored only as bcrypt hashes (cost 12).
- Sessions: HttpOnly + Secure + SameSite=Strict cookie, ends at min(guest expiry, 2 hours), re-checked with the bridge at least every
  60 seconds (verified live: a revoked guest was logged out 48 s after the revoke). If the bridge cannot be reached for two periods
  the session ends (fails closed).
- Login: CSRF token, 5 tries per minute per IP and per username, lockout after 10 failures (15 min, doubling), the same error text
  for a wrong password and an unknown username.
- Headers on every answer: strict CSP (no inline script/style, no third-party code), HSTS, X-Frame-Options DENY, nosniff,
  Referrer-Policy no-referrer, minimal Permissions-Policy, `X-Robots-Tag: noindex, nofollow`; robots.txt disallows all; no /docs,
  no /openapi, no source maps, no directory listing.

## Frontend choice
Plain HTML / CSS / JS, no framework and no third-party scripts. The main dashboard's own code is not copied: it carries the real
system's words and API names. Inter, JetBrains Mono and Lucide licences are in `demo_web/licenses/`.

## Limits
- Free plan: the demo server sleeps after 15 minutes without visitors; the first visit takes 30-60 s.
- Sessions are kept in the demo server's memory: a restart of the demo server logs guests out (they log in again).
- Max 5 active guests, 1-72 hours each.
- The demo service does not auto-deploy (Render's build filter is not available through the tools used); after a change in
  `demo_web/` it is deployed with a manual deploy (Render dashboard > sindhu-intelligence-demo > Manual Deploy) or by Claude.

## Files
`demo_web/` (server `app.py`, `static/`, `licenses/`), real server `paper_trading/web_guests.py`,
`sindhu_web/api/demo_bridge.py`, `paper_trading/telegram_grand.py`, migration `sql/web_demo.sql` (+ rollback), tests
`tests/test_demo_web.py`, `tests/test_web_guests.py`, `tests/demo_web_e2e/` (Playwright), workflow `.github/workflows/demo_web.yml`.
The shared secret is in `D:\sindhu_keys\demo_bridge_secret.txt` (also set on both Render services). Never paste it anywhere.
