"""Prompt 3 Part E: /api/v4/brain is read-only, owner-only (guest 403, stranger 401), cached, and built by fixed rules."""
import pytest

from tests.test_p2_private_access import pa, client, _owner, _guest_login  # noqa: F401  (fixtures and helpers of Prompt 2)


def test_brain_requires_login(client):
    assert client.get("/api/v4/brain").status_code in (401, 403)


def test_brain_guest_gets_403(client, pa):
    _guest_login(client, pa)
    assert client.get("/api/v4/brain").status_code == 403
    assert client.get("/api/guest/view").status_code == 200           # the guest allowlist itself is unchanged


def test_brain_owner_payload_and_cache(client):
    _owner(client)
    from sindhu_web.api import brain_v4
    brain_v4._cache.update(at=0.0, data=None)
    r = client.get("/api/v4/brain")
    assert r.status_code == 200
    d = r.json()
    assert {"mood", "state", "sentence", "light", "feed", "vitals", "wallet", "strategies", "as_of", "paper_only"} <= set(d)
    assert d["mood"] in ("blue", "amber", "red") and d["light"]["color"] in ("green", "amber", "red") and d["paper_only"] is True
    assert "UTC" in d["as_of"] and "PKT" in d["as_of"] and d["cached"] is False
    assert client.get("/api/v4/brain").json()["cached"] is True


def test_brain_is_get_only(client):
    h = _owner(client)
    for method in ("post", "put", "delete"):
        assert getattr(client, method)("/api/v4/brain", headers=h).status_code == 405


def test_rules_cover_every_idle_state_and_moods():
    from sindhu_web.api import brain_v4 as b
    for state in ("ACTIVE", "REGIME_DOWN", "VOLATILE", "NO_ELIGIBLE_STRATEGY", "DAILY_LOSS_LIMIT", "PAUSED", "UNKNOWN"):
        assert state in b.RULES
    assert b.RULES["ACTIVE"][0] == "blue" and b.RULES["REGIME_DOWN"][0] == "amber" and b.RULES["PAUSED"][0] == "red"
    assert b.RULES["REGIME_DOWN"][2] == "Bazaar neeche hai, isliye Sindhu cash mein hai."


def test_feed_item_reason_code_and_both_times():
    from sindhu_web.api import brain_v4 as b
    it = b.feed_item({"event": "shadow", "symbol": "BTC/USDT", "strategy_id": "ST-PB4H", "created_at": "2026-11-16T12:00:00+00:00",
                      "reason": "SHADOW_ST4H: ST-PB4H BTC/USDT 4h - valid shadow signal"})
    assert it["code"] == "SHADOW_ST4H" and "ST-PB4H" in it["text"] and it["at"] == "2026-11-16 12:00 UTC (17:00 PKT)"
    assert b.reason_code("price moved too far") is None and b.both(None) is None


def test_module_has_no_write_route_and_no_sql_writes():
    src = open(__import__("sindhu_web.api.brain_v4", fromlist=["x"]).__file__, encoding="utf-8").read()
    for bad in ("@router.post", "@router.put", "@router.delete", "INSERT ", "UPDATE ", "DELETE "):
        assert bad not in src, bad
