"""Master plan V4 A7: Binance REST retries never wait longer than _MAX_WAIT_S, and a bad Retry-After header cannot crash a scan."""
import pytest

from data_engine import binance_client as bc


class _R:
    def __init__(self, code, headers=None):
        self.status_code, self.headers = code, headers or {}

    def json(self):
        return {"ok": 1}

    def raise_for_status(self):
        pass


@pytest.mark.parametrize("hdr", ["86400", "soon", None])
def test_retry_after_is_capped_and_parsed_safely(monkeypatch, hdr):
    seq = [_R(429, {"Retry-After": hdr} if hdr else {}), _R(200)]
    slept = []
    monkeypatch.setattr(bc._session, "get", lambda *a, **k: seq.pop(0))
    monkeypatch.setattr(bc.time, "sleep", lambda s: slept.append(s))
    assert bc._get("/x") == {"ok": 1}
    assert slept and max(slept) <= bc._MAX_WAIT_S
