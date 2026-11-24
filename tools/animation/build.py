"""Build the two SINDHU animations (owner + friends) from ONE scene file. 1920x1080, 30 fps, Hinglish voice (edge-tts), -16 LUFS.

    python tools/animation/build.py --out D:\\SINDHU_HUB\\13_Videos\\Animations [--work DIR] [--silent] [--only owner|friends]

Steps: resolve both versions -> voice every scene in both versions -> scene length = longer of the two voice tracks (so both stay in sync) ->
render frames in headless Chromium (SVG page, hand-wobbled flat shapes) piped into ffmpeg -> concat + loudnorm -> mux -> SRT + QC evidence.
Nothing here reads secrets or the network except the public TTS text of the (neutral or public) scene script."""
import argparse
import asyncio
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.animation import content as C  # noqa: E402
from scripts.brand import logo_defs as L  # noqa: E402

VOICE = "en-IN-NeerjaNeural"
FPS, W, H = 30, 1920, 1080
LEAD, TAIL = 0.5, 1.2
FONT = ROOT / "sindhu_web" / "static" / "vendor" / "fonts" / "inter-latin-wght-normal.woff2"
LOUD = "loudnorm=I=-16:TP=-1.5:LRA=11"


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise RuntimeError(f"{cmd[0]} failed: {r.stderr[-500:]}")
    return r


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).stdout.strip())


def voice(text, out, silent):
    out = Path(out)
    if out.exists():
        return
    if silent:
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(max(4.0, len(text.split()) / 2.4)), "-q:a", "9", str(out)])
        return
    try:
        import edge_tts
    except ImportError:          # the stable venv has no edge-tts; the system Python does (override with SINDHU_TTS_PYTHON)
        import os
        py = os.environ.get("SINDHU_TTS_PYTHON", r"C:\Users\sindh\AppData\Local\Programs\Python\Python313\python.exe")
        run([py, "-I", "-c", "import asyncio,sys,edge_tts; asyncio.run(edge_tts.Communicate(sys.argv[1], sys.argv[2]).save(sys.argv[3]))", text, VOICE, str(out)])
        return
    asyncio.run(edge_tts.Communicate(text, VOICE).save(str(out)))


def logo_markup():
    inner = L.mark("D_dolphin", L.GOLD, uid="an", detail=False)
    return f'<rect width="1024" height="1024" rx="224" fill="{L.NAVY}"/><g transform="translate(512 512) scale(1.1) translate(-542 -631)">{inner}</g>'


def page_file(work):
    html = (ROOT / "tools" / "animation" / "scene.html").read_text(encoding="utf-8")
    html = html.replace("__FONT__", FONT.as_uri()).replace("__LOGO__", logo_markup().replace('"', '\\"'))
    p = Path(work) / "scene.html"
    p.write_text(html, encoding="utf-8")
    return p


def sentence_at(scene, t, vo_len):
    """Index of the sentence being spoken at time t (proportional to characters: approximate, no word timings)."""
    s = scene["sentences"]
    total = sum(len(x) for x in s)
    pos, acc = max(0.0, t - LEAD), 0.0
    for i, x in enumerate(s):
        acc += vo_len * len(x) / total
        if pos < acc:
            return i
    return len(s) - 1


def build_version(version, scenes, durs, vo_lens, work, out_dir, footer, silent):
    from playwright.sync_api import sync_playwright
    segs, cues, t0 = [], [], 0.0
    total = len(scenes)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(page_file(work).as_uri())
        pg.evaluate("document.fonts.ready")
        for i, sc in enumerate(scenes):
            d = durs[i]
            anim_end = pg.evaluate("([s, d]) => plan(s, d)", [sc, d])
            seg = Path(work) / f"{version}_{i:02d}.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-vf", "format=yuv420p", "-c:v", "libx264",
                                   "-preset", "veryfast", "-crf", "20", "-r", str(FPS), str(seg)], stdin=subprocess.PIPE, stderr=open(Path(work) / f"{version}_{i:02d}.log", "wb"))
            nf, cache = round(d * FPS), {}
            for k in range(nf):
                t = k / FPS
                si = sentence_at(sc, t, vo_lens[i])
                key = (round(t, 4), si) if t < anim_end else ("end", si)
                if key not in cache:
                    pg.evaluate("([s, i, n, t, d, c, f]) => draw(s, i, n, t, d, c, f)", [sc, i, total, t, d, sc["sentences"][si], footer])
                    cache[key] = pg.screenshot(type="jpeg", quality=92)
                ff.stdin.write(cache[key])
            ff.stdin.close()
            ff.wait()
            segs.append(seg)
            # SRT cues: one per sentence, proportional inside the voice window
            ch = sum(len(x) for x in sc["sentences"])
            a = t0 + LEAD
            for x in sc["sentences"]:
                l = vo_lens[i] * len(x) / ch
                cues.append((a, a + l, x))
                a += l
            t0 += d
            print(version, "scene", i + 1, "/", total, "frames", nf, "fresh", len(cache), flush=True)
        b.close()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    vlist = Path(work) / f"{version}_v.txt"
    vlist.write_text("".join(f"file '{s.as_posix()}'\n" for s in segs), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(vlist), "-c", "copy", str(Path(work) / f"{version}_v.mp4")])
    alist = Path(work) / f"{version}_a.txt"
    alist.write_text("".join(f"file '{(Path(work) / f'{version}_pad{i:02d}.wav').as_posix()}'\n" for i in range(total)), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(alist), "-af", LOUD, "-ar", "44100", "-ac", "1", str(Path(work) / f"{version}_a.wav")])
    mp4 = out_dir / f"SINDHU_animation_{version}.mp4"
    run(["ffmpeg", "-y", "-i", str(Path(work) / f"{version}_v.mp4"), "-i", str(Path(work) / f"{version}_a.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
         "-shortest", "-movflags", "+faststart", str(mp4)])

    def ts(x):
        return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x % 1 * 1000):03d}"
    (out_dir / f"SINDHU_animation_{version}.srt").write_text("".join(f"{n}\n{ts(a)} --> {ts(b_)}\n{c}\n\n" for n, (a, b_, c) in enumerate(cues, 1)), encoding="utf-8")
    (out_dir / f"SINDHU_animation_{version}_script.txt").write_text("\n\n".join(f"[{i + 1}] {s['title']}\n{s['text']}" for i, s in enumerate(scenes)), encoding="utf-8")
    return mp4


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default=str(ROOT.parent.parent / "sindhu_tmp_anim"))
    ap.add_argument("--silent", action="store_true")
    ap.add_argument("--only", choices=["owner", "friends"])
    ap.add_argument("--limit", type=int, default=0, help="only the first N scenes (smoke test)")
    a = ap.parse_args(argv)
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    versions = {v: C.load(v) for v in ("owner", "friends")}
    if a.limit:
        versions = {v: s[:a.limit] for v, s in versions.items()}
    import yaml
    foot = {v: yaml.safe_load((C.A / f"names_{v}.yaml").read_text(encoding="utf-8"))["footer"] for v in versions}
    n = len(versions["owner"])
    vo = {v: [] for v in versions}
    for v, scenes in versions.items():
        for i, s in enumerate(scenes):
            f = work / f"{v}_{i:02d}_{hashlib.sha1(s['text'].encode()).hexdigest()[:8]}.mp3"
            voice(s["text"], f, a.silent)
            vo[v].append((f, dur(f)))
    durs = [max(vo["owner"][i][1], vo["friends"][i][1]) + LEAD + TAIL for i in range(n)]
    for v in versions:
        for i, (f, l) in enumerate(vo[v]):
            run(["ffmpeg", "-y", "-i", str(f), "-af", f"adelay={int(LEAD * 1000)}:all=1,apad=pad_dur={durs[i]:.3f}", "-t", f"{durs[i]:.3f}", "-ar", "44100", "-ac", "1", str(work / f"{v}_pad{i:02d}.wav")])
    out = Path(a.out)
    res = {}
    for v in ([a.only] if a.only else list(versions)):
        res[v] = str(build_version(v, versions[v], durs, [l for _, l in vo[v]], work, out / v, foot[v], a.silent))
    print(json.dumps({"scenes": n, "scene_durations_s": [round(x, 2) for x in durs], "total_s": round(sum(durs), 1), "outputs": res}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
