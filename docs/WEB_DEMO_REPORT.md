# SINDHU Intelligence demo website: final report (Hinglish)

## 1. Link aur kitna kaam hua
**Link:** https://sindhu-intelligence-demo.onrender.com
**Lag bhag 97 % kaam ho gaya.** Website live hai: login page, guest login, 11 screens, English + Hinglish, dark + light, animation,
aur real system se poori tarah alag. Screenshots: CI ke 98 full-page screenshots (12 routes x English/Hinglish x dark/light x 360/1280 px + login) aur local preview ke 15 screenshots
`D:\sindhu_releases\web-demo-1.0.0\screenshots\` mein hain; Lighthouse reports `lighthouse\` mein. Asli phone/iPhone par haath se test nahi hua (CI mein Chromium phone + desktop size par hua).

## 2. Har qadam
| qadam | haal | saboot |
|---|---|---|
| Baseline | DONE | MAIN 100 / epoch 2 / 0 / 66, RLS 91/91 (03:46 UTC) |
| Guests real DB mein + bridge | DONE | `demo_guests`, `demo_guest_events` (RLS on); bridge `/api/demo-bridge/verify`, `/session-check`; 8 tests |
| Telegram commands | DONE | `/guest_new`, `/guest_list`, `/guest_extend`, `/guest_revoke`, `/guest_revoke_all`; login par notification; purane codes `/guest_code*`; /help updated |
| Demo server + frontend | DONE | `demo_web/` (FastAPI + plain HTML/CSS/JS, SINDHU colours) |
| Tests | DONE | 28 unit/security + 13 Playwright e2e (CI run 44673087232 green) |
| Render service | DONE | `sindhu-intelligence-demo` (free, Oregon); auto-deploy band (tool mein build filter nahi), deploy manually |
| Secret | DONE | 64-char `DEMO_BRIDGE_SECRET` dono services par; file `D:\sindhu_keys\demo_bridge_secret.txt`; kahin print nahi |
| Live check | DONE | test guest se login, data, headers, revoke, network; phir guest revoke |
| Screenshots | DONE | 98 CI + 15 local = 113 files in `D:\sindhu_releases\web-demo-1.0.0\screenshots\` (download retried after network resets) |
| Docs | DONE | WEB_DEMO.md, WEB_DEMO_STATE.md, yeh report, OWNER_TODO, BOOK_UPDATES, CHANGELOG |

## 3. Security checklist
| check | nateeja |
|---|---|
| Login rate limit 5/min per IP aur per username | PASS (test; spoofed X-Forwarded-For se bhi bypass nahi) |
| Lockout (10 galtiyan -> 15 min, phir double) | PASS (test) |
| Ek jaisa error (galat password = anjaan username) | PASS (test + live) |
| Passwords sirf bcrypt hash (cost 12), random 3 lafz + 3 digit | PASS (test) |
| Session cookie HttpOnly + Secure + SameSite=Strict | PASS (live) |
| Expiry server par (zyada se zyada 2 ghante) | PASS (test) |
| Revoke 60 s ke andar | PASS (live: 48 s) |
| CSRF login/logout par | PASS (test) |
| Headers: CSP (koi inline/third-party nahi), HSTS, XFO DENY, nosniff, no-referrer, Permissions-Policy | PASS (live) |
| noindex: robots.txt + X-Robots-Tag + meta | PASS (live) |
| /docs, /openapi.json, /redoc, source map, directory listing | PASS: sab 404 (live) |
| Browser sirf demo server se baat karta hai | PASS (e2e har route + live login page: 5 requests, sab demo host) |
| Bridge: galat/khaali secret 401, constant-time, rate limit, sirf {valid, expires_at} | PASS (test + live) |
| Secret scan (demo_web folder + CI) | PASS |

## 4. Banned-content scan
0 hits: static files (index.html, app.js, app.css, icon.svg, manifest, robots), har API jawab (12 endpoints + errors), sample data,
aur har route ka dikhne wala text, English + Hinglish, dark + light, 360 + 1280 px (8 combos x 12 routes = 96 pages, CI), live login page.

## 5. Lighthouse aur cold start
| page (mobile, CI warm server) | Performance | Accessibility | Best Practices | SEO |
|---|---|---|---|---|
| Login | 94 | 96 | 100 | 66 (jaan-boojh kar noindex) |
| Home (logged in) | 100 | 93 | 100 | 63 (noindex) |
Cold start (18 min khaali ke baad): **22.8 s**; warm load 1.1 s; login (bridge ke saath) 2.9 s.

## 6. Guest ko access dene ke 3 qadam (Telegram)
1. Bot ko likho `/guest_new` (1 ghanta) ya `/guest_new 3`.
2. Bot jo link, username, password de, woh guest ko bhejo.
3. Kaam khatam: `/guest_revoke <username>` (ya waqt khud khatam ho jayega).

## 7. Real system: pehle aur baad
| | pehle (03:46 UTC) | baad (04:29 UTC) |
|---|---|---|
| MAIN | 100 / epoch 2 / 0 open / 66 closed, hash 8a63edc1 | same, same hash |
| S-A-vt tracker hash | 0f3e77ed | 0f3e77ed |
| LAB members | 41 | 41 |
| RLS | 91 / 91 | 93 / 93 (2 nayi tables) |
| anon/authenticated grants | 0 | 0 (nayi tables par anon 401) |
| /health | 200 | 200; dono services ke logs 04:07-04:29 mein 0 errors |

## 8. Owner ke liye aur risks
- Owner ko kuch zaroori nahi. Bas `D:\sindhu_keys\demo_bridge_secret.txt` ko keys ke USB backup mein shamil karein.
- Free server so jata hai: pehli baar ~20-60 s.
- Demo server restart hone par guests ko dobara login karna padta hai (sessions memory mein).
- Auto-deploy band hai: `demo_web/` badle to manual deploy chahiye.
- NOT VERIFIED: asli iPhone/Android browser par haath se; live Lighthouse (sirf CI local warm server).
- Flutter web istemal nahi kiya (wajah WEB_DEMO.md mein); design tokens wahi hain.
