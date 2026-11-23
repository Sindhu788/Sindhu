"""Master plan V4 R5 (replaces the Day 6 opt-in test): the confidence figure is HIDDEN by default. It is shown only when a stored
out-of-sample AUC >= 0.55 exists AND SINDHU_HIDE_CONFIDENCE=0. The flag alone can never show it."""
import json
import os

import pytest

from paper_trading import confidence_display as cd, telegram_bot

POS = {"id": "p1", "symbol": "BTCUSDT", "direction": "long", "entry_price": 100.0, "stop_loss": 95.0, "take_profit": 110.0, "confidence": 46.3,
       "timeframe": "15m", "strategy_id": None, "strategy_name": "S", "exchange": "okx"}
HIDDEN = "Confidence: chhupa hai (model abhi bharosemand nahi, AUC 0.46)"


@pytest.fixture
def auc_file(tmp_path, monkeypatch):
    from data_engine import config as base_config
    monkeypatch.setattr(base_config, "CONFIG_DIR", str(tmp_path))

    def write(**rec):
        with open(os.path.join(str(tmp_path), cd.STATE_FILE), "w", encoding="utf-8") as f:
            json.dump(rec, f)
    return write


def test_hidden_by_default_with_the_honest_text(monkeypatch, test_db, auc_file):
    monkeypatch.delenv("SINDHU_HIDE_CONFIDENCE", raising=False)
    text = telegram_bot.format_signal_message(dict(POS), lang="en")
    assert HIDDEN in text and "46.3" not in text
    assert "Entry:" in text and "Stop-Loss:" in text and "Take-Profit:" in text      # the trading fields are untouched


@pytest.mark.parametrize("flag", ["0", "", "no", "off", "1", "false"])
def test_flag_alone_never_shows_it_without_a_stored_auc(monkeypatch, test_db, auc_file, flag):
    monkeypatch.setenv("SINDHU_HIDE_CONFIDENCE", flag)
    assert cd.visible() is False
    assert "46.3" not in telegram_bot.format_signal_message(dict(POS), lang="en")


def test_low_or_in_sample_auc_keeps_it_hidden(monkeypatch, test_db, auc_file):
    monkeypatch.setenv("SINDHU_HIDE_CONFIDENCE", "0")
    auc_file(auc=0.54, n=500, out_of_sample=True)
    assert cd.visible() is False and "AUC 0.54" in cd.hidden_text()
    auc_file(auc=0.70, n=500, out_of_sample=False)
    assert cd.visible() is False
    auc_file(auc="garbage", out_of_sample=True)
    assert cd.visible() is False


def test_shown_only_with_good_oos_auc_and_the_owner_unhiding(monkeypatch, test_db, auc_file):
    auc_file(auc=0.56, n=400, measured_at="2027-01-05T00:00:00Z", out_of_sample=True)
    monkeypatch.delenv("SINDHU_HIDE_CONFIDENCE", raising=False)
    assert cd.visible() is False                                                      # still needs the owner's explicit un-hide
    monkeypatch.setenv("SINDHU_HIDE_CONFIDENCE", "1")
    assert cd.visible() is False
    monkeypatch.setenv("SINDHU_HIDE_CONFIDENCE", "0")
    assert cd.visible() is True
    assert "Confidence: 46.3%" in telegram_bot.format_signal_message(dict(POS), lang="en")


def test_disclaimer_and_validation_class_are_always_on_whatever_the_old_flag_says(monkeypatch, test_db):
    """Master plan A14 (P13) replaced the Day 7 opt-in flag: every signal message ends with the validation class and the disclaimer."""
    outs = []
    for v in (None, "0", "1"):
        if v is None:
            monkeypatch.delenv("SINDHU_SIGNAL_DISCLAIMER", raising=False)
        else:
            monkeypatch.setenv("SINDHU_SIGNAL_DISCLAIMER", v)
        outs.append(telegram_bot.format_signal_message(dict(POS), lang="en"))
    assert outs[0] == outs[1] == outs[2]
    lines = outs[0].splitlines()
    assert lines[-1] == telegram_bot.SIGNAL_DISCLAIMER and lines[-2].startswith("Backtest validation: ")


def test_api_and_ui_default_to_hidden():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ds = open(os.path.join(root, "sindhu_web", "static", "js", "v2", "ds.js"), encoding="utf-8").read()
    assert "S2.conf = { visible: false" in ds
    tr = open(os.path.join(root, "sindhu_web", "static", "js", "v2", "pages_trades.js"), encoding="utf-8").read()
    assert "S2.confText(v)" in tr
    st = cd.status()
    assert st["visible"] is False and st["text"].startswith("Confidence: chhupa hai")
