"""SINDHU School: owner-only chart API. PAPER ONLY. Guests never reach it (Prompt 2 allowlist answers 403; every handler re-checks).

GET /api/school/meta     coins, timeframes, classes (+ Hinglish explain), config hash, data note
GET /api/school/chart    candles + annotations for one coin/timeframe (annotations computed server side, cached per coin/tf/config hash/range)
                         params: coin, tf, limit (<= 3000), end (ms, older history), classes (comma list), since (ms: only annotations confirmed later)
"""
import json
import os
import threading
import time
from collections import OrderedDict

from fastapi import APIRouter, HTTPException, Request

router = APIRouter()
_ANN_CACHE = OrderedDict()
_ANN_MAX = 60


def owner_only(request):
    from sindhu_web import private_access as pa
    if pa.guest_from_request(request) is not None:
        raise HTTPException(403, "forbidden")


def _cfg():
    from school import concepts as K
    cfg = K.load_config()
    return cfg, K.config_hash(cfg)


_warm = [False]


def _prewarm_once(cfg, chash):
    """GRAND2 M3: the first time the owner opens School, warm the candle + annotation caches for the usual first views (4 requests, one thread)."""
    if _warm[0] or os.environ.get("PYTEST_CURRENT_TEST"):
        return
    _warm[0] = True

    def go():
        from school import data
        for coin, tf in (("BTCUSDT", "1h"), ("ETHUSDT", "1h"), ("BTCUSDT", "4h"), ("ETHUSDT", "4h")):
            try:
                _compute(data.fetch(coin, tf, 1500), cfg, chash)
            except Exception:
                pass
    threading.Thread(target=go, daemon=True, name="school-prewarm").start()


def _compute(res, cfg, chash):
    from school import concepts as K, signals as S
    cs = res["candles"]
    key = (res["coin"], res["tf"], chash, cs[0][0], cs[-1][0], len(cs))
    got = _ANN_CACHE.get(key)
    if got is not None:
        return got
    tf = {"15m": 900000, "1h": 3600000, "4h": 14400000, "1d": 86400000}[res["tf"]]
    c = K.make_candles([r[0] for r in cs], [r[1] for r in cs], [r[2] for r in cs], [r[3] for r in cs], [r[4] for r in cs], [r[5] for r in cs], tf)
    ann = K.detect_all(c, cfg)
    for a in ann["sr"]:                                                 # keep the strongest levels near the last price (chart stays readable)
        a["_d"] = abs(a["p0"] - cs[-1][4]) / cs[-1][4]
    k = cfg["sr"]["max_levels_shown"]
    ann["sr"] = sorted(sorted(ann["sr"], key=lambda a: a["_d"])[:k * 2], key=lambda a: -a["strength"])[:k]
    for a in ann["sr"]:
        a.pop("_d", None)
    sigs = S.make_signals(c, cfg, ann)
    byann, trades = {}, []
    t = c["t"]
    for sg in sigs:
        ev = S.evaluate(c, sg, cfg["trade"], force=True)
        if "entry_idx" not in ev or "entry" not in ev:
            continue
        row = {"concept": sg["concept"], "ann_id": sg["ann_id"], "name": sg["name"], "side": sg["side"], "decided_at": int(t[sg["idx"]]) + tf, "entry_t": int(t[ev["entry_idx"]]),
               "entry": ev["entry"], "stop": ev["stop"], "target": ev["target"], "net_rr": ev.get("net_rr"), "wait": bool(ev.get("gated")), "r": ev.get("r"), "open": bool(ev.get("open")),
               "reason": ev.get("reason"), "exit_t": (int(t[ev["exit_idx"]]) + tf) if ev.get("exit_idx") is not None else None, "exit": ev.get("exit")}
        trades.append(row)
        byann.setdefault(sg["ann_id"], row)
    for kk, lst in ann.items():
        for a in lst:
            if a["id"] in byann:
                a["outcome"] = byann[a["id"]]
    hi, lo = K.pivots(c, cfg["pivot_n"])
    swings = [{"t": int(t[p["idx"]]), "price": p["price"], "kind": "high", "confirmed_at": int(t[p["conf"]]) + tf} for p in hi if p["conf"] < len(t)]
    swings += [{"t": int(t[p["idx"]]), "price": p["price"], "kind": "low", "confirmed_at": int(t[p["conf"]]) + tf} for p in lo if p["conf"] < len(t)]
    got = {"annotations": ann, "trades": trades, "swings": swings}
    _ANN_CACHE[key] = got
    while len(_ANN_CACHE) > _ANN_MAX:
        _ANN_CACHE.popitem(last=False)
    return got


@router.get("/api/school/meta")
def meta(request: Request):
    owner_only(request)
    from school import concepts as K, data, explain
    cfg, h = _cfg()
    _prewarm_once(cfg, h)
    return {"coins": data.coins(), "timeframes": list(data.TF_MS), "classes": [{"id": c, "explain": explain.TERMS.get(c) or explain.TERMS.get("pattern")} for c in K.CLASS_ORDER],
            "config_hash": h, "config_version": cfg["version"], "max_candles": data.MAX_CANDLES, "paper_only": True,
            "explain": {"pages": explain.PAGES, "terms": explain.TERMS, "lessons": explain.LESSONS},
            "data_note": "Candles come live from the exchange (closed candles only, UTC). The cloud keeps no candle history, so the range shown is what the exchange returns."}


@router.get("/api/school/chart")
def chart(request: Request, coin: str = "BTCUSDT", tf: str = "1h", limit: int = 1500, end: int = 0, classes: str = "", since: int = 0):
    owner_only(request)
    from school import concepts as K, data
    t0 = time.perf_counter()
    try:
        res = data.fetch(coin, tf, limit, end or None)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except RuntimeError as e:
        return {"ok": False, "empty": True, "message": "no data for this range right now", "detail": str(e)[:200], "paper_only": True}
    t1 = time.perf_counter()
    cfg, h = _cfg()
    want = [c for c in (classes.split(",") if classes else K.CLASS_ORDER) if c in K.CLASS_ORDER]
    comp = _compute(res, cfg, h)
    ann = {k: v for k, v in comp["annotations"].items() if k in want}
    if since:
        ann = {k: [a for a in v if a["confirmed_at"] > since] for k, v in ann.items()}
    t2 = time.perf_counter()
    body = {"ok": True, "coin": res["coin"], "tf": tf, "source": res["source"], "range": res["range"], "candles": res["candles"], "annotations": ann, "trades": comp["trades"], "swings": comp["swings"],
            "counts": {k: len(v) for k, v in ann.items()}, "config_hash": h, "timing_ms": {"candles": round((t1 - t0) * 1000), "annotations": round((t2 - t1) * 1000)},
            "paper_only": True, "note": "closed candles only; times are epoch ms UTC"}
    from fastapi.responses import Response                    # plain json.dumps: FastAPI's jsonable_encoder needed ~2.4 s for 3000 candles + annotations
    return Response(content=json.dumps(body, separators=(",", ":"), default=float), media_type="application/json")
