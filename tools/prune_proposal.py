"""Master plan V3 ST11: library pruning PROPOSAL generator. READ-ONLY and ANALYSIS ONLY.

It never deletes, disables, archives or edits anything: no strategy file, no config row, no database row. The local SQLite file (if
given) is opened with mode=ro. Output goes to stdout, or to --out (a NEW file you name; refused if it already exists).
Every line it prints is a PROPOSAL: it needs owner approval and, if approved, an archive-first step (export to archive/<UTC>/ before
anything is marked ARCHIVED_RESEARCH). Whatever could not be measured is labelled NOT VERIFIED.

Usage:
  python tools/prune_proposal.py [--library strategies/library] [--classes paper_trading/validation_classes.json]
                                 [--db <sindhu.db>] [--db-timeout-s 60] [--format md|json] [--out FILE]
Without --db the live statistics (live trades, wallet/research-book membership, graveyard, same-bet correlation) are NOT VERIFIED."""
import argparse
import datetime as dt
import json
import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

MAX_SHORTLIST = 6                      # plan ST11 point 2
CLASS_RANK = {"ROBUST": 0, "FRAGILE": 1, "INSUFFICIENT_DATA": 2, "NOT VALIDATED": 3, "FAILED": 4}
NV = "NOT VERIFIED"


def load_library(lib_dir):
    out = {}
    for name in sorted(os.listdir(lib_dir)):
        p = os.path.join(lib_dir, name, "meta.json")
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                m = json.load(f)
            snap = m.get("backtest_snapshot") or {}
            out[str(m.get("id", name))] = {"name": m.get("name", name), "archived_in_library": bool(m.get("archived")),
                                           "backtest_trades": snap.get("total_trades"), "tags": m.get("tags") or []}
    return out


def load_classes(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f).get("classes", {})
    except Exception:
        return None


def _open_ro(db_path, timeout_s):
    conn = sqlite3.connect("file:" + db_path.replace("\\", "/") + "?mode=ro", uri=True, timeout=10)
    deadline = time.time() + timeout_s
    conn.set_progress_handler(lambda: 1 if time.time() > deadline else 0, 100000)   # abort a query that runs too long
    return conn


def load_db_stats(db_path, timeout_s=60, now=None):
    """Read-only. Returns dict with keys live_trades, enabled, wallet_ids, graveyard, corr, errors (each may be None = NOT VERIFIED)."""
    res = {"live_trades": None, "enabled": None, "wallet_ids": None, "graveyard": None, "corr": None, "errors": []}
    try:
        conn = _open_ro(db_path, timeout_s)
    except Exception as e:
        res["errors"].append(f"open failed: {type(e).__name__}")
        return res

    def q(label, sql, args=()):
        try:
            return conn.execute(sql, args).fetchall()
        except Exception as e:
            res["errors"].append(f"{label}: {type(e).__name__}: {e}")
            return None
    r = q("live_trades", "SELECT strategy_id, COUNT(*) FROM paper_positions WHERE status != 'open' AND strategy_id IS NOT NULL GROUP BY strategy_id")
    if r is not None:
        res["live_trades"] = {str(a): int(b) for a, b in r}
    r = q("paper_strategy_config", "SELECT strategy_id, enabled, paused FROM paper_strategy_config")
    if r is not None:
        res["enabled"] = {str(a): {"enabled": bool(b), "paused": bool(c)} for a, b, c in r}
    r = q("wallet_positions", "SELECT DISTINCT strategy_id FROM wallet_positions")
    if r is not None:
        res["wallet_ids"] = sorted(str(a) for (a,) in r if a)
    r = q("strategy_graveyard", "SELECT strategy_id, reason_category FROM strategy_graveyard")
    if r is not None:
        res["graveyard"] = {str(a): b for a, b in r}
    try:
        from paper_trading import strategy_corr_runtime as scr
        now = now or dt.datetime.now(dt.timezone.utc)
        since = int((now - dt.timedelta(days=max(scr.WINDOWS))).timestamp() * 1000)
        rows = scr._fetch_closed(conn, since)
        rep = scr.build_from_rows(rows, now)
        pairs = {}
        for w in rep["windows"].values():
            for p in w["same_bet"]:
                k = tuple(sorted((p["a"], p["b"])))
                pairs[k] = max(pairs.get(k, -2.0), p["corr"])
        res["corr"] = {"pairs": [(a, b, c) for (a, b), c in sorted(pairs.items())], "n_strategies_with_enough_data": len(rep["strategies"])}
    except Exception as e:
        res["errors"].append(f"correlation: {type(e).__name__}: {e}")
    conn.close()
    return res


def build_proposal(library, classes, stats=None, max_shortlist=MAX_SHORTLIST):
    """Pure function. library: {id: {...}}; classes: {id: {'class':..}} or None; stats: load_db_stats() dict or None.
    Returns {'rows': [...], 'shortlist': [...], 'notes': [...]}. Each row: id, name, cls, backtest_trades, live_trades, in_wallet,
    in_research_book, graveyard, same_bet_with, action, reason."""
    stats = stats or {}
    live = stats.get("live_trades")
    enabled = stats.get("enabled")
    wallet = set(stats["wallet_ids"]) if stats.get("wallet_ids") is not None else None
    grave = stats.get("graveyard")
    corr = stats.get("corr")
    pairs = corr["pairs"] if corr else None
    partners = {}
    for a, b, c in (pairs or []):
        partners.setdefault(a, {})[b] = c
        partners.setdefault(b, {})[a] = c

    def cls_of(sid):
        return ((classes or {}).get(sid) or {}).get("class") or "NOT VALIDATED"

    def key(sid):
        lt = (live or {}).get(sid) or 0
        bt = library[sid].get("backtest_trades") or 0
        return (CLASS_RANK.get(cls_of(sid), 3), -lt, -bt, sid)

    rows = {}
    for sid, m in library.items():
        rows[sid] = {"id": sid, "name": m["name"], "cls": cls_of(sid), "archived_in_library": m["archived_in_library"],
                     "backtest_trades": m.get("backtest_trades"),
                     "live_trades": ((live or {}).get(sid, 0) if live is not None else None),
                     "in_wallet": (sid in wallet) if wallet is not None else None,
                     "in_research_book": ((enabled.get(sid, {}).get("enabled", False) and not enabled.get(sid, {}).get("paused", False))
                                          if enabled is not None else None),
                     "graveyard": (grave.get(sid, "") if grave is not None else None),
                     "same_bet_with": (sorted(partners.get(sid, {})) if pairs is not None else None),
                     "action": None, "reason": None}

    kept = []
    for sid in sorted(rows, key=key):
        r = rows[sid]
        c = r["cls"]
        if r["archived_in_library"]:
            r["action"], r["reason"] = "ALREADY_ARCHIVED", "already flagged archived in the library; nothing to do"
            continue
        if c == "FAILED":
            r["action"], r["reason"] = "RETIRE (ARCHIVED_RESEARCH)", "validator class FAILED" + ("; already in graveyard" if r["graveyard"] else "")
            continue
        if c in ("ROBUST", "FRAGILE"):
            dup = [k for k in kept if k in (r["same_bet_with"] or [])]
            if dup:
                r["action"], r["reason"] = "MERGE", f"same bet (return corr > 0.7) as kept {dup[0]}; keep the better-ranked one only"
            elif len(kept) >= max_shortlist:
                r["action"], r["reason"] = "RETIRE (ARCHIVED_RESEARCH)", f"{c} but shortlist of {max_shortlist} is full"
            else:
                kept.append(sid)
                r["action"] = "KEEP"
                r["reason"] = ("ROBUST (rule: all ROBUST kept)" if c == "ROBUST" else "FRAGILE, best-ranked with distinct logic")
                if r["same_bet_with"] is None:
                    r["reason"] += "; same-bet check " + NV
            continue
        # INSUFFICIENT_DATA or NOT VALIDATED: no evidence for keeping
        r["action"] = "RETIRE (ARCHIVED_RESEARCH)"
        r["reason"] = ("no validator result (NOT VALIDATED)" if c == "NOT VALIDATED" else "INSUFFICIENT_DATA: no evidence of an edge") + \
                      "; may be re-added later through the normal validation path"
    # ROBUST are never capped away by rule; flag if more than the cap
    notes = []
    n_robust = sum(1 for r in rows.values() if r["cls"] == "ROBUST" and not r["archived_in_library"])
    if n_robust > max_shortlist:
        notes.append(f"{n_robust} ROBUST strategies exceed the cap of {max_shortlist}: owner must decide.")
    if classes is None:
        notes.append("validation_classes.json unreadable: all classes NOT VALIDATED " + NV)
    if not kept:
        notes.append("Shortlist is EMPTY: no strategy is ROBUST or FRAGILE in the local validator file. Plan ST11 asks for the best FRAGILE "
                     "with distinct logic; none exist, so nothing is proposed for live research from the current library.")
    if stats.get("live_trades") is None:
        notes.append("live trade counts " + NV + " (no readable --db)")
    if stats.get("wallet_ids") is None:
        notes.append("wallet membership " + NV)
    if stats.get("enabled") is None:
        notes.append("research-book membership (paper_strategy_config enabled and not paused) " + NV)
    if stats.get("graveyard") is None:
        notes.append("graveyard entries " + NV)
    if pairs is None:
        notes.append("same-bet correlation " + NV + " (paper_positions not readable); MERGE rule could not be applied")
    for e in stats.get("errors", []):
        notes.append("db: " + e)
    notes.append("ST1-ST10 judgement status " + NV + ": plan ST11 runs only after the ten new strategies are judged.")
    notes.append("Every action is a PROPOSAL. Owner approval is required; approved retirements are archive-first (archive/<UTC>/) "
                 "and mean ARCHIVED_RESEARCH (stop scanning, keep records and graveyard entry), never deletion.")
    return {"rows": [rows[s] for s in sorted(rows, key=key)], "shortlist": kept, "notes": notes}


def render_md(p):
    def f(v):
        return NV if v is None else ("yes" if v is True else "no" if v is False else str(v))
    lines = ["| id | name | class | bt trades | live trades | wallet | research book | graveyard | same bet with | proposal | reason |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in p["rows"]:
        sb = NV if r["same_bet_with"] is None else (", ".join(r["same_bet_with"]) or "-")
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["id"], str(r["name"]).replace("|", "/"), r["cls"], f(r["backtest_trades"]), f(r["live_trades"]), f(r["in_wallet"]),
            f(r["in_research_book"]), NV if r["graveyard"] is None else (r["graveyard"] or "-"),
            sb, r["action"], r["reason"]))
    lines += ["", "Shortlist (max %d): %s" % (MAX_SHORTLIST, ", ".join(p["shortlist"]) or "EMPTY"), "", "Notes:"]
    lines += ["- " + n for n in p["notes"]]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--library", default=os.path.join(ROOT, "strategies", "library"))
    ap.add_argument("--classes", default=os.path.join(ROOT, "paper_trading", "validation_classes.json"))
    ap.add_argument("--db", default=None)
    ap.add_argument("--db-timeout-s", type=int, default=60)
    ap.add_argument("--format", choices=("md", "json"), default="md")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    lib = load_library(a.library)
    stats = load_db_stats(a.db, a.db_timeout_s) if a.db else None
    p = build_proposal(lib, load_classes(a.classes), stats)
    text = json.dumps(p, indent=1, default=str) if a.format == "json" else render_md(p)
    if a.out:
        if os.path.exists(a.out):
            print("refusing to overwrite existing file: " + a.out, file=sys.stderr)
            return 2
        with open(a.out, "x", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
