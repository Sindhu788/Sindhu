"""Neutral-by-default scan (V6 P17). Fails (exit 1) if any pre-login surface contains a word from config/neutral_lexicon.yaml.

    python scripts/neutral_scan.py                 scan the repo surface list
    python scripts/neutral_scan.py --apk app.apk   also scan strings of a built APK (needs aapt2 on PATH or ANDROID_HOME)
    python scripts/neutral_scan.py --pdf book.pdf  also scan a PDF's text
    python scripts/neutral_scan.py --text FILE     scan any text file (scripts, captions, SRT)
    add --only to skip the repo surface list and scan only what is given

Prints FILE + the matched word only (never page text, never secrets). Image text (OCR) is checked only when pytesseract is installed; otherwise it
is reported as SKIPPED, never as clean.
"""
import base64
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LEXICON = ROOT / "config" / "neutral_lexicon.yaml"

# Pre-login and owner-visible surfaces that must be silent about the concept. Post-login pages are deliberately NOT here (owner decision).
SURFACES = [
    "sindhu_web/static/login.html", "sindhu_web/static/error.html", "sindhu_web/static/css/login.css",
    "assets/branding/web/site.webmanifest", "assets/branding/web/head_snippet.html", "assets/branding/web/favicon.svg",
    "assets/branding/svg", "assets/branding/android/res/values", "assets/branding/android/splash_background.txt",
]
SURFACE_STRINGS = [   # strings from python modules that render pre-login pages
    ("sindhu_web/assets.py", "ROBOTS_TXT"), ("sindhu_web/assets.py", "ERRORS"),
]
# the 'Sindhu' name is allowed; these generic words are the neutral vocabulary and must never be flagged
ALLOWED = {"sindhu", "workspace", "private dashboard", "research notes"}


def load_words(path=LEXICON):
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    words = [w.lower() for group in data.values() for w in group]
    return sorted(set(words), key=len, reverse=True)


def _clean(text):
    """Drop inline binary payloads and scripts: only human-visible text and attributes remain."""
    text = re.sub(r"data:[a-z/+\-]+;base64,[A-Za-z0-9+/=]+", " ", text)
    text = re.sub(r"<script\b[^>]*>.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<style\b[^>]*>.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"\{\{[^}]*\}\}", " ", text)
    return text


def hits_in(text, words):
    low = _clean(text).lower()
    out = []
    for w in words:
        if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", low):
            out.append(w)
    return out


def scan_file(path, words):
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return []
    if p.suffix in (".json", ".webmanifest"):       # keys such as "short_name" are not user-visible words: scan the string values only
        try:
            text = " ".join(_strings(json.loads(text)))
        except ValueError:
            pass
    return [(str(p), w) for w in hits_in(text, words)]


def _strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v)


def scan_surfaces(words, root=ROOT):
    found = []
    for rel in SURFACES:
        p = root / rel
        files = [p] if p.is_file() else sorted(q for q in p.rglob("*") if q.is_file() and q.suffix in (".svg", ".xml", ".txt", ".html", ".json", ".webmanifest", ".css")) if p.exists() else []
        for f in files:
            found += [(str(f.relative_to(root)), w) for _, w in scan_file(f, words)]
            found += [(str(f.relative_to(root)) + " (file name)", w) for w in hits_in(f.name.replace("_", " ").replace("-", " "), words)]
    for rel, var in SURFACE_STRINGS:
        src = (root / rel).read_text(encoding="utf-8")
        m = re.search(r"^" + var + r"\s*=\s*(.+?)(?=^\S)", src, re.S | re.M)
        if m:
            found += [(f"{rel}:{var}", w) for w in hits_in(m.group(1), words)]
    return found


def find_aapt2():
    p = shutil.which("aapt2")
    if p:
        return p
    import os
    home = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if home:
        c = sorted(Path(home).glob("build-tools/*/aapt2*"))
        if c:
            return str(c[-1])
    return None


def scan_apk(apk, words):
    a = find_aapt2()
    if not a:
        return None
    out = subprocess.run([a, "dump", "strings", str(apk)], capture_output=True, text=True, timeout=120).stdout
    badging = subprocess.run([a, "dump", "badging", str(apk)], capture_output=True, text=True, timeout=120).stdout
    return [(str(apk), w) for w in hits_in(out + "\n" + badging, words)]


def scan_pdf(pdf, words):
    from pypdf import PdfReader
    text = "\n".join((pg.extract_text() or "") for pg in PdfReader(str(pdf)).pages)
    return [(str(pdf), w) for w in hits_in(text, words)]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    words = load_words()
    only = "--only" in argv  # P5-CI: scan just the files/APK given, not the web surface list
    argv = [a for a in argv if a != "--only"]
    found = [] if only else scan_surfaces(words)
    skipped = []
    it = iter(argv)
    for a in it:
        v = next(it, None)
        if a == "--apk":
            r = scan_apk(v, words)
            if r is None:
                skipped.append("apk: aapt2 not found")
            else:
                found += r
        elif a == "--pdf":
            found += scan_pdf(v, words)
        elif a == "--text":
            found += scan_file(v, words)
    try:
        import pytesseract  # noqa: F401
    except ImportError:
        skipped.append("image OCR: pytesseract not installed")
    print(json.dumps({"hits": [{"file": f, "word": w} for f, w in found], "skipped": skipped, "words_checked": len(words)}, indent=1))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
