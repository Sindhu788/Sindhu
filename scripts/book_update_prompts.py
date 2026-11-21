"""Rebuild the book chapter "Prompts ka safar - har prompt ki kahani" (docs/book/16_prompts_ka_safar.md) + data + charts.

Sources (read-only):
  * Claude Code transcripts  C:\\Users\\<user>\\.claude\\projects\\D--sindhu\\*.jsonl  (main sessions only, not subagents).
    Only the OWNER's own messages (type=user, not meta / tool results / reminders / compaction summaries) and the assistant's
    final text of each prompt are used. Nothing else from the transcripts is copied.
  * git log --all (dates, subjects, shortstat) of the repo this script lives in.
  * docs/book/data/prompts_meta.json  (hand-written per-prompt notes: what was built, decisions, problems, outcome, report file).
Privacy: every text that goes into the chapter passes scrub(): e-mail addresses, long hex / base64 runs, key=value secrets, bearer
tokens, URLs with query strings and 6+ digit codes are removed. Times are UTC in the data, shown as PKT (UTC+5) in the chapter.
Exact vs estimated: prompt start / finish / active time and commit counts are exact (timestamps); "total project time" and the
pre-transcript era (Jul-Oct 2026, before Claude Code transcripts exist on this PC) are estimates and are labelled so.
Usage: python scripts/book_update_prompts.py [--transcripts DIR]"""
import glob
import json
import os
import re
import subprocess
import sys
from collections import Counter, OrderedDict
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "docs", "book")
DATA = os.path.join(BOOK, "data")
ASSETS = os.path.join(BOOK, "assets")
DEFAULT_TR = os.path.join(os.path.expanduser("~"), ".claude", "projects", "D--sindhu")
PKT = timezone(timedelta(hours=5))
IDLE_GAP_MIN = 30          # gaps longer than this between events do not count as active time
MAJOR_MIN_CHARS = 1500     # an owner message this long (or with a prompt header) is a "prompt"
HEADER_RE = re.compile(r"^(ROLE|CONTEXT|GRAND|DAY \d|FINAL MASTER|SINDHU|PROMPT \d|MASTER|You are working on SINDHU|@\"[^\"]+\.md\")", re.I)
SKIP_RE = re.compile(r"^\s*(<task-notification>|<system-reminder>|<local-command|<command-name>|<command-message>|This session is being continued)", re.I)


# ------------------------------------------------------------------ privacy
SCRUB = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"(?i)\b(bearer|token|secret|password|passwd|api[_-]?key|pin|code)\s*[:=]\s*\S+"), r"\1=[hidden]"),
    (re.compile(r"\b[0-9a-fA-F]{32,}\b"), "[hex]"),
    (re.compile(r"\b[A-Za-z0-9+/_-]{40,}={0,2}"), "[long-string]"),
    (re.compile(r"https?://\S+\?\S+"), "[url-with-query]"),
    (re.compile(r"\b\d{6,}\b"), "[number]"),
    (re.compile(r"sk-[A-Za-z0-9]{10,}"), "[key]"),
]


def scrub(text):
    t = str(text or "")
    for rx, rep in SCRUB:
        t = rx.sub(rep, t)
    return t


# ------------------------------------------------------------------ transcripts
def _text(msg):
    c = (msg or {}).get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
    return ""


def _ts(s):
    return datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def read_sessions(tr_dir):
    events = []
    for f in sorted(glob.glob(os.path.join(tr_dir, "*.jsonl"))):
        sid = os.path.basename(f)[:8]
        with open(f, encoding="utf-8", errors="replace") as fh:
            for ln in fh:
                try:
                    d = json.loads(ln)
                except Exception:
                    continue
                if d.get("isSidechain") or not d.get("timestamp"):
                    continue
                t = d.get("type")
                if t not in ("user", "assistant"):
                    continue
                txt = _text(d.get("message"))
                tool_result = isinstance((d.get("message") or {}).get("content"), list) and any(
                    isinstance(x, dict) and x.get("type") == "tool_result" for x in d["message"]["content"])
                events.append({"t": _ts(d["timestamp"]), "type": t, "text": txt, "meta": bool(d.get("isMeta")), "tool": tool_result, "session": sid})
    events.sort(key=lambda e: e["t"])
    return events


def is_owner_message(e):
    return e["type"] == "user" and not e["meta"] and not e["tool"] and e["text"].strip() and not SKIP_RE.match(e["text"])


def _clean(txt):
    t = re.sub(r"</?pasted_content[^>]*>", "", txt).strip()
    return t.replace("�", "-")


def title_of(txt):
    for ln in _clean(txt).splitlines():
        ln = ln.strip(" #=*-\t")
        if len(ln) >= 6:
            return scrub(ln[:110])
    return "(untitled)"


def goal_of(txt):
    t = _clean(txt)
    m = re.search(r"(?im)^\s*(GOAL|TASK|MISSION)\s*[:\n-]+(.{20,600}?)(\n\s*\n|\n[A-Z=]{4,})", t, re.S)
    body = m.group(2) if m else " ".join(t.splitlines()[1:8])
    body = re.sub(r"\s+", " ", body).strip()
    sents = re.split(r"(?<=[.!?])\s+", body)
    return scrub(" ".join(sents[:3])[:420])


HING = set("hai hain karo kar karna mein mai nahi nhi kya ka ki ke ko se aur yeh ye abhi tum muje mujhe jo bi bhi wala wali hoa hua kaam baato batao "
           "jaldi sab sai par lekn lekin agar to".split())
ENG = set("the and to of a in is for on with that this be are it as you your all must not or any from by".split())


def language_of(txt):
    w = re.findall(r"[a-zA-Z']+", txt.lower())
    h, e = sum(1 for x in w if x in HING), sum(1 for x in w if x in ENG)
    if h + e == 0:
        return "bahut chhota"
    return "Hinglish" if h > e else "English"


def prompt_size(txt):
    """B3: size of a prompt. For an attached plan file (@"...MASTER_PLAN*.md") the size comes from the repo copy docs/<file> (marked)."""
    t = _clean(txt)
    src = "message"
    m = re.match(r'@"[^"]*\\([^"\\]+\.md)"', t)
    if m and os.path.exists(os.path.join(ROOT, "docs", m.group(1))):
        t = open(os.path.join(ROOT, "docs", m.group(1)), encoding="utf-8", errors="replace").read()
        src = "attached file (repo copy docs/" + m.group(1) + ")"
    words = len(re.findall(r"\S+", t))
    return {"p_chars": len(t), "p_words": words, "p_lines": t.count("\n") + 1, "p_tokens_est": round(len(t) / 4),
            "p_language": language_of(t), "p_size_source": src, "excerpt": scrub(re.sub(r"\s+", " ", t)[:140])}


def segments(events):
    owner = [e for e in events if is_owner_message(e)]
    majors, seen = [], set()
    for e in owner:
        txt = _clean(e["text"])
        if len(txt) >= MAJOR_MIN_CHARS or HEADER_RE.match(txt):
            key = txt[:400]
            if key in seen:                     # the same prompt pasted twice: count once
                continue
            seen.add(key)
            majors.append(e)
    out = []
    for i, m in enumerate(majors):
        end_t = majors[i + 1]["t"] if i + 1 < len(majors) else events[-1]["t"] + timedelta(seconds=1)
        seg = [e for e in events if m["t"] <= e["t"] < end_t]
        last_asst = [e for e in seg if e["type"] == "assistant" and e["text"].strip()]
        finish = last_asst[-1]["t"] if last_asst else m["t"]
        active = 0.0
        prev = None
        for e in seg:
            if prev is not None:
                gap = (e["t"] - prev).total_seconds()
                if gap <= IDLE_GAP_MIN * 60:
                    active += gap
            prev = e["t"]
        chats = [e for e in seg if is_owner_message(e) and e is not m and len(_clean(e["text"])) < MAJOR_MIN_CHARS]
        size = prompt_size(m["text"])
        out.append({**size, "n": i + 1, "start": m["t"].isoformat(), "finish": finish.isoformat(), "active_h": round(active / 3600, 2),
                    "wall_h": round((finish - m["t"]).total_seconds() / 3600, 2), "title": title_of(m["text"]), "goal": goal_of(m["text"]),
                    "chars": len(_clean(m["text"])), "owner_followups": len(chats), "session": m["session"],
                    "final_words": scrub(re.sub(r"\s+", " ", last_asst[-1]["text"])[:600]) if last_asst else ""})
    small = [e for e in owner if len(_clean(e["text"])) < MAJOR_MIN_CHARS and not HEADER_RE.match(_clean(e["text"]))]
    return out, small


# ------------------------------------------------------------------ git
def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def commits():
    out = []
    for ln in git("log", "--all", "--format=%H|%aI|%s").splitlines():
        try:
            h, d, s = ln.split("|", 2)
        except ValueError:
            continue
        out.append({"h": h[:7], "t": datetime.fromisoformat(d), "s": scrub(s)[:120]})
    out.sort(key=lambda c: c["t"])
    return out


def line_totals():
    ins = dele = 0
    for ln in git("log", "--all", "--shortstat", "--format=").splitlines():
        m1 = re.search(r"(\d+) insertion", ln)
        m2 = re.search(r"(\d+) deletion", ln)
        ins += int(m1.group(1)) if m1 else 0
        dele += int(m2.group(1)) if m2 else 0
    return ins, dele


def tests_over_time():
    """'NNNN passed' found in docs (STATE / REPORT / CHANGELOG lines) with the date of the commit that first added that line: estimate."""
    pts = {}
    for ln in git("log", "--all", "-G", r"[0-9]{3,5} passed", "--format=@@%aI", "-p", "--", "docs", "CHANGELOG.md").splitlines():
        if ln.startswith("@@") and not ln.startswith("@@ "):
            cur = ln[2:12]
            continue
        if ln.startswith("+") and "passed" in ln:
            for m in re.finditer(r"(\d{3,5}) passed", ln):
                n = int(m.group(1))
                if 100 <= n <= 20000:
                    pts[cur] = max(pts.get(cur, 0), n)
    out, best = OrderedDict(), 0
    for d, n in sorted(pts.items()):            # running maximum: suite size reported so far (subset runs report smaller numbers)
        best = max(best, n)
        out[d] = best
    return out


# ------------------------------------------------------------------ B2: languages per part (measured)
LANG = {".py": "Python", ".dart": "Dart", ".js": "JavaScript", ".mjs": "JavaScript", ".css": "CSS", ".html": "HTML", ".sql": "SQL",
        ".yml": "YAML", ".yaml": "YAML", ".kts": "Kotlin (Gradle)", ".kt": "Kotlin", ".ps1": "PowerShell", ".cmd": "Batch", ".sh": "Shell",
        ".toml": "TOML", ".xml": "XML (Android)", ".arb": "ARB (translations)"}
EXCLUDE = re.compile(r"(^|/)(vendor|build|\.dart_tool|node_modules|venv|\.venv|__pycache__|generated|archive)/|\.min\.(js|css)$|"
                     r"app_localizations[_a-z]*\.dart$|\.g\.dart$|lucide-sprite|(^|/)docs/|(^|/)strategies/library/")
PARTS = [  # (part, test(path)) first match wins
    ("Tests", lambda p: p.startswith("tests/") or "/test/" in p or p.startswith("mobile/test") or p.startswith("demo/test") or p.startswith("mobile/integration_test")),
    ("Telegram bot", lambda p: re.search(r"telegram", p.split("/")[-1]) is not None and p.endswith(".py")),
    ("CI/CD", lambda p: p.startswith(".github/") or p in ("render.yaml", "nixpacks.toml")),
    ("Database (SQL)", lambda p: p.startswith("sql/")),
    ("Web demo", lambda p: p.startswith("demo_web/")),
    ("Offline demo app", lambda p: p.startswith("demo/")),
    ("Mobile app", lambda p: p.startswith("mobile/")),
    ("Web dashboard", lambda p: p.startswith("sindhu_web/static/") or p.startswith("sindhu_web/templates/") or p.startswith("dashboard/")),
    ("Local PC tools + research", lambda p: p.split("/")[0] in ("scripts", "research", "tools", "ops", "data_platform") or p.endswith((".ps1", ".cmd"))),
    ("Server / cloud", lambda p: p.endswith(".py")),
]
WHY = {
    "Server / cloud": ("Python + FastAPI, pandas / numpy, psycopg2, ccxt", "Python mein data aur research ki sab se achi libraries; FastAPI tez aur saaf API deta hai."),
    "Telegram bot": ("Python (Telegram Bot HTTP API)", "server ke andar hi; alag library ki zaroorat nahi."),
    "Database (SQL)": ("PostgreSQL (Supabase) SQL migrations + rollback", "har nayi table ke saath RLS aur wapas jaane ka rasta."),
    "Web dashboard": ("JavaScript (bina framework), CSS, HTML", "build step nahi, tez load, strict CSP ke saath."),
    "Web demo": ("Python (FastAPI) + plain JavaScript / CSS / HTML", "asli server se bilkul alag; Flutter web ki jagah halka aur strict CSP ke qabil."),
    "Mobile app": ("Dart (Flutter), Kotlin / Gradle (Android)", "ek code se poori Android app; build GitHub Actions par."),
    "Offline demo app": ("Dart (Flutter)", "bina internet, sample data, alag app id."),
    "Local PC tools + research": ("Python (research, backtests), PowerShell / Batch (Windows scripts)", "laptop par lambe research kaam aur Windows ke helpers."),
    "CI/CD": ("YAML (GitHub Actions, Render)", "har push par tests; releases cloud mein sign hoti hain."),
    "Tests": ("Python (pytest), Dart (flutter_test), Playwright (Python)", "har feature ke saath test; ~3,700 server tests."),
}


def _part_of(path):
    for name, fn in PARTS:
        if fn(path):
            return name
    return None


def count_lines(text):
    return sum(1 for ln in text.splitlines() if ln.strip())


def languages_now():
    out = {}
    for path in git("ls-files").splitlines():
        ext = os.path.splitext(path)[1].lower()
        if ext not in LANG or EXCLUDE.search(path):
            continue
        part = _part_of(path)
        if not part:
            continue
        try:
            n = count_lines(open(os.path.join(ROOT, path), encoding="utf-8", errors="replace").read())
        except Exception:
            continue
        d = out.setdefault(part, {}).setdefault(LANG[ext], {"files": 0, "lines": 0})
        d["files"] += 1
        d["lines"] += n
    return out


def languages_growth():
    """Total code lines (same rules) at the last commit of each month on the deployed history (HEAD), sampled from git."""
    out = OrderedDict()
    first = git("log", "--reverse", "--format=%aI", "HEAD").splitlines()
    if not first:
        return out
    start = datetime.fromisoformat(first[0][:19])
    y, mth = start.year, start.month
    now = datetime.now()
    while (y, mth) <= (now.year, now.month):
        ny, nm = (y + 1, 1) if mth == 12 else (y, mth + 1)
        cut = f"{ny:04d}-{nm:02d}-01"
        rev = git("rev-list", "-1", f"--before={cut}", "HEAD").strip()
        if rev:
            tot = 0
            files = [ln.split("\t", 1)[1] for ln in git("ls-tree", "-r", rev).splitlines() if "\t" in ln]
            files = [f for f in files if os.path.splitext(f)[1].lower() in LANG and not EXCLUDE.search(f) and _part_of(f)]
            for i in range(0, len(files), 200):
                chunk = files[i:i + 200]
                r = subprocess.run(["git", "cat-file", "--batch"], cwd=ROOT, input="".join(f"{rev}:{f}\n" for f in chunk).encode(),
                                   capture_output=True)
                data = r.stdout.decode("utf-8", "replace")
                tot += sum(1 for ln in data.splitlines() if ln.strip())
            out[f"{y:04d}-{mth:02d}"] = tot
        y, mth = ny, nm
    return out


def write_languages_chapter():
    now = languages_now()
    growth = languages_growth()
    json.dump({"now": now, "growth": growth}, open(os.path.join(DATA, "languages.json"), "w", encoding="utf-8"), indent=1)
    order = [p for p, _ in PARTS][::-1]
    L = ["# 4. Kaunsi language kahan use hui", "",
         "SINDHU ek hi language mein nahi bana. Har hissa us kaam ke hisaab se chuna gaya. Neeche ke number **naape gaye** hain (script",
         "`scripts/book_update_prompts.py`, har hafte dobara): git mein tracked files, sirf code (khaali lines nahi gini), aur ye cheezein bahar:",
         "vendor, build, `.dart_tool`, node_modules, venv, generated files (jaise `app_localizations*.dart`), minified files, docs aur strategy data.", "",
         "## Ek nazar mein", "", "| hissa | languages / frameworks | kyun |", "|---|---|---|"]
    for part in order:
        if part in now:
            L.append(f"| {part} | {WHY.get(part, ('', ''))[0]} | {WHY.get(part, ('', ''))[1]} |")
    L += ["", "## Har hissa: files aur lines (naapa hua)", ""]
    totals = {}
    for part in order:
        if part not in now:
            continue
        rows = sorted(now[part].items(), key=lambda kv: -kv[1]["lines"])
        ptot = sum(v["lines"] for _, v in rows)
        totals[part] = ptot
        L += [f"### {part}", "", "| language | files | lines |", "|---|---|---|"]
        L += [f"| {lang} | {v['files']} | {v['lines']:,} |" for lang, v in rows]
        L += [f"| **kul** | {sum(v['files'] for _, v in rows)} | **{ptot:,}** |", ""]
        slug = re.sub(r"[^a-z]+", "_", part.lower()).strip("_")
        img = write_chart("lang_" + slug, f"{part}: lines per language", [l for l, _ in rows], [v["lines"] for _, v in rows])
        L += [f"![{part}]({img})", ""]
    by_lang = Counter()
    for part in now.values():
        for lang, v in part.items():
            by_lang[lang] += v["lines"]
    L += ["## Poora project: language ke hisaab se", "", "| language | lines | hissa |", "|---|---|---|"]
    tot = sum(by_lang.values()) or 1
    L += [f"| {lang} | {n:,} | {100 * n / tot:.1f} % |" for lang, n in by_lang.most_common()]
    L += ["", f"Kul code: **{tot:,} lines**.", ""]
    img = write_chart("lang_parts", "Lines of code per part", list(totals), list(totals.values()))
    L += [f"![Parts]({img})", ""]
    if growth:
        img = write_chart("code_growth", "Code lines over time (monthly sample)", list(growth), list(growth.values()), line=True)
        L += ["## Code waqt ke saath kaise bada", "", "| mahina (aakhir) | code lines |", "|---|---|"]
        L += [f"| {m} | {n:,} |" for m, n in growth.items()]
        L += ["", "Har mahine ke aakhri commit (deploy wali history) par wahi ginti dobara ki gayi (`git ls-tree` + `git cat-file`). Ye pakka hai,",
              "magar sirf us branch ki history ka; doosre branches ka adhoora kaam is mein nahi.", "", f"![Growth]({img})", ""]
    L += ["## Khulasa (5 baatein)", "",
          "1. Server, research aur tests Python mein: data aur research ki libraries ki wajah se.",
          "2. Web dashboard bina framework ke JavaScript: tez aur strict CSP ke saath.",
          "3. Mobile aur offline demo Flutter (Dart) mein; build sirf GitHub Actions par.",
          "4. Database ki har tabdeeli SQL migration + rollback ke saath.",
          "5. Ye number script se naape gaye hain aur har hafte taaza ho sakte hain.", "",
          "## Common mistakes / FAQ", "",
          "- **\"Lines zyada = kaam zyada?\"** Zaroori nahi; tests aur safai bhi lines badhate hain.",
          "- **\"JSON aur docs kyun nahi gine?\"** Wo code nahi, data aur likhai hain.",
          "- **\"Flutter web kyun nahi?\"** Demo website ke liye strict CSP aur halka page chahiye tha.",
          "- **\"Kotlin itna kam kyun?\"** Android ka sirf zaroori hissa; baaki Flutter.",
          "- **\"Ye number kab badlenge?\"** Har dafa jab script chale.", ""]
    open(os.path.join(BOOK, "03b_languages.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    return {"parts": totals, "by_language": dict(by_lang), "total": tot, "growth": growth}


# ------------------------------------------------------------------ charts (SVG, light + dark)
THEMES = {"light": {"bg": "#ffffff", "fg": "#1f2430", "grid": "#d9dce3", "bar": "#6d28d9", "line": "#0f766e"},
          "dark": {"bg": "#14111f", "fg": "#e8e6f0", "grid": "#3a3550", "bar": "#a78bfa", "line": "#5eead4"}}


def svg_bars(title, labels, values, theme, w=640, h=300, line=False):
    c = THEMES[theme]
    P, n = 46, max(len(values), 1)
    mx = max(values) if values else 1
    mx = mx or 1
    bw = (w - 2 * P) / n
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Inter,Arial,sans-serif">',
             f'<rect width="{w}" height="{h}" fill="{c["bg"]}"/>', f'<text x="{P}" y="22" fill="{c["fg"]}" font-size="14" font-weight="600">{title}</text>']
    for k in range(5):
        y = h - P - (h - 2 * P - 10) * k / 4
        parts.append(f'<line x1="{P}" x2="{w - 10}" y1="{y:.1f}" y2="{y:.1f}" stroke="{c["grid"]}" stroke-width="1"/>')
        parts.append(f'<text x="{P - 6}" y="{y + 4:.1f}" fill="{c["fg"]}" font-size="10" text-anchor="end">{round(mx * k / 4)}</text>')
    pts = []
    for i, v in enumerate(values):
        x = P + i * bw
        bh = (h - 2 * P - 10) * v / mx
        if line:
            pts.append(f"{x + bw / 2:.1f},{h - P - bh:.1f}")
        else:
            parts.append(f'<rect x="{x + bw * 0.15:.1f}" y="{h - P - bh:.1f}" width="{bw * 0.7:.1f}" height="{bh:.1f}" fill="{c["bar"]}" rx="2"/>')
        step = max(1, n // 10)
        if i % step == 0:
            parts.append(f'<text x="{x + bw / 2:.1f}" y="{h - P + 14}" fill="{c["fg"]}" font-size="9" text-anchor="middle">{labels[i]}</text>')
    if line and pts:
        parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{c["line"]}" stroke-width="2.5"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def svg_scatter(title, xs, ys, xlab, ylab, theme, w=640, h=300):
    c = THEMES[theme]
    P = 50
    mx, my = (max(xs) or 1) if xs else 1, (max(ys) or 1) if ys else 1
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Inter,Arial,sans-serif">',
             f'<rect width="{w}" height="{h}" fill="{c["bg"]}"/>', f'<text x="{P}" y="22" fill="{c["fg"]}" font-size="14" font-weight="600">{title}</text>',
             f'<line x1="{P}" x2="{w - 10}" y1="{h - P}" y2="{h - P}" stroke="{c["grid"]}"/>', f'<line x1="{P}" x2="{P}" y1="30" y2="{h - P}" stroke="{c["grid"]}"/>',
             f'<text x="{w / 2}" y="{h - 12}" fill="{c["fg"]}" font-size="11" text-anchor="middle">{xlab} (max {round(mx):,})</text>',
             f'<text x="14" y="{h / 2}" fill="{c["fg"]}" font-size="11" transform="rotate(-90 14 {h / 2})" text-anchor="middle">{ylab} (max {round(my, 1)})</text>']
    for x, y in zip(xs, ys):
        px, py = P + (w - P - 20) * x / mx, h - P - (h - P - 40) * y / my
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{c["bar"]}" fill-opacity="0.8"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def write_scatter(name, title, xs, ys, xlab, ylab):
    os.makedirs(ASSETS, exist_ok=True)
    for th in THEMES:
        open(os.path.join(ASSETS, f"{name}_{th}.svg"), "w", encoding="utf-8").write(svg_scatter(title, xs, ys, xlab, ylab, th))
    return f"assets/{name}_light.svg"


def write_chart(name, title, labels, values, line=False):
    os.makedirs(ASSETS, exist_ok=True)
    for th in THEMES:
        open(os.path.join(ASSETS, f"{name}_{th}.svg"), "w", encoding="utf-8").write(svg_bars(title, labels, values, th, line=line))
    return f"assets/{name}_light.svg"


# ------------------------------------------------------------------ chapter
def pkt(iso):
    return datetime.fromisoformat(iso).astimezone(PKT).strftime("%d %b %Y, %H:%M PKT")


def build(tr_dir):
    os.makedirs(DATA, exist_ok=True)
    events = read_sessions(tr_dir)
    segs, small = segments(events)
    cms = commits()
    meta = {}
    mp = os.path.join(DATA, "prompts_meta.json")
    if os.path.exists(mp):
        meta = json.load(open(mp, encoding="utf-8"))
    for s in segs:
        a, b = datetime.fromisoformat(s["start"]), datetime.fromisoformat(s["finish"])
        inside = [c for c in cms if a <= c["t"] <= b]
        s["commits"] = len(inside)
        s["main_commits"] = [f"{c['h']} {c['s']}" for c in inside[-4:]]
        s.update({k: v for k, v in (meta.get(str(s["n"])) or {}).items()})
    ins, dele = line_totals()
    tests = tests_over_time()
    # pre-transcript era from git (estimate)
    first_tr = events[0]["t"] if events else None
    pre = [c for c in cms if first_tr is None or c["t"] < first_tr]
    months = OrderedDict()
    for c in cms:
        months.setdefault(c["t"].strftime("%Y-%m"), 0)
        months[c["t"].strftime("%Y-%m")] += 1
    weeks = Counter(datetime.fromisoformat(s["start"]).strftime("%G-W%V") for s in segs)
    wk = sorted(weeks)
    cum, acc = [], 0
    for m in months:
        acc += months[m]
        cum.append(acc)
    active_total = round(sum(s["active_h"] for s in segs), 1)
    commit_days = sorted({c["t"].date() for c in pre})
    est_pre_h = round(len(commit_days) * 4.0, 0)       # estimate: 4 working hours per day that has commits before transcripts exist
    owner_h = round(len(segs) * 0.75 + len(small) * 0.05, 1)   # estimate: reading/pasting/checking per prompt and per small message
    totals = {"prompts": len(segs), "owner_small_messages": len(small), "active_claude_hours": active_total,
              "pre_transcript_commit_days": len(commit_days), "pre_transcript_hours_est": est_pre_h, "owner_hours_est": owner_h,
              "total_project_hours_est": round(active_total + est_pre_h + owner_h, 0), "commits": len(cms),
              "first_commit": cms[0]["t"].date().isoformat() if cms else None, "last_commit": cms[-1]["t"].date().isoformat() if cms else None,
              "lines_added": ins, "lines_deleted": dele, "tests_points": tests,
              "transcripts_from": events[0]["t"].isoformat() if events else None, "transcripts_to": events[-1]["t"].isoformat() if events else None}
    c1 = write_chart("prompts_per_week", "Prompts per week", wk, [weeks[w] for w in wk])
    c2 = write_chart("commits_cumulative", "Commits (cumulative, by month)", list(months), cum, line=True)
    tl = list(tests)
    c3 = write_chart("tests_cumulative", "Tests passing (from reports)", [t[5:] for t in tl], [tests[t] for t in tl], line=True)
    phases = OrderedDict()
    for s in segs:
        ph = s.get("phase") or "Other"
        phases[ph] = phases.get(ph, 0) + s["active_h"]
    c4 = write_chart("time_per_phase", "Active Claude Code hours per phase", list(phases), [round(v, 1) for v in phases.values()])
    # ---- B3 prompt size statistics
    import statistics as st
    words = [x["p_words"] for x in segs]
    chars = [x["p_chars"] for x in segs]
    toks = [x["p_tokens_est"] for x in segs]
    langs = Counter(x["p_language"] for x in segs)
    small_lang = Counter(language_of(_clean(e["text"])) for e in small)
    big5 = sorted(segs, key=lambda x: -x["p_words"])[:5]
    sml5 = sorted(segs, key=lambda x: x["p_words"])[:5]
    c5 = write_chart("prompt_size_over_time", "Prompt size (words) in order", [str(x["n"]) for x in segs], words)
    c6 = write_scatter("prompt_size_vs_time", "Prompt size vs active hours", words, [x["active_h"] for x in segs], "words", "active hours")
    totals.update({"prompt_words": sum(words), "prompt_chars": sum(chars), "prompt_tokens_est": sum(toks),
                   "prompt_words_mean": round(st.mean(words)) if words else 0, "prompt_words_median": round(st.median(words)) if words else 0,
                   "prompt_languages": dict(langs), "owner_message_languages": dict(small_lang)})
    lang_stats = write_languages_chapter()
    totals["code_lines_total"] = lang_stats["total"]
    totals["code_lines_parts"] = lang_stats["parts"]
    json.dump({"totals": totals, "prompts": segs}, open(os.path.join(DATA, "prompts.json"), "w", encoding="utf-8"), indent=1, default=str)
    L = ["# 16. Prompts ka safar - har prompt ki kahani", "",
         "Ye chapter batata hai ke SINDHU kaise bana: har bada prompt (owner ka likha hua kaam ka hukum), kab shuru hua, kab khatam, kya bana,",
         "kya faisle hue, kya toota aur kaise theek hua. Ye chapter `scripts/book_update_prompts.py` se har hafte dobara banaya ja sakta hai.", "",
         "## Kaunse number pakke hain, kaunse andaza", "",
         "| number | kism | kaise |", "|---|---|---|",
         f"| Prompts: **{totals['prompts']}** | pakka | Claude Code transcripts ({totals['transcripts_from'][:10]} se {totals['transcripts_to'][:10]}); {MAJOR_MIN_CHARS}+ characters ya prompt header wala owner message = 1 prompt; ek hi prompt do baar paste hua to 1 gina |",
         f"| Chhote owner messages: **{totals['owner_small_messages']}** | pakka | sawal, \"continue\", chhoti hidayat |",
         f"| Active Claude Code waqt: **{totals['active_claude_hours']} ghante** | pakka (timestamps) | do events ke beech {IDLE_GAP_MIN} min se kam ka farq hi gina |",
         f"| Commits: **{totals['commits']}** ({totals['first_commit']} se {totals['last_commit']}) | pakka | `git log --all` |",
         f"| Lines: +{totals['lines_added']:,} / -{totals['lines_deleted']:,} | pakka | `git log --all --shortstat` (data files bhi shamil) |",
         f"| Transcripts se pehle ka waqt: ~{int(totals['pre_transcript_hours_est'])} ghante | andaza | {totals['pre_transcript_commit_days']} din jin par commits hain x 4 ghante |",
         f"| Owner ka apna waqt: ~{totals['owner_hours_est']} ghante | andaza | 45 min har prompt (likhna, padhna, check) + 3 min har chhota message |",
         f"| **Kul project waqt: ~{int(totals['total_project_hours_est'])} ghante** | andaza | upar ke teeno ka jod |",
         f"| Tests ka graph | andaza | docs mein likhe \"NNNN passed\" aur us line ke commit ki tareekh |", "",
         f"![Prompts per week]({c1})", "", f"![Commits cumulative]({c2})", "", f"![Tests over time]({c3})", "", f"![Time per phase]({c4})", "",
         "## Prompts ka size aur zubaan", "",
         "Har prompt ke lafz, characters aur lines **pakke** hain (text se gine). Tokens ka number **andaza** hai: characters / 4 (English ke liye",
         "aam qaida; asli tokenizer thoda alag gin sakta hai). Jo prompt ek file attach kar ke diya gaya (`@\"...MASTER_PLAN*.md\"`), us ka size repo",
         "mein rakhi us file ki copy se liya gaya (andaza: owner ki asal file thodi alag ho sakti hai).", "",
         "| cheez | number |", "|---|---|",
         f"| Prompts | {len(segs)} |",
         f"| Kul lafz / characters | {sum(words):,} / {sum(chars):,} |",
         f"| Kul tokens (andaza, chars/4) | ~{sum(toks):,} |",
         f"| Lafz per prompt: average / median | {totals['prompt_words_mean']:,} / {totals['prompt_words_median']:,} |",
         f"| Prompt ki zubaan | " + ", ".join(f"{k}: {v}" for k, v in langs.most_common()) + " |",
         f"| Owner ke chhote messages ki zubaan | " + ", ".join(f"{k}: {v}" for k, v in small_lang.most_common()) + " |", "",
         "Owner apni baat aksar Hinglish mein karte the (chhote messages), jab ke bade prompts English mein likhe gaye: kaam ke hukum English mein,",
         "bataana aur poochna Hinglish mein. Zubaan ka faisla lafzon ki ginti se (Hinglish ke aam lafz vs English ke aam lafz), andaza.", "",
         "**5 sab se bade prompts (lafz):** " + "; ".join(f"#{x['n']} {x.get('short_title') or x['title']} ({x['p_words']:,})" for x in big5), "",
         "**5 sab se chhote prompts (lafz):** " + "; ".join(f"#{x['n']} {x.get('short_title') or x['title']} ({x['p_words']:,})" for x in sml5), "",
         f"![Prompt size over time]({c5})", "", f"![Prompt size vs time]({c6})", "",
         "## Transcripts se pehle (Jul - Oct 2026): andaza", "",
         "July se October tak ka kaam is PC ke Claude Code transcripts mein nahi hai (us waqt doosre tools / sessions use hue). Is daur ko git commits",
         "aur `docs/SINDHU_PROJECT_HISTORY_HINGLISH.md` se likha gaya hai, isliye prompts ki ginti aur waqt yahan andaza hai.", "",
         "| mahina | commits |", "|---|---|"]
    for m, n in months.items():
        if first_tr is None or m < first_tr.strftime("%Y-%m"):
            L.append(f"| {m} | {n} |")
    L += ["", "## Har prompt", ""]
    for s in segs:
        L += [f"### Prompt {s['n']}: {s.get('short_title') or s['title']}", "",
              f"- **Shuru:** {pkt(s['start'])}  |  **Khatam:** {pkt(s['finish'])}",
              f"- **Waqt:** active {s['active_h']} ghante (deewar ki ghadi: {s['wall_h']} ghante)  |  owner ke chhote messages: {s['owner_followups']}  |  commits: {s['commits']}",
              f"- **Maqsad:** {s.get('goal_hi') or s['goal']}",
              f"- **Size:** {s['p_words']:,} lafz, {s['p_chars']:,} characters, {s['p_lines']:,} lines, ~{s['p_tokens_est']:,} tokens (andaza); zubaan: {s['p_language']}"
              + ("" if s["p_size_source"] == "message" else f" (size: {s['p_size_source']})"),
              f"- **Shuruaat ke alfaaz:** \"{s['excerpt'][:120]}...\"", ""]
        if s.get("built"):
            L += [f"**Kya bana:** {s['built']}", ""]
        if s.get("decisions"):
            L += ["**Bade faisle:**", ""] + [f"- {x}" for x in s["decisions"]] + [""]
        if s.get("problems"):
            L += ["**Masle aur hal:**", ""] + [f"- {x}" for x in s["problems"]] + [""]
        L += [f"**Nateeja:** {s.get('outcome') or 'DONE (transcript ke aakhri jawab ke mutabiq)'}", ""]
        if s.get("report"):
            L += [f"Report: `{s['report']}`", ""]
        if s["main_commits"]:
            L += ["Main commits: " + "; ".join(f"`{c.split(' ', 1)[0]}` {c.split(' ', 1)[1][:80]}" for c in s["main_commits"]), ""]
    L += ["## Is chapter ka khulasa (5 baatein)", "",
          f"1. Transcripts mein {totals['prompts']} bade prompts mile; har ek ki shuru aur khatam ki tareekh pakki hai.",
          f"2. Claude Code ka active waqt {totals['active_claude_hours']} ghante (pakka); poore project ka andaza ~{int(totals['total_project_hours_est'])} ghante.",
          "3. Har prompt ek state file aur ek final report chhodta hai; yahi kitab ke saboot hain.",
          "4. Bade prompts \"bina sawal ke, khud karo\" style mein the; owner ke kaam OWNER_TODO mein BLOCKED likhe gaye.",
          "5. Andaze wale number alag likhe hain, taake koi unhein pakka na samjhe.", "",
          "## Common mistakes / FAQ", "",
          "- **\"Kya har chhota message bhi prompt hai?\"** Nahi. Prompt = bada kaam ka hukum. Chhote messages alag gine hain.",
          "- **\"Deewar ki ghadi aur active waqt mein farq kyun?\"** Prompt raat bhar khula reh sakta hai; active waqt sirf kaam ke lamhe ginta hai.",
          "- **\"July-October ke prompts kahan hain?\"** Is PC ke transcripts mein nahi; git se andaza lagaya hai.",
          "- **\"Ye chapter purana ho jaye to?\"** `python scripts/book_update_prompts.py` chalao, phir `python scripts/book_build.py`.",
          "- **\"Koi secret to chapter mein nahi?\"** Har text scrub() se guzarta hai, aur build ke baad PDF ka secret-scan hota hai.", ""]
    open(os.path.join(BOOK, "16_prompts_ka_safar.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    return totals


if __name__ == "__main__":
    tr = DEFAULT_TR
    if "--transcripts" in sys.argv:
        tr = sys.argv[sys.argv.index("--transcripts") + 1]
    t = build(tr)
    print(json.dumps({k: v for k, v in t.items() if k != "tests_points"}, indent=1, default=str))
