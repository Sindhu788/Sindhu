# MASTER PLAN V2 - FINAL REPORT (X3)

Written 2026-11-07 ~10:45 UTC. State: `docs/MASTER_PLAN_V2_STATE.md`: **34 of 36 steps done or skipped**. Blocked: R7 (needs a Neon
test branch) and X1 (Cloud deploy). The Neon database quota is exceeded, so Cloud has been down since 2026-11-06 17:32 UTC.

**Read this first:**
- **Cloud is down.** The cause is outside the code: Neon refuses every connection ("Your account or project has exceeded the
  quota"). Only the owner can fix it (docs/OWNER_TODO.md, "URGENT").
- **G1 is the code that ran on Cloud.** It went live on 6 Nov at 07:40 UTC and was verified there.
- **G2 is not live.** It is pushed and tested (2,664 tests pass), but its deploy failed at startup for the same Neon reason.
  Everything after G1 has been checked locally only.

## 8.1 Point table
| ID | Name | Status | Evidence | Owner action |
|---|---|---|---|---|
| P5 | No scanner stalls (CoinGecko deadline) | ✅ Done | R1: one 20 s deadline, 5/10 s timeouts, last good list on disk, logged once; `tests/test_coingecko_deadline.py` (slow local server); on Cloud (G1) the fallback fired without a stall | - |
| P9 | Settings 50-cycle test on Postgres | ⛔ Blocked-owner | `tools/settings_cycles.py --postgres` (refuses production); guard tests pass | Neon branch + `.env` TEST_DATABASE_URL (OWNER_TODO V2 R7) |
| P11 | Memory headroom (<= 400 MB steady) | ✅ Done | lazy ccxt (import RSS 141 -> 106 MiB), float32 unused columns; Cloud after G1: **359-392 MB** over 10 warm scans (was 409-415) | - |
| P26 | WebSocket 1m feed | ➖ Skipped (Tier 3) | not built: database is 56-62 % of a scan, candles only 45-80 s | later plan |
| P27 | Full-refetch budget | ✅ Done | R2 + fix: 8 per scan after 2 unlimited scans; a deferral is "data still loading", not an error; `refetch_queue` in /health/details | - |
| P29 | Log lines per hour | ✅ Done | about **33/h after G1 vs ~240/h** at F2 (-86 %), errors kept; hourly counter in /health/details | - |
| P34 | Full trade journal view | ✅ Done (local) | Trades > Journal: every wallet decision, gates, sources, filters, expandable rows, CSV | check on Cloud after the fix |
| P35 | Dashboard password / login | ✅ Done | env login + saved account + reset tool; CSRF, backoff, 12 h idle; 23 login/asset tests | confirm login once Cloud is back |
| P46 | UI/UX redesign completed | ⚠️ Partial | 6 sections + login + 404 rebuilt and audited; 24 research pages stay LEGACY (old layout, new tokens) | - |
| U5 | Professional tables | ✅ Done | `S2.table`: sticky header, sort, filters, 20 per page, density, CSV, empty state | - |
| U6 | Text status badges everywhere | ⚠️ Partial | new pages yes (ROBUST/FRAGILE/FAILED/PAUSED/STALE/LIVE...); legacy pages unchanged | - |
| U7 | Loading states everywhere | ⚠️ Partial | new pages: skeletons + `role=status`; legacy pages unchanged | - |
| U8 | Charts | ✅ Done | uPlot 1.6.31: wallet equity + drawdown, Part B equity/drawdown vs BTC, memory trend | - |
| U9 | Human empty/error states everywhere | ⚠️ Partial | new pages + 404/500/offline + "Cloud jaag raha hai"; legacy pages unchanged | - |
| U10 | Settings page regrouped | ✅ Done | 6 groups, help, units, ranges, server-side rules, confirm on more risk, Local-vs-Cloud table | - |
| N1 | Position cap 25 % -> 15 % | ✅ Done | live since G1 (6 Nov 07:40); tests changed on purpose; FORWARD_TEST_LOG | - |
| N2 | DB round-trip share measured | ✅ Done | `docs/DB_LATENCY_FINDINGS.md`: SELECT 1 p50 47 ms; DB = **56-62 %** of 10 warm scans; Ohio claim VERIFIED as main cost; biggest query cached | Ohio move = owner decision |
| N3 | 48-hour soak monitor + report | ⚠️ Partial | scripts + report work; only 7 samples (first run killed by a session restart) | run `ops/soak/install_soak_task.cmd` |
| N4 | Asset fingerprinting + cache headers | ✅ Done (local) | `/assets/...<hash>` immutable, gzip, ETag, HTML no-cache, build tag; tests | verify on Cloud after the fix |
| N5 | Owner login recovery (no lockout) | ✅ Done | `tools/reset_dashboard_user.py`, OWNER_TODO + one-pager + login page panel | - |
| L1 | Hand-crafted login layout and copy | ✅ Done | 40/60 split, UTC clock, paper note, build tag, market line; screenshots `docs/ui/v2/after/login_*.png` | - |
| L2 | Live 3D market scene | ✅ Done (local) | three 0.160.1, 288 instances, 3 draw calls, accent rim light, drift, parallax | - |
| L3 | Public, safe, cached scene data | ✅ Done | `/api/public/login-scene`: 3.1 KB, 0-1 shapes only, 5 min cache, from memory, demo fallback | - |
| L4 | Fallbacks | ✅ Done | reduced motion, no WebGL, low-end (192 instances, 30 fps), frame watchdog -> 5.9 KB WebP poster, pause hidden/off-screen, GPU freed | - |
| L5 | Login security hardening | ✅ Done | CSRF, per-username backoff, generic error, constant-time compare, rotation, 12 h idle, CSP/headers, attempt log; `docs/SECURITY_REVIEW.md` | - |
| L6 | Login UX details | ✅ Done | autocomplete, show/hide, Caps Lock, Enter, spinner, focus, "Password bhool gaye?" | - |
| L7 | Optional TOTP 2FA | ➖ Skipped (Tier 3) | not built (needs a QR library); off by default in the plan | later plan |
| L8 | Login tests + no-lockout | ✅ Done (SQLite) | `tests/test_v2_login_and_assets.py`; Postgres run blocked with P9 | - |
| W1 | Design system v2 | ✅ Done | `tokens.css` v2, Inter + JetBrains Mono self-hosted, Lucide sprite, motion; `docs/ui/DESIGN_SYSTEM.md` (teal accent, why) | - |
| W2 | Component library | ✅ Done | `ds.css` + `ds.js`, `/ui-kit` | - |
| W3 | App shell | ✅ Done | sidebar, phone tabs + More, paper banner, kill switch, freshness dot, theme, user menu, logout | - |
| W4 | Home v2 | ✅ Done | 4 stat cards, equity + drawdown, last 10 events, next-scan countdown, freshness | - |
| W5 | Trades page | ✅ Done | Open / Closed / Journal / Rejected, wallet + research books | - |
| W6 | Strategies page | ✅ Done | badges, wallet eligible/paused + confirmed un-pause, research stats labelled, Part B FRAGILE + why | - |
| W7 | Backtests page | ✅ Done | verdict meanings, Part B charts + metrics + walk-forward + ROBUST checks, library table; library batches have no stored curve (said so) | - |
| W8 | Settings page v2 | ✅ Done | = U10 | - |
| W9 | System page | ✅ Done | health, last scan stages + DB share + slow statements, memory trend, freshness drill-down, checks, scans, versions, links | - |
| W10 | Legacy pages migrated; nothing lost | ✅ Done | `docs/ui/FEATURE_MAP.md`: 0 TODO, 8 NEW, 15 MERGED, 24 LEGACY; `/legacy` + old links redirect | - |
| W11 | 404 / error / offline pages | ✅ Done | `static/error.html`, offline toast, slow-Cloud message; tests | - |
| W12 | Command palette and shortcuts | ✅ Done | Ctrl/Cmd+K, g h/t/s/b/y/, , ? | - |
| W13 | Visual QA | ✅ Done (local) | `docs/ui/v2/README.md`: 0 console errors, no h-scroll, 0 serious axe issues on new pages after fixes | - |
| P7 | 1m/5m strategies off Cloud | ➖ Excluded | owner excluded it | - |

## 8.2 Before vs after
| Cloud | Before (F2, 3eabeac) | After G1 (ab38f58, 10 warm scans) |
|---|---|---|
| Memory (RSS) | 409-415 MB warm, Render max 431 MB | **359-392 MB** |
| Warm scan time | 1,948-1,964 s | 1,808-2,179 s (G2 cache not deployed yet) |
| Error lines/hour | 0 | 0 real errors (scans showed 6-14 refetch deferrals as "errors", fixed in G2) |
| Log lines/hour | ~240 (estimate, 25 min sample) | **~33** (counter) |
| `/health` latency (laptop) | avg 0.77 s | not measurable now (Cloud down) |
| DB share of a warm scan | not measured | **56-62 %** (scan thread), 47 ms per round trip |

| UI (local QA server) | Before (old app) | After (new pages) |
|---|---|---|
| JS gzip per page | 242 KB | **32 KB** |
| Transferred per page | ~264 KB median | 96-164 KB |
| Requests | ~18.5 | 10-14 |
| LCP | 2.7 s phone / 3.0 s laptop (median) | 0.8-2.2 s |
| CLS | 0.40 phone median | <= 0.045 |
| Console errors | 0 | 0 |
| Serious accessibility issues | not measured | 0 on new pages (axe-core) |
| Anti-AI checklist | not measured | pass on all 7 rebuilt surfaces (self-assessed) |
Screenshots: `docs/ui/v2/before/` (38 pages x 2 sizes) and `docs/ui/v2/after/` (12 pages x 2 sizes x 2 themes + login).

## 8.3 What changed for the owner
- **Login:**
  - A new login page with a live 3D candle scene, or a still picture on weak phones.
  - Two ways in: `owner` + DASHBOARD_PASSWORD, or the saved account.
  - "Password bhool gaye?" explains the reset.
  - A session ends after 12 hours without use.
- **New pages:** Home (wallet), Trades (with the full journal), Strategies, Backtests (with charts), Settings (grouped, with limits),
  System (server health), and Ctrl+K to jump anywhere.
- **The old dashboard:** `/legacy`, and the menu "More / Legacy". Every old page is still there.
- **New setting:** the wallet position cap (default 15 %, allowed 5-25 %).
- **Password reset:** `python -m tools.reset_dashboard_user --list`, then `--reset <name>` (add `--cloud` for Cloud).

## 8.4 Owner TODO (one action per line)
1. **Neon:** open console.neon.tech -> Billing / Usage. Check which quota ran out and when it resets. Then wait for the reset, or
   upgrade (paid, your decision). Tell me when it is back.
2. After that I redeploy G2. Then log in once and confirm you can get in.
3. Decide how long the scanner runs each day on a free Neon plan (24/7 probably does not fit), or keep a paid plan.
4. Optional: run `ops\soak\install_soak_task.cmd` so the 48-hour soak runs without my session.
5. Optional (P9): create a Neon branch and add its URL to `.env` as TEST_DATABASE_URL.
6. Still from V1: OWNER_CHAT_ID, Windows tasks, old Render services, secrets rotation (OWNER_TODO).

## 8.5 Hinglish summary
- **Kya hua:**
  - Server fixes live hue (G1): memory 409 se ~380 MB, log lines ~86 % kam.
  - CoinGecko ka stall khatam, aur position cap 15 %.
  - Database ka asli kharcha naapa: scan ka ~60 % database ka intezaar hai (Oregon -> Ohio, 47 ms har baar).
- **Naya design (tayyar, tested):**
  - Naya login (3D candles) aur 6 naye pages.
  - Har page ka JS 242 KB se 32 KB, page 1-2 second mein, layout nahi hilta.
  - Purane saare pages `/legacy` par.
- **Kya nahi hua, aur kyun:**
  - Naya design abhi Cloud par **live nahi**: Neon (database) ka free quota 6 Nov 17:32 UTC ko khatam ho gaya, isliye Cloud band hai.
    Yeh code ki galti nahi; Neon mein tumhara qadam chahiye.
  - Postgres settings test ke liye Neon branch chahiye.
  - WebSocket feed aur 2FA chhode (Tier 3).
  - 48 ghante ka soak poora nahi hua.
- **Meri galti, jo theek ki:** G1 ke baad refetch limit (3) ki wajah se kuch coins kai scans tak skip hue aur "errors" dikhe.
  Limit 8 ki, aur yeh ab error nahi ginta (G2 mein).
- **Agla sabse zaroori kaam:** Neon quota theek karo. Phir main G2 deploy karke login aur pages Cloud par check karunga.

## 8.6 Honesty check
- **NOT VERIFIED on Cloud:** the new design, login, 3D scene, asset caching, the cloud_settings cache's effect, the R2 fix, and
  `/health` latency. All of these were checked on the local QA server only.
- **Lab numbers:** LCP/CLS come from a laptop with no phone throttling. The "mid phone" budget was not measured. The first full audit
  was wrong (10-16 s LCP) because of dev-mode asset rebuilding; the reported numbers are from the re-run.
- **Tests changed on purpose:**
  - wallet cap 25 -> 15 %, and the risk-test stop 95 -> 92;
  - the login-throttle test now uses distinct usernames, and the backoff is reset in the "other client" part;
  - the landing-page test now checks `/legacy`;
  - the session-expiry test now expects 12 h instead of 30 days.
- **Estimates:**
  - Log lines/hour at F2 come from one 25-minute window.
  - The Ohio gain is estimated, not measured.
  - The Neon quota cause ("a 24/7 scanner keeps compute on") is my reading, NOT VERIFIED against Neon's usage page.
- **Sample sizes:** 10 warm Cloud scans on one instance (G1); soak only 7 samples; UI audit on SQLite with an empty paper account, so
  tables show empty states locally.
- **Self-assessed:** the anti-AI checklist was filled in by the builder, not an independent reviewer.
- **I caused one regression:** the R2 budget produced "partial" scans for about 10 hours on Cloud. It is fixed in G2 (not deployed).
- **One weakness I found by accident:** `save_config` was not atomic (a reader could see an empty file). It is fixed, with a stress
  test.
