"""Grand P0.4: the Home brain panel shows a calm 'no data yet' state when the wallet inputs fail or the DB is empty (never a raw error type)."""
import pytest


def test_idle_state_empty_db_is_calm(tmp_path, monkeypatch):
    monkeypatch.setenv("SINDHU_DATA_DIR", str(tmp_path))
    from paper_trading import wallet
    st = wallet.idle_state()
    assert st["state"] in ("ACTIVE", "UNKNOWN", "NO_ELIGIBLE_STRATEGY", "REGIME_DOWN", "VOLATILE") and "TypeError" not in st["reason"]


def test_idle_state_exception_gives_no_data_yet(monkeypatch):
    from paper_trading import wallet
    def boom(*a, **k):
        raise TypeError("x")
    from paper_trading import p1_gates
    monkeypatch.setattr(p1_gates, "ENABLED", True)
    monkeypatch.setattr(wallet, "daily_limit_hit", boom)
    st = wallet.idle_state()
    assert st["state"] == "UNKNOWN" and st.get("no_data") is True and "no data yet" in st["reason"] and "TypeError" not in st["reason"]


def test_brain_build_survives_idle_failure(monkeypatch):
    from paper_trading import wallet
    from sindhu_web.api import brain_v4
    monkeypatch.setattr(wallet, "idle_state", lambda *a, **k: (_ for _ in ()).throw(TypeError("x")))
    d = brain_v4.build()
    assert d["state"] in brain_v4.RULES and d["sentence"] and "TypeError" not in str(d["light"])
