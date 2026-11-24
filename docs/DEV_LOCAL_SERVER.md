# Standard safe UI-testing tool: `scripts/dev_local_server.py`

```powershell
cd D:\sindhu
D:\sindhu_venv_stable\Scripts\python.exe scripts\dev_local_server.py
```
* Port 8431, own data folder (`%TEMP%\sindhu_p3_dev`, or `SINDHU_DEV_DATA`), safe start (no engine, no schedulers, no Telegram, no Supabase), a LOCAL test owner account `devowner` whose random password is written only to `<data dir>\dev_owner.txt`.
* Never uses production credentials. Use it for every UI/Playwright check. Production (`sindhu-cloud-1`) is never used for testing.
* Empty library for a "nothing there" view: set `SINDHU_STRATEGY_LIBRARY_DIR` to an empty folder first (used by `scripts/demo/parity_pass.py`).
* Demo next to it: `scripts/demo/run_local.py --pw-file <file> --port 8771` (throw-away guest passwords).
