"""Master plan V3 S7: web_main.py refuses to start a second copy on a port that is already in use (one clear line, no crash)."""
import socket

import pytest


def test_port_in_use_detection_and_refusal(capsys, monkeypatch):
    from sindhu_web import server
    # never start a real server from this test, whatever happens
    monkeypatch.setattr(server, "_dual_stack_socket", lambda port: pytest.fail("tried to bind a second server"))
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(64)                                          # like a real server: room for the probe connections
    port = srv.getsockname()[1]
    try:
        assert server._port_in_use(port) is True
        server.run(port=port, open_browser=False)           # returns at once instead of binding
        assert "already running on port" in capsys.readouterr().out
    finally:
        srv.close()
    assert server._port_in_use(port) is False
