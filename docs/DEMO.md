# SINDHU Intelligence: the neutral demo app (Grand plan Phase 3)

> Since 2026-11-20 the offline Android codes use `/guest_code*`; `/guest_new` now makes **website** guests (docs/WEB_DEMO.md).

A separate showcase app for friends and teachers. It shows the engineering and the design (animated brain with "learning rounds",
animated progress rings, a live-moving chart, smooth page transitions) and nothing about trading. **Every number is synthetic sample
data**; every screen shows the label "Demo — sample data".

## Which plan: B (offline)
| item | choice | why |
|---|---|---|
| D4 isolation | **Plan B**: a separate Flutter project `demo/` that runs fully offline | No second server, no production secret anywhere, nothing to keep running. The release APK has **no INTERNET permission** (checked by the release job with `aapt2`), no HTTP library, no server address (`strings` scan), and no file from the owner app. |
| D3 data | deterministic generator `demo/lib/sample_data.dart` (seed 20261120) | Never derived from real results. Same numbers on every phone. |
| D1 words | neutral terms: Cell, Experiment, Score, Pattern, Event, Environment | CI test (`demo/test/demo_test.dart` and `tests/test_grand_telegram_demo.py`) fails on any banned word in demo code, Android resources or assets: trade, trading, crypto, coin, BTC, ETH, wallet, profit, loss, signal, strategy, buy, sell, price, market, exchange, portfolio, P&L. |
| D6 app | name "SINDHU Intelligence", app id `com.sindhuintelligent.sindhu.demo` | Installs beside the owner app. Signed with the same upload key (from GitHub secrets, only inside the release job). |
| D2 motion | brain, rings, live chart, zoom page transitions | All of it stops when the phone's "remove animations" setting is on. |

## Guest access (D5, offline codes)
The owner makes codes in the private Telegram chat with the bot:

| command | what it does |
|---|---|
| `/guest_code` or `/guest_code 3` | next free slot (G1..G5), valid 1 hour by default (max 72 h). Replies with a code like `AIDR-X3CK-UDRG-J4BH`. |
| `/guest_code_list` | the 5 slots: free / active (minutes left) / expired / revoked |
| `/guest_code_extend G2 4` | a new code for slot G2, valid 4 hours (the old one still works until its own end) |
| `/guest_code_revoke G2` | marks G2 revoked and frees the slot |

The guest types the code in the demo app. The app checks it **offline**: a 6-byte HMAC-SHA256 over (slot, expiry) with a key that is
compiled into the app.

**Honest limits (by design of Plan B):**
- **An offline code cannot be revoked early.** The demo never talks to a server, so `/guest_code_revoke` only frees the slot in your list; the
  code keeps opening the demo until its expiry. Use short codes (1 hour).
- The phone's clock decides expiry; a guest who sets the clock back can stretch a code.
- The key ships inside the app, so a determined person could make their own codes. All three limits only ever unlock the same
  synthetic sample data that is already inside the APK: there is nothing real behind the gate.

## Release
Tag `demo-v1.0.0` -> workflow `.github/workflows/demo.yml` -> signed APK + `signature.txt` + `SHA256SUMS.txt` -> copied to
`D:\sindhu_releases\demo-1.0.0\`. The owner app release is not affected.

## How to show it
1. Install `sindhu-intelligence-demo-v1.0.0.apk` (same steps as `docs/INSTALL_ON_PHONE.md`, it is a separate app).
2. Telegram: `/guest_code` -> give the code to the guest.
3. Guest opens "SINDHU Intelligence", types the code: Overview (brain + rings + Environment), Cells (tap an Experiment for the live chart), About.
