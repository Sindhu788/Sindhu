"""DataProvider for the demo. In demo mode every data endpoint answers with an EMPTY structure and nothing else: no wallet, trade,
journal, signal, score, candle or strategy number. The structures come from `fixtures/empty_api.json` (shapes captured from the real
code on an empty throw-away database, see scripts/demo/gen_empty_fixtures.py) plus hand-written empty shapes in
`fixtures/overrides.json`. The real provider (the live database) is never imported here."""
import json
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _load(name):
    p = FIXTURES / name
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def _is_empty(v):
    """True when a fixture value holds no data: no numbers other than 0, no non-empty string, no list element."""
    if isinstance(v, dict):
        return all(_is_empty(x) for x in v.values())
    if isinstance(v, list):
        return len(v) == 0
    return v in (None, 0, False, "") or (isinstance(v, str) and v.startswith("Demo - "))   # the calm empty-state message is allowed


class EmptyProvider:
    def __init__(self):
        base = _load("empty_api.json").get("endpoints", {})
        over = _load("overrides.json").get("endpoints", {})
        # /api/auth/* has its own real routes in app.py (guest login); never answered from fixtures
        self.table = {k: v for k, v in {**base, **over}.items() if not k.startswith("/api/auth/")}
        bad = [k for k, v in self.table.items() if not _is_empty(v)]
        if bad:                                           # a fixture with data in it must never be served
            raise RuntimeError("fixtures contain data for: " + ", ".join(sorted(bad)))

    def get(self, path):
        """Empty structure for a GET path, or None when the path is not part of the app."""
        path = path.rstrip("/") or "/"
        if path in self.table:
            return self.table[path]
        # parametrised paths (/api/v5/wallets/<id>): the fixture key ends with "/"
        for key, val in self.table.items():
            if key.endswith("/") and path.startswith(key) and len(path) > len(key):
                return val
        return None
