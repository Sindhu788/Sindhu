"""P7 demo data for the LOCAL dev server only (isolated data folder, never production): a few Lab bina fee trades + one research wallet.

    SINDHU_DEV_DATA=<folder> python scripts/p7_demo_seed.py     (refuses without SINDHU_DEV_DATA, so it can never touch a real data folder)"""
import datetime as dt
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SINDHU_DEV_DATA")
if not DATA:
    sys.exit("REFUSED: set SINDHU_DEV_DATA to an isolated demo folder")
os.makedirs(DATA, exist_ok=True)
os.environ["SINDHU_DATA_DIR"] = DATA
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from paper_trading import lab_nofee_store as S, multi_wallet as M, wallet  # noqa: E402

wallet.ensure()
M.ensure()
if not [w for w in M.list_wallets() if w["wtype"] == "LAB"]:
    M.create_wallet("Demo research wallet", 100, [sorted(M.known_strategy_ids())[0]])
now = dt.datetime.utcnow() - dt.timedelta(days=3)
for i in range(24):
    sid = "DEMO-A" if i % 3 else "DEMO-B"
    S.offer_and_save({"id": f"d{i}", "strategy_id": sid, "symbol": ["BTC", "ETH", "SOL"][i % 3], "side": "long" if i % 2 else "short", "entry": 100.0, "stop": 98.0 if i % 2 else 102.0}, now + dt.timedelta(hours=i))
    S.close_and_save(f"d{i}", (103.0 if i % 4 else 99.0) if i % 2 else (97.0 if i % 4 else 101.0), now + dt.timedelta(hours=i, minutes=40))
print("seeded demo data in", DATA)
