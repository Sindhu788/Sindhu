"""Prompt 4 Part D CLI.  D:/sindhu_venv_bt/Scripts/python.exe -m research.p4.run_p4 freeze|run [ST-PB4H|ST-BR4H ...]
Reads the local 1m history read-only, runs at low CPU priority, one strategy after the other (one worker)."""
import json
import sys

from research.p3 import rules as R
from research.p4 import framework as F

SPECS = {"ST-PB4H": ("ST-PB4H", R.PB_GRID, "Trend pullback 4h (net 1:2)"), "ST-BR4H": ("ST-BR4H", R.BR_GRID, "Breakout and retest 4h (net 1:2)")}


def config_for(sid, variant="A"):
    """A = the Prompt 3 pre-registered rule (daily bias + BTC >= SMA200). B = same rule WITHOUT the BTC >= SMA200 filter (daily bias only);
    created only after design showed that A has zero design trades because BTC was below its 200-day average for the whole design period."""
    kind, grid, name = SPECS[sid]
    cfg = F.default_config(sid, kind, grid, [c for c in F.coins_available()], name)
    if variant == "B":
        cfg["btc_sma200_gate"] = False
        cfg["gates"] = "daily bias only (close > EMA50 and EMA20 > EMA50 on the last CLOSED daily candle); NO BTC >= SMA200 filter"
        cfg["variant"] = "B"
    return cfg


if __name__ == "__main__":
    cmd, rest = sys.argv[1], sys.argv[2:]
    variant = "B" if "--B" in rest else "A"
    ids = [x for x in rest if not x.startswith("--")] or list(SPECS)
    for sid in ids:
        cfg = config_for(sid, variant)
        if cmd == "freeze":
            p, rec = F.freeze(cfg)
            print("frozen", sid, rec["config_hash"], rec["data_version"], rec["frozen_at_utc"], flush=True)
        elif cmd == "design":          # design period only: never touches the lockbox
            o = F.run(cfg, only_design=True)
            print(sid, "design only", json.dumps(o["grid_design"][o["selected_index"]]["design"]["metrics"]), flush=True)
        elif cmd == "run":
            o = F.run(cfg)
            print(sid, o["verdict"], o["verdict_why"], "runtime", o["runtime_s"], "s", flush=True)
