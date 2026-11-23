"""Ops Telegram notifier: send (mocked transport), redaction with FAKE secrets, wrong-chat block, rate limit, outbox, no crash."""
import json
import time

import pytest

from tools import notify_telegram as nt

FAKE_TOKEN = "1234567890:" + "AbCdEfGhIjKlMnOpQrStUvWxYz012345_-"
FAKE_CHAT = "424242"


@pytest.fixture
def env(tmp_path, monkeypatch):
    f = tmp_path / ".env.master"
    f.write_text(f"TELEGRAM_OPS_BOT_TOKEN={FAKE_TOKEN}\nTELEGRAM_OPS_CHAT_ID={FAKE_CHAT}\nSOME_SERVICE_KEY=fake-value-123456\n", encoding="utf-8")
    box = tmp_path / "outbox"
    monkeypatch.setattr(nt, "OUTBOX", box)
    calls = []

    def fake_post(token, method, fields, files=None, timeout=30):
        calls.append((method, dict(fields), files))
        return {"ok": True}
    monkeypatch.setattr(nt, "_post", fake_post)
    monkeypatch.setattr(nt.time, "sleep", lambda s: None)
    return f, box, calls


def test_send_delivers_to_ops_chat(env):
    f, box, calls = env
    assert nt.send("PROGRESS: 8% | P1 test\n✅ done", env_file=f) == "sent"
    assert calls[0][0] == "sendMessage" and calls[0][1]["chat_id"] == FAKE_CHAT


def test_wrong_chat_id_blocked(env):
    f, box, calls = env
    assert nt.send("hello", chat_id="999", env_file=f) == "blocked"
    assert calls == []


def test_explicit_correct_chat_ok(env):
    f, box, calls = env
    assert nt.send("hello", chat_id=FAKE_CHAT, env_file=f) == "sent"


def test_long_text_split_at_3500(env):
    f, box, calls = env
    nt.send("a b " * 2000, env_file=f)
    assert len(calls) == 3 and all(len(c[1]["text"]) <= 3500 for c in calls)


@pytest.mark.parametrize("secret", [
    FAKE_TOKEN,
    "ghp_" + "a1B2c3D4e5F6g7H8i9J0",
    "sk-" + "abcdefghijklmnop1234",
    "0123456789abcdef0123456789abcdef0123",
    "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abcdefghijk",
    "$2b$12$abcdefghijklmnopqrstuuABCDEFGHIJKLMNOPQRSTUVWXYZ01234",
    "postgresql://user:hunter2pass@db.example.com:5432/x",
    "fake-value-123456",
])
def test_redaction(env, secret):
    f, box, calls = env
    clean, kinds = nt.redact(f"note {secret} end", env_file=f)
    assert secret not in clean and "[redacted]" in clean and kinds


def test_redaction_applies_on_send(env):
    f, box, calls = env
    nt.send(f"token is {FAKE_TOKEN}", env_file=f)
    assert FAKE_TOKEN not in calls[0][1]["text"]


def test_env_line_redacted(env):
    f, box, calls = env
    clean, kinds = nt.redact("SOME_SERVICE_KEY=x\nok line", env_file=f)
    assert "x\n" not in clean.split("\n")[0].split("=")[1] and "[redacted]" in clean


def test_labelled_sha256_kept(env):
    f, box, calls = env
    h = "a" * 64
    clean, _ = nt.redact(f"file.apk sha256: {h}", env_file=f)
    assert h in clean
    clean2, _ = nt.redact(f"random {h}", env_file=f)
    assert h not in clean2


def test_normal_text_untouched(env):
    f, box, calls = env
    t = "PROGRESS: 12% | P3 FD folders\n• tests: 412 pass / 0 fail"
    assert nt.redact(t, env_file=f)[0] == t


def test_outbox_mode_without_credentials(tmp_path, monkeypatch):
    f = tmp_path / ".env.master"
    f.write_text("TELEGRAM_OPS_BOT_TOKEN=\nTELEGRAM_OPS_CHAT_ID=\n", encoding="utf-8")
    box = tmp_path / "ob"
    monkeypatch.setattr(nt, "OUTBOX", box)
    assert nt.send("queued message", env_file=f) == "outbox"
    assert len(list(box.glob("*.txt"))) == 1


def test_flush_outbox_delivers_and_keeps_files(env):
    f, box, calls = env
    box.mkdir()
    (box / "20260101-000000-aaaaaa.txt").write_text("text item", encoding="utf-8")
    (box / "20261121-180723-92d6d4.json").write_text(json.dumps({"created": "x", "text": "legacy item"}), encoding="utf-8")
    assert nt.flush_outbox(env_file=f) == 2
    assert not list(box.glob("*.txt")) and len(list(box.glob("*.sent"))) == 2     # renamed, never deleted


def test_flush_digest_for_many(env):
    f, box, calls = env
    box.mkdir()
    for i in range(5):
        (box / f"2026010{i}-000000-a{i}.txt").write_text(f"item {i}", encoding="utf-8")
    assert nt.flush_outbox(env_file=f) == 5
    assert len(calls) == 1 and "digest" in calls[0][1]["text"]


def test_rate_limit_batches_to_outbox(env):
    f, box, calls = env
    results = [nt.send(f"m{i}", env_file=f) for i in range(23)]
    assert results.count("sent") == 20 and results.count("outbox") == 3
    assert len(list(box.glob("*.txt"))) == 3


def test_network_failure_never_raises(env, monkeypatch):
    f, box, calls = env

    def boom(*a, **k):
        raise OSError("network down")
    monkeypatch.setattr(nt, "_post", boom)
    assert nt.send("will fail", env_file=f) == "outbox"
    assert len(list(box.glob("*.txt"))) == 1


def test_send_file_forbidden_kinds_blocked(env, tmp_path):
    f, box, calls = env
    for name in (".env.master", "x.key", "x.pem", "dump.sql", "data.sqlite3"):
        p = tmp_path / name
        p.write_text("x")
        assert nt.send_file(p, "c", env_file=f) == "blocked"
    assert calls == []


def test_send_file_png_as_photo(env, tmp_path):
    f, box, calls = env
    p = tmp_path / "a.png"
    p.write_bytes(b"\x89PNG" + b"0" * 100)
    assert nt.send_file(p, "shot", env_file=f) == "sent"
    assert calls[0][0] == "sendPhoto"


def test_big_file_becomes_text_with_sha(env, tmp_path, monkeypatch):
    f, box, calls = env
    monkeypatch.setattr(nt, "FILE_LIMIT", 10)
    p = tmp_path / "big.apk"
    p.write_bytes(b"x" * 100)
    assert nt.send_file(p, "apk", env_file=f) == "sent"
    t = calls[0][1]["text"]
    assert calls[0][0] == "sendMessage" and "big.apk" in t and "sha256: " in t and len(t.split("sha256: ")[1].split(" ")[0]) == 64


def test_discover_chat_id(tmp_path, monkeypatch):
    f = tmp_path / ".env.master"
    f.write_text(f"TELEGRAM_OPS_BOT_TOKEN={FAKE_TOKEN}\nTELEGRAM_OPS_CHAT_ID=\n", encoding="utf-8")
    monkeypatch.setattr(nt, "_post", lambda *a, **k: {"ok": True, "result": [{"message": {"text": "/start", "chat": {"id": 777, "type": "private"}}}]})
    assert nt.discover_chat_id(f) is True
    assert "TELEGRAM_OPS_CHAT_ID=777" in f.read_text()


def test_progress_line():
    assert nt.progress_line(8, "P1 Telegram Ops", "1h") == "PROGRESS: 8% | P1 Telegram Ops | 1h"
