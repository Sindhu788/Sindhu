"""Prompt 4 Part E: Results API, status logic and the owner switch (permissions, confirmation, gates untouched, change log)."""
import json

import pytest

from tests.test_p2_private_access import pa, client, _owner, _guest_login  # noqa: F401  (fixtures and helpers of Prompt 2)


def _ids():
    from paper_trading import strategy_switch as S
    return S


def test_results_requires_login(client):
    assert client.get("/api/v4/results").status_code in (401, 403)
    assert client.post("/api/v4/results/switch/ST-PB4H", json={"state": "off", "confirm": True}).status_code in (401, 403)


def test_guest_cannot_see_or_use_results(client, pa):
    _guest_login(client, pa)
    assert client.get("/api/v4/results").status_code == 403
    assert client.post("/api/v4/results/switch/ST-PB4H", json={"state": "off", "confirm": True}).status_code == 403
    assert client.get("/api/guest/view").status_code == 200


def test_owner_payload_short_names_and_mapping(client):
    _owner(client)
    d = client.get("/api/v4/results").json()
    rows = d["strategies"]
    shorts = [r["short"] for r in rows]
    assert len(set(shorts)) == len(shorts) and all(s.startswith("ST") and s[2:].isdigit() for s in shorts)
    by = {r["id"]: r for r in rows}
    assert by["ST-PB4H"]["short"] == "ST1" and by["ST-BR4H"]["short"] == "ST2"
    assert by["ST-PB4H"]["status"] == "shadow" and by["ST-BR4H"]["status"] == "shadow"
    assert d["paper_only"] is True and "lockbox_register" in d and "change_log" in d


def test_status_reasons_for_inactive():
    S = _ids()
    classes = json.load(open(S.os.path.join(S.HERE, "validation_classes.json"), encoding="utf-8"))["classes"]
    failed = next(k for k, v in classes.items() if v["class"] == "FAILED")
    c = S.classify(failed, switch={}, paused={})
    assert c["status"] == "inactive" and any("FAILED validation" in r for r in c["reasons"]) and c["wallet_eligible"] is False
    fast = next((k for k, v in classes.items() if v.get("entry_tf") in ("1m", "5m")), None)
    if fast:
        assert any("timeframe" in r for r in S.classify(fast, switch={}, paused={})["reasons"])


def test_switch_needs_confirmation_and_owner(client):
    h = _owner(client)
    r = client.post("/api/v4/results/switch/ST-PB4H", json={"state": "off"}, headers=h)
    assert r.status_code == 400
    assert client.post("/api/v4/results/switch/nope", json={"state": "off", "confirm": True}, headers=h).status_code == 404
    assert client.post("/api/v4/results/switch/ST-PB4H", json={"state": "maybe", "confirm": True}, headers=h).status_code == 400


def test_switch_off_pauses_logs_and_on_restores(client):
    h = _owner(client)
    from paper_trading import wallet
    r = client.post("/api/v4/results/switch/ST-PB4H", json={"state": "off", "confirm": True}, headers=h)
    assert r.status_code == 200 and r.json()["status"]["status"] == "inactive"
    assert "ST-PB4H" in wallet.paused() and _ids().is_off("ST-PB4H")
    log = client.get("/api/v4/results").json()["change_log"]
    assert log[0]["setting_key"] == "strategy_switch:ST-PB4H" and log[0]["old_value"] == "default" and log[0]["new_value"] == "off" and log[0]["actor"] == "owner"
    r = client.post("/api/v4/results/switch/ST-PB4H", json={"state": "on", "confirm": True}, headers=h)
    assert r.json()["status"]["status"] == "shadow" and "ST-PB4H" not in wallet.paused()
    assert client.get("/api/v4/results").json()["change_log"][0]["old_value"] == "off"


def test_failed_strategy_switched_on_is_shadow_only_never_wallet(client):
    h = _owner(client)
    S = _ids()
    classes = json.load(open(S.os.path.join(S.HERE, "validation_classes.json"), encoding="utf-8"))["classes"]
    failed = next(k for k, v in classes.items() if v["class"] == "FAILED")
    r = client.post(f"/api/v4/results/switch/{failed}", json={"state": "on", "confirm": True}, headers=h).json()["status"]
    assert r["status"] == "shadow" and r["wallet_eligible"] is False and any("shadow only" in x for x in r["reasons"])
    from paper_trading import p1_gates
    assert "FAILED" not in set(p1_gates._cfg("main_wallet_allowed_validation_classes"))      # the gate itself is unchanged


def test_switch_on_does_not_clear_an_automatic_pause(client, monkeypatch):
    h = _owner(client)
    from paper_trading import wallet
    wallet.ensure()
    S = _ids()
    sid = "d781b37694ef"        # GRAND2 S2: no strategy is MAIN-eligible any more, so the test pretends this one is FRAGILE on 1d
    base = dict(S._all_ids())
    base[sid] = dict(base[sid], **{"class": "FRAGILE", "entry_tf": "1d"})
    monkeypatch.setattr(S, "_all_ids", lambda: base)
    p = wallet.paused()
    p[sid] = {"at": "2026-11-01T00:00:00Z", "why": "profit factor 0.5 < 0.9", "trades": 20}
    wallet._set("paused_strategies", json.dumps(p))
    r = client.post(f"/api/v4/results/switch/{sid}", json={"state": "on", "confirm": True}, headers=h).json()["status"]
    assert sid in wallet.paused() and r["wallet_eligible"] is False and r["status"] == "inactive"


def test_shadow_module_skips_a_switched_off_strategy():
    from paper_trading import shadow_st4h
    src = open(shadow_st4h.__file__, encoding="utf-8").read()
    assert "strategy_switch.is_off" in src


def test_short_names_file_covers_every_strategy_and_is_stable():
    S = _ids()
    saved = json.load(open(S.NAMES_FILE, encoding="utf-8"))
    names = S.build_names()
    assert names == {k: saved[k] for k in names}
    assert len(set(saved.values())) == len(saved)
