"""Exam unit names (no heavy imports; safe on the cloud)."""
CONCEPTS = ["regime", "sr", "sweep", "ob", "fvg", "candle", "combo"]
TFS = ["1h", "4h"]
UNITS = [f"{c}@{tf}" for c in CONCEPTS for tf in TFS]
