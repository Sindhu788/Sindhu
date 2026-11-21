"""Book tools (scripts/book_update_prompts.py, scripts/book_build.py): privacy scrub, prompt stats, language counting rules, markdown
converter, light + dark charts. No transcripts, network or PDF build needed."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


U = _load("book_update_prompts")
B = _load("book_build")


def test_scrub_removes_secret_shapes():
    s = U.scrub("mail owner@example.com token=abcdef123456 key " + "a" * 48 + " hex " + "f" * 40 + " code 1234567 https://x.io/a?b=c")
    for bad in ("owner@example.com", "abcdef123456", "a" * 48, "f" * 40, "1234567", "?b=c"):
        assert bad not in s


def test_language_and_prompt_size():
    assert U.language_of("abhi tum sab kaam karo aur batao kitna hua hai") == "Hinglish"
    assert U.language_of("You are the lead engineer and you must read the state file for all items") == "English"
    z = U.prompt_size("ROLE: test prompt\nline two\nline three")
    assert z["p_lines"] == 3 and z["p_words"] == 7 and z["p_tokens_est"] == round(z["p_chars"] / 4) and z["p_size_source"] == "message"


def test_owner_message_filter():
    from datetime import datetime, timezone
    t = datetime(2026, 11, 20, tzinfo=timezone.utc)
    ok = {"t": t, "type": "user", "text": "continue karo", "meta": False, "tool": False}
    assert U.is_owner_message(ok)
    for txt in ("<task-notification> x", "This session is being continued from a previous conversation", "<system-reminder>x"):
        assert not U.is_owner_message(dict(ok, text=txt))
    assert not U.is_owner_message(dict(ok, tool=True)) and not U.is_owner_message(dict(ok, meta=True))


def test_language_counting_rules():
    assert U.EXCLUDE.search("sindhu_web/static/vendor/x.js") and U.EXCLUDE.search("mobile/.dart_tool/a.dart")
    assert U.EXCLUDE.search("mobile/lib/l10n/app_localizations_en.dart") and U.EXCLUDE.search("a/b.min.js")
    assert not U.EXCLUDE.search("paper_trading/ggm.py")
    assert U._part_of("tests/test_x.py") == "Tests" and U._part_of("paper_trading/telegram_bot.py") == "Telegram bot"
    assert U._part_of("sindhu_web/static/js/v2/ds.js") == "Web dashboard" and U._part_of("mobile/lib/main.dart") == "Mobile app"
    assert U._part_of("paper_trading/ggm.py") == "Server / cloud" and U._part_of("sql/ggm.sql") == "Database (SQL)"
    assert U.count_lines("a\n\n  \nb\n") == 2


def test_charts_light_and_dark(tmp_path, monkeypatch):
    monkeypatch.setattr(U, "ASSETS", str(tmp_path))
    rel = U.write_chart("t1", "T", ["a", "b"], [1, 3])
    assert rel == "assets/t1_light.svg" and (tmp_path / "t1_dark.svg").exists()
    U.write_scatter("t2", "S", [1, 2], [3, 4], "x", "y")
    light, dark = (tmp_path / "t2_light.svg").read_text(), (tmp_path / "t2_dark.svg").read_text()
    assert "<svg" in light and light != dark


def test_markdown_converter_and_numbering():
    h, heads = B.md_to_html("# 7. Title\n\n## 7.1 Part\n\ntext **bold** `code`\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n- x\n- y\n\n> box\n\n## Khulasa (5 baatein)\n", 3, [0, 0])
    assert '<h1 id="ch3">3. Title</h1>' in h and "<h2>3.1 Part</h2>" in h and "<h2>Khulasa (5 baatein)</h2>" in h
    assert "<strong>bold</strong>" in h and "<code>code</code>" in h and "<td>1</td>" in h and "<li>x</li>" in h and "<blockquote>" in h
    assert heads[0] == ("h1", "Title")


def test_diagrams_have_both_themes():
    for th in ("light", "dark"):
        assert B.architecture(th).startswith("<svg") and B.journey(th).count("<circle") == len(B.JOURNEY)
    assert B.architecture("light") != B.architecture("dark")


def test_secret_patterns_catch_examples():
    import re
    sample = "x@y.com " + "0123456789abcdef" * 3 + " password=hunter22 AIDR-X3CK-UDRG-J4BH"
    found = {name for rx, name in B.SECRET_PATTERNS if re.search(rx, sample)}
    assert {"email", "long hex", "key=value", "guest code shape"} <= found
