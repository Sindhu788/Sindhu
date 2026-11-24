import os
import subprocess

from scripts import book_weekly_update as W


def test_scrub_and_block_replace(tmp_path):
    assert "[email]" in W.scrub("mail me a@b.com") and "[hex]" in W.scrub("x " + "a" * 40) and "hidden" in W.scrub("password=abc123")
    ch = tmp_path / "c.md"
    ch.write_text("# c\n\n## Common mistakes / FAQ\n- x\n", encoding="utf-8")
    t1 = W.update(str(ch), W.render_week("2026-11-10", "2026-11-17", [("2026-11-12", "one")]))
    ch.write_text(t1, encoding="utf-8")
    t2 = W.update(str(ch), W.render_week("2026-11-17", "2026-11-24", [("2026-11-20", "two")]))
    assert t2.count(W.BEGIN) == 1 and "one" in t2 and "two" in t2 and t2.index("two") < t2.index("one") and t2.index(W.END) < t2.index("## Common mistakes")


def test_week_log_from_git(tmp_path):
    r = str(tmp_path)
    subprocess.run(["git", "init", "-q", r], check=True)
    f = tmp_path / "a.txt"
    f.write_text("x")
    env = dict(os.environ, GIT_AUTHOR_DATE="2026-11-20T10:00:00", GIT_COMMITTER_DATE="2026-11-20T10:00:00")
    subprocess.run(["git", "-C", r, "add", "-A"], check=True)
    subprocess.run(["git", "-C", r, "-c", "user.email=a@b", "-c", "user.name=t", "commit", "-qm", "feature one " + "tok" + "en=fake-fixture-value"], check=True, env=env)
    rows = W.week_log(r, "2026-11-17", "2026-11-24")
    assert rows == [("2026-11-20", "feature one token=[hidden]")]
