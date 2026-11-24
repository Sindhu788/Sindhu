"""Part B long video builder: SCRIPT_LONG.md table -> per-scene voice (edge-tts) + demo screenshot + burned caption -> 1920x1080 30 fps mp4, loudness -16 LUFS.

    python tools/long_video/build_part_b.py <shots_dir> <out_mp4> [--lang en|hing] [--silent]

Captions: --lang en burns the English caption column (default); --lang hing burns the Hinglish voice-over text instead. A .srt sidecar is written for both.
Screens come only from tools/long_video/capture.py (demo UI, isolated data). Scenes without a screenshot (title and closing cards) use the logo card."""
import argparse
import asyncio
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(ROOT, "docs", "video", "SCRIPT_LONG.md")
LOGO = os.path.join(ROOT, "assets", "branding", "png", "icon_512.png")
VOICE = "en-IN-NeerjaNeural"
W, H, FPS, GAP = 1920, 1080, 30, 0.6
SHOT = {1: None, 2: "home", 3: "mission", 4: "chart", 5: "edge", 6: "strategies", 7: "wallets", 8: "rwallets", 9: "labnofee", 10: "limits", 11: "school", 12: "system", 13: "reports", 14: None}
DISCLAIMER = "Paper trading research. Not financial advice. Results do not predict future results."
FORBIDDEN = ["guaranteed", "get rich", "passive income", "risk free", "signals for sale", "financial freedom", "easy money"]


def scenes():
    out = []
    for line in open(SCRIPT, encoding="utf-8"):
        m = re.match(r"\|\s*(\d+)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*\"?([^|]+?)\"?\s*\|\s*([^|]+?)\s*\|\s*$", line)
        if m:
            out.append({"n": int(m.group(1)), "vo": m.group(4).strip().strip('"'), "cap": m.group(5).strip()})
    return out


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(cmd[0] + " failed: " + r.stderr[-400:])
    return r


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout.strip())


def font(size):
    from PIL import ImageFont
    for f in (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def card(sc, shots, caption, path):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), (14, 20, 26))
    d = ImageDraw.Draw(img)
    key = SHOT.get(sc["n"])
    sp = os.path.join(shots, (key or "") + ".png")
    if key and os.path.isfile(sp):
        s = Image.open(sp).convert("RGB")
        s = s.resize((W, int(s.height * W / s.width)))
        img.paste(s.crop((0, 0, W, H - 190)), (0, 0))
    else:
        lg = Image.open(LOGO).convert("RGBA").resize((300, 300))
        img.paste(lg, (W // 2 - 150, 250), lg)
        d.text((W // 2, 640), "SINDHU", font=font(96), fill=(238, 242, 245), anchor="mm")
        d.text((W // 2, 740), "paper-trading research desk", font=font(44), fill=(150, 165, 175), anchor="mm")
    d.rectangle([0, H - 190, W, H], fill=(8, 12, 16))
    f = font(44)
    lines = wrap(d, caption, f, W - 240)[:2]
    for i, ln in enumerate(lines):
        d.text((W // 2, H - 150 + i * 56), ln, font=f, fill=(244, 247, 249), anchor="mm")
    d.text((W // 2, H - 28), DISCLAIMER, font=font(26), fill=(130, 145, 155), anchor="mm")
    img.save(path)


async def tts(text, out):
    import edge_tts
    await edge_tts.Communicate(text, VOICE).save(out)


def srt_time(t):
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t % 1 * 1000):03d}"


def build(shots, out_mp4, lang="en", silent=False):
    sc = scenes()
    assert len(sc) == 14, f"expected 14 scenes, found {len(sc)}"
    for s in sc:
        bad = [w for w in FORBIDDEN if w in (s["vo"] + " " + s["cap"]).lower()]
        assert not bad, (s["n"], bad)
    work = tempfile.mkdtemp(prefix="partb_")
    try:
        segs, aud, cues, t = [], [], [], 0.0
        for s in sc:
            a = os.path.join(work, f"a{s['n']:02d}.mp3")
            if silent:
                run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(max(3.0, len(s["vo"].split()) / 2.6)), "-q:a", "9", a])
            else:
                asyncio.run(tts(s["vo"], a))
            d = dur(a) + GAP
            png = os.path.join(work, f"c{s['n']:02d}.png")
            cap = s["cap"] if lang == "en" else s["vo"]
            card(s, shots, cap, png)
            seg = os.path.join(work, f"s{s['n']:02d}.mp4")
            run(["ffmpeg", "-y", "-loop", "1", "-i", png, "-t", f"{d:.3f}", "-r", str(FPS), "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", seg])
            pad = os.path.join(work, f"p{s['n']:02d}.wav")
            run(["ffmpeg", "-y", "-i", a, "-af", f"apad=pad_dur={GAP}", "-t", f"{d:.3f}", "-ar", "44100", "-ac", "1", pad])
            segs.append(seg)
            aud.append(pad)
            cues.append((t, t + d - GAP, cap))
            t += d
        for name, items in (("v.txt", segs), ("a.txt", aud)):
            open(os.path.join(work, name), "w").write("".join(f"file '{p.replace(chr(92), '/')}'\n" for p in items))
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "v.txt"), "-c", "copy", os.path.join(work, "v.mp4")])
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "a.txt"), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", os.path.join(work, "a.wav")])
        os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
        run(["ffmpeg", "-y", "-i", os.path.join(work, "v.mp4"), "-i", os.path.join(work, "a.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_mp4])
        with open(os.path.splitext(out_mp4)[0] + f"_{lang}.srt", "w", encoding="utf-8") as f:
            for i, (a0, a1, c) in enumerate(cues, 1):
                f.write(f"{i}\n{srt_time(a0)} --> {srt_time(a1)}\n{c}\n\n")
        return t
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("shots")
    ap.add_argument("out")
    ap.add_argument("--lang", default="en", choices=["en", "hing"])
    ap.add_argument("--silent", action="store_true")
    a = ap.parse_args()
    print("total seconds", round(build(a.shots, a.out, a.lang, a.silent), 1))
