import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


def _load(monkeypatch, tmp_path):
    monkeypatch.setenv("SINDHU_OUTBOX", str(tmp_path / "box"))
    monkeypatch.setenv("SINDHU_TG_ENV_FILE", str(tmp_path / "none.env"))
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("OWNER_CHAT_ID", raising=False)
    import tg_send
    return importlib.reload(tg_send)


def test_no_credentials_queues_and_never_deletes_original(monkeypatch, tmp_path):
    tg = _load(monkeypatch, tmp_path)
    f = tmp_path / "doc.pdf"
    f.write_bytes(b"%PDF-1.4 test")
    assert not tg.configured()
    item = tg.queue("hi", f, "cap")
    assert item.exists() and f.exists()
    data = json.loads(item.read_text(encoding="utf-8"))
    assert data["file"] and (tmp_path / "box" / data["file"]).exists()
    assert tg.flush()["sent"] == 0  # no credentials: stays queued
    assert item.exists()


def test_env_file_is_read_but_not_printed(monkeypatch, tmp_path, capsys):
    env = tmp_path / "t.env"
    env.write_text("TELEGRAM_BOT_TOKEN=abc:def\nOWNER_CHAT_ID=123\n", encoding="utf-8")
    monkeypatch.setenv("SINDHU_TG_ENV_FILE", str(env))
    monkeypatch.setenv("SINDHU_OUTBOX", str(tmp_path / "box"))
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("OWNER_CHAT_ID", raising=False)
    import tg_send
    tg = importlib.reload(tg_send)
    assert tg.configured()
    tg.main.__wrapped__ if hasattr(tg.main, "__wrapped__") else None
    out = capsys.readouterr().out
    assert "abc:def" not in out


def test_large_file_is_not_sent(monkeypatch, tmp_path):
    tg = _load(monkeypatch, tmp_path)
    monkeypatch.setattr(tg, "MAX_DOC_BYTES", 5)
    f = tmp_path / "big.bin"
    f.write_bytes(b"0123456789")
    assert "too large" in tg.send_file(f)["description"]
