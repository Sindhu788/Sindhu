# CLAUDE_HANDOFF: read this first (no secrets in this file)

SINDHU is a crypto **PAPER-trading research system**. No real money, ever. Owner language: simple Hinglish.

## HARD RULES (a Claude Code session must stop and report if one would be broken)
1. Never print, log, echo, commit, upload or send a secret value (chat, terminal, reports, Telegram, Drive, screenshots). Names only; values as `****`.
2. Never read, move or copy `D:\sindhu_keys`. Only mention that it exists.
3. Never touch MAIN_WALLET, the S-A-vt forward test (runs to 2027-02-15), md5 baselines, frozen configs, or the 10-check research gates.
4. The demo never connects to the real Supabase or to sindhu-cloud-1's env. The demo holds zero real keys.
5. No fake profits, win rates or deceptive content. Empty means empty.
6. Every claim in a report needs evidence (command output, test result, screenshot path). Otherwise write "unverified".
7. Never merge to or push `main`. **Never push `codex/trading-intelligence` casually: sindhu-cloud-1 auto-deploys from it on every commit.**
8. Never delete: archive or rename. Real secrets live only in `.env.master`.

## Architecture
* **MAIN web** = `cloud_runtime/app.py` (FastAPI, Render service `sindhu-cloud-1`). UI = v2 app: `sindhu_web/static/app2.html` + `js/v2/*` (one bundle built by `sindhu_web/assets.py`), login page `static/login.html`. Old dashboard at `/legacy` (`static/index.html`, `js/app.js`).
* Engine/data: `paper_trading/`, `data_engine/`, `backtest_engine/`, `research/`, Postgres (Supabase) in production, SQLite locally.
* **DEMO** = `demo_mirror/` (same UI files, served by the same `assets.py`; empty data; every write 403; guest logins). Started with `DEMO_MODE=1 python -m uvicorn demo_mirror.main:app`. It refuses to start if DEMO_MODE != 1 or if any real-system variable exists (names only are logged).
* Master env: `sindhu_env/` (`load_env`, schema), file `D:\sindhu\.env.master` (git-ignored, ACL owner only). Index of names: `SECRETS_INDEX.md`. Template: `.env.example`.
* Old demo (`demo_web`, bridge to the real server) is archived in `_archive/demo_web_v1/`.

## Branches and deploy rules
| Branch | Rule |
|---|---|
| `main` | never touch |
| `codex/trading-intelligence` | deploys MAIN automatically on commit (Render autoDeploy). Push only with the owner's go-ahead |
| `codex/demo-mirror` | demo work; no upstream set on purpose; owner reviews and merges |

Render workspace "My Workspace" (`tea-d7v56md7vvec73edl2p0`). Services: `sindhu-cloud-1` = `srv-dabhrd8jo6nc739e08k0` (MAIN, do not change settings), `sindhu-intelligence-demo` = `srv-dbvsfa7f3r2c7380dkk0` (demo; autoDeploy off; currently follows `codex/trading-intelligence` with the OLD start command).
Before and after any deploy compare: `/health` 200 and the deploy id of sindhu-cloud-1 (must not change when only the demo is deployed).
Demo service settings (owner/dashboard): branch `codex/demo-mirror`, build `pip install -r demo_mirror/requirements.txt`, start `python -m uvicorn demo_mirror.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips '*'`, env: `DEMO_MODE=1`, `DEMO_GUEST_HASHES`, `DEMO_GUEST_DISABLED` (optional), `DEMO_SESSION_SECRET`. No other variable.

## How to run tests
```
python -m pytest tests/test_demo_mirror.py -q        # demo: empty data, 403 on writes, guard, guests (91 tests)
python -m pytest -q                                   # full suite (about 17 min; last known: 3835 passed, 5 skipped on 22 Nov)
```
Use the stable venv (`D:\sindhu_venv_stable`). Tests are hermetic (temp data dir).

## How to run the demo locally
`python scripts/demo/run_local.py --pw-file <scratch file> --port 8765` (throw-away guest passwords written only to that file; real ones are not read). Visual pass: `python scripts/demo/demo_pass.py --base http://127.0.0.1:8765 --pw-file <same file> --out <folder>`.
Rebuild the empty fixtures after the UI calls new endpoints: `python scripts/demo/gen_empty_fixtures.py` (runs the real app on an empty temp database with the network blocked).

## How to rotate the guest logins
`python scripts/demo/guests_cli.py rotate` (new passwords into `.env.master` section DEMO_GUESTS; nothing printed), then copy `DEMO_GUEST_HASHES` and `DEMO_SESSION_SECRET` into the demo service env and redeploy. `disable guest3` / `enable guest3` / `status` also exist.

## Known open issues (23 Nov 2026)
* Demo is not deployed yet (owner go-ahead + service branch change needed).
* `/legacy` (old dashboard) is not mirrored in the demo (about 200 endpoints; shapes cannot be captured safely).
* Main-vs-demo screenshot comparison needs the owner logged in to MAIN in Chrome (Claude never types the owner password).
* Telegram credentials not configured for the outbox; USB backup of `D:\sindhu_keys` and `.env.master` not done by the owner yet (`docs/USB_BACKUP_INSTRUCTIONS.txt`).
* Components still read their old env sources: migration plan in `docs/ENV_MIGRATION_CHECKLIST.md`.
