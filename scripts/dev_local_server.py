"""Local UI check server (Prompt 3). Isolated data folder, safe start (no engine, no schedulers, no Telegram), a LOCAL test owner account.
Never uses production credentials. The test password is random and written only to <data dir>/dev_owner.txt.

  python scripts/dev_local_server.py            (port 8431, data in %TEMP%/sindhu_p3_dev)
"""
import os
import secrets
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SINDHU_DEV_DATA") or os.path.join(tempfile.gettempdir(), "sindhu_p3_dev")
os.makedirs(DATA, exist_ok=True)
os.environ["SINDHU_DATA_DIR"] = DATA
os.environ["SINDHU_SAFE_START"] = "1"
os.environ["SINDHU_OPEN_BROWSER"] = "0"
os.environ["SINDHU_ASSETS_DEV"] = "1"          # rebuild the asset manifest on every request so JS/CSS edits show at once
os.environ.setdefault("PORT", "8431")
for k in ("SINDHU_ENTRY_TOKEN", "SINDHU_ENTRY_CODE", "DATABASE_URL", "TELEGRAM_BOT_TOKEN"):
    os.environ.pop(k, None)
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from sindhu_web import auth  # noqa: E402

note = os.path.join(DATA, "dev_owner.txt")
if not auth.has_credentials() or not os.path.exists(note):
    pw = secrets.token_urlsafe(12)
    auth.set_credentials("devowner", pw)
    open(note, "w", encoding="utf-8").write(f"devowner\n{pw}\n")

from sindhu_web.server import run  # noqa: E402

run(host="127.0.0.1")
