"""Phase-end / BLOCKED / FAILED notifier for the owner (Hinglish, short). Uses scripts/tg_send.py.

  from scripts.notify import notify          (or: python scripts/notify.py "text" [--file path --caption c])

Sends to Telegram if credentials exist; otherwise queues in the outbox (see tg_send.py). Never raises,
never prints secrets. Files above 49 MB are NOT sent: only name, size and SHA-256 go in the text.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tg_send  # noqa: E402


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def notify(text: str, file: str | None = None, caption: str = "") -> dict:
    try:
        if file:
            p = Path(file)
            if p.is_file() and p.stat().st_size > tg_send.MAX_DOC_BYTES:
                text = (text + "\n" if text else "") + (
                    f"File bada hai (Telegram limit): {p.name} | {p.stat().st_size / 1e6:.1f} MB | "
                    f"SHA-256 {_sha256(p)} | folder {p.parent}")
                file = None
        if file:
            r = tg_send.send_file(file, caption or text)
            if r.get("description") == "no credentials":
                tg_send.queue(text, file, caption or text)
                return {"ok": False, "queued": True}
            return r
        r = tg_send.send_text(text)
        if r.get("description") == "no credentials":
            tg_send.queue(text)
            return {"ok": False, "queued": True}
        return r
    except Exception as e:  # notifier must never break a job
        return {"ok": False, "description": type(e).__name__}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("text")
    ap.add_argument("--file")
    ap.add_argument("--caption", default="")
    a = ap.parse_args()
    print(notify(a.text, a.file, a.caption))
