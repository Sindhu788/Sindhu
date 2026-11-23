# Prompt 2 final report: private login and guest links (written 2026-11-17 00:05 UTC / 05:05 PKT)

**Prompt 2: 12/12 steps DONE, 0 PARTIAL, 0 BLOCKED** (the private mode itself is switched on by the owner: two env vars, see the end).
The Prompt 3 session took over this prompt from step P2-8 (browser check) and P2-12 (suite, deploy, Render check, report).

## Steps
| Step | Status | Commit |
|---|---|---|
| P2-1 preflight | DONE | 39fe92f |
| P2-2 hide from search (noindex headers, robots.txt) | DONE | 8471fd8 |
| P2-3 neutral root / unknown paths (same plain 404) | DONE | 8471fd8, b6d9d57 |
| P2-4 secret entry link `/enter/<token>` | DONE | 8471fd8 |
| P2-5 access code box with rate limits | DONE | 8471fd8 |
| P2-6 guest link backend (hashes only, TTL, max uses, lock, revoke) | DONE | 8471fd8 |
| P2-7 guest read-only role (server allowlist, 403 elsewhere) | DONE | 8471fd8 |
| P2-8 Settings "Guest links" UI | DONE | 872dce9, 3afcf98 |
| P2-9 owner notices (in-app, Telegram when OWNER_CHAT_ID is set) | DONE | 8471fd8 |
| P2-10 tests | DONE | 8471fd8, 410434b, 0638ce6 |
| P2-11 docs | DONE | 872dce9 (docs/PRIVATE_ACCESS.md) |
| P2-12 deploy + report | DONE | 0638ce6 -> deploy 60af4c5 |

## P2-8 browser check (local dev server, test owner, real browser)
The panel renders with its warning box, form and lists. **Bug found and fixed (3afcf98):** after "Link banao" the link and password were shown once, but the "Banaye hue links" list stayed at "Abhi koi link nahi" until the page was reopened. Now the list refreshes at once (rows 2 -> 3 after a create). The long link wraps; no sideways scroll at 375 px.

## Tests
- tests/test_p2_private_access.py: 19 tests.
- First full run on the merged branch (3afcf98): 3,327 passed, 2 failed. Both were fixed in 0638ce6: `config/sindhu_v4.json` lacked the 6 new keys (values equal the code defaults, no behaviour change), and `test_chart_v4` still expected a redirect for a signed-out `/` (now the neutral 404 by design).
- Full suite on 0638ce6 (includes Prompt 1): **3,329 passed, 4 skipped, 0 failed** (1,048 + 1,115 + 1,166).
- Older tests changed on purpose because `/` is now a 404 without a session: test_security_hardening, test_v2_login_and_assets (2 tests), test_health_head_and_probes, test_chart_v4.

## Deploy and Render verification
- Merged `--no-ff` as 60af4c5 (tree identical to 0638ce6), pushed 2026-11-16 23:51 UTC; Render deploy `dep-dbtpe2dg1s2s73efc21g` live 23:53:08 UTC.
- Engine auto-resumed: `[2026-11-16 23:52:59] [paper-trading] engine started`. No `Traceback` line.
- Scans after the deploy: `23:58:20 scan finished: complete, 10 coins, 0 errors, 321s` (first cold scan); `23:59:50 ... complete, 10 coins, 0 errors, 30s`; `2026-11-17 00:04:12 ... complete, 10 coins, 0 errors, 202s`.
- Memory (Render metric): 207-230 MB between 23:54 and 00:02 UTC. Below 450 MB.
- Fail-safe log line: `[private-access] 2026-11-16 23:53 UTC (04:53 PKT) WARNING SINDHU_ENTRY_TOKEN is not set: the public /login page is still reachable (fail-safe); SINDHU_ENTRY_CODE is not set: the access-code box is skipped`.
- Live public surface (curl, 2026-11-16 23:55 UTC): `/health` 200 `{"status":"ok"}`; `/`, `/nothing-here`, `/legacy`, `/g/abcdef` all 404 `Not found`; `/robots.txt` `Disallow: /`; `/api/wallet` 401; headers on `/`: `x-robots-tag: noindex, nofollow, noarchive, nosnippet`, `referrer-policy: no-referrer`, `x-frame-options: DENY`, `Cache-Control: no-store`; `/login` 200 (fail-safe mode, because the entry token is not set yet).

## NOT VERIFIED
- The entry link, the access-code box and its lockout on Render (need `SINDHU_ENTRY_TOKEN` / `SINDHU_ENTRY_CODE`, owner-only).
- A real guest opening a link on Render, the 5-minutes-left and expiry notices live, Telegram delivery (needs `OWNER_CHAT_ID`).
- The Settings panel on the live site (needs the owner login); it was checked on the local dev server only.

## Left for the owner (Render > Environment, one variable at a time)
1. `SINDHU_ENTRY_TOKEN` (48+ characters, letters, digits, `-`, `_`), then open `/enter/<token>` once.
2. `SINDHU_ENTRY_CODE` after step 1 works.
3. `OWNER_CHAT_ID` for Telegram notices.
4. Search Console removal request for the old public URL (docs/OWNER_TODO.md).
Steps and the fail-safe are explained in docs/PRIVATE_ACCESS.md.
