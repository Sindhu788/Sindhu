"""Owner-only Telegram sender (stdlib only). PAPER-trading project.

Reads TELEGRAM_BOT_TOKEN and OWNER_CHAT_ID from the environment, or from the local env file
(default %USERPROFILE%\\.sindhu\\telegram.env, one KEY=VALUE per line, outside every repo).
Values are never printed or logged. Only the owner's private chat id is used (never a group).

If the values are missing, messages/files are queued in the outbox folder and sent later with
`python scripts/tg_send.py --flush`.

Usage:
  python scripts/tg_send.py --text "hello"
  python scripts/tg_send.py --file report.pdf --caption "caption"
  python scripts/tg_send.py --flush
  python scripts/tg_send.py --status
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

MAX_DOC_BYTES = 49 * 1024 * 1024
ENV_FILE = Path(os.environ.get("SINDHU_TG_ENV_FILE") or (Path.home() / ".sindhu" / "telegram.env"))


def outbox_dir() -> Path:
    override = os.environ.get("SINDHU_OUTBOX")
    if override:
        return Path(override)
    # NOTE: Windows paths are case-insensitive, so D:\SINDHU would be the same folder as the repo D:\sindhu.
    # The owner hub therefore lives in D:\SINDHU_HUB (outside every git repo).
    hub = Path(r"D:\SINDHU_HUB")
    if hub.exists():
        return hub / "_outbox"
    return Path.home() / ".sindhu" / "_outbox"


def _read_env_file() -> dict:
    out = {}
    try:
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return out


def credentials() -> tuple[str | None, str | None]:
    fileenv = _read_env_file()
    token = os.environ.get("TELEGRAM_BOT_TOKEN") or fileenv.get("TELEGRAM_BOT_TOKEN")
    chat = os.environ.get("OWNER_CHAT_ID") or fileenv.get("OWNER_CHAT_ID")
    return token, chat


def configured() -> bool:
    t, c = credentials()
    return bool(t and c)


def _api(token: str, method: str, fields: dict, file: tuple[str, Path] | None = None, timeout: int = 120) -> dict:
    url = f"https://api.telegram.org/bot{token}/{method}"
    if file is None:
        data = urllib.parse.urlencode(fields).encode()
        req = urllib.request.Request(url, data=data)
    else:
        boundary = uuid.uuid4().hex
        parts = []
        for k, v in fields.items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        fname = file[1].name
        ctype = mimetypes.guess_type(fname)[0] or "application/octet-stream"
        parts.append((f'--{boundary}\r\nContent-Disposition: form-data; name="{file[0]}"; filename="{fname}"\r\n'
                      f"Content-Type: {ctype}\r\n\r\n").encode())
        parts.append(file[1].read_bytes())
        parts.append(f"\r\n--{boundary}--\r\n".encode())
        req = urllib.request.Request(url, data=b"".join(parts),
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:  # body has the reason, never the token
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"ok": False, "description": f"HTTP {e.code}"}
    except Exception as e:  # network errors: message only (the URL holds the token, so do not echo it)
        return {"ok": False, "description": type(e).__name__}



def send_text(text: str) -> dict:
    token, chat = credentials()
    if not (token and chat):
        return {"ok": False, "description": "no credentials"}
    r = _api(token, "sendMessage", {"chat_id": chat, "text": text[:4000]})
    return {"ok": bool(r.get("ok")), "message_id": (r.get("result") or {}).get("message_id"),
            "description": r.get("description")}


def send_file(path: str | Path, caption: str = "") -> dict:
    token, chat = credentials()
    p = Path(path)
    if not p.is_file():
        return {"ok": False, "description": "file missing"}
    if p.stat().st_size > MAX_DOC_BYTES:
        return {"ok": False, "description": "file too large (> 49 MB): send name/size/sha only"}
    if not (token and chat):
        return {"ok": False, "description": "no credentials"}
    r = _api(token, "sendDocument", {"chat_id": chat, "caption": caption[:1000]}, ("document", p), timeout=600)
    return {"ok": bool(r.get("ok")), "message_id": (r.get("result") or {}).get("message_id"),
            "description": r.get("description")}


def queue(text: str = "", file: str | Path | None = None, caption: str = "") -> Path:
    box = outbox_dir()
    box.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]
    item = {"created": stamp, "text": text, "caption": caption, "file": None}
    if file is not None:
        src = Path(file)
        if src.is_file() and src.stat().st_size <= MAX_DOC_BYTES:
            dst = box / f"{stamp}__{src.name}"
            shutil.copy2(src, dst)  # copy only; the original is never touched
            item["file"] = dst.name
        else:
            item["text"] = (text + "\n" if text else "") + f"[file not queued: {src.name}]"
    (box / f"{stamp}.json").write_text(json.dumps(item, ensure_ascii=False, indent=1), encoding="utf-8")
    return box / f"{stamp}.json"


def flush() -> dict:
    """Send everything in the outbox; delivered items are renamed *.sent (not deleted)."""
    if not configured():
        return {"sent": 0, "pending": len(list(outbox_dir().glob("*.json"))), "note": "no credentials"}
    box = outbox_dir()
    sent = failed = 0
    for jf in sorted(box.glob("*.json")):
        item = json.loads(jf.read_text(encoding="utf-8"))
        ok = True
        if item.get("file"):
            ok = send_file(box / item["file"], item.get("caption") or item.get("text") or "").get("ok", False)
            if ok and item.get("text") and item.get("caption"):
                ok = send_text(item["text"]).get("ok", False)
        elif item.get("text"):
            ok = send_text(item["text"]).get("ok", False)
        if ok:
            jf.rename(jf.with_suffix(".sent"))
            sent += 1
        else:
            failed += 1
    return {"sent": sent, "failed": failed}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--text")
    ap.add_argument("--file")
    ap.add_argument("--caption", default="")
    ap.add_argument("--flush", action="store_true")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    if a.status:
        print(json.dumps({"configured": configured(), "outbox": str(outbox_dir()),
                          "pending": len(list(outbox_dir().glob("*.json"))) if outbox_dir().exists() else 0}))
        return 0
    if a.flush:
        print(json.dumps(flush()))
        return 0
    if a.file:
        r = send_file(a.file, a.caption)
        if not r["ok"] and r.get("description") == "no credentials":
            print("queued:", queue(a.text or "", a.file, a.caption).name)
            return 0
        print(json.dumps({k: r[k] for k in ("ok", "message_id", "description")}))
        return 0 if r["ok"] else 1
    if a.text:
        r = send_text(a.text)
        if not r["ok"] and r.get("description") == "no credentials":
            print("queued:", queue(a.text).name)
            return 0
        print(json.dumps({k: r[k] for k in ("ok", "message_id", "description")}))
        return 0 if r["ok"] else 1
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
