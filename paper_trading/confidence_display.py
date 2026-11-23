"""Master plan V4 R5 / project review points 5 + 20: the confidence figure is HIDDEN from the owner by default.

Why: on 1,132 closed paper trades the stored confidence had AUC 0.463 (bootstrap 95 % 0.428-0.497; 0.5 = coin flip), docs/SIGNAL_QUALITY.md.
A number that does not predict wins must not look like advice.

Rule (display only; this module never changes any trading decision):
  visible  <=>  a STORED out-of-sample AUC >= 0.55 exists (config file confidence_oos_auc.json: {"auc", "n", "measured_at",
                "out_of_sample": true})  AND  the owner un-hides it with SINDHU_HIDE_CONFIDENCE=0 (or false/no/off).
  Anything else (no file, unreadable, not out-of-sample, AUC < 0.55, flag unset or 1) -> hidden. The flag can never show it alone."""
import os

REQUIRED_AUC = 0.55
KNOWN_AUC = 0.463                 # last measured value (docs/SIGNAL_QUALITY.md), used in the hidden text when nothing newer is stored
STATE_FILE = "confidence_oos_auc.json"
_UNHIDE = ("0", "false", "no", "off")


def stored_oos_auc():
    """The stored out-of-sample AUC record, or None. Never raises."""
    try:
        from data_engine import config as base_config
        path = os.path.join(base_config.CONFIG_DIR, STATE_FILE)
        if not os.path.exists(path):
            return None
        import json
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        auc = float(d.get("auc"))
        if d.get("out_of_sample") is not True or not (0.0 <= auc <= 1.0):
            return None
        return {"auc": auc, "n": d.get("n"), "measured_at": d.get("measured_at")}
    except Exception:
        return None


def visible():
    flag = str(os.environ.get("SINDHU_HIDE_CONFIDENCE", "")).strip().lower()
    rec = stored_oos_auc()
    return flag in _UNHIDE and rec is not None and rec["auc"] >= REQUIRED_AUC


def hidden_text():
    rec = stored_oos_auc()
    auc = rec["auc"] if rec else KNOWN_AUC
    return f"Confidence: chhupa hai (model abhi bharosemand nahi, AUC {auc:.2f})"


def status():
    rec = stored_oos_auc()
    return {"visible": visible(), "required_auc": REQUIRED_AUC, "stored_oos_auc": rec, "known_auc": KNOWN_AUC,
            "text": None if visible() else hidden_text()}
