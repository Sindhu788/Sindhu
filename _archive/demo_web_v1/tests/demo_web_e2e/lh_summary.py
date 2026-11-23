"""CI helper: print category scores of Lighthouse JSON reports."""
import json
import sys

for f in sys.argv[1:]:
    d = json.load(open(f, encoding="utf-8"))
    print(f, {k: round((v.get("score") or 0) * 100) for k, v in d["categories"].items()})
