"""Deterministic SYNTHETIC sample data for the SINDHU Intelligence demo website. Never derived from real results or real names:
every number comes from this seeded generator (seed 20261120). Neutral vocabulary only: Cell, Experiment, Score, Pattern, Event,
Environment, Simulation, Dip, Collection, Event log."""
import math
import random

SEED = 20261120
CELLS = ["Aurora", "Banyan", "Cobalt", "Delta", "Ember", "Fjord"]
COLORS = ["#8B5CF6", "#F48FBE", "#4ADE80", "#60A5FA", "#FBBF24", "#2DD4BF"]
ENV_STATES = ["calm", "breezy", "changing", "stormy"]
STATUS = ["running", "did_not_pass", "did_not_pass", "did_not_pass", "too_few_events", "running"]


def _series(rng, n=120, start=50.0):
    v, out = start, []
    drift = (rng.random() - 0.45) * 0.3
    for _ in range(n):
        v = min(95.0, max(5.0, v + drift + rng.gauss(0, 1.2)))
        out.append(round(v, 2))
    return out


def _build():
    rng = random.Random(SEED)
    cells, experiments = [], []
    for ci, name in enumerate(CELLS):
        exps = []
        for e in range(3):
            sid = f"{name.lower()}-{e + 1}"
            s = _series(rng)
            peak, dip = s[0], 0.0
            for x in s:
                peak = max(peak, x)
                dip = min(dip, x / peak - 1)
            ex = {"id": sid, "name": f"{name} {e + 1}", "cell": name.lower(), "status": STATUS[(ci * 3 + e) % len(STATUS)],
                  "score": s[-1], "scores": s, "patterns": 3 + rng.randrange(20), "events": 10 + rng.randrange(90),
                  "dip_pct": round(dip * 100, 1), "simulation": {"runs": 8, "passed_runs": rng.randrange(0, 4), "luck_test": round(rng.random() * 0.6, 2),
                                                                 "folds_positive_pct": rng.choice([25, 38, 50, 63])}}
            exps.append(ex)
        experiments += exps
        cells.append({"id": name.lower(), "name": name, "color": COLORS[ci], "experiments": [x["id"] for x in exps],
                      "score": round(sum(x["score"] for x in exps) / 3, 2), "scores": [round(sum(x["scores"][i] for x in exps) / 3, 2) for i in range(120)]})
    events = []
    kinds = ["pattern_seen", "experiment_started", "experiment_paused", "simulation_done", "check_ok", "learning_round"]
    for i in range(240):
        k = kinds[rng.randrange(len(kinds))]
        c = CELLS[rng.randrange(len(CELLS))]
        events.append({"n": 240 - i, "minutes_ago": i * 7 + rng.randrange(7), "kind": k, "cell": c.lower(),
                       "text_key": k, "cell_name": c})
    return {"cells": cells, "experiments": experiments, "events": events}


DATA = _build()


def home():
    exps = DATA["experiments"]
    avg = round(sum(c["score"] for c in DATA["cells"]) / len(DATA["cells"]), 1)
    return {"sample": True, "average_score": avg, "patterns": sum(e["patterns"] for e in exps), "events": sum(e["events"] for e in exps),
            "experiments": len(exps), "passed": sum(1 for e in exps if e["status"] == "passed"),
            "environment": ENV_STATES[1], "learning_round": 42,
            "today": {"all_good": False, "to_check": 1},
            "live_seed": SEED, "live_start": DATA["cells"][0]["scores"][-40:]}


def cells():
    return {"sample": True, "items": [{k: c[k] for k in ("id", "name", "color", "score", "experiments")} | {"spark": c["scores"][-30:]} for c in DATA["cells"]]}


def cell(cid):
    for c in DATA["cells"]:
        if c["id"] == cid:
            return {"sample": True, **c, "experiment_items": [e for e in DATA["experiments"] if e["cell"] == cid]}
    raise KeyError(cid)


def experiments():
    items = [{k: e[k] for k in ("id", "name", "cell", "status", "score", "patterns", "events", "dip_pct", "simulation")} for e in DATA["experiments"]]
    return {"sample": True, "items": items, "passed": sum(1 for e in items if e["status"] == "passed"), "total": len(items)}


def results():
    items = sorted(DATA["experiments"], key=lambda e: -e["score"])
    buckets = {"0-25": 0, "25-50": 0, "50-75": 0, "75-100": 0}
    for e in items:
        b = "0-25" if e["score"] < 25 else "25-50" if e["score"] < 50 else "50-75" if e["score"] < 75 else "75-100"
        buckets[b] += 1
    return {"sample": True, "top": [{"id": e["id"], "name": e["name"], "score": e["score"]} for e in items[:5]],
            "bottom": [{"id": e["id"], "name": e["name"], "score": e["score"]} for e in items[-5:]], "buckets": buckets,
            "collection_score": round(sum(e["score"] for e in items) / len(items), 1)}


def events(page=1, size=20):
    page = max(1, int(page))
    ev = DATA["events"]
    return {"sample": True, "items": ev[(page - 1) * size: page * size], "page": page, "total": len(ev), "has_more": page * size < len(ev)}


def health():
    return {"sample": True, "lights": [{"key": "heartbeat", "color": "green"}, {"key": "data", "color": "green"}, {"key": "backup", "color": "green"},
                                       {"key": "experiments", "color": "amber"}, {"key": "environment", "color": "green"}, {"key": "security", "color": "green"}]}


def live_points(n=40, offset=0):
    """Deterministic 'live' continuation used by the moving chart (also computable in the browser)."""
    rng = random.Random(SEED + 7 + offset)
    v, out = 50.0, []
    for i in range(n):
        v = min(95.0, max(5.0, v + rng.gauss(0, 1.1) + math.sin(i / 6) * 0.2))
        out.append(round(v, 2))
    return out
