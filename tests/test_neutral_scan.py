"""P17: neutral scan with fake strings, plus the real pre-login surfaces must be clean."""
import json
from pathlib import Path

from scripts import neutral_scan as N

W = N.load_words()


def test_lexicon_has_english_and_hinglish_words():
    assert {"trade", "crypto", "bitcoin", "wallet", "signal", "profit"} <= set(W)
    assert {"munafa", "nuksan"} <= set(W)


def test_hits_found_whole_words_only():
    assert N.hits_in("Welcome to the trading desk", W) == ["trading"]
    assert "short" in N.hits_in("go SHORT now", W)
    assert N.hits_in("Shortcut keys, longer text, marketplace-free", W) == []      # no partial-word hits
    assert "get rich" in N.hits_in("How to get rich fast", W)
    assert "munafa" in N.hits_in("aaj ka munafa", W)


def test_neutral_vocabulary_is_never_flagged():
    assert N.hits_in("SINDHU private dashboard, workspace, research notes. Authorized access only", W) == []


def test_inline_payloads_and_scripts_are_ignored():
    html = '<link href="data:image/svg+xml;base64,dHJhZGluZw=="><script>var trade=1</script><style>.chart{}</style><p>Sign in</p>'
    assert N.hits_in(html, W) == []


def test_json_keys_are_not_user_visible_words(tmp_path):
    f = tmp_path / "m.webmanifest"
    f.write_text(json.dumps({"short_name": "SINDHU", "name": "SINDHU"}))
    assert N.scan_file(f, W) == []
    f.write_text(json.dumps({"short_name": "Crypto desk"}))
    assert N.scan_file(f, W) == [(str(f), "crypto")]


def test_pre_login_surfaces_are_clean():
    assert N.scan_surfaces(W) == []


def test_login_marks_are_the_active_logo_not_the_retired_s():
    html = (Path(__file__).resolve().parents[1] / "sindhu_web/static/login.html").read_text(encoding="utf-8")
    assert "M112 640C200 630" in html          # D_dolphin outline
    assert html.count('class="sx-mark') == 2
