# Python environments on this PC (GGM L3, 20 Nov 2026)

| venv | Python | packages | used for | key packages |
|---|---|---|---|---|
| D:\sindhu_venv_stable | 3.13.14 | 77 | server tests (pytest), local dev server, Playwright UI checks, research scripts that do not read parquet | fastapi 0.162.0, uvicorn 0.54.0, pandas 3.1.0, numpy 2.5.4, ccxt 4.5.91, requests, bcrypt 4.2.1, pytest 9.2.0, playwright 1.64.1 - **no pyarrow** |
| D:\sindhu_venv_data | 3.13.14 | 11 | research that reads the parquet stores (D:\sindhu_p12_data, D:\sindhu_p13_data): research.ggm.scorecard, research.p13 | pandas 3.1.1, numpy 2.5.4, **pyarrow 21.0.0**, requests |

Other folders (D:\sindhu_venv, D:\sindhu_venv_bt, D:\sindhu_backup_venv_20261104) are older environments; they are not used by current scripts and were not touched.

Exact package lists (pip freeze): `requirements-research.txt` (stable) and `requirements-data.txt` (data). The cloud server uses its own pinned `requirements-cloud.txt` (unchanged).

## Recommendation
Keep both for now (nothing is deleted). The only real difference is pyarrow. A single environment would be: stable + `pip install pyarrow==21.0.0`.
That is one command the owner (or the next session) can run; it does not change any test result:
`D:\sindhu_venv_stable\Scripts\python.exe -m pip install pyarrow==21.0.0`
After that, D:\sindhu_venv_data is no longer needed (keep it until the scorecard has been re-run once from stable).
