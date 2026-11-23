"""Grand Phase 2: builds the self-contained what-if trade set (docs/backtests/whatif_trades.json.gz) from the FROZEN ST-PB4H / ST-BR4H entry rules.
Entries: regime filter OFF (variant B: BTC>=200d filter admits zero design trades), selected params of the frozen B config (no tuning), 49 coins.
Each trade carries its own 4h candle path (entry candle + 29 more), so the what-if engine (and the Render server) needs no market data."""
import gzip
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ.setdefault("SINDHU_P4_DATA", r"D:\sindhu_g1_run\dataroot\candles\binance")
os.environ.setdefault("SINDHU_P4_DAILY", r"D:\sindhu_g1_run\dataroot\daily")
os.environ.setdefault("SINDHU_P4_CACHE", r"D:\sindhu_g1_cache")
from research.p3 import rules as R  # noqa: E402
from research.p4 import framework as F  # noqa: E402

OUT = os.path.join(ROOT, "docs", "backtests", "whatif_trades.json.gz")
FROZEN = {"ST-PB4H": "ST-PB4H_ccfb1b16ea4b3547.json", "ST-BR4H": "ST-BR4H_bf0fc162bd307415.json"}
SPLIT = F.ms("2026-08-01")


def main():
    F.low_priority()
    trades, meta = [], {}
    for sid, fn in FROZEN.items():
        rec = json.load(open(os.path.join(F.FROZEN_DIR, fn)))
        cfg = rec["config"]
        params = cfg["grid"][0]            # the design-selected point of the frozen B run (both strategies selected grid[0])
        frames = {s: F.load_frames(s) for s in cfg["coins"]}
        gates = F.day_gate(frames, cfg["coins"], False)
        a_ms = F.ms(cfg["design"][0])
        n0 = len(trades)
        for s in cfg["coins"]:
            f4 = frames[s]["4h"]
            tr = F.trades_for(cfg, params, s, f4, gates[s], a_ms, None, a_ms)
            if not tr:
                continue
            o, h, l, c = (f4[k].to_numpy(float) for k in ("open", "high", "low", "close"))
            atr = R.atr(h, l, c)
            for x in tr:
                e = x["entry_i"]
                path = [[round(float(v), 10) for v in (o[i], h[i], l[i], c[i])] for i in range(e, min(e + R.TIME_STOP_BARS, len(c)))]
                trades.append({"id": f"{sid}:{s}:{x['entry_ms']}", "sym": s, "strategy": sid, "entry_ms": int(x["entry_ms"]), "entry_price": x["entry_price"],
                               "stop": x["stop"], "target": x["target"], "atr": float(atr[x["signal_i"]]), "period": "design" if x["entry_ms"] < SPLIT else "lockbox",
                               "orig_reason": x["reason"], "orig_r": x["r"], "path": path})
        meta[sid] = {"frozen_hash": rec["config_hash"], "params": params, "data_version": rec["data_version"], "trades": len(trades) - n0}
    trades = [t for t in trades if t["entry_ms"] < F.ms("2026-11-05")]
    doc = {"meta": {"built_with": "research/g2/build_dataset.py", "split_utc": "2026-08-01", "strategies": meta, "note": "regime filter OFF; frozen B configs; no tuning"}, "trades": trades}
    with gzip.open(OUT, "wt", encoding="utf-8") as f:
        json.dump(doc, f, separators=(",", ":"))
    print({k: v["trades"] for k, v in meta.items()}, "total", len(trades), "design", sum(1 for t in trades if t["period"] == "design"), "lockbox", sum(1 for t in trades if t["period"] == "lockbox"), os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main()
