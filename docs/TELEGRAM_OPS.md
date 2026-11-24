# Telegram Ops notifier (names only, no values)

Tool: `tools/notify_telegram.py` (separate bot from the SINDHU trading bot).

## Variables (in `D:\sindhu\.env.master`, nowhere else)
* `TELEGRAM_OPS_BOT_TOKEN` - from BotFather
* `TELEGRAM_OPS_CHAT_ID` - the owner's private chat. If only the token is set, `discover_chat_id()` reads the owner's `/start` once and stores the id.

## Behaviour
* `send(text)`: only to `TELEGRAM_OPS_CHAT_ID` (another chat id -> `blocked`). Plain text, split at 3500 characters, 5 retries with growing wait, never raises. Max 20 messages/hour, the rest waits in the outbox and goes out as one digest.
* `send_file(path, caption)`: up to 50 MB direct (png/jpg up to 10 MB as photo). Bigger files: a text message with name, size, sha256 and path instead. `.env*`, `*.key`, `*.pem`, `*.sql`, databases are refused.
* `flush_outbox()`: sends everything waiting in `D:\SINDHU_HUB\_outbox` (old `{created,text}` json, `.txt`, `{file,caption}` json). Sent items are renamed `*.sent`, never deleted.
* No credentials -> OUTBOX MODE: messages are written to the outbox and nothing is lost. Run `python tools/notify_telegram.py --flush` after the credentials exist.

## Redaction (every outgoing byte)
Replaced by `[redacted]`: the literal value of every variable in `.env.master`, `KEY=value` lines for those names, Telegram tokens, `sk-`/`ghp_`/`github_pat_`/`xox` keys, JWTs, bcrypt/argon2 hashes, URLs with embedded `user:password@`, hex strings of 32+ characters, base64-like strings of 40+ characters.
Deliberate exception: a hex string written right after the label `sha256`/`md5` is kept, because file checksums are public and the APK/video messages need them. A redaction writes a `REDACTION_EVENT` line (class names only) to `docs/OWNER_TODO.md`.

## Check
`python tools/notify_telegram.py` prints only `token set: True/False | chat id set: True/False`.
Tests: `tests/test_notify_telegram.py` (26 tests: send, redaction with fake secrets, wrong chat, rate limit, outbox flush, network failure, file rules).
