"""P13 Reels QC: forbidden words, disclaimer, token/link scan, safe margins, topic scripts pass the text rules."""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools", "reels"))
import qc  # noqa: E402
import pipeline as P  # noqa: E402


def test_forbidden_phrases_and_missing_disclaimer():
    f = qc.text_checks("Get rich with guaranteed signals for sale")
    assert any("get rich" in x for x in f) and any("guaranteed" in x for x in f) and any("disclaimer" in x for x in f)
    assert qc.text_checks("Learning about paper trading. This is not advice.") == []


def test_links_and_tokens_flagged_unless_allowed_cta():
    assert any("unexpected link" in x for x in qc.text_checks("see https://example.com/x not advice"))
    assert qc.text_checks("join https://t.me/example_channel not advice", allowed_link="https://t.me/example_channel") == []
    assert any("token-like" in x for x in qc.text_checks("key 123456789:" + "A" * 35 + " not advice"))


def test_safe_margin_box():
    assert qc.inside_safe_margins((100, 300, 900, 1500))
    assert not qc.inside_safe_margins((10, 300, 900, 1500))         # side
    assert not qc.inside_safe_margins((100, 100, 900, 1500))        # top overlay zone
    assert not qc.inside_safe_margins((100, 300, 900, 1800))        # bottom overlay zone


def test_topic_scripts_pass_text_rules_and_have_length():
    topics = P.load_topics()
    assert len(topics) >= 3
    for t in topics:
        cap = P.caption_text(t, "")
        assert qc.text_checks(cap + "\n" + " ".join(t["script"])) == [], t["id"]
        words = sum(len(s.split()) for s in t["script"])
        assert 150 <= words <= 200, (t["id"], words)             # about 60-90 s at the voice speed
    assert "Learn more" not in P.caption_text(topics[0], "")      # no CTA without a configured link


def test_promo_link_never_read_from_repo_and_empty_ok(tmp_path, monkeypatch):
    f = tmp_path / "env"
    f.write_text("OTHER=1\nPROMO_TELEGRAM_LINK=\n", encoding="utf-8")
    monkeypatch.setenv("ENV_MASTER", str(f))
    assert P.promo_link() == ""
    f.write_text("PROMO_TELEGRAM_LINK=https://t.me/example\n", encoding="utf-8")
    assert P.promo_link() == "https://t.me/example"
