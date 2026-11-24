"""Resolve animation/scenes.yaml through a names map into one version's scenes (text, captions, labels). Same scenes, different words."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "animation"
TOKEN = re.compile(r"\{\{([a-z0-9_]+)\}\}")


def _sub(value, names):
    if isinstance(value, str):
        def rep(m):
            if m.group(1) not in names:
                raise KeyError(f"token {m.group(1)} missing in names map")
            return str(names[m.group(1)])
        return TOKEN.sub(rep, value)
    if isinstance(value, list):
        return [_sub(v, names) for v in value]
    if isinstance(value, dict):
        return {k: _sub(v, names) for k, v in value.items()}
    return value


def load(version):
    """version: 'owner' or 'friends'."""
    names = yaml.safe_load((A / f"names_{version}.yaml").read_text(encoding="utf-8"))
    scenes = yaml.safe_load((A / "scenes.yaml").read_text(encoding="utf-8"))["scenes"]
    out = [_sub(s, names) for s in scenes]
    for s in out:
        s["sentences"] = [x.strip() for x in re.split(r"(?<=[.!?])\s+", s["text"]) if x.strip()]
    return out


def all_strings(scenes):
    """Every user-visible string of a resolved version (used by the lexicon scan)."""
    acc = []

    def walk(v):
        if isinstance(v, str):
            acc.append(v)
        elif isinstance(v, list):
            [walk(x) for x in v]
        elif isinstance(v, dict):
            [walk(x) for k, x in v.items() if k not in ("id",)]
    for s in scenes:
        walk({k: v for k, v in s.items() if k != "sentences"})
    return acc


def unresolved(scenes):
    return [x for x in all_strings(scenes) if "{{" in x or "}}" in x]
