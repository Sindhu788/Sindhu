"""P18: both animation versions come from one scene file; the friends version has zero lexicon hits."""
from scripts import neutral_scan as N
from tools.animation import content as C

W = N.load_words()


def test_same_scene_structure_in_both_versions():
    o, f = C.load("owner"), C.load("friends")
    assert len(o) == len(f) == 12
    assert [s["id"] for s in o] == [s["id"] for s in f]
    for a, b in zip(o, f):
        assert len(a.get("nodes", [])) == len(b.get("nodes", [])) and len(a.get("chips", [])) == len(b.get("chips", []))
        assert [(n["x"], n["y"]) for n in a.get("nodes", [])] == [(n["x"], n["y"]) for n in b.get("nodes", [])]


def test_no_unresolved_tokens():
    assert C.unresolved(C.load("owner")) == [] and C.unresolved(C.load("friends")) == []


def test_friends_version_has_zero_lexicon_hits():
    hits = [(s, N.hits_in(s, W)) for s in C.all_strings(C.load("friends")) if N.hits_in(s, W)]
    assert hits == []


def test_owner_version_does_use_the_real_names():     # the scan itself works: the owner text must trip it
    assert any(N.hits_in(s, W) for s in C.all_strings(C.load("owner")))


def test_friends_map_never_contains_real_names():
    import yaml
    from pathlib import Path
    txt = " ".join(str(v) for v in yaml.safe_load((Path(C.A) / "names_friends.yaml").read_text(encoding="utf-8")).values()).lower()   # values only: keys are internal
    for bad in ("btc", "bitcoin", "binance", "wallet", "telegram", "strategy"):
        assert bad not in txt


def test_facts_not_invented():
    o = " ".join(C.all_strings(C.load("owner")))
    assert "0 / 14" in o and "0.30%" in o and "at least 30 round trips" in o.lower()
