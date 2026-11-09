"""Master plan V4 T1 + U2 (front end): the v2 time helper (S2.tz in ds.js) gives the same UTC + PKT text as paper_trading/timefmt.py,
the header clock uses it, and the main menu has at most 6 items with everything else under Advanced. Runs ds.js in Node when available."""
import json
import os
import re
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2 = os.path.join(ROOT, "sindhu_web", "static", "js", "v2")

CASES = [
    "2026-11-08T14:05:00+00:00", "2026-11-08T14:05:59Z", "2026-11-08T21:30:00Z", "2026-11-08T19:00:00Z", "2026-11-08T18:59:00Z",
    "2026-12-31T23:59:00Z", "2027-01-01T00:00:00Z", "2026-12-31T20:00:00Z", "2026-11-08 14:05:00", "2026-11-08T14:05:00",
    "2026-11-08T16:05:00+02:00", "2026-11-08T14:05:00.123456+00:00", 1762610700, 1762610700000,
]
BAD = [None, "", "not a time", True]

_JS = r"""
const fs = require("fs"), vm = require("vm");
const ctx = { window: {}, console };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[2], "utf8"), ctx);
const S2 = ctx.window.S2, input = JSON.parse(fs.readFileSync(0, "utf8"));
const out = { time: input.good.map(v => S2.tz.time(v)), dt: input.good.map(v => S2.tz.dateTime(v)), clock: input.good.map(v => S2.tz.clock(v)),
  bad: input.bad.map(v => [S2.tz.time(v), S2.tz.dateTime(v), S2.fmt.utc(v), S2.fmt.time(v)]) };
process.stdout.write(JSON.stringify(out));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_js_helper_matches_the_python_formatter(tmp_path):
    from paper_trading import timefmt as tf
    script = tmp_path / "tz.js"
    script.write_text(_JS, encoding="utf-8")
    r = subprocess.run(["node", str(script), os.path.join(V2, "ds.js")], input=json.dumps({"good": CASES, "bad": BAD}),
                       capture_output=True, text=True, timeout=60, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert out["time"] == [tf.fmt_time(v) for v in CASES]
    assert out["dt"] == [tf.fmt_datetime(v) for v in CASES]
    assert out["clock"] == [tf.clock(v) for v in CASES]
    assert out["time"][2] == "8 Nov 21:30 UTC (9 Nov 02:30 PKT)"            # date change between UTC and PKT
    assert out["time"][5] == "31 Dec 23:59 UTC (1 Jan 04:59 PKT)"           # midnight + year rollover
    assert all(x == "--" for row in out["bad"] for x in row)                 # None / invalid: never a guess


def test_header_clock_and_menu():
    shell = open(os.path.join(V2, "shell.js"), encoding="utf-8").read()
    assert "S2.tz.clock()" in shell
    nav = re.search(r"const NAV = \[(.*?)\];", shell, re.S).group(1)
    ids = re.findall(r'id: "([a-z_-]+)"', nav)
    assert ids == ["home", "mission", "chart", "edge", "system", "settings"] and len(ids) <= 6
    assert 'label: "Aaj ka haal"' in nav
    adv = re.search(r"const ADVANCED = \[(.*?)\];", shell, re.S).group(1)
    for page in ("trades", "strategies", "backtests", "reports", "wallet"):
        assert f'id: "{page}"' in adv
    assert 'href="/legacy"' not in shell                                     # /legacy reachable, but not in any menu
    assert "Jald aa raha hai" in shell and "if (S2.pages[id]) return;" in shell   # placeholder only when no page exists


def test_no_v2_page_formats_a_utc_only_time():
    for fn in os.listdir(V2):
        if not fn.endswith(".js") or fn in ("login.js", "core_sphere.js", "core_brain.js", "ds.js"):
            continue
        text = open(os.path.join(V2, fn), encoding="utf-8").read()
        assert "toISOString().slice(11" not in text, fn
        assert '(UTC)"' not in text, fn


def test_mission_page_is_bundled_and_reads_the_mission_api():
    from sindhu_web import assets
    assert "js/v2/pages_mission.js" in assets.BUNDLE_FILES
    text = open(os.path.join(V2, "pages_mission.js"), encoding="utf-8").read()
    assert "S2.pages.mission" in text and "/api/v4/mission" in text and "NOT VERIFIED" in text
    assert "UTC + PKT" in text                                                # trade times carry both zones
