# Demo deploy steps (owner does this in the Render dashboard; Claude never deploys)

Service: **sindhu-intelligence-demo** (srv-dbvsfa7f3r2c7380dkk0). Do NOT touch `sindhu-cloud-1`.

## 1. Settings tab
| Field | Value |
|---|---|
| Branch | `codex/demo-mirror` (after you merge it, the merged branch) |
| Build Command | `pip install -r demo_mirror/requirements.txt` |
| Start Command | `python -m uvicorn demo_mirror.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips '*'` |

Click **Save Changes**. (On 24 Nov the service still showed the OLD values: branch `codex/trading-intelligence`, build `pip install -r demo_web/requirements.txt`, last updated 20 Nov. Deploying with those would fail, because the old `demo_web` is archived in `_archive/demo_web_v1/`.)

## 2. Environment tab
1. **Remove** every old `DEMO_BRIDGE_*` variable and any `SINDHU_*`, `SUPABASE_*`, `TELEGRAM_*`, `DATABASE_URL`, exchange or AI key. The demo refuses to start if one of these names exists, and logs only the NAME.
2. **Add exactly these three** (copy the lines from `D:\sindhu\render_demo_env_paste.txt`, which only you can read; never paste them in chat):
   * `DEMO_MODE=1`
   * `DEMO_GUEST_HASHES=...`
   * `DEMO_SESSION_SECRET=...`
3. Optional: `DEMO_GUEST_DISABLED=guest3,guest4` to switch guests off.
4. Never add SUPABASE_ / TELEGRAM_ / exchange variables.

Save. Render redeploys.

## 3. Check
* `https://<demo-url>/health` shows `{"status":"ok","mode":"demo"}`.
* Open the demo URL, you land on the login page. Log in as `guest1`; the password is in `D:\sindhu\.env.master` section DEMO_GUESTS (`DEMO_GUEST1_PASSWORD`).
* Every page shows the banner "DEMO - sirf dekhne ke liye, real data/real paisa nahi" and empty states. Buttons that change something are greyed out and the server answers 403 "Demo mode: read only".
* The old dashboard is at `/legacy` (same look as MAIN, empty).
* Login stops after 1 hour; 5 wrong tries lock the address for 15 minutes.
* If the service does not start: Logs tab. A line `demo guard refused: forbidden variable names: ...` means one of the removed variables is still there.

## Rotate guest passwords
```powershell
cd D:\sindhu
D:\sindhu_venv_stable\Scripts\python.exe scripts\demo_rotate_guests.py
```
This writes new passwords only into `.env.master` and regenerates `render_demo_env_paste.txt`. Paste the new `DEMO_GUEST_HASHES` and `DEMO_SESSION_SECRET` into Render, save.

## Rollback
Set the Branch back to `codex/trading-intelligence` and restore the old build/start commands (see above). The old demo code is in `_archive/demo_web_v1/` (restore by moving it back).
