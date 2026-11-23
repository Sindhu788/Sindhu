"""SINDHU School S3-S6: exam scoring, random baseline, verdict rules, tables (up/down), importer, API permissions, practice / job gates. Paper only."""
import json
import os

import numpy as np
import pytest

from tests.test_p2_private_access import pa, client, _owner, _guest_login  # noqa: F401

ROUTES_GET = ["/api/school/overview", "/api/school/exams", "/api/school/cards", "/api/school/mistakes", "/api/school/teacher/summary", "/api/school/teacher/task?i=0", "/api/school/practice",
              "/api/school/meta", "/api/school/chart?coin=BTCUSDT&tf=1h"]


# ---------------------------------------------------------------- scoring rules
def test_metrics_basic():
    from school import exam
    m = exam.metrics([2.5, -1.0, -1.0, 2.5])
    assert m["trades"] == 4 and m["win_pct"] == 50.0 and m["profit_factor"] == 2.5 and m["expectancy_r"] == 0.75 and m["net_r"] == 3.0
    assert exam.metrics([])["trades"] == 0


def test_judge_inconclusive_below_50_trades_whatever_the_numbers():
    from school import exam
    m = exam.metrics([2.5] * 49)
    v, why = exam.judge(m, 99.0)
    assert v == "INCONCLUSIVE" and "49" in why


def test_judge_needs_pf_expectancy_and_random_percentile():
    from school import exam
    good = exam.metrics(([2.5] * 20 + [-1.0] * 30))
    assert exam.judge(good, 96.0)[0] == "PASS"
    assert exam.judge(good, 94.9)[0] == "FAIL"                      # not better than random
    assert exam.judge(good, None)[0] == "FAIL"
    bad = exam.metrics([2.5] * 12 + [-1.0] * 38)
    assert bad["profit_factor"] < 1.2 and exam.judge(bad, 99.0)[0] == "FAIL"


def test_percentile():
    from school import exam
    col = np.array([0.0, 0.1, 0.2, 0.3, np.nan])
    assert exam.percentile(0.25, col) == 75.0 and exam.percentile(-1, col) == 0.0


def test_random_sim_stop_first_and_target():
    from school import exam
    n = 12
    o = np.full(n, 100.0); h = np.full(n, 100.5); l = np.full(n, 99.5); c = np.full(n, 100.0)
    d = {"o": o, "h": h.copy(), "l": l.copy(), "c": c}
    # candle 3 touches both stop (97) and target (107.5): stop must win
    d["l"][3] = 96.0; d["h"][3] = 110.0
    r = exam.sim_random(d, [2], "long", 0.03, 2.5, 6, 0.0)
    assert r[0] == pytest.approx(-1.0)
    # only the target is touched
    d2 = {"o": o, "h": h.copy(), "l": l.copy(), "c": c}
    d2["h"][3] = 108.0
    r2 = exam.sim_random(d2, [2], "long", 0.03, 2.5, 6, 0.0)
    assert r2[0] == pytest.approx(2.5)
    # costs are inside the risk: a stopped trade is exactly -1R, a winner is below the gross 2.5R
    assert exam.sim_random(d, [2], "long", 0.03, 2.5, 6, 0.0015)[0] == pytest.approx(-1.0)
    assert exam.sim_random(d2, [2], "long", 0.03, 2.5, 6, 0.0015)[0] < 2.5


def test_units_and_combo_is_lab_only():
    from school import units, exam
    assert len(units.UNITS) == 14 and units.UNITS == exam.units()
    assert "combo@1h" in units.UNITS


def test_frozen_records_exist_with_hash():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fz = [f for f in os.listdir(os.path.join(root, "docs", "backtests", "frozen")) if f.startswith("school_")]
    assert len(fz) >= 14


# ---------------------------------------------------------------- tables: migration up / down, importer idempotent
def _exam_json(unit="sr@1h", stage="lockbox", verdict="PASS", n=60):
    return {"id": f"{unit}:{stage}:1", "unit": unit, "stage": stage, "attempt": 1, "unit_hash": "abc123", "period": "2026-08-01..2026-11-04", "verdict": verdict, "why": "test",
            "opened_at": "2026-11-17 00:00:00", "metrics": {"trades": n, "win_pct": 40.0, "profit_factor": 1.5, "expectancy_r": 0.3, "max_drawdown_r": 4.0}, "random": {"percentile": 97.0},
            "licence": {"uptrend": {"trades": 55, "profit_factor": 1.4}},
            "items": [{"coin": "BTCUSDT", "t": "2026-08-02", "side": "long", "answer": "Long", "correct": True, "r": 2.5, "cond": "uptrend", "why": "x"}]}


def test_tables_up_down_and_importer_idempotent(test_db, tmp_path):
    from school import store
    store.ensure()
    store.ensure()                                                  # additive: running twice is fine
    p = tmp_path / "exam_a.json"
    p.write_text(json.dumps(_exam_json()))
    assert store.import_exams(str(tmp_path)) == 1
    assert store.import_exams(str(tmp_path)) == 1
    assert len(store.rows("SELECT * FROM school_exams")) == 1 and len(store.rows("SELECT * FROM school_licences")) == 1
    assert store.rows("SELECT status FROM school_concepts WHERE unit='sr@1h'")[0]["status"] == "EXAM_PASSED"
    assert store.rows("SELECT attempt FROM school_attempts")[0]["attempt"] == 1
    store.drop_all()
    for t in store.TABLES:
        with pytest.raises(Exception):
            store.rows(f"SELECT * FROM {t}")
    store.ensure()                                                  # and back up again
    assert store.rows("SELECT * FROM school_exams") == []


def test_no_exam_means_learning_never_invented(test_db):
    from school import store
    store.ensure()
    store.refresh_concepts()
    assert store.rows("SELECT * FROM school_concepts") == []


# ---------------------------------------------------------------- API: guests blocked everywhere, owner works
def test_guest_blocked_on_every_school_route(client, pa):
    _guest_login(client, pa)
    for p in ROUTES_GET:
        assert client.get(p).status_code == 403, p
    for p, b in (("/api/school/practice", {"unit": "sr@1h", "mode": "shadow", "confirm": True}), ("/api/school/teacher/mark", {"concept": "sr", "mark": "right"})):
        assert client.post(p, json=b).status_code == 403, p


def test_owner_cards_overview_and_empty_states(client, pa, tmp_path, monkeypatch):
    from sindhu_web.api import school_cards_v6 as C
    monkeypatch.setattr(C, "DOCS", str(tmp_path))                   # no exam files yet
    h = _owner(client)
    ov = client.get("/api/school/overview", headers=h)
    assert ov.status_code == 200
    j = ov.json()
    assert j["total_units"] == 14 and j["exams_done"] == 0 and {x["status"]: x["count"] for x in j["ladder"]}["LEARNING"] == 14
    assert j["paper_only"] is True
    cards = client.get("/api/school/cards", headers=h).json()["cards"]
    assert len(cards) == 14 and all(c["lockbox"] is None and c["status"] == "LEARNING" for c in cards)
    assert client.get("/api/school/mistakes", headers=h).json()["top3_overall"] == []
    assert client.get("/api/school/exams", headers=h).json()["exams"] == []


def test_teacher_marks_only_flag_never_change_config(client, pa):
    from school import concepts as K
    h = _owner(client)
    before = K.config_hash(K.load_config())
    assert client.post("/api/school/teacher/mark", json={"concept": "sr", "mark": "maybe"}, headers=h).status_code == 400
    assert client.post("/api/school/teacher/mark", json={"concept": "nope", "mark": "right"}, headers=h).status_code == 400
    for m in ("wrong",) * 5 + ("right",):
        assert client.post("/api/school/teacher/mark", json={"concept": "sr", "coin": "BTCUSDT", "tf": "1h", "ann_id": "x", "mark": m}, headers=h).status_code == 200
    s = client.get("/api/school/teacher/summary", headers=h).json()
    assert s["agreement"]["sr"]["n"] == 6 and s["agreement"]["sr"]["flag"] is True and "sr" in s["disagree_with"]
    assert K.config_hash(K.load_config()) == before                # marks never touch parameters


# ---------------------------------------------------------------- practice / job approval gates
def _import(tmp_path, monkeypatch, **kw):
    from sindhu_web.api import school_cards_v6 as C
    (tmp_path / "exam_x.json").write_text(json.dumps(_exam_json(**kw)))
    monkeypatch.setattr(C, "DOCS", str(tmp_path))
    C._sig["v"] = None


def test_practice_needs_confirm_and_a_lockbox_pass(client, pa, tmp_path, monkeypatch):
    h = _owner(client)
    _import(tmp_path, monkeypatch, unit="sr@1h", verdict="FAIL")
    assert client.post("/api/school/practice", json={"unit": "sr@1h", "mode": "shadow"}, headers=h).status_code == 400            # no confirm
    assert client.post("/api/school/practice", json={"unit": "sr@1h", "mode": "shadow", "confirm": True}, headers=h).status_code == 400  # FAIL cannot practise
    assert client.post("/api/school/practice", json={"unit": "ob@1h", "mode": "shadow", "confirm": True}, headers=h).status_code == 400  # never examined


def test_shadow_ok_but_lab_needs_licence_practice_age_and_lab_wallet(client, pa, tmp_path, monkeypatch):
    h = _owner(client)
    _import(tmp_path, monkeypatch, unit="sr@1h", verdict="PASS")
    r = client.post("/api/school/practice", json={"unit": "sr@1h", "mode": "shadow", "confirm": True}, headers=h)
    assert r.status_code == 200 and r.json()["mode"] == "shadow"
    st = [c for c in client.get("/api/school/cards", headers=h).json()["cards"] if c["unit"] == "sr@1h"][0]
    assert st["status"] == "PRACTICE"
    # LAB straight away: practice is younger than 7 days
    r2 = client.post("/api/school/practice", json={"unit": "sr@1h", "mode": "lab", "wallet_id": "MAIN_WALLET", "confirm": True}, headers=h)
    assert r2.status_code == 400
    # age the practice row, MAIN_WALLET must still be refused (LAB wallets only)
    from school import store
    store.run("UPDATE school_practice SET approved_at = '2020-01-01 00:00:00' WHERE unit = 'sr@1h'")
    r3 = client.post("/api/school/practice", json={"unit": "sr@1h", "mode": "lab", "wallet_id": "MAIN_WALLET", "confirm": True}, headers=h)
    assert r3.status_code == 400
    assert store.rows("SELECT mode FROM school_practice WHERE unit = 'sr@1h'")[0]["mode"] == "shadow"      # nothing attached


def test_combo_is_lab_experiment_only(client, pa, tmp_path, monkeypatch):
    h = _owner(client)
    _import(tmp_path, monkeypatch, unit="combo@1h", verdict="PASS")
    assert client.post("/api/school/practice", json={"unit": "combo@1h", "mode": "shadow", "confirm": True}, headers=h).status_code == 400
