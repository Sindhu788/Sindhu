# Code map (top-level directories, from the F3 audit and the repo listing, 8 Nov 2026)

| Directory | What it does |
|---|---|
| `cloud_runtime/` | Cloud entry point (`app.py`, FastAPI), keepalive. Imports no heavy research code. |
| `sindhu_web/` | Dashboard: `server.py`, `auth.py`, API routers in `api/` (e.g. `reports_v3.py`), static v2 pages, legacy app at `/legacy`. |
| `paper_trading/` | Engine, wallet (MAIN_WALLET and caps), entry gates, risk layer (`risk_v3.py`, `shock_watch.py`, `depeg_watch.py`, `event_calendar.py`, `feed_guard.py`, `data_quality.py`, `cross_check.py`), reports (`scorecard.py`, `alerts_v3.py`, `drift_report.py`, `edge_report.py`, `champion_v3.py`), learning modules (`learning_v3.py`). |
| `data_engine/` | Database backend (SQLite or Postgres via `db_backend.py`), `storage.py`, candle fetch/cache, clock drift, DB size guard. |
| `data_platform/` | Datasets, lockbox (`lockbox_v3.py`), test register, validation rigor (`rigor.py`), downloaders. |
| `backtest_engine/` | Backtester, cost model, benchmarks (`benchmarks_v3.py`), strategy library access. |
| `research/` | V3 research: ST runner (`run_st.py`), analysis, walk-forward, job queue, forward discipline, universe. `research/strategies_v3/` holds the ST1-ST10 code. |
| `strategies/`, `sindhu_strategy/` | Strategy library (`strategies/library/<id>/meta.json`), base classes, builders and lifecycle. |
| `evolution_engine/`, `automation_pipeline/`, `self_learning_engine/`, `knowledge_*`, `ai_integration/`, `external_signals/` | Laptop-only research and helper modules; not loaded by the Cloud runtime. |
| `tools/` | Operational tools: `backup_cloud.py`, `restore_test.py`, `explain_decision.py`, `reset_dashboard_user.py`, `capacity_check.py`, `prune_proposal.py`, `clean_stuck_jobs.py`, parity and equivalence tools. |
| `scripts/` | One-off helper scripts (many `_tmp_*`); not part of the runtime. |
| `tests/` | pytest suite (about 406 files). |
| `docs/` | All documentation; `docs/strategies_v3/` for ST specs and results; `docs/HANDOVER/` this folder. |
| `data/` | Local data and config, git-ignored (holds secrets on the laptop). Never commit. |
| `archive/`, `ops/`, `dashboard/` | Archived rows/files from cleanups; operational helpers and older dashboard assets (purpose NOT VERIFIED in detail). |

| `sql/` | Prepared SQL that is NOT applied automatically (V4 SEC-B RLS plan: `rls_enable_all_public_tables.sql`, rollback, checks). Only the owner runs it, after writing "RLS laga do". |
| `ops/` | `ops/local/start_local.cmd` (git copy of the laptop launcher), `ops/windows_tasks/install_tasks.cmd` (owner installs), `ops/soak/` (soak monitor). |

Key root files: `render.yaml` (Cloud build `pip install -r requirements-cloud.txt` and start command), `run.py`, `web_main.py`, `pytest.ini`, `CHANGELOG.md` (V4 A5).
Laptop folders outside git: `D:\sindhu_runtime` (start/stop scripts, logs), `D:\sindhu_data` (candle datasets), `D:\sindhu_backups` (weekly Cloud backups), venvs `D:\sindhu_venv_stable` and `D:\sindhu_venv_bt`.
Not checked line by line here; where a purpose is not stated above it is NOT VERIFIED.
