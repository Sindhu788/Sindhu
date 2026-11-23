"""Master plan V4 X7: fixed 1:2 stop/target on R1-TSM-F (pre-registered in docs/strategies_v4/X7_PREREG.md). Same R2 protocol as X1.

  D:/sindhu_venv_bt/Scripts/python.exe -m research.r1.x7 register <prereg_commit>
  D:/sindhu_venv_bt/Scripts/python.exe -m research.r1.x7 run <prereg_commit>
Lockbox never opened; nothing is promoted or enabled."""
import itertools
import os
import sys
import time

import numpy as np

K = (1.5, 2.0, 3.0)
FAM = "X7-TSMF-RR2"


def families():
    from research.r1 import prereg as PR
    grid = [dict(base_k=k, **bp, exit="fixed", param=v) for (k, bp), v in itertools.product(enumerate(PR.FAMILIES["R1-TSM-F"]["grid"]), K)]
    return {FAM: {"name": "TSMOM 1d + BTC 200d filter + fixed 1:2 stop/target (k x ATR14)", "base": "R1-TSM-F", "grid": grid}}


def register_all(prereg_commit):
    from data_platform import test_register as reg
    from research.r1 import prereg as PR
    n = 0
    for fam, spec in families().items():
        for k, params in enumerate(spec["grid"]):
            n += reg.add(PR.test_id(fam, k), f"{fam} {spec['name']}", params, "universe_v2 (20 coins, daily)",
                         "dev 2019-01-01..2026-07-07 (warm-up from 2018-01-01)", f"research.r1.x7 prereg {prereg_commit} (docs/strategies_v4/X7_PREREG.md)")
    return n


def stats(pos, p, a):
    """OOS trade statistics against the pre-registered bar."""
    pos = [x for x in pos if x["entry_t"] >= a]
    n = len(pos)
    if not n:
        return {"trades": 0}
    w = [x["pnl"] for x in pos if x["pnl"] > 0]
    l = [x["pnl"] for x in pos if x["pnl"] <= 0]
    win = len(w) / n
    rr = (np.mean(w) / abs(np.mean(l))) if w and l else None
    exp_ret = float(np.mean([x["ret"] for x in pos]))
    days = len({x["entry_t"] for x in pos})
    span = max(1, p.days.shape[0] - a)
    return {"trades": n, "win_pct": round(100 * win, 1), "avg_win_over_avg_loss": None if rr is None else round(float(rr), 2),
            "expectancy_pct_per_trade": round(100 * exp_ret, 2), "entry_days_pct": round(100 * days / span, 1),
            "bar_met": bool(win >= 0.5 and rr is not None and rr >= 1.5 and exp_ret > 0)}


def run(prereg_commit):
    from data_platform import test_register as reg
    from research.r1 import engine as E, exits as X, prereg as PR, run_r1 as R, strategies as S
    t0 = time.time()
    spec = families()[FAM]
    p = E.load_panel()
    e0 = p.idx(E.EVAL_START)
    slip = E.slippage(p)
    regime200 = S.btc_regime(p, PR.FILTER["n"], PR.FILTER["band"])
    ids = {r["id"] for r in reg.load()}
    missing = [PR.test_id(FAM, k) for k in range(len(spec["grid"])) if PR.test_id(FAM, k) not in ids]
    if missing:
        raise SystemExit(f"not pre-registered: {missing[:3]}")
    base_cache, rows = {}, []
    for k, params in enumerate(spec["grid"]):
        bk = params["base_k"]
        if bk not in base_cache:
            base_cache[bk] = R.build(p, "R1-TSM-F", PR.FAMILIES["R1-TSM-F"]["grid"][bk], regime200)[0]
        w, red = X.apply(p, base_cache[bk], "fixed", params["param"])
        sim = E.simulate(p, w, "hold", e0, slip=slip, reduce=red)
        rnd = R.random_entry(p, [x for x in sim["positions"] if x["entry_t"] >= e0], e0, sim["end_idx"], return_p=True)
        pv = rnd.get("p_value") if rnd and not rnd.get("error") else None
        reg.set_result(PR.test_id(FAM, k), pv, {"trades": len(sim["positions"]), "final_equity": round(float(sim["equity"][sim["end_idx"]]), 4)})
        st = stats(sim["positions"], p, e0)
        st.update(k=k, base_k=bk, atr_mult=params["param"], p_value=pv, final_equity=round(float(sim["equity"][sim["end_idx"]]), 3))
        rows.append(st)
        print(st, flush=True)
    reg.render()
    write_summary(rows, prereg_commit, R.code_commit())
    print(f"done in {time.time() - t0:.0f}s", flush=True)


def write_summary(rows, prereg_commit, code):
    from research.r1 import run_r1 as R
    best = max(rows, key=lambda r: r.get("expectancy_pct_per_trade", -9e9))
    met = [r for r in rows if r.get("bar_met")]
    L = ["# X7 fixed 1:2 exit summary (development window 2019-01-01..2026-07-07; lockbox NOT opened)", "",
         f"Code {code} | prereg {prereg_commit}", "",
         ("**Pre-registered bar met by %d of %d grid points (win rate >= 50 %%, avg win / avg loss >= 1.5, expectancy > 0).**" % (len(met), len(rows))
          if met else "**The pre-registered bar (win rate >= 50 %%, avg win / avg loss >= 1.5, expectancy > 0) was NOT met by any of the %d grid points.**" % len(rows)), "",
         "No variant is ROBUST (needs the lockbox, not opened). Survivorship-biased 20-coin universe applies.", "",
         "| base k | ATR mult | trades | win % | avg win / avg loss | expectancy % per trade | entry days % | final equity x | random-entry p | bar met |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['base_k']} | {r['atr_mult']} | {r['trades']} | {r.get('win_pct')} | {r.get('avg_win_over_avg_loss')} | {r.get('expectancy_pct_per_trade')} | "
                 f"{r.get('entry_days_pct')} | {r['final_equity']} | {R.fnum(r['p_value'], 3) if r['p_value'] is not None else 'NV'} | {'YES' if r.get('bar_met') else 'no'} |")
    L += ["", f"Highest expectancy: base k {best['base_k']}, ATR x {best['atr_mult']}: win {best.get('win_pct')} %, avg win / avg loss {best.get('avg_win_over_avg_loss')}.", ""]
    open(os.path.join(R.OUT_DOCS, "X7_SUMMARY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "register":
        from data_platform import test_register as reg
        print("registered", register_all(sys.argv[2]), "render", reg.render())
    elif cmd == "run":
        run(sys.argv[2])
    else:
        print("usage: register <commit> | run <commit>")
