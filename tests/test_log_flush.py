"""Every log line is flushed at once: on Render stdout is a pipe, and at ~33 lines/hour an unflushed buffer hid the scan for an hour."""
import builtins


def test_log_prints_with_flush(monkeypatch, tmp_path):
    from data_engine import logging_setup
    monkeypatch.setattr(logging_setup, "LOG_FILE", str(tmp_path / "x.log"))
    seen = []
    real = builtins.print
    monkeypatch.setattr(builtins, "print", lambda *a, **k: seen.append(k) or real(*a, **{x: y for x, y in k.items() if x != "flush"}))
    logging_setup.log("hello")
    assert seen and seen[-1].get("flush") is True
