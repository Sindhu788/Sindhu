"""P18 QC for the two animations. Writes docs/MASTER_RUN/evidence/P18/qc.json, qc.md and 6 frame stills per version.

    python tools/animation/qc.py D:/SINDHU_HUB/13_Videos/Animations

Checks: 1920x1080, 30 fps, audio present, same total duration within 1 s, FRIENDS lexicon scan over script + SRT + file names + container metadata
(zero hits required), both versions free of secret-looking strings and private URLs, 6 frame stills each.
NOT done (reported as UNVERIFIED, never as clean): OCR of frames (needs pytesseract) and an audio transcript (needs an ASR model): the spoken text is the
scanned script text, so a mismatch between voice and script is not detected."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts import neutral_scan as N  # noqa: E402

EV = ROOT / "docs" / "MASTER_RUN" / "evidence" / "P18"
SECRET = re.compile(r"[0-9a-f]{32,}|eyJ[A-Za-z0-9_-]{10,}\.|\d{8,10}:[A-Za-z0-9_-]{30,}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|onrender\.com|supabase\.co", re.I)


def probe(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration:format_tags", "-of", "json", str(mp4)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def main(base):
    base = Path(base)
    EV.mkdir(parents=True, exist_ok=True)
    words = N.load_words()
    res = {"versions": {}, "unverified": ["OCR of frames (pytesseract not installed)", "audio transcript (no ASR model installed): voice is assumed to equal the script text",
                                         "a human listen / watch in the built-in browser player"]}
    for v in ("owner", "friends"):
        d = base / v
        mp4 = d / f"SINDHU_animation_{v}.mp4"
        info = probe(mp4)
        vs = next(s for s in info["streams"] if s["codec_type"] == "video")
        has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
        num, den = vs["r_frame_rate"].split("/")
        rec = {"file": str(mp4), "width": vs["width"], "height": vs["height"], "fps": round(int(num) / int(den), 2), "audio": has_audio,
               "duration_s": round(float(info["format"]["duration"]), 2)}
        rec["format_ok"] = (rec["width"], rec["height"], rec["fps"]) == (1920, 1080, 30.0) and has_audio
        texts = {"script": (d / f"SINDHU_animation_{v}_script.txt").read_text(encoding="utf-8"), "srt": (d / f"SINDHU_animation_{v}.srt").read_text(encoding="utf-8"),
                 "metadata": json.dumps(info["format"].get("tags", {})), "file_names": " ".join(p.name for p in d.iterdir()).replace("_", " ")}
        rec["secret_or_private_url_hits"] = [k for k, t in texts.items() if SECRET.search(t)]
        if v == "friends":
            rec["lexicon_hits"] = {k: N.hits_in(t, words) for k, t in texts.items() if N.hits_in(t, words)}
        for i in range(6):
            png = EV / f"{v}_frame_{i + 1}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{rec['duration_s'] * (i + 0.5) / 6:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=960:-1", str(png)], check=True)
        res["versions"][v] = rec
    o, f = res["versions"]["owner"], res["versions"]["friends"]
    res["duration_diff_s"] = round(abs(o["duration_s"] - f["duration_s"]), 3)
    res["pass"] = bool(o["format_ok"] and f["format_ok"] and res["duration_diff_s"] <= 1.0 and not f.get("lexicon_hits")
                       and not o["secret_or_private_url_hits"] and not f["secret_or_private_url_hits"])
    (EV / "qc.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    lines = ["# P18 QC", "", f"result: **{'PASS (automatic checks)' if res['pass'] else 'FAIL'}**", f"duration difference: {res['duration_diff_s']} s (limit 1 s)", ""]
    for v, r in res["versions"].items():
        lines.append(f"- {v}: {r['width']}x{r['height']} @ {r['fps']} fps, audio {r['audio']}, {r['duration_s']} s, secret/private-URL hits {r['secret_or_private_url_hits'] or 'none'}"
                     + (f", friends lexicon hits {r.get('lexicon_hits') or 'none'}" if v == "friends" else ""))
    lines += ["", "UNVERIFIED (not done):"] + [f"- {x}" for x in res["unverified"]]
    (EV / "qc.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"pass": res["pass"], "duration_diff_s": res["duration_diff_s"], "friends_lexicon_hits": f.get("lexicon_hits") or "none"}, indent=1))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else r"D:\SINDHU_HUB\13_Videos\Animations"))
