"""Master plan V3: analysis + result files for ST1-ST10 (called by `research.run_st analyze`). Development window only; nothing is promoted."""
import glob
import json
import os

from research import analyze_st as an

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_trades(out_dir, spec_id):
    out = {}
    for f in glob.glob(os.path.join(out_dir, spec_id, "*.json")):
        r = json.load(open(f, encoding="utf-8"))
        if r.get("error") or not r.get("result") or r.get("status") == "FAILED_JOB":
            continue
        out[int(r["params"]["_k"])] = r["result"]["trades"]
    return out


def hinglish(res):
    c, oos = res["class"], res["walk_forward"].get("oos_pf")
    base = {"ROBUST": "Yeh strategy sab shartein paas karti hai, lekin MAIN_WALLET me daalna sirf owner ka faisla hai.",
            "FRAGILE": "Kuch signal dikha lekin sab shartein paas nahi hui - abhi bharose layak nahi.",
            "FAILED": "Development window me koi saabit edge nahi mila.",
            "INSUFFICIENT_DATA": "Itne trades nahi bane ki koi nateeja nikale."}[c]
    return f"{base} (class {c}, out-of-sample PF {an.fmt(oos)}). Yeh sirf purane data par test hai; asli faisla forward test ke baad."


def analyze_all(run_st):
    summary, wfrows = [], []
    for sid in run_st.SPECS:
        mod = run_st.module(sid)
        trades = load_trades(run_st.OUT_DIR, sid)
        frames = run_st.load_frames(sid)
        etf = mod.TIMEFRAMES["entry"]
        ohlc = {s: f[etf] for s, f in frames.items() if etf in f}
        holds = [int(t["exit_time"]) - int(t["entry_time"]) for v in trades.values() for t in v] or [0]
        res = an.analyze(sid, list(mod.GRID), trades, None, ohlc, max(holds))
        d = os.path.join(ROOT, "docs", "strategies_v3")
        json.dump(res, open(os.path.join(d, f"{sid}_RESULT.json"), "w"), indent=1, default=str)
        ch, w = res["per_combo"][res["chosen_k"]], res["walk_forward"]
        md = [f"# {sid} result (development window 2025-11-01..2026-07-08; fee 0.1% + slippage 0.05% per side)", "",
              f"**V3 class: {res['class']}** | FDR pass: {res['fdr_pass']} | chosen params: `{res['chosen']}`", "",
              f"- trades (chosen): {ch['n']}  profit factor: {an.fmt(ch['pf'])}  random-entry percentile (PF): {an.fmt(ch.get('random_pct_pf'))}",
              f"- walk-forward OOS PF: {an.fmt(w.get('oos_pf'))}  overfit: {w.get('overfit')}",
              f"- compare: `{json.dumps(res['compare'], default=str)[:600]}`", "", "## Hinglish", hinglish(res), "",
              "NOT a promotion. Lockbox untouched. Class = FDR + V1/V2 rules, not the legacy validator."]
        open(os.path.join(d, f"{sid}_RESULT.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
        summary.append((sid, res["class"], ch["n"], an.fmt(ch["pf"]), an.fmt(w.get("oos_pf")), res["fdr_pass"]))
        wfrows.append((sid, w))
        print(sid, res["class"], flush=True)
    s = ["# ST1-ST10 summary (development window only)", "", "| Strategy | Class | Trades | PF | OOS PF | FDR |", "|---|---|---|---|---|---|"]
    s += [f"| {a} | {b} | {c} | {d_} | {e} | {f} |" for a, b, c, d_, e, f in summary]
    s += ["", "Edge abhi saabit nahi hua; asli faisla forward test ke baad.", "No strategy is promoted by this file."]
    open(os.path.join(ROOT, "docs", "STRATEGIES_V3_SUMMARY.md"), "w", encoding="utf-8").write("\n".join(s) + "\n")
    ws = ["# Walk-forward results (train 4m / test 2m / step 2m, purge = max holding)", ""]
    for sid, w in wfrows:
        ws += [f"## {sid}", "```", json.dumps(w, default=str, indent=1)[:3000], "```"]
    open(os.path.join(ROOT, "docs", "WALK_FORWARD_RESULTS.md"), "w", encoding="utf-8").write("\n".join(ws) + "\n")
    from data_platform import test_register as reg
    reg.render()
