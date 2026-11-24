"""Reels pipeline (P13): topic -> script -> voice (edge-tts) -> visuals (PIL scene cards + FFmpeg motion) -> 9:16 1080x1920 30 fps with burned-in captions
-> QC -> D:\\SINDHU_HUB\\13_Videos\\Reels\\ready\\<id>.mp4 + <id>_caption.txt.   PAPER-TRADING RESEARCH, EDUCATION ONLY, NOT ADVICE.

    python tools/reels/pipeline.py --topic what_is_paper_trading          (needs edge-tts, Pillow, ffmpeg; the voice step needs internet)
    python tools/reels/pipeline.py --topic what_is_paper_trading --silent  (no network: silent placeholder audio for layout tests; QC will flag loudness)

Content rules (enforced by tools/reels/qc.py): educational and honest, "not advice" in every caption, no income promise, no signals for sale, no profit screenshots,
no get-rich tone. The CTA link is read from PROMO_TELEGRAM_LINK in .env.master (value never printed); if empty the CTA is omitted and OWNER_TODO says so.
Manim 2D / 3D scenes are NOT used in this version (the visuals are typographic scene cards with a slow zoom): documented, not hidden."""
import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import qc  # noqa: E402

OUT = os.environ.get("REELS_OUT", r"D:\SINDHU_HUB\13_Videos\Reels\ready")
LOGO = os.path.join(ROOT, "assets", "branding", "png", "icon_192.png")
GAP = 0.35
VOICE = "en-IN-NeerjaNeural"
W, H, FPS = 1080, 1920, 30
HASHTAGS = "#papertrading #learning #research #investingbasics #education"
DISCLAIMER = "Paper-trading research, not advice. Results do not predict future results."


def load_topics():
    return json.load(open(os.path.join(HERE, "topics.json"), encoding="utf-8"))


def promo_link():
    """PROMO_TELEGRAM_LINK from .env.master (git-ignored). Returns '' when missing/empty. The value is never printed."""
    for p in (os.environ.get("ENV_MASTER"), r"D:\sindhu\.env.master", os.path.join(ROOT, ".env.master")):
        if p and os.path.isfile(p):
            for line in open(p, encoding="utf-8", errors="ignore"):
                if line.startswith("PROMO_TELEGRAM_LINK="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def caption_text(t, link):
    parts = [t["title"], "", t["caption"], ""]
    if link:
        parts += [f"Learn more: {link}", ""]
    parts += [DISCLAIMER, HASHTAGS]
    return "\n".join(parts)


def _font(size):
    from PIL import ImageFont
    for f in (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def scene_card(text, idx, total, path, accent=(120, 200, 190)):
    """One 1080x1920 PNG: dark background, big caption text inside the safe margins, small logo watermark, step dots. Returns the text box (for the safe-margin check)."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), (14, 20, 26))
    d = ImageDraw.Draw(img)
    for y in range(H):                                               # soft vertical gradient
        c = int(14 + 22 * y / H)
        d.line([(0, y), (W, y)], fill=(c, c + 6, c + 12))
    size = 78
    maxw = W - 2 * qc.SAFE_SIDE - 40
    while True:
        f = _font(size)
        lines = wrap(d, text, f, maxw)
        lh = int(size * 1.28)
        if len(lines) * lh <= H - qc.SAFE_TOP - qc.SAFE_BOTTOM - 200 or size <= 44:
            break
        size -= 4
    block = len(lines) * lh
    y0 = qc.SAFE_TOP + 120 + max(0, (H - qc.SAFE_TOP - qc.SAFE_BOTTOM - 240 - block) // 2)
    x0, x1 = qc.SAFE_SIDE + 20, qc.SAFE_SIDE + 20
    wmax = 0
    for i, ln in enumerate(lines):
        wmax = max(wmax, d.textlength(ln, font=f))
        d.text((x0, y0 + i * lh), ln, font=f, fill=(238, 242, 245))
    d.rectangle([x0, y0 - 28, x0 + 120, y0 - 20], fill=accent)
    dots_y = H - qc.SAFE_BOTTOM - 60
    for i in range(total):
        cx = W // 2 - (total - 1) * 22 + i * 44
        d.ellipse([cx - 8, dots_y - 8, cx + 8, dots_y + 8], fill=accent if i == idx else (60, 72, 82))
    if os.path.isfile(LOGO):
        lg = Image.open(LOGO).convert("RGBA").resize((96, 96))
        lg.putalpha(lg.getchannel("A").point(lambda a: int(a * 0.7)))
        img.paste(lg, (W - qc.SAFE_SIDE - 96, qc.SAFE_TOP - 150 + 40), lg)
    foot = _font(30)
    d.text((qc.SAFE_SIDE + 20, H - qc.SAFE_BOTTOM + 30), "paper trading research, not advice", font=foot, fill=(150, 165, 175))
    img.save(path)
    return (x0, y0, x0 + int(wmax), y0 + block)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(cmd[0] + " failed: " + r.stderr[-400:])
    return r


def dur(path):
    return float(qc.probe(path)["format"]["duration"])


async def _tts(text, out):
    import edge_tts
    await edge_tts.Communicate(text, VOICE, rate="+0%").save(out)


def make_voice(sentences, work, silent):
    files = []
    for i, s in enumerate(sentences):
        p = os.path.join(work, f"v{i:02d}.mp3")
        if silent:
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(max(2.0, len(s.split()) / 2.6)), "-q:a", "9", p])
        else:
            asyncio.run(_tts(s, p))
        files.append(p)
    return files


def build(topic_id, silent=False, out_dir=None):
    topics = load_topics()
    t = next((x for x in topics if x["id"] == topic_id), None)
    if not t:
        raise SystemExit("unknown topic: " + topic_id)
    sents = t["script"]
    link = promo_link()
    cap = caption_text(t, link)
    fails = qc.text_checks(cap + "\n" + " ".join(sents), link or None)
    if fails:
        raise SystemExit("script/caption QC failed before rendering: " + "; ".join(fails))
    out_dir = out_dir or OUT
    os.makedirs(out_dir, exist_ok=True)
    work = tempfile.mkdtemp(prefix="reel_")
    try:
        voice = make_voice(sents, work, silent)
        durs = [dur(v) + GAP for v in voice]
        segs, boxes = [], []
        for i, s in enumerate(sents):
            png = os.path.join(work, f"s{i:02d}.png")
            boxes.append(scene_card(s, i, len(sents), png))
            seg = os.path.join(work, f"s{i:02d}.mp4")
            n = int(durs[i] * FPS)
            vf = (f"scale=1188:2112,zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
                  f"fade=t=in:st=0:d=0.25,fade=t=out:st={max(0.0, durs[i] - 0.25):.2f}:d=0.25,format=yuv420p")
            run(["ffmpeg", "-y", "-loop", "1", "-i", png, "-vf", vf, "-t", f"{durs[i]:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", seg])
            segs.append(seg)
        bad = [i for i, b in enumerate(boxes) if not qc.inside_safe_margins(b)]
        lst = os.path.join(work, "list.txt")
        open(lst, "w").write("".join(f"file '{p.replace(chr(92), '/')}'\n" for p in segs))
        vid = os.path.join(work, "video.mp4")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
        alst = os.path.join(work, "alist.txt")
        pads = []
        for i, v in enumerate(voice):                                  # voice + 0.45 s gap after each sentence, so audio and scene lengths match
            pad = os.path.join(work, f"p{i:02d}.mp3")
            run(["ffmpeg", "-y", "-i", v, "-af", "apad=pad_dur=" + str(GAP) + "", "-t", f"{durs[i]:.3f}", "-ar", "44100", "-ac", "1", pad])
            pads.append(pad)
        open(alst, "w").write("".join(f"file '{p.replace(chr(92), '/')}'\n" for p in pads))
        aud = os.path.join(work, "audio.wav")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", alst, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", aud])
        final = os.path.join(out_dir, topic_id + ".mp4")
        run(["ffmpeg", "-y", "-i", vid, "-i", aud, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", final])
        capf = os.path.join(out_dir, topic_id + "_caption.txt")
        open(capf, "w", encoding="utf-8").write(cap + "\n")
        mf, info = qc.media_checks(final)
        if bad:
            mf.append(f"text outside safe margins in scenes {bad}")
        return {"video": final, "caption": capf, "info": info, "fails": mf, "cta": bool(link)}
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", required=True)
    ap.add_argument("--silent", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    r = build(a.topic, a.silent, a.out)
    print(json.dumps(r, default=str))
    sys.exit(1 if r["fails"] else 0)
