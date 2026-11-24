# DEMO MIRROR: Phase 0 recon (read-only findings, 23 Nov 2026)

Evidence = commands run on branch `codex/demo-mirror` (worktree `D:\SINDHU_HUB\02_Worktrees\demo-mirror`). Names only, no secret values.

## 1. Repo facts that changed the plan
| Fact | Evidence | Consequence |
|---|---|---|
| MAIN (`sindhu-cloud-1`, srv-dabhrd8jo6nc739e08k0) deploys branch **`codex/trading-intelligence`** with **autoDeploy = commit** | Render `list_services` | Any push to that branch redeploys MAIN. Demo work lives ONLY on `codex/demo-mirror`; its upstream was removed (`git branch --unset-upstream`) so a bare `git push` cannot hit it. |
| Local checkout `D:\sindhu` was **601 commits behind** `origin/codex/trading-intelligence` (HEAD 97d554b vs 97ad7a4) and has uncommitted files | `git rev-list --count` | Branch was cut from `origin/codex/trading-intelligence` (97ad7a4) in a separate worktree. `D:\sindhu` was not touched. |
| Existing demo = a separate fork `demo_web/` (own UI, 374-line server, synthetic cells/experiments, no trading words) that logs guests in through a **bridge to the real server** (`/api/demo-bridge/*`, guests in the real DB, managed by Telegram `/guest_new`) | `demo_web/app.py`, `docs/WEB_DEMO.md` | Opposite of this task (same UI as MAIN, zero link to real systems). The old fork gets archived, not deleted. |
| Demo service `sindhu-intelligence-demo` (srv-dbvsfa7f3r2c7380dkk0): branch `codex/trading-intelligence`, autoDeploy off, start `uvicorn --app-dir demo_web app:app` | Render `get_service` data | Deploying the new demo needs the service to follow another branch/start command (see section 6). |
| MAIN UI = **v2 app**: `/` serves `static/app2.html` + one bundle (`js/v2/*`), `/login` serves `static/login.html` + `login.bundle.js`; old dashboard is `/legacy` (`static/index.html`, `app.js`, 14,739 lines) | `cloud_runtime/app.py`, `sindhu_web/assets.py` | The "exact copy" is: reuse these static files untouched. |

## 2. MAIN structure
* App: `cloud_runtime/app.py` (FastAPI). Lifespan starts Postgres, paper engine, Telegram polling, schedulers, cloud sync, status ping, daily report (all must stay OUT of the demo).
* Auth: `sindhu_web/api/auth.py` (+ `sindhu_web/auth.py`): `GET /api/auth/csrf`, `GET /api/auth/status`, `POST /api/auth/login` (CSRF double-submit cookie `sindhu_login_csrf` + header `X-Login-Csrf`; soft mode header `X-Login-Soft: 1` answers HTTP 200 `{ok:false,status,detail}`), session cookie `sindhu_session`, `POST /api/auth/logout`.
* Static: `sindhu_web/assets.py` fingerprints css/js/vendor under `/assets/...`; signed-out visitors may fetch only 4 public files (login.css, login.bundle.js, 2 fonts).
* Theme: `css/tokens.css`, `css/ds.css`, `js/v2/theme.js`; EN / Hinglish toggle inside `pages_settings.js` / `ds.js`.

## 3. Page table
Main routes are hash routes (`/#/<id>`). "Demo treatment": **empty** = GET answered with the empty shape; **disabled** = write action blocked (backend 403 plus disabled button).

| Page | Main route | Data source (GET) | Write / control actions | Demo treatment |
|---|---|---|---|---|
| Aaj ka haal | #home | /api/v4/aaj, /api/summary, /api/wallet, /api/wallet/equity, /api/v5/wallets, /api/g2/marks, /api/safety-status, /api/v4/mission | none | empty |
| Mission | #mission | /api/v4/mission | none | empty |
| Chart | #chart | /api/v4/chart/btc | none | empty (empty axes) |
| Edge | #edge | /api/edge-report, /api/drift-report, /api/champion | none | empty |
| System | #system | /api/v2/system, /api/safety-status | POST /api/paper-trading/stop, /start | disabled |
| Settings | #settings | /api/v2/settings-schema, /api/paper-trading/settings, /api/paper-trading/telegram/settings, /api/wallet/settings, /api/settings/account, /api/guest-links, /api/qa-links, /api/mobile/admin/devices | POST guest-links, qa-links, pair-code, device actions, paper-trading/settings, telegram/settings, wallet/settings, account username/password | disabled (language/theme stay local) |
| Top bar | all | /api/paper-trading/kill-switch/status, /api/v4/confidence-display | POST kill-switch activate/deactivate, auth/logout | kill switch disabled; logout works |
| Advanced menu | #more | /api/v4/daily-reports(+preview) | none | empty |
| Scorecard / Pre-registration / Edge scoreboard | #scorecard #prereg #scoreboard | /api/v6/ggm, /api/v6/ggm/prereg, /api/v6/ggm/scoreboard/* | POST ggm/prereg, restore-drill | disabled |
| Results | #results | /api/v4/results, /api/paper-trading/strategy-overview | POST /api/v4/results/switch/* | disabled |
| Backtests | #backtests | /api/backtesting/strategies, /api/v2/benchmark, /api/v2/validation | none | empty |
| Portfolio Lab | #lab, #labwallet | /api/p13/lab, /api/v5/lab/* , /api/v5/exit-profiles | POST /api/v5/lab/wallets* | disabled |
| What-If | #whatif | /api/v5/whatif/options, /runs | POST /api/v5/whatif/run | disabled |
| Chart Lab (shadow) | #chartlab | /api/chartlab/meta, /log, /scan, /view | none | empty |
| Wallets / Wallet detail | #wallets #wallet | /api/v5/wallets(/id), /api/wallet | POST /api/v5/wallets/* | disabled |
| Trades / Leaderboard / Heatmap / Kyun nahi liya | #trades #leaderboard #heatmap #whynot | /api/paper-trading/trades, /positions, /decisions, /api/g2/whynot | none | empty |
| Strategies | #strategies | /api/paper-trading/strategy-overview, /api/strategies/correlation, /api/summary, /api/v2/validation | POST /api/wallet/unpause/* | disabled |
| Limits / Risk tools / Execution / Asli paise meter / Coin report | #limits #tools #execution #realmoney #coins | /api/g2/realmoney, /api/g2/coins(/id), /api/g2/probation | POST /api/g2/realmoney/approval, /api/g2/coins/* | disabled |
| AI chart opinion | #aichart | /api/g2/ai/status, /report, /scoreboard | POST /api/g2/ai/analyze | disabled |
| Alerts & Errors / Reports | #alerts #reports | /api/v4/daily-reports | none | empty |
| School (+ chart, exams, teacher, cards, mistakes) | #school* | /api/school/* | POST /api/school/practice, /teacher/mark | disabled |
| Login | /login | /api/auth/status, /csrf | POST /api/auth/login | guests only |
| Old dashboard | /legacy | ~200 endpoints of `app.js` | many | **not offered in demo** (404). Reason in section 5. |

## 4. Differences: current demo vs MAIN
Current `demo_web` = different HTML/CSS/JS (435-line `app.js`), different pages (Cells, Experiments, Health), guest accounts in the real DB through a bridge secret, sessions up to 2 h, synthetic invented numbers. MAIN = v2 shell. The new demo reuses MAIN's own static files and has no bridge, no real DB, no invented numbers.

## 5. Decisions (flagged for review)
1. **Same UI, separate entry.** The demo is `demo_mirror/app.py` (`DEMO_MODE=1` required): it serves MAIN's own `sindhu_web/static` files through MAIN's own `sindhu_web/assets.py` (pure file reads, no DB). It does NOT import `cloud_runtime`, `data_engine`, `paper_trading`, Telegram, exchange or scheduler code. MAIN's code path is unchanged (diff stays additive).
2. **DataProvider = empty shapes captured from the real code on an empty throw-away DB** (`scripts/demo/gen_empty_fixtures.py`), so the UI gets the exact keys it expects but no values.
3. **/legacy is not mirrored.** The old dashboard has ~200 endpoints and its shapes cannot be captured safely; the prompt's "old dashboard" item is therefore partial. Said openly in the final report.
4. Old `demo_web/` and its tests/workflow are archived under `_archive/demo_web_v1/` (git mv), not deleted.

## 6. Deploy gate (Phase 3)
Render exposes only env-var and trigger-deploy tools here; changing the demo service's branch/start command is a dashboard action by the owner. Deploying also changes a public site. Therefore Phase 3 is prepared (blueprint, env list, checks) but not executed without the owner's go-ahead.
