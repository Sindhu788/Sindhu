"""Reels QC (P13): checks a rendered Reel + its caption/script text against the content rules. Pure checks are importable; ffprobe/ffmpeg are used for the media checks.

    python tools/reels/qc.py <video.mp4> <caption.txt>        exit 0 = PASS, 1 = FAIL (every failed check is printed)

Checks: 9:16 1080x1920, 30 fps, duration 30-90 s (60-90 s target), audio track, loudness -16 LUFS +/- 2, forbidden words, required disclaimer,
no URL/token-like strings in caption text (a CTA link is allowed only if it equals the configured PROMO_TELEGRAM_LINK value), safe-margin helper for caption boxes."""
import json
import re
import subprocess
import sys

FORBIDDEN = ["guaranteed", "guarantee", "get rich", "get-rich", "easy money", "passive income", "risk free", "risk-free", "100% win", "sure shot", "sureshot",
             "double your money", "profit screenshot", "buy now", "sell now", "join my signals", "paid signals", "signals for sale", "financial freedom", "quit your job",
             "earn daily", "daily income", "pump", "to the moon"]
DISCLAIMER = "not advice"
TOKEN_RE = re.compile(r"(\b\d{8,}:[A-Za-z0-9_-]{30,}\b|\bsk-[A-Za-z0-9]{20,}\b|\b[A-Fa-f0-9]{40,}\b|eyJ[A-Za-z0-9_-]{20,})")
URL_RE = re.compile(r"https?://\S+|\b\w+\.(?:com|io|app|me|org|net)/\S*", re.I)
SAFE_TOP, SAFE_BOTTOM, SAFE_SIDE = 250, 340, 60       # px, Instagram UI overlays (top bar, bottom caption/controls, edges)


def text_checks(text, allowed_link=None):
    """Returns list of failure strings (empty = pass)."""
    fails = []
    low = text.lower()
    for w in FORBIDDEN:
        if w in low:
            fails.append(f"forbidden phrase: {w!r}")
    if DISCLAIMER not in low:
        fails.append("missing disclaimer ('not advice')")
    if TOKEN_RE.search(text):
        fails.append("token-like string in text")
    for m in URL_RE.findall(text):
        if not allowed_link or allowed_link not in m:
            fails.append(f"unexpected link: {m[:30]}")
    return fails


def inside_safe_margins(box, w=1080, h=1920):
    """box = (x0, y0, x1, y1) of a caption/text box in pixels; True when it stays inside the safe area."""
    x0, y0, x1, y1 = box
    return x0 >= SAFE_SIDE and x1 <= w - SAFE_SIDE and y0 >= SAFE_TOP and y1 <= h - SAFE_BOTTOM


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?\d+\.\d+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def media_checks(path):
    fails, info = [], {}
    p = probe(path)
    v = next((s for s in p["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        return ["no video stream"], info
    info["size"] = (v["width"], v["height"])
    if (v["width"], v["height"]) != (1080, 1920):
        fails.append(f"size {v['width']}x{v['height']} (need 1080x1920)")
    n, d = (v.get("r_frame_rate") or "0/1").split("/")
    fps = float(n) / float(d or 1)
    info["fps"] = fps
    if abs(fps - 30) > 0.01:
        fails.append(f"fps {fps:.2f} (need 30)")
    dur = float(p["format"]["duration"])
    info["duration"] = dur
    if not (30 <= dur <= 90):
        fails.append(f"duration {dur:.1f}s (need 30-90, target 60-90)")
    if not a:
        fails.append("no audio track")
    else:
        lu = loudness(path)
        info["lufs"] = lu
        if lu is None or abs(lu + 16) > 2:
            fails.append(f"loudness {lu} LUFS (need -16 +/- 2)")
    return fails, info


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    video, cap = argv[1], argv[2]
    link = None
    if len(argv) > 3:
        link = argv[3]
    fails = text_checks(open(cap, encoding="utf-8").read(), link)
    mf, info = media_checks(video)
    fails += mf
    print(json.dumps({"video": video, "info": info, "fails": fails}, default=str))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
