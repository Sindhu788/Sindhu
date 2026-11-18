# Mobile security (simple words)

| danger | what we do |
|---|---|
| **Stolen phone** | Tokens sit in Android Keystore (flutter_secure_storage). Revoke the phone from web Settings > Mobile app or Telegram `/revoke <id>`: it stops working at once. The app is read-only, so even a thief cannot change anything (and nothing here can trade: paper only). |
| **Leaked token** | Access token lives 1 hour. Only SHA-256 hashes are stored on the server; tokens are never logged. Refresh tokens rotate on every use; if an old one is used again the device is revoked automatically (theft signal) and you get a Telegram message. |
| **Brute force** | Pairing code: 6 digits, valid 5 minutes, one use, burnt after 5 wrong tries, only one code valid at a time. 10 bad codes/tokens from one IP in 10 min lock that IP for 15 min + Telegram alert. Per-device 120/min and per-IP 240/min limits. Tokens are 256-bit random, so guessing is impossible. |
| **Replay** | Single-use pairing code, short access token, rotating refresh token, HTTPS only. |
| **Server mix-up** | Demo devices see only synthetic data and never run the real builders. The app cannot reach admin endpoints (those need the owner's web session + X-Sindhu-Token). |

Audit: table `mobile_audit` (device, endpoint, time, status; no payloads).
Existing private access (entry link, access code, guest links, QA link, neutral 404, noindex) is untouched. The only exceptions are `/api/mobile/v1/*` (own bearer token), `/internal/*` (own secret header, neutral 404 otherwise) and `/privacy` (public, Google Play needs it). Unknown paths under them still give the neutral 404.
Secret NAMES only: SINDHU_CRON_SECRET, SINDHU_MOBILE_DEMO, SINDHU_MOBILE_DEMO_CODE, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, SINDHU_EXPECTED_COMMIT.
Demo mode (Play review): off unless `SINDHU_MOBILE_DEMO=on` and `SINDHU_MOBILE_DEMO_CODE` (8+ characters) are both set on Render. Turn it off after review.
