# LATER items - ready plans (master plan V4 Section 3 "LATER", not built)

Written 8 Nov 2026, 18:20 UTC (23:20 PKT). None of these is built. Each plan says when it may start (the entry condition), the steps, the tests, and what "done" means. All hard rules of `docs/HANDOVER/RULES_FOR_ANY_AI.md` apply. Start any of them with `PROMPT_1_RESUME.md` (or `PROMPT_3_ADD_STRATEGY.md` for the two research items) and point the assistant at the section below.

| # | Item | Entry condition (do not start before) | Owner needed? |
|---|---|---|---|
| L1 | Funding-rate carry (research only) | Owner asks for it; research framework (R2) in place. **Never live, never on MAIN_WALLET.** | only to ask for it |
| L2 | Meta-labeling filter | Confidence model AUC >= 0.55 out-of-sample (today 0.463) | no |
| L3 | Custom domain | Owner buys a domain | yes (purchase, DNS, Render setting) |
| L4 | TOTP two-factor login | Settings page U4 live and tested | yes (scans the QR code) |
| L5 | Third-party "trading skills" security review | Owner names a specific repo/skill and asks | yes (asks) |

---

## L1 - Funding-rate carry (spot long + perpetual short), RESEARCH ONLY

**Why LATER:** the carry needs a SHORT perpetual leg. SINDHU is long-only spot by hard rule (MAIN_WALLET), has no short support, no futures accounts and must never get real exchange keys. So this can only ever be a backtest/simulation. It is **never live and never on MAIN_WALLET**, even on paper, unless the owner later changes the rules in writing (not recommended).

**Idea:** when perpetual funding is strongly positive, holding spot long + perp short of equal size collects funding while price exposure is roughly neutral. Risks: funding flips negative, basis moves, exchange margin/liquidation of the short leg, fees on 4 legs, borrow/transfer costs, exchange failure.

**Plan:**
1. Pre-register (`docs/strategies_v4/CARRY01.md`): universe (BTC, ETH + top liquid perps), entry rule (e.g. 8h funding annualised above a fixed threshold for N periods), exit rule (funding below threshold or negative for M periods), fixed parameter grid, sizing (hedge ratio 1:1), leverage on the short leg fixed at 1x, costs: 0.1% per side on BOTH legs + 0.05% slippage + funding paid/received + a liquidation buffer rule. Add to `docs/TEST_REGISTER.json`.
2. Data (laptop only, public endpoints, no keys): historical funding rates and perp + spot closes from Binance/OKX public archives into `D:\sindhu_data\funding\` (outside git, hashed manifest like the candle data).
3. Simulator: a separate research module (e.g. `research/carry_sim.py`) that never imports wallet or engine code and cannot place or record a paper trade. Models both legs, funding every 8h, margin of the short leg and a forced close when the margin buffer is used up.
4. Tests on synthetic data: funding accrual sign, both-leg costs, hedge stays neutral, liquidation path, no look-ahead (funding known only after its timestamp).
5. Evaluate with the full Section 8 protocol: walk-forward, lockbox once, benchmarks (BTC buy-and-hold and "hold USDT at 0%"), FDR across the register, Monte Carlo of the funding sequence.
6. Result file with the R3 label. Even ROBUST stays a research note: write "not tradable in SINDHU (needs shorts)" in the first line.
**Done means:** result file + tests; no code path from the simulator to any wallet (a test imports the module and asserts it has no wallet/engine imports).

## L2 - Meta-labeling filter (only after the confidence model passes)

**Why LATER:** a meta-label model decides "take or skip" a primary signal. It is only worth building if the existing confidence model shows real information. Today its out-of-sample AUC is **0.463 (worse than random)**, and V4 R5 hides it from the UI and decisions until AUC >= 0.55.

**Entry condition:** confidence model AUC >= 0.55 on out-of-sample data (time-split, after the forward-test period is closed), measured with `tools/confidence_analysis.py` and written in a result file. If not met: do not start.
**Plan:**
1. Pre-register: label definition (did the primary trade reach +1R before -1R, with costs), features (only information known at signal time: regime, volatility, distance to 200-day average, time of day, recent strategy results), model class fixed in advance (logistic regression or a small gradient-boosted tree; no tuning on test data), the threshold rule.
2. Purged, embargoed walk-forward splits (no overlap between label windows of train and test).
3. Benchmarks: the primary strategy without the filter, and a random filter with the same skip rate.
4. Accept only if: AUC >= 0.55 out-of-sample, AND the filtered strategy beats the unfiltered one after costs with lower drawdown, AND it survives FDR in the register. Otherwise label NO EDGE DEMONSTRATED.
5. If accepted: shadow mode (signals only, >= 2 weeks) logging "would skip / would take"; the filter may only REMOVE trades, never add trades or increase size.
**Done means:** result file, tests for no look-ahead in features, shadow log; enabling it needs an owner click.

## L3 - Custom domain

**Why LATER:** needs the owner to buy a domain and change DNS and a Render setting (owner-only by rule 4).
**Owner steps (Hinglish, when ready):**
1. Domain kharido (e.g. Namecheap / Cloudflare Registrar). Naam mein trading ya crypto ke words na hon (login page secrecy, rule 13).
2. Render -> the SINDHU service -> Settings -> Custom Domains -> Add -> e.g. `app.<domain>` -> Render ek CNAME target dikhayega.
3. Domain ke DNS mein CNAME record banao (`app` -> Render ka target). Cloudflare use karo to pehle "DNS only" (grey cloud) rakho jab tak Render certificate na bana de.
4. Render "Verified" + certificate issued dikhaye to `https://app.<domain>/health` kholo -> `{"status":"ok"}`.
5. UptimeRobot monitor ko naye URL par bhi lagao (purana `sindhu-cloud-1.onrender.com` bhi chalta rahega).
**Assistant steps after that:** add the new origin to any allowed-origin / CORS list (if one is used), make sure cookies stay `Secure` + `HttpOnly` + `SameSite`, update docs (README, RUNBOOK, OWNER_TODO) with the new URL, tests for the origin list. No secret is involved.
**Done means:** both URLs answer `/health`, login works on the new one, docs updated.

## L4 - TOTP two-factor login

**Why LATER:** the Settings page (U4: change username/password, sessions, audit log) must be live and tested first; TOTP builds on it. Was V3 C5 (not built).
**Plan:**
1. Library: `pyotp` (small, pure Python; add to requirements-cloud.txt only in this change; check Cloud memory before/after).
2. Settings page: "Enable 2FA" -> server creates a random secret, shows a QR code + text once, the owner scans it in an authenticator app and types one code to confirm. Store the secret encrypted at rest (key from an env var the owner sets - owner step) or at minimum never return it again after setup; never log it.
3. Login: after a correct password, ask for the 6-digit code; allow +/- 1 time step; rate-limit wrong codes (same lockout/cool-down as passwords); record in the audit log (time UTC+PKT, IP hash, "2FA ok/failed" - never the code).
4. Recovery codes: 10 one-time codes shown once, stored hashed.
5. **No-lockout rule:** the env recovery path (`owner` + `DASHBOARD_PASSWORD` on Render, and `tools/reset_dashboard_user.py` on the laptop) must still work and can disable 2FA for the saved account. Test it.
6. Tests: setup, correct/wrong/expired code, replay of a used code rejected, recovery code once only, rate limit, env recovery still works, login page still has no trading words.
**Owner step:** scan the QR code; keep recovery codes offline. **Done means:** tests green, owner confirms login with 2FA on Cloud.

## L5 - Security review of third-party GitHub "trading skills"

**Why LATER:** optional, only if the owner asks to use a specific third-party skill, plugin, bot or strategy repo. Such code can contain hidden network calls, key stealing, or real-order paths.
**Plan (review BEFORE any use; never run it first):**
1. Get the exact repo URL and commit from the owner. Clone into a new, empty folder outside the SINDHU repo; never `pip install` it into a SINDHU venv; never run its scripts during the review.
2. Read every file. Look for: network calls (requests/httpx/websocket/urllib/curl) and their hosts; reading env vars, `~/.ssh`, browser data, `.env`, `data/config`; `eval`/`exec`/`pickle`/obfuscated or base64 code; install hooks (`setup.py`, post-install scripts); exchange order endpoints, API-key fields, withdrawal calls; telemetry; very new or unpinned dependencies.
3. Licence check (can it be used and changed?).
4. Write `docs/THIRD_PARTY_REVIEW_<name>.md`: findings with file:line (no secrets), risk level, verdict (USE AS IDEA ONLY / USE CODE AFTER CHANGES / DO NOT USE).
5. If used at all: re-implement the idea inside SINDHU's own code, through PROMPT_3 (pre-registration and the full protocol). Never copy code that places orders or needs keys.
**Done means:** review file committed; nothing installed or run without the owner's yes.
