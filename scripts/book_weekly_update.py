"""Weekly book updater: appends the week's changelog (git commit subjects) into the prompts chapter (docs/book/16_prompts_ka_safar.md).

    python scripts/book_weekly_update.py [--since 2026-11-17] [--until 2026-11-24] [--chapter PATH] [--repo PATH]

Writes/replaces ONE block between <!-- WEEKLY:BEGIN --> and <!-- WEEKLY:END --> (created before the FAQ heading if missing), newest week first, keeping earlier weeks.
Only commit date + subject are used; subjects pass scrub() (e-mails, long hex/base64, key=value secrets, tokens, URLs with queries removed).
Then run `python scripts/book_build.py` to rebuild the PDF. Never touches anything else."""
import argparse
import datetime as dt
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPTER = os.path.join(ROOT, "docs", "book", "16_prompts_ka_safar.md")
BEGIN, END = "<!-- WEEKLY:BEGIN -->", "<!-- WEEKLY:END -->"
SCRUBS = [(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", "[email]"), (r"\b[0-9a-f]{32,}\b", "[hex]"), (r"(?i)\b(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*\S+", r"\1=[hidden]"),
          (r"\b[A-Za-z0-9+/]{40,}={0,2}", "[b64]"), (r"\b\d{9,}:[A-Za-z0-9_-]{30,}", "[token]"), (r"https?://\S+\?\S+", "[url]")]


def scrub(s):
    for pat, rep in SCRUBS:
        s = re.sub(pat, rep, s)
    return s


def week_log(repo, since, until):
    out = subprocess.run(["git", "-C", repo, "log", "--all", f"--since={since}", f"--until={until} 23:59:59", "--no-merges", "--format=%ad|%s", "--date=short"],
                         capture_output=True, text=True).stdout.strip().splitlines()
    rows = []
    for l in out:
        d, _, subj = l.partition("|")
        subj = scrub(subj.replace("Co-Authored-By:", "").strip())
        if subj:
            rows.append((d, subj))
    seen, uniq = set(), []
    for r in rows:
        if r not in seen:
            seen.add(r)
            uniq.append(r)
    return sorted(uniq)


def render_week(since, until, rows):
    L = [f"### Hafta {since} se {until}", ""]
    L += [f"- {d}: {s}" for d, s in rows] or ["- koi commit nahi mila"]
    return "\n".join(L) + "\n"


def update(chapter, block):
    t = open(chapter, encoding="utf-8").read()
    if BEGIN in t and END in t:
        a, rest = t.split(BEGIN, 1)
        old, b = rest.split(END, 1)
        new = f"{BEGIN}\n{block}\n{old.strip()}\n{END}".replace("\n\n\n", "\n\n")
        return a + new + b
    marker = "## Common mistakes / FAQ"
    sec = f"## Haftawar update\n\n{BEGIN}\n{block}\n{END}\n\n"
    return t.replace(marker, sec + marker, 1) if marker in t else t + "\n" + sec


def main(argv=None):
    ap = argparse.ArgumentParser()
    today = dt.date.today()
    ap.add_argument("--since", default=(today - dt.timedelta(days=7)).isoformat())
    ap.add_argument("--until", default=today.isoformat())
    ap.add_argument("--chapter", default=CHAPTER)
    ap.add_argument("--repo", default=ROOT)
    a = ap.parse_args(argv)
    rows = week_log(a.repo, a.since, a.until)
    open(a.chapter, "w", encoding="utf-8").write(update(a.chapter, render_week(a.since, a.until, rows)))
    print(f"{len(rows)} commits added to {a.chapter}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
