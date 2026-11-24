import json
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools import yt_research as Y   # noqa: E402

FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "yt")


def test_video_id_forms():
    for s in ("Xc_gLDARbqs", "https://www.youtube.com/watch?v=Xc_gLDARbqs", "https://youtu.be/Xc_gLDARbqs?t=5", "https://www.youtube.com/shorts/Xc_gLDARbqs"):
        assert Y.video_id(s) == "Xc_gLDARbqs"
    with pytest.raises(ValueError):
        Y.video_id("hello")


def test_vtt_fixture_dedupe_and_ideas(tmp_path):
    segs = Y.dedupe(Y.parse_any(os.path.join(FX, "fixture_trend.vtt")))
    assert len(segs) == 4                                   # the repeated caption line is dropped
    a = Y.analyse(segs, duration=40)
    labels = {d["label"]: d for d in a["ideas"]}
    assert "Donchian / breakout trend" in labels and labels["Donchian / breakout trend"]["testable"]
    assert labels["Moving-average trend filter"]["status"].startswith("TESTED")
    assert any("300%" in c for c in a["claims"])
    assert a["coverage"]["transcript_share_of_video"] == pytest.approx(30 / 40)
    md = Y.render("abcdefghijk", {"title": "t"}, a)
    assert "not a result" in md.lower() and "75 % of the video" in md


def test_json3_fixture_chart_zones_are_excluded_and_music_dropped():
    segs = Y.parse_any(os.path.join(FX, "fixture_zones.json3"))
    a = Y.analyse(segs)
    lab = {d["label"]: d for d in a["ideas"]}
    assert lab["Chart-zone / pattern concept"]["status"].startswith("EXCLUDED")
    assert lab["Scalping / order flow"]["status"].startswith("EXCLUDED")
    assert lab["Sentiment / on-chain"]["status"].startswith("NOT TESTED") and not lab["Sentiment / on-chain"]["testable"]
    assert not any("Music" in s for s in Y.sentences(segs))
    assert any("90%" in c for c in a["claims"])


def test_no_captions_means_stop_not_guess(monkeypatch, tmp_path):
    def fake_run(cmd, **kw):
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="ERROR: unable to download")
    segs, info = Y.fetch_captions("abcdefghijk", run=fake_run, tmp=str(tmp_path))
    assert segs is None and "unable" in info["reason"]
    monkeypatch.setattr(Y, "fetch_captions", lambda vid: (None, {"reason": "blocked"}))
    assert Y.main(["abcdefghijk", "--out-dir", str(tmp_path)]) == 3
    assert not list(tmp_path.iterdir())


def test_file_run_writes_note_and_candidates(tmp_path):
    rc = Y.main(["abcdefghijk", "--transcript-file", os.path.join(FX, "fixture_trend.vtt"), "--out-dir", str(tmp_path), "--append-candidates"])
    assert rc == 0 and (tmp_path / "abcdefghijk.md").exists()
    note = (tmp_path / "abcdefghijk.md").read_text(encoding="utf-8")
    assert "Coverage" in note and "CLAIM or an IDEA" in note
