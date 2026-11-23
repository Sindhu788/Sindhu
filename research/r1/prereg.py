"""Master plan V4 R1: the pre-registered strategies, grids and protocol constants (mirror of docs/strategies_v4/PREREG.md).

Written and committed BEFORE any backtest of these rules. Changing anything here after results were seen is forbidden (hard rule 14):
a changed rule is a NEW test with a new id. Every (family, grid index) pair is one row in docs/TEST_REGISTER.json with id
"v4:<family>:<k>", registered before its first run."""
import hashlib
import itertools
import json

PREREG_DOC = "docs/strategies_v4/PREREG.md"
PROTOCOL = {
    "data": "D:/sindhu_data/daily native Binance spot 1d, universe_v2.json (20 coins), rows >= 2026-07-08 filtered in the reader",
    "warmup": "2018-01-01..2018-12-31 (indicators only, no trades)",
    "evaluation": "2019-01-01..2026-07-07 (development window)",
    "lockbox": "2026-07-08..2026-11-04 (last 120 days) NOT OPENED",
    "walk_forward": "train 2 calendar years, test the next 1 (2021, 2022, 2023, 2024, 2025, 2026-01-01..07-07), step 1 year; "
                    "choice = highest train Sharpe, ties -> lower grid index; switch charge 0.5 % of equity when the choice changes",
    "execution": "decision at close t, fill at open t+1",
    "costs": "fee 0.10 %/side + slippage 0.05 % (>= 100M USDT 30d median quote volume) / 0.10 % (20-100M) / 0.20 % (< 20M) per side",
    "benchmarks": "BTC buy-and-hold (same period, same costs) and 1,000 random-entry runs (seed 7) with the same trades per coin and "
                  "holding times (backtest_engine.benchmarks_v3.random_entry_benchmark)",
    "p_value": "one-sided random-entry p on the total net return of the combination over the evaluation window: (#runs >= strategy + 1)/(1000 + 1)",
    "fdr": "Benjamini-Hochberg q = 0.05 over every test in docs/TEST_REGISTER.json with a p-value",
    "monte_carlo": "10,000 reshuffles (seed 20261108) of the chosen OOS trade contributions; ruin = drawdown >= 50 %; report 95 % worst drawdown",
    "labels": "R3 (ROBUST needs the lockbox, which is not opened in this run -> ROBUST is impossible here)",
}

FAMILIES = {
    "R1-DON": {"name": "Donchian breakout 1d", "builder": "donchian",
               "grid": [{"n": n, "m": m} for n, m in itertools.product((20, 55, 100), (10, 20))]},
    "R1-TSM": {"name": "TSMOM 1d, vol-scaled", "builder": "tsmom",
               "grid": [{"lookback": L, "target_vol": v} for L, v in itertools.product((30, 60, 90), (0.5, 1.0))]},
    "R1-REG": {"name": "BTC moving-average regime, alone (long BTC while on)", "builder": "regime_alone",
               "grid": [{"n": n, "band": b} for n, b in itertools.product((150, 200), (0.0, 0.02))]},
    "R1-XSM": {"name": "Cross-sectional momentum weekly (top-20 liquid, hold top 3-5)", "builder": "xsmom",
               "grid": [{"lookback": L, "hold": h} for L, h in itertools.product((28, 56, 84), (3, 5))]},
    "R1-ENS": {"name": "Trend ensemble (Donchian 55/20 + TSMOM 90 + Ichimoku 9/26/52, >= 2 of 3, vol-targeted)", "builder": "ensemble",
               "grid": [{"target_vol": v} for v in (0.5, 0.75, 1.0)]},
    # the BTC 200-day regime as a FILTER (n = 200, band 0) on every grid point of DON, TSM and XSM
    "R1-DON-F": {"name": "Donchian breakout 1d + BTC 200-day filter", "builder": "donchian", "filter": True, "base": "R1-DON"},
    "R1-TSM-F": {"name": "TSMOM 1d + BTC 200-day filter", "builder": "tsmom", "filter": True, "base": "R1-TSM"},
    "R1-XSM-F": {"name": "Cross-sectional momentum + BTC 200-day filter", "builder": "xsmom", "filter": True, "base": "R1-XSM"},
}
for _f in FAMILIES.values():
    if "base" in _f:
        _f["grid"] = FAMILIES[_f["base"]]["grid"]
FILTER = {"n": 200, "band": 0.0}
RESULT_FILES = {"donchian": ["R1-DON"], "tsmom": ["R1-TSM"], "btc_regime": ["R1-REG", "R1-DON-F", "R1-TSM-F", "R1-XSM-F"],
                "xsmom": ["R1-XSM"], "ensemble": ["R1-ENS"]}


def test_id(family, k):
    return f"v4:{family}:{k}"


def all_tests():
    return [(fam, k, params) for fam, spec in FAMILIES.items() for k, params in enumerate(spec["grid"])]


def config_hash(family=None):
    """D4: hash of the protocol + the family spec (or everything)."""
    body = {"protocol": PROTOCOL, "filter": FILTER,
            "families": {f: {k: v for k, v in s.items()} for f, s in FAMILIES.items() if family is None or f == family}}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]


def register_all(prereg_commit, register_path=None):
    from data_platform import test_register as reg
    n = 0
    for fam, k, params in all_tests():
        n += reg.add(test_id(fam, k), f"{fam} {FAMILIES[fam]['name']}", dict(params, filter=FILTER if FAMILIES[fam].get("filter") else None),
                     "universe_v2 (20 coins, daily)", "dev 2019-01-01..2026-07-07 (warm-up from 2018-01-01)",
                     f"research.r1 prereg {prereg_commit} ({PREREG_DOC})", **({"path": register_path} if register_path else {}))
    return n
