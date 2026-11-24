import datetime as dt
import json

from scripts.research import edge_scoreboard as S


def test_scoreboard_from_both_verdict_formats(tmp_path):
    (tmp_path / "A_VERDICTS.json").write_text(json.dumps({"x": {"label": "FAIL", "passed": 4}, "y": {"label": "BLOCKED", "passed": 0}}))
    (tmp_path / "NX_VERDICTS.json").write_text(json.dumps({"P1": {"all_pass": False, "passed": 5}}))
    (tmp_path / "TRIAL_COUNTER.json").write_text(json.dumps({"total": 101}))
    (tmp_path / "NEXT_IDEAS.md").write_text("| 2026-12 | idea one | why | data | cost | proposed |\n")
    (tmp_path / "EDGE_SCOREBOARD_TEMPLATE.md").write_text("{{headline}}|{{trials}}|{{tested}}|{{passed}}|{{closest}}|{{days_left}}|{{next_idea}}|{{verdict_lines}}")
    out = S.build("2026-12", dt.date(2026, 12, 1), str(tmp_path))
    assert "No strategy has passed" in out and "|101|2|0|NX:P1 (5/10)|" in out
    assert "idea one" in out and "|76|" in out and "1 BLOCKED" in out


def test_pass_is_only_a_candidate(tmp_path):
    (tmp_path / "A_VERDICTS.json").write_text(json.dumps({"x": {"label": "PASS-ALL-10", "passed": 10}}))
    (tmp_path / "TRIAL_COUNTER.json").write_text(json.dumps({"total": 5}))
    (tmp_path / "EDGE_SCOREBOARD_TEMPLATE.md").write_text("{{headline}}")
    assert "CANDIDATES" in S.build("2027-01", dt.date(2027, 1, 1), str(tmp_path))
