# SINDHU Mobile API v1 (read-only, paper only)

Base: `https://sindhu-cloud-1.onrender.com/api/mobile/v1`. Every answer: `{"ok": true|false, "data": ..., "error": null|"code", "ts": "UTC iso"}`.
Auth: `Authorization: Bearer <access token>` (1 hour). Pair once, then refresh. All data endpoints are GET. ETag / `If-None-Match` give 304; gzip is on.
Data comes from a 60-second snapshot cache and the same builders as the web dashboard (a test compares the numbers). Keys named like token, secret, password, hash, chat id, url, cookie are removed from every answer. OpenAPI docs (/docs) are not public.

| method + path | purpose |
|---|---|
| POST /pair `{code, device_name}` | 6-digit code from web Settings > Mobile app -> `{device_id, access_token, refresh_token, expires_in, scopes:["read"]}` |
| POST /token/refresh `{refresh_token}` | rotates both tokens (re-use of an old refresh token revokes the device) |
| POST /demo-login `{code}` | Play-review demo, 404 unless SINDHU_MOBILE_DEMO=on; synthetic data only |
| GET /me | device name, scopes, demo flag, server commit |
| GET /home | brain panel: mood, state, sentence, idle reason, wallet, vitals, feed |
| GET /wallets, /wallets/{id} | MAIN + LAB cards; one wallet dashboard (cash, equity, open/closed, epoch) |
| GET /positions?status=open or closed&page=1 | 20 per page: `items,page,page_size,total,has_more` |
| GET /journal?page= | wallet journal, same paging |
| GET /results | strategy groups by status with simple names + codes, verdict counts, why MAIN is in cash, name-to-code map, sources |
| GET /portfolio-lab | S-A-vt shadow tracker vs BTC buy-and-hold: equity, drawdown %, in-market %, decision date 2027-02-15 |
| GET /school | School overview and report cards |
| GET /system/health | heartbeat, last tracker record, last candle, last backup, open alerts, deploy commit |
| GET /meta | app min/latest version, server commit, maintenance flag (no token needed, rate limited) |

Errors: 401 `unauthorized` / `invalid_code` / `invalid_refresh`, 404 `not_found`, 429 `rate_limited` or `locked`, 503 `unavailable:<Type>`.
Limits: 120 requests/min per device, 240/min per IP; 10 bad tokens in 10 minutes lock the IP for 15 minutes and alert the owner.

Example (fake values):

```
POST /api/mobile/v1/pair  {"code":"123456","device_name":"Pixel 8"}
-> {"ok":true,"data":{"device_id":"a1b2c3d4e5f6","access_token":"<256-bit>","refresh_token":"<256-bit>","expires_in":3600,"scopes":["read"]},"error":null,"ts":"2026-11-19T04:00:00+00:00"}
GET /api/mobile/v1/wallets  (Bearer ...)
-> {"ok":true,"data":{"count":1,"main":[{"id":"MAIN_WALLET","equity":100.0,"cash":100.0}],"lab":[],"paper_only":true},"error":null,"ts":"..."}
```
