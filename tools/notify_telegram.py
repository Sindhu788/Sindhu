"""Ops Telegram notifier for the MASTER RUN (a separate bot from the SINDHU trading bot).

    from tools.notify_telegram import send, send_file, flush_outbox
    send("PROGRESS: 8% | P1 Telegram Ops | 1h\n✅ done: ...")

Rules (docs/TELEGRAM_OPS.md):
* credentials come ONLY from the master env file (TELEGRAM_OPS_BOT_TOKEN, TELEGRAM_OPS_CHAT_ID); values are never printed or logged
* messages go ONLY to TELEGRAM_OPS_CHAT_ID; any other chat id is refused
* every outgoing byte passes redact(); names of secrets may appear, values never
* no credentials -> OUTBOX MODE: text is written to D:\\SINDHU_HUB\\_outbox and flushed later (flush_outbox)
* never raises into the caller; max 20 messages per hour (the rest is batched into one digest); text is split at 3500 chars
"""
import json
import mimetypes
import os
import re
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path

ENV_NAME = ".env.master"
TOKEN_VAR = "TELEGRAM_OPS_BOT_TOKEN"
CHAT_VAR = "TELEGRAM_OPS_CHAT_ID"
OUTBOX = Path(os.environ.get("SINDHU_OUTBOX", r"D:\SINDHU_HUB\_outbox"))
MAX_LEN = 3500
MAX_PER_HOUR = 20
FILE_LIMIT = 50 * 1024 * 1024
PHOTO_LIMIT = 10 * 1024 * 1024
FORBIDDEN_NAMES = re.compile(r"(^|[\\/])(\.env.*|.*\.(key|pem|jks|keystore|sql|dump|bak|db|sqlite3?))$", re.I)

_SHA_LABEL = re.compile(r"(sha-?256|sha-?1|md5|sha)\s*[:=]?\s*$", re.I)
_PATTERNS = [
    ("jwt", re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{6,}")),
    ("tg_token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}")),
    ("prefixed", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})")),
    ("pwhash", re.compile(r"\$(?:2[aby]|argon2(?:id|i|d)?)\$[^\s,;|]{20,}")),
    ("url_creds", re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]+@[^\s]+", re.I)),
    ("hex", re.compile(r"\b[0-9a-fA-F]{32,}\b")),
    ("b64", re.compile(r"(?<![A-Za-z0-9+/=_-])[A-Za-z0-9+/_-]{40,}={0,2}(?![A-Za-z0-9+/=_-])")),
]


# ---------------------------------------------------------------- env
def env_candidates():
    out = []
    if os.environ.get("SINDHU_ENV_FILE"):
        out.append(Path(os.environ["SINDHU_ENV_FILE"]))
    out.append(Path(__file__).resolve().parents[1] / ENV_NAME)
    out.append(Path(r"D:\sindhu") / ENV_NAME)
    return out


def find_env_file():
    for p in env_candidates():
        if p.is_file():
            return p
    return None


def parse_env(text):
    out = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        k, v = k.strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        if k and v:
            out[k] = v
    return out


def load_values(env_file=None):
    """-> {NAME: value} from the master env file (empty dict when missing). Values stay inside this process."""
    p = Path(env_file) if env_file else find_env_file()
    try:
        return parse_env(p.read_text(encoding="utf-8")) if p and p.is_file() else {}
    except OSError:
        return {}


def credentials(env_file=None):
    v = load_values(env_file)
    return v.get(TOKEN_VAR, ""), v.get(CHAT_VAR, "")


# ---------------------------------------------------------------- redaction
def redact(text, values=None, env_file=None):
    """Replace anything that looks like a secret with [redacted]. Returns (clean_text, kinds_triggered). kinds are NAMES of
    pattern classes or env variable names, never the matched text."""
    if text is None:
        return "", []
    text = str(text)
    kinds = []
    vals = load_values(env_file) if values is None else values
    for name, val in sorted(vals.items(), key=lambda kv: -len(kv[1])):
        if len(val) >= 6 and val in text:
            text = text.replace(val, "[redacted]")
            kinds.append("env:" + name)
    for name, pat in _PATTERNS:
        def sub(m, name=name):
            if name in ("hex", "b64") and _SHA_LABEL.search(text[max(0, m.start() - 12):m.start()]):
                return m.group(0)                      # a labelled file checksum is public information, not a secret
            kinds.append(name)
            return "[redacted]"
        text = pat.sub(sub, text)
    # KEY=value lines for any variable that exists in the master file (even when its value is short)
    for name in vals:
        pat = re.compile(r"(?m)^(\s*" + re.escape(name) + r"\s*=)(.*)$")
        if pat.search(text):
            text = pat.sub(lambda m: m.group(1) + "[redacted]", text)
            kinds.append("env_line:" + name)
    return text, sorted(set(kinds))


def _note_redaction(kinds):
    """Names only, appended to docs/OWNER_TODO.md of this checkout when it exists (best effort)."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return
    try:
        todo = Path(__file__).resolve().parents[1] / "docs" / "OWNER_TODO.md"
        if todo.is_file():
            with todo.open("a", encoding="utf-8") as f:
                f.write(f"\n- REDACTION_EVENT {datetime.now():%Y-%m-%d %H:%M}: classes={','.join(kinds)} (an outgoing message contained secret-like text; it was redacted)\n")
    except OSError:
        pass


# ---------------------------------------------------------------- outbox
def _stamp():
    return datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]


def _to_outbox(text, reason=""):
    try:
        OUTBOX.mkdir(parents=True, exist_ok=True)
        name = _stamp()
        (OUTBOX / f"{name}.txt").write_text(text, encoding="utf-8")
        return name
    except OSError:
        return None


def _outbox_file(path, caption):
    try:
        OUTBOX.mkdir(parents=True, exist_ok=True)
        name = _stamp()
        src = Path(path)
        (OUTBOX / f"{name}.json").write_text(json.dumps({"created": name, "file": str(src), "caption": caption}), encoding="utf-8")
        return name
    except OSError:
        return None


# ---------------------------------------------------------------- rate limit
def _rate_path():
    return OUTBOX / ".ops_rate.json"


def _rate_take(now=None):
    """True when another message may go out this hour (and counts it)."""
    now = now or time.time()
    try:
        data = json.loads(_rate_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = []
    data = [t for t in data if now - t < 3600]
    ok = len(data) < MAX_PER_HOUR
    if ok:
        data.append(now)
    try:
        OUTBOX.mkdir(parents=True, exist_ok=True)
        _rate_path().write_text(json.dumps(data), encoding="utf-8")
    except OSError:
        pass
    return ok


# ---------------------------------------------------------------- transport
def _post(token, method, fields, files=None, timeout=30):
    """Default transport. Returns parsed JSON dict. Tests replace this function."""
    url = f"https://api.telegram.org/bot{token}/{method}"
    if files:
        boundary = "----sindhu" + uuid.uuid4().hex
        body = b""
        for k, v in fields.items():
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, (fname, data) in files.items():
            ctype = mimetypes.guess_type(fname)[0] or "application/octet-stream"
            body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{fname}"\r\nContent-Type: {ctype}\r\n\r\n').encode() + data + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(fields).encode())
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


import urllib.parse  # noqa: E402  (used by _post)


def _call(token, method, fields, files=None, sleep=time.sleep):
    delay = 1.0
    for attempt in range(5):
        try:
            res = _post(token, method, fields, files)
            if res.get("ok"):
                return True
        except Exception:
            pass
        if attempt < 4:
            sleep(delay)
            delay = min(delay * 2, 30)
    return False


def _chunks(text):
    return [text[i:i + MAX_LEN] for i in range(0, len(text), MAX_LEN)] or [""]


# ---------------------------------------------------------------- public API
def send(text, chat_id=None, env_file=None):
    """Send plain text to the ops chat. Returns 'sent', 'outbox', 'blocked' or 'error'. Never raises."""
    try:
        values = load_values(env_file)
        token, chat = values.get(TOKEN_VAR, ""), values.get(CHAT_VAR, "")
        clean, kinds = redact(text, values)
        if kinds:
            _note_redaction([k.split(":")[0] if k.startswith("env") else k for k in kinds])
        if chat_id is not None and chat and str(chat_id) != str(chat):
            return "blocked"                         # only the configured ops chat is ever used
        if chat_id is not None and not chat:
            return "blocked"
        if not token or not chat:
            _to_outbox(clean, "no credentials")
            return "outbox"
        if not _rate_take():
            _to_outbox(clean, "rate limit")          # digest: flush_outbox sends these together
            return "outbox"
        ok = all(_call(token, "sendMessage", {"chat_id": chat, "text": c}) for c in _chunks(clean))
        if ok:
            return "sent"
        _to_outbox(clean, "send failed")
        return "outbox"
    except Exception:
        try:
            _to_outbox(redact(text, {})[0], "exception")
        except Exception:
            pass
        return "error"


def send_file(path, caption="", chat_id=None, env_file=None):
    """Send a file. <=50 MB direct (image <=10 MB as photo); larger files: a text message with name/size/sha256 instead.
    Forbidden kinds (.env*, keys, dumps, databases) are refused."""
    try:
        import hashlib
        p = Path(path)
        if FORBIDDEN_NAMES.search(str(p)):
            return "blocked"
        if not p.is_file():
            return "error"
        size = p.stat().st_size
        values = load_values(env_file)
        token, chat = values.get(TOKEN_VAR, ""), values.get(CHAT_VAR, "")
        cap, _ = redact(caption, values)
        if chat_id is not None and (not chat or str(chat_id) != str(chat)):
            return "blocked"
        if size > FILE_LIMIT:
            h = hashlib.sha256()
            with p.open("rb") as f:
                for blk in iter(lambda: f.read(1 << 20), b""):
                    h.update(blk)
            return send(f"{cap}\n📎 file too big for Telegram: {p.name} | {size / 1048576:.1f} MB | sha256: {h.hexdigest()} | path: {p}", env_file=env_file)
        if not token or not chat:
            _outbox_file(p, cap)
            return "outbox"
        if not _rate_take():
            _outbox_file(p, cap)
            return "outbox"
        is_img = p.suffix.lower() in (".png", ".jpg", ".jpeg") and size <= PHOTO_LIMIT
        method, field = ("sendPhoto", "photo") if is_img else ("sendDocument", "document")
        ok = _call(token, method, {"chat_id": chat, "caption": cap[:1000]}, {field: (p.name, p.read_bytes())})
        if ok:
            return "sent"
        _outbox_file(p, cap)
        return "outbox"
    except Exception:
        return "error"


def flush_outbox(env_file=None):
    """Send queued outbox items once credentials exist. Returns the number delivered. Old '{created,text}' json items, '.txt' items and
    '{file,caption}' items are understood. Delivered items are renamed *.sent (never deleted)."""
    delivered = 0
    try:
        token, chat = credentials(env_file)
        if not token or not chat or not OUTBOX.is_dir():
            return 0
        texts = []
        for p in sorted(OUTBOX.glob("*.txt")) + sorted(OUTBOX.glob("*.json")):
            if p.name.startswith("."):
                continue
            try:
                if p.suffix == ".txt":
                    texts.append((p, p.read_text(encoding="utf-8")))
                else:
                    d = json.loads(p.read_text(encoding="utf-8"))
                    if d.get("file"):
                        if send_file(d["file"], d.get("caption", ""), env_file=env_file) == "sent":
                            p.rename(p.with_suffix(p.suffix + ".sent"))
                            delivered += 1
                    elif d.get("text"):
                        texts.append((p, d["text"]))
            except (OSError, ValueError):
                continue
        if texts:
            joined = "\n\n".join(t for _, t in texts) if len(texts) > 3 else None
            if joined is not None:                      # more than 3 queued items: one digest
                if send("📬 digest of queued messages\n" + joined, env_file=env_file) == "sent":
                    for p, _ in texts:
                        p.rename(p.with_suffix(p.suffix + ".sent"))
                    delivered += len(texts)
            else:
                for p, t in texts:
                    if send(t, env_file=env_file) == "sent":
                        p.rename(p.with_suffix(p.suffix + ".sent"))
                        delivered += 1
    except Exception:
        pass
    return delivered


def discover_chat_id(env_file=None):
    """Token present but chat id missing: read the owner's /start from getUpdates once and store the id in the master file.
    Returns True when stored. The id is never printed."""
    try:
        p = Path(env_file) if env_file else find_env_file()
        values = load_values(p)
        token = values.get(TOKEN_VAR, "")
        if not token or values.get(CHAT_VAR) or not p:
            return False
        res = _post(token, "getUpdates", {"timeout": 0})
        for u in reversed(res.get("result", [])):
            m = u.get("message") or {}
            if (m.get("chat") or {}).get("type") == "private" and str(m.get("text", "")).startswith("/start"):
                cid = str(m["chat"]["id"])
                lines = p.read_text(encoding="utf-8").splitlines()
                for i, ln in enumerate(lines):
                    if ln.strip().startswith(CHAT_VAR + "="):
                        lines[i] = f"{CHAT_VAR}={cid}"
                        break
                else:
                    lines.append(f"{CHAT_VAR}={cid}")
                p.write_text("\n".join(lines) + "\n", encoding="utf-8")
                return True
    except Exception:
        pass
    return False


def progress_line(pct, phase, elapsed):
    return f"PROGRESS: {pct}% | {phase} | {elapsed}"


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--flush":
        print("delivered:", flush_outbox())
    elif len(sys.argv) > 1:
        print(send(" ".join(sys.argv[1:])))
    else:
        t, c = credentials()
        print("token set:", bool(t), "| chat id set:", bool(c))
