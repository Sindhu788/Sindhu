"""YouTube idea extractor for SINDHU research (public captions only, never guesses a transcript).

    python tools/yt_research.py <youtube url or id> [--transcript-file FILE] [--out-dir docs/research/video_ideas] [--append-candidates]

Steps: (1) get PUBLIC captions with yt-dlp (or youtube_transcript_api if installed), or read a transcript file you give (--transcript-file: json3 / vtt / srt / plain text);
(2) split into sentences; (3) pick claims and strategy ideas with plain keyword rules (no AI guesswork, no network beyond the caption download);
(4) say for each idea whether it is testable and whether SINDHU already tested it; (5) write docs/research/video_ideas/<id>.md with the coverage stated honestly.
A claim from a video is NEVER a result. Nothing is traded, nothing is uploaded, no secret is read. If no captions exist the tool says so and stops (exit code 3)."""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID_RE = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/)?([A-Za-z0-9_-]{11})(?:[&?/].*)?$")

# idea keyword -> (label, SINDHU status, evidence pointer)
IDEAS = [
    (r"\b(donchian|breakout|channel breakout|\d+[- ]?day (?:high|low))\b", "Donchian / breakout trend", "TESTED, no pass (NX-1 P1/P2/P5/P6, P9 B)", "docs/research/NX_RESULTS.md"),
    (r"\b(moving average|sma|ema|golden cross|death cross|200[- ]?day)\b", "Moving-average trend filter", "TESTED, no pass (NX-1 P2, P9 A2)", "docs/research/NX_RESULTS.md"),
    (r"\b(momentum|rate of change|roc|time[- ]series momentum|tsmom)\b", "Momentum", "TESTED, no pass (NX-1 P4, P9 A1)", "docs/research/NX_RESULTS.md"),
    (r"\b(volatility target|vol target|risk parity|atr)\b", "Volatility targeting / ATR sizing", "TESTED, no pass (NX-1 P3, P9 A3)", "docs/research/NX_RESULTS.md"),
    (r"\b(funding rate|open interest|long[- /]short ratio)\b", "Funding / positioning regime", "PARTLY TESTED (NX-1 P5, P9 D1); long/short ratio BLOCKED (no history)", "docs/research/PREREG_P9_2026-11-24.md"),
    (r"\b(m2|liquidity|balance sheet|fed)\b", "Macro liquidity filter", "TESTED in P9 (C1/C2)", "docs/research/PREREG_P9_2026-11-24.md"),
    (r"\b(support|resistance|supply and demand|supply zone|demand zone|order block|fair value gap|fvg|liquidity sweep|break of structure|bos|choch|elliott|harmonic|gann|fibonacci|fib)\b",
     "Chart-zone / pattern concept", "EXCLUDED: already failed or infeasible (no mechanical, testable definition passed)", "docs/research/PREREG_P9_2026-11-24.md section 2"),
    (r"\b(rsi|macd|stochastic|bollinger|ichimoku|supertrend|adx)\b", "Classic indicator rule", "TESTED earlier in the backtest library (see strategy verdicts); no strategy passes the 10 checks", "docs/EDGE_RESEARCH_REPORT.md"),
    (r"\b(scalp|scalping|order flow|tick data|footprint|delta)\b", "Scalping / order flow", "EXCLUDED: needs tick data we do not have", "docs/research/PREREG_P9_2026-11-24.md section 2"),
    (r"\b(hold longer|trailing stop|let (?:your )?winners run|take profit early|cut losses)\b", "Exit style (hold longer vs early profit)", "TESTED in P9 (B_15/B_25/B_35)", "docs/research/PREREG_P9_2026-11-24.md"),
    (r"\b(stop loss|take profit|risk[- ]reward|risk to reward|position siz)\b", "Risk management / sizing", "PARTLY TESTED (limits, sizing tools); not an edge by itself", "docs/GLOSSARY.md"),
    (r"\b(dca|dollar cost|buy and hold|hodl)\b", "Buy-and-hold / DCA", "BENCHMARK in every study", "docs/research/NX_RESULTS.md"),
    (r"\b(pairs trading|arbitrage|market making|mean reversion|mean-reverting)\b", "Mean reversion / arbitrage", "NOT TESTED as a family (candidate)", "docs/research/NEXT_IDEAS.md"),
    (r"\b(sentiment|fear and greed|twitter|news|on[- ]chain|whale)\b", "Sentiment / on-chain", "NOT TESTED (needs a historical source)", "docs/research/NEXT_IDEAS.md"),
]
CLAIM_RE = re.compile(r"(\d+(?:\.\d+)?\s?%|\b\d+\s?x\b|win rate|profitab|guarantee|never lose|always|100 ?%|backtest|\bprofit\b|per month|per year|millionaire|passive income)", re.I)
RULE_RE = re.compile(r"\b(buy|sell|enter|exit|long|short|when|if|cross(?:es)?|above|below|close[sd]?|breaks?)\b", re.I)
NUM_RE = re.compile(r"\b\d+(?:\.\d+)?\b")


def video_id(s):
    s = s.strip()
    m = ID_RE.search(s)
    if not m:
        raise ValueError("not a YouTube url or 11-character id")
    return m.group(1)


# ------------------------------------------------------------------ transcript parsing
def parse_json3(text):
    d = json.loads(text)
    segs = []
    for ev in d.get("events", []):
        if "segs" not in ev:
            continue
        t = "".join(s.get("utf8", "") for s in ev["segs"]).replace("\n", " ").strip()
        if t:
            segs.append((ev.get("tStartMs", 0) / 1000.0, (ev.get("tStartMs", 0) + ev.get("dDurationMs", 0)) / 1000.0, t))
    return segs


def _ts(s):
    s = s.replace(",", ".").strip()
    parts = [float(x) for x in s.split(":")]
    while len(parts) < 3:
        parts.insert(0, 0.0)
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def parse_vtt_srt(text):
    segs = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        lines = [l for l in block.split("\n") if l.strip()]
        for i, l in enumerate(lines):
            m = re.match(r"(\d+:)?(\d+:\d+[.,]\d+)\s*-->\s*(\d+:)?(\d+:\d+[.,]\d+)", l.strip())
            if m:
                a = ((m.group(1) or "") + m.group(2))
                b = ((m.group(3) or "") + m.group(4))
                t = re.sub(r"<[^>]+>", "", " ".join(lines[i + 1:])).strip()
                if t:
                    segs.append((_ts(a), _ts(b), t))
                break
    return segs


def parse_any(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    if path.lower().endswith(".json3") or text.lstrip().startswith("{"):
        return parse_json3(text)
    if "-->" in text:
        return parse_vtt_srt(text)
    return [(0.0, 0.0, l.strip()) for l in text.splitlines() if l.strip()]


def dedupe(segs):
    """Auto-captions repeat lines while they roll; drop exact consecutive repeats and lines contained in the previous one."""
    out = []
    for a, b, t in segs:
        if out and (t == out[-1][2] or t in out[-1][2]):
            continue
        out.append((a, b, t))
    return out


def fetch_captions(vid, run=subprocess.run, tmp=None):
    """Public captions via yt-dlp. Returns (segments, info dict) or (None, {'reason': ...}). Never transcribes audio."""
    tmp = tmp or tempfile.mkdtemp(prefix="ytcap_")
    cmd = ["yt-dlp", "--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "en.*,hi.*", "--sub-format", "json3",
           "--dump-single-json", "--no-warnings", "-o", os.path.join(tmp, "%(id)s.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"]
    try:
        r = run(cmd, capture_output=True, text=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, {"reason": f"yt-dlp could not run: {type(e).__name__}"}
    info = {}
    try:
        info = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
    except ValueError:
        info = {}
    files = sorted(glob.glob(os.path.join(tmp, f"{vid}*.json3")))
    if not files:
        why = (r.stderr or "").strip().splitlines()[-1][:160] if (r.stderr or "").strip() else "no public captions found"
        return None, {"reason": why or "no public captions found"}
    segs = dedupe(parse_json3(open(files[0], encoding="utf-8").read()))
    return segs, {"title": info.get("title"), "duration": info.get("duration"), "channel": info.get("channel"), "caption_file_lang": os.path.basename(files[0])}


# ------------------------------------------------------------------ analysis
def sentences(segs):
    text = " ".join(t for _, _, t in segs)
    text = re.sub(r"\[[^\]]*\]", " ", text)
    parts = re.split(r"(?<=[.!?])\s+|\s{2,}", text)
    return [p.strip() for p in parts if len(p.strip()) > 20]


def analyse(segs, duration=None, max_chars=400_000):
    full = " ".join(t for _, _, t in segs)
    used = full[:max_chars]
    sents = sentences([(0, 0, used)])
    claims, ideas = [], {}
    for s in sents:
        if CLAIM_RE.search(s):
            claims.append(s)
        low = s.lower()
        for pat, label, status, ev in IDEAS:
            if re.search(pat, low):
                d = ideas.setdefault(label, {"label": label, "status": status, "evidence": ev, "quotes": [], "testable": False})
                if len(d["quotes"]) < 3:
                    d["quotes"].append(s[:240])
                if RULE_RE.search(s) and NUM_RE.search(s):
                    d["testable"] = True
    last = max((b for _, b, _ in segs), default=0.0)
    cov = {"chars_total": len(full), "chars_read": len(used), "analysis_share": (len(used) / len(full)) if full else 0.0,
           "caption_span_s": last, "video_duration_s": duration,
           "transcript_share_of_video": (min(last / duration, 1.0) if duration else None)}
    return {"claims": claims[:40], "ideas": list(ideas.values()), "coverage": cov, "sentences": len(sents)}


def render(vid, meta, a):
    c = a["coverage"]
    share = "unknown (video length not available)" if c["transcript_share_of_video"] is None else f"{c['transcript_share_of_video'] * 100:.0f} % of the video's length has captions"
    L = [f"# Video notes: {meta.get('title') or vid}", "",
         f"- Video id: `{vid}`" + (f", channel: {meta['channel']}" if meta.get("channel") else ""),
         f"- Source of text: {meta.get('source', 'public captions')}",
         f"- **Coverage:** analysed {c['analysis_share'] * 100:.0f} % of the {c['chars_total']} caption characters; {share}. Partial coverage means missing ideas, not 'no ideas'.",
         "- **Rule:** everything below is a CLAIM or an IDEA from the video. It is not a result. Only a pre-registered SINDHU test can turn an idea into evidence.", "",
         "## Claims heard (unverified, do not treat as results)"]
    L += [f"- {s}" for s in a["claims"]] or ["- none found by the keyword rules"]
    L += ["", "## Strategy ideas", "", "| idea | testable as stated? | already in SINDHU? | evidence |", "|---|---|---|---|"]
    for d in a["ideas"]:
        L.append(f"| {d['label']} | {'yes: has a rule and numbers' if d['testable'] else 'no: no exact rule/numbers given'} | {d['status']} | `{d['evidence']}` |")
    if not a["ideas"]:
        L.append("| (none matched) | | | |")
    L += ["", "## Quotes behind each idea (max 3 each)"]
    for d in a["ideas"]:
        L += [f"- **{d['label']}**"] + [f"  - \"{q}\"" for q in d["quotes"]]
    new = [d for d in a["ideas"] if d["status"].startswith("NOT TESTED") and d["testable"]]
    L += ["", "## New candidates for NEXT_IDEAS (not for any frozen pre-registration)"]
    L += [f"- {d['label']}: write a pre-registration first, count the trials, then run." for d in new] or ["- none"]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--transcript-file")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "docs", "research", "video_ideas"))
    ap.add_argument("--append-candidates", action="store_true")
    a = ap.parse_args(argv)
    vid = video_id(a.video)
    meta = {}
    if a.transcript_file:
        segs, meta = dedupe(parse_any(a.transcript_file)), {"source": f"transcript file {os.path.basename(a.transcript_file)} (given by the owner)"}
    else:
        segs, meta = fetch_captions(vid)
        if segs is None:
            print(f"NO TRANSCRIPT for {vid}: {meta['reason']}. Not guessing. Give a file with --transcript-file.")
            return 3
        meta["source"] = "public captions via yt-dlp"
    res = analyse(segs, meta.get("duration"))
    os.makedirs(a.out_dir, exist_ok=True)
    path = os.path.join(a.out_dir, f"{vid}.md")
    open(path, "w", encoding="utf-8").write(render(vid, meta, res))
    if a.append_candidates:
        cand = os.path.join(a.out_dir, "CANDIDATES.md")
        new = [d["label"] for d in res["ideas"] if d["status"].startswith("NOT TESTED") and d["testable"]]
        if new:
            with open(cand, "a", encoding="utf-8") as f:
                for n in new:
                    f.write(f"- {n} (from {vid}, coverage {res['coverage']['analysis_share'] * 100:.0f} %): candidate only, needs a pre-registration\n")
    print(f"{path}  claims={len(res['claims'])} ideas={len(res['ideas'])} analysis_share={res['coverage']['analysis_share']:.0%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
