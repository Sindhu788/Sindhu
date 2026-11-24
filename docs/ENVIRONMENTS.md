# Python environments on this laptop (MASTER RUN P3, 24 Nov 2026)

All four are Python 3.13.14. Virtual environments store absolute paths inside their scripts, so they are NOT moved (hub shortcuts only, see `docs/FOLDER_MAP.md`). Versions below were read with `pip list`, nothing was installed or upgraded.

| venv | use | pyarrow | pandas | numpy | ccxt | fastapi | extra |
|---|---|---|---|---|---|---|---|
| `D:\sindhu_venv_stable` | main: tests, servers, Playwright, demo | **no** | 3.1.0 | 2.5.4 | 4.5.93 | 0.162.0 | bcrypt 4.2.1, playwright 1.64.1, pytest 9.2.0 |
| `D:\sindhu_venv` | older copy of the same stack | no | 3.1.0 | 2.5.4 | 4.5.91 | 0.162.0 | playwright, pytest |
| `D:\sindhu_venv_bt` | backtests, parquet | **21.0.0** | 3.1.0 | 2.5.4 | 4.5.91 | 0.162.0 | playwright, pytest |
| `D:\sindhu_venv_data` | data jobs (small) | **21.0.0** | 3.1.1 | 2.5.4 | - | - | requests only |

The real difference: **only `_bt` and `_data` have pyarrow**. `sindhu_venv_stable` cannot read or write parquet. Rule: tests and servers use `_stable`; anything that reads/writes parquet (research data jobs, `scripts/refresh_daily_parquet.py` parquet output) uses `_data` or `_bt`. `scripts/refresh_daily_parquet.py` always writes csv and adds parquet only when pyarrow is importable.

Not installed anywhere (needed by later phases): gitleaks was installed with winget on 24 Nov (8.30.1); flutter, java, adb, apksigner, manim, vectorbt, quantstats, yt-dlp, edge-tts are missing (see `docs/OWNER_TODO.md`).

Do not upgrade packages blindly: the test baseline (3926 passed) was measured with `_stable` as listed above. Pin first (`pip freeze > requirements-lock.txt`), then upgrade one package at a time, rerun the suite.
