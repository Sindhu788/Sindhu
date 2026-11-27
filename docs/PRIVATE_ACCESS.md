# Private access: secret entry link, access code, guest links (Prompt 2)

Paper trading only. All times UTC (PKT = UTC+5). Code: `sindhu_web/private_access.py` (rules + middleware), `sindhu_web/api/private_access_api.py` (owner API + guest page), Settings > Security > "Guest links" (UI).

## What a stranger sees
| Request | Answer |
|---|---|
| `/`, `/legacy`, `/ui-kit`, any unknown path, wrong or old guest link | the **same** plain `404 Not found` (same body, same headers) |
| `/health` | only `{"status":"ok"}` (uptime pinger) |
| `/robots.txt` | `Disallow: /` |
| every response | `X-Robots-Tag: noindex, nofollow, noarchive, nosnippet`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, HTML pages `Cache-Control: no-store` |

Note (changed 27 Nov 2026, owner request): while `SINDHU_ENTRY_TOKEN` is **not** set, `/` without a session redirects (303) to the sign-in page, because `/login` is public then anyway. While the token **is** set, `/` stays the neutral 404: use your private entry link. This replaces the `/` row above for the token-off case only; `/legacy`, `/ui-kit` and unknown paths are unchanged.

## Owner steps (Render > Sindhu-cloud--1 > Environment). One variable at a time, save, wait 2 minutes.
1. `SINDHU_ENTRY_TOKEN`: a long random text, **at least 48 characters, only letters, digits, `-` and `_`**. Make one (PowerShell): `[Convert]::ToBase64String((1..48 | % {Get-Random -Max 256}) -as [byte[]]).Replace('+','-').Replace('/','_').Replace('=','')`. Write it only in Render, never in chat, GitHub or screenshots.
2. Open `https://<your-site>/enter/<that token>` once. The token disappears from the address bar at once (redirect) and the browser gets a signed pass cookie.
3. After you see the sign-in page work, set `SINDHU_ENTRY_CODE` (your own short secret, also only in Render). Now the order is: entry link, then a small box asking for the code, then the normal sign-in page.
4. From then on the public `/login` page is a 404 for everybody without that pass. Your normal username/password sign-in is unchanged.

**Fail-safe:** if `SINDHU_ENTRY_TOKEN` is unset (or too short / has wrong characters) the old `/login` stays open and you are NOT locked out; `/health/details` (signed in) shows `private_access.warnings`, a log line `[private-access] ... WARNING` is written and the owner gets one alert. The same for a missing `SINDHU_ENTRY_CODE` (box skipped).
**If you lose the link:** change the token value in Render (new link). A signed-in session keeps working. Nothing is stored in the database for this layer.

## Access code limits
5 wrong codes from one IP in an hour, or 20 in total, lock the box for 15 minutes (the answer is then a 404). Limits are config keys (`entry_code_*`) and can only be made **stricter**. Wrong tries are logged without the code.

## Guest links
Settings > Security > Guest links. Choose a name, a duration (30 minutes / 1 hour / 1 day), and how many times it may be opened (1-5). You get a **link and a separate 12-character password, shown once**. Send them over **two different channels**.
- The guest opens the link, types the password, and sees a read-only page (equity, cash, open positions, last 20 closed trades). No strategy names, keys, settings, logs, kill switch or Telegram.
- Server-side allowlist: a guest can reach only `/guest`, `/guest.js`, `/api/guest/view` (GET). Every other path, and every POST/PUT/DELETE, answers **403** (the browser is not trusted to hide buttons).
- 3 wrong passwords lock that link for good. Expired, revoked, locked, used-up or unknown links give the same 404.
- "Band karo" (revoke) or "Sab links band karo" works within about 3 seconds, also for a page the guest already has open.
- Stored: SHA-256 of the link token, scrypt hash of the password, label, times, use counts. The plain token/password are never stored or logged. Tables `guest_links`, `guest_notices` are created on first use (no RLS or role change).

## Telegram / in-app notices
To the owner chat only (`OWNER_CHAT_ID` must be set, else the notice stays in the list in Settings): link opened first time, 5 minutes left, expired, revoked, locked, failed attempt on a dead link (at most one per link per 10 minutes). Texts contain only the label and time (UTC + PKT), never a link, password or data.

## Security notes and limits (honest)
- The entry token is a shared secret in a URL: anyone who sees it (browser history of a shared PC, a screen share) can reach the next layer; the access code and your password still stand behind it. Rotate the token if in doubt.
- Behind a proxy the client IP is read from `X-Forwarded-For` (Render sets it); limits are per that address.
- This hides the site from search engines and strangers; it is not a replacement for the sign-in password.
- Not tested live yet: see PROMPT2_FINAL_REPORT.md for what was verified on Render.
