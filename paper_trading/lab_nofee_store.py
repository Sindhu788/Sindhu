"""Lab bina fee: persistence + read views (P7 B). PAPER only, record only. Touches ONLY lab_nofee_* tables (never wallets / wallet_* / MAIN_WALLET tables).

The whole LabBook is saved as one JSON snapshot in lab_nofee_settings (k='book_state'), the config in k='config'. The migration file
migrations/2026_11_24_p7_research_wallets.sql creates the tables; ensure() runs the same CREATE TABLE IF NOT EXISTS statements, so a fresh dev copy works.
The scanner hook is NOT wired (see docs/P7_RESEARCH_WALLETS.md): offer_and_save() / close_and_save() are the two calls a scanner would make."""
import contextlib
import datetime as dt
import json
import os
import re

from paper_trading import lab_nofee as L

_SQL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "migrations", "2026_11_24_p7_research_wallets.sql")
TABLES = ("lab_nofee_trades", "lab_nofee_journal", "lab_nofee_tiers", "lab_nofee_settings")


@contextlib.contextmanager
def _use(conn=None):
    """Yield the given connection, or open one through storage.get_conn() (a context manager that commits on exit)."""
    if conn is not None:
        yield conn
        return
    from data_engine import storage
    with storage.get_conn() as c:
        yield c


def ensure(conn=None):
    sql = re.sub(r"--[^\n]*", "", open(_SQL, encoding="utf-8").read())
    stmts = [x.strip() for x in sql.split(";") if x.strip()]
    with _use(conn) as c:
        for x in stmts:
            c.execute(x)


def _get(c, k):
    r = c.execute("SELECT v FROM lab_nofee_settings WHERE k = ?", (k,)).fetchone()
    return r[0] if r else None


def _put(c, k, v):
    if c.execute("SELECT 1 FROM lab_nofee_settings WHERE k = ?", (k,)).fetchone():
        c.execute("UPDATE lab_nofee_settings SET v = ? WHERE k = ?", (v, k))
    else:
        c.execute("INSERT INTO lab_nofee_settings (k, v) VALUES (?, ?)", (k, v))


# ------------------------------------------------------------------ (de)serialisation
def _enc(o):
    if isinstance(o, (dt.datetime, dt.date)):
        return {"__dt__": o.isoformat()}
    raise TypeError(type(o))


def _dec(d):
    if "__dt__" in d:
        return dt.datetime.fromisoformat(d["__dt__"])
    return d


def dump_book(book):
    def b(x):
        return {"balance": x.balance, "balance_fee": x.balance_fee, "open": x.open, "closed": x.closed}
    return json.dumps({"cfg": book.cfg.__dict__, "combined": b(book.combined), "strategies": {k: b(v) for k, v in book.strategies.items()}, "journal": book.journal[-2000:]},
                      default=_enc)


def load_book(text, cfg=None):
    d = json.loads(text, object_hook=_dec)
    cfg2, _ = L.validate_config(d.get("cfg") or {})
    book = L.LabBook(cfg or cfg2)

    def fill(bk, s):
        bk.balance, bk.balance_fee, bk.open, bk.closed = s["balance"], s["balance_fee"], s["open"], s["closed"]
    fill(book.combined, d["combined"])
    for sid, s in d["strategies"].items():
        fill(book._book(sid), s)
    book.journal = d.get("journal", [])
    return book


def load(conn=None):
    with _use(conn) as c:
        ensure(c)
        t = _get(c, "book_state")
        cfg_t = _get(c, "config")
    cfg, _ = L.validate_config(json.loads(cfg_t)) if cfg_t else (L.LabConfig(), [])
    return load_book(t, cfg) if t else L.LabBook(cfg)


def save(book, conn=None):
    with _use(conn) as c:
        ensure(c)
        _put(c, "book_state", dump_book(book))


def offer_and_save(offer, now=None, conn=None):
    now = now or dt.datetime.utcnow()
    book = load(conn)
    out = book.offer(offer, now)
    save(book, conn)
    return out


def close_and_save(oid, exit_price, now=None, reason="exit", conn=None):
    now = now or dt.datetime.utcnow()
    book = load(conn)
    done = book.close(oid, exit_price, now, reason)
    save(book, conn)
    return done


def set_config(values, conn=None):
    """Lab-only config edit. Returns (config dict, errors). Nothing is saved when there is any error (all or nothing)."""
    with _use(conn) as c:
        ensure(c)
        cur_t = _get(c, "config")
        base, _ = L.validate_config(json.loads(cur_t)) if cur_t else (L.LabConfig(), [])
        cfg, errs = L.validate_config(values, base=base)
        if errs:
            return base.__dict__, errs
        _put(c, "config", json.dumps(cfg.__dict__))
        return cfg.__dict__, []


def view(now=None, conn=None):
    """Everything the Lab page shows: 3 cards, tiers table, per-strategy list, last journal lines. Pure read."""
    now = now or dt.datetime.utcnow()
    book = load(conn)
    s = book.summary()
    tm = L.tiers(book, now)
    rows = []
    for sid, st in s["strategies"].items():
        rows.append({"strategy_id": sid, **st, "tier": tm.get(sid, {}).get("tier", L.TIER_FEW), "tier_win_rate": tm.get(sid, {}).get("win_rate"), "tier_n": tm.get(sid, {}).get("n", 0)})
    return {"label": L.LABEL, "footer": L.FOOTER, "paper_only": True, "config": s["config"], "combined": s["combined"], "strategies": rows,
            "tier_report": L.tier_difference_report(tm, book), "journal": [{**j, "ts": str(j["ts"])} for j in book.journal[-30:]][::-1],
            "scanner_hook_wired": False}
