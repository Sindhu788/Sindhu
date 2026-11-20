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

## Mobile P3 additions (20 Nov 2026)

| method + path | purpose |
|---|---|
| GET /lab/wallets | the five backtest-bucket LAB wallets: rule, members, paper equity, P&L, status (active / paused / empty), overlap, ineligible list, snapshot id, disclaimer |
| GET /lab/wallets/{LAB-n} | members (backtest win %, trades, net R, verdict, signal status, paper equity / trades / P&L), open mirror positions |
| GET /lab/wallets/{LAB-n}/trades?page= | closed paper trades, 20 per page, `has_more` |
| GET /lab/wallets/{LAB-n}/equity | hourly paper equity points |
| POST /control/session `{"reauth": {"method": "pin" or "biometric", "ok": true, "at": "<UTC iso, max 2 min old>"}}` | owner device only -> `{control_token, expires_in: 600, allowed_actions}`; `Cache-Control: no-store` |
| POST /control/action `{"action", "target"}` + headers `X-Control-Token`, `Idempotency-Key` (8-100 chars) | `lab_pause` / `lab_resume` (LAB-1..LAB-5 only), `device_revoke` (device id), `health_check` |
| GET /app_version | `latest_version, min_supported_version, release_notes, published_at` (no token, rate limited like /meta) |
| POST /push/register | 503 `push_disabled` while push is off (needs the owner's Firebase project) |

Any id other than LAB-1..LAB-5 on /lab/wallets -> 404. Control errors: 403 `control_token_invalid`, `reauth_required`, `not_owner`,
`action_not_allowed`, `main_forbidden`, `bad_target`; 400 `idempotency_key_required`; 429 `rate_limited` (5 actions / 10 min / device).
A repeated Idempotency-Key returns the first answer with `"replayed": true` and runs nothing again.

Example (fake values):

```
POST /api/mobile/v1/control/session  {"reauth":{"method":"pin","ok":true,"at":"2026-11-20T03:00:00+00:00"}}
-> {"ok":true,"data":{"control_token":"<256-bit>","expires_in":600,"expires_at":"...","allowed_actions":["lab_pause","lab_resume","device_revoke","health_check"]}}
POST /api/mobile/v1/control/action  X-Control-Token: <...>  Idempotency-Key: app-1794000000000-1a2b3c4d5e6f  {"action":"lab_pause","target":"LAB-4"}
-> {"ok":true,"data":{"done":"lab_pause","wallet_id":"LAB-4","paused":true}}
POST same with {"action":"lab_pause","target":"MAIN_WALLET"} -> 403 {"ok":false,"error":"main_forbidden"}
```

## Grand plan endpoints (2026-11-20)
Same envelope, bearer auth, rate limits, audit and ETag as above. Module `sindhu_web/api/mobile_grand.py`. Demo-scope devices get
`403 demo_forbidden` on everything except `/flags`. Bad ids answer 404 (strategy ids must match `GP-S43|GP-S44|S-A-vt|12 hex`, wallets `LAB-1..5|MAIN`).

| method + path | answer | notes |
|---|---|---|
| GET `/flags` | `{flags: {name: bool}}` | remote feature flags; the app keeps local fallbacks |
| GET `/research/experiments?kind=&strategy=&page=` | ledger page (`config_id` = config hash) | imports stored result files idempotently on first call |
| GET `/research/experiments/{EXP-…}` | one ledger row with config | |
| GET `/research/integrity` | R6 summary + 42 rows (DSR, PBO, folds, fee drag) | report only |
| GET `/research/prereg` | S43 / S44 verdicts, criteria, neighbourhood | one pre-registered run each |
| GET `/research/health`, `/research/health/{id}` | health cards (+ integrity, ledger ids, readiness) | |
| GET `/research/explorer/{id}` | frozen settings, equity curve, folds, last trades | read-only |
| GET `/risk/readiness` | READY / NOT READY checklist per strategy + S-A-vt | never enables money |
| GET `/risk/decay` | CUSUM per strategy, LAB pauses, rule | |
| GET `/risk/breakers` | LAB breaker state per wallet + MAIN shadow numbers | MAIN: alert only |
| GET `/risk/portfolio` | correlation, inverse-vol + HRP weights, warnings | shadow report |
| GET `/risk/regime` | `trend_up / trend_down / range / high_vol`, labels EN + Hinglish | BTC daily, cached 1 h |
| GET `/risk/signals` | funding, open interest, stablecoin supply with quality labels | research only |
| GET `/risk/data_quality` | last hourly check, retry attempts | |
| GET `/forward_test` | S-A-vt days left, equity vs BTC, drawdowns, points | read-only |
| GET `/ops/backup` | last backup, last restore drill | |
| GET `/today` | U1 status line + U2 traffic lights | |
| GET `/changes?since=` | U16 events since the last open | |
| GET `/search?q=` | U7 screens, wallets, strategies, trades | |
| GET `/summary/{daily|weekly}`, `/summary/{kind}/pdf` | U15 text lines / PDF | |
| GET `/compare?a=&b=` | U17 two wallets or strategies | |
| GET `/export/{lab_trades|experiments|health}.{csv|pdf}` | U19 file | owner only, CSV-injection safe |
| GET/POST `/notes` | U18 note + tags on a paper trade (`ref` = `lab:…|research:…|main:…`) | own table `trade_notes`; max 1000 chars, 8 tags |
| GET/POST `/alert_prefs` | U13 quiet hours (PKT), decay / data alerts, LAB daily loss limit (1-20 %) | |
