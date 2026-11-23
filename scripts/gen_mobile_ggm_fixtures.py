"""Generate the owner app's GGM test fixtures (mobile/test/fixtures/ggm_*.json) from the real server code on a throw-away SQLite
database with synthetic LAB data. No production data, no tokens: device ids are replaced. Re-run after changing /api/mobile/v1/ggm/*.
  python scripts/gen_mobile_ggm_fixtures.py"""
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ["PYTEST_CURRENT_TEST"] = "fixture-generator"          # no Telegram, no background work
tmp = tempfile.mkdtemp(prefix="ggm_fix_")
os.environ["SINDHU_DATA_DIR"] = tmp

from data_engine import storage  # noqa: E402

storage.DB_PATH = os.path.join(tmp, "fix.db")
storage.init_db()

from fastapi.testclient import TestClient  # noqa: E402

from paper_trading import lab_buckets as LB, lab_web as L, multi_wallet as MW, wallet  # noqa: E402
from sindhu_web import mobile_auth as MA, security  # noqa: E402
from tests.test_mobile_p3 import SAMPLE, _store  # noqa: E402

security.CLOUD_MODE = True
OUT = os.path.join(ROOT, "mobile", "test", "fixtures")
UTC = timezone.utc


def main():
    wallet.ensure()
    MW.ensure()
    _store(SAMPLE)
    LB.create_snapshot(datetime(2026, 11, 19, 21, 45, tzinfo=UTC))
    t0 = datetime.now(UTC) - timedelta(days=3)
    for k, (sid, sym, px) in enumerate((("s40", "ETH/USDT", 110.0), ("s50", "BTC/USDT", 96.0), ("s2999", "SOL/USDT", 104.0))):
        pos = {"id": f"R{k}", "strategy_id": sid, "symbol": sym, "direction": "long", "entry_price": 100.0, "stop_loss": 95.0, "take_profit": 110.0,
               "timeframe": "1h"}
        LB.on_signal(pos, t0 + timedelta(hours=6 * k))
        LB.on_close(pos, px, "take_profit" if px > 100 else "stop_loss", t0 + timedelta(hours=6 * k + 4))
    LB.record_equity(t0)
    LB.record_equity(datetime.now(UTC))
    sid = sorted(MW.known_strategy_ids())[0]
    w = L.create_custom({"name": "phone-lab", "start_balance": 150, "strategies": [sid]})
    L.set_strategy_paused(w["id"], sid, True, actor="fixture")
    from paper_trading import ggm_jobs, grand_risk
    grand_risk._send("SINDHU (fixture): LAB-4 daily loss stop reached; new LAB entries paused for today.", send=lambda t: None)
    ggm_jobs._log({"kind": "scan_gap", "gap_start": (datetime.now(UTC) - timedelta(hours=5)).isoformat(), "minutes": 95.0,
                   "logged_at": datetime.now(UTC).isoformat(), "action": "logged; the tracker backfills its own missed days"})
    from cloud_runtime.app import app
    c = TestClient(app)
    code, _ = MA.new_pairing_code()
    b = c.post("/api/mobile/v1/pair", json={"code": code, "device_name": "Fixture phone"}).json()["data"]
    h = {"Authorization": "Bearer " + b["access_token"]}
    lt = c.get("/api/mobile/v1/lab/wallets/LAB-2/trades", headers=h).json()["data"]["items"]
    paths = {"/ggm/edge": "ggm_edge.json", "/ggm/performance": "ggm_performance.json", "/ggm/scorecard": "ggm_scorecard.json",
             "/ggm/leaderboard": "ggm_leaderboard.json", "/ggm/heatmap": "ggm_heatmap.json", "/ggm/alerts": "ggm_alerts.json",
             "/ggm/widget": "ggm_widget.json", "/ggm/lab": "ggm_lab.json", "/ggm/lab/LAB-2": "ggm_lab_LAB-2.json",
             f"/ggm/lab/{w['id']}": "ggm_lab_custom.json", "/ggm/lab-strategies": "ggm_lab_strategies.json", "/devices": "devices.json"}
    if lt:
        paths[f"/ggm/replay/{lt[0]['id']}"] = "ggm_replay.json"
    for path, name in paths.items():
        r = c.get("/api/mobile/v1" + path, headers=h)
        assert r.status_code == 200, (path, r.text[:200])
        text = r.text.replace(b["device_id"], "devfixture01").replace(w["id"], "LAB-c0ffee01")
        if lt:
            text = text.replace(lt[0]["id"], "LW-fixture01")
        assert not re.search(r"(access|refresh)_token", text)
        open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n").write(json.dumps(json.loads(text), indent=1) + "\n")
        print(name, len(text))


if __name__ == "__main__":
    main()
