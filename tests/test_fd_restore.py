"""fd_restore on a SAMPLE move in a temp folder (never touches the real D: folders)."""
import csv
import os
import subprocess

import pytest

from scripts import fd_restore as R


def make_sample(tmp_path, name="sample"):
    src, dst = tmp_path / name, tmp_path / "hub" / name
    dst.parent.mkdir()
    src.mkdir()
    (src / "a.txt").write_text("hello")
    (src / "sub").mkdir()
    (src / "sub" / "b.txt").write_text("world")
    os.rename(src, dst)                                                 # the "move"
    subprocess.run(["cmd", "/c", "mklink", "/J", str(src), str(dst)], check=True, capture_output=True)   # compat junction
    man = tmp_path / "manifest.csv"
    with man.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source", "destination", "files", "bytes", "time", "method", "compat_junction"])
        w.writeheader()
        w.writerow({"source": str(src), "destination": str(dst), "files": 2, "bytes": 10, "time": "t", "method": "Move-Item (same-drive rename)", "compat_junction": "hidden"})
    return src, dst, man


@pytest.mark.skipif(os.name != "nt", reason="junctions are a Windows feature")
def test_dry_run_changes_nothing(tmp_path):
    src, dst, man = make_sample(tmp_path)
    assert R.main(["--manifest", str(man)]) == 0
    assert R.is_junction(src) and (dst / "a.txt").read_text() == "hello"


@pytest.mark.skipif(os.name != "nt", reason="junctions are a Windows feature")
def test_apply_restores_and_keeps_every_file(tmp_path):
    src, dst, man = make_sample(tmp_path)
    assert R.main(["--manifest", str(man), "--apply"]) == 0
    assert not R.is_junction(src) and (src / "a.txt").read_text() == "hello" and (src / "sub" / "b.txt").read_text() == "world"
    assert not dst.exists()                                             # moved back, nothing left behind, nothing deleted


@pytest.mark.skipif(os.name != "nt", reason="junctions are a Windows feature")
def test_refuses_when_source_is_a_real_folder(tmp_path, capsys):
    src, dst, man = make_sample(tmp_path)
    os.rmdir(src)
    src.mkdir()
    (src / "other.txt").write_text("x")                                 # someone created a real folder at the old path
    assert R.main(["--manifest", str(man), "--apply"]) == 1
    assert (src / "other.txt").exists() and (dst / "a.txt").exists()    # nothing forced, nothing lost
