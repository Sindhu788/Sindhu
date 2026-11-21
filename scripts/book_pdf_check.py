"""Book PDF QA (NX N3.6 / N7.5): page count, bookmarks, internal TOC links, secret-pattern scan, e-mail scan.
  python -I scripts/book_pdf_check.py <pdf>        exit 1 on any failure.  Read-only."""
import re
import sys

import pypdf

PATTERNS = {
    "telegram_token": r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b",
    "jwt": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.",
    "db_url": r"postgres(?:ql)?://\S+:\S+@",
    "private_key": r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY",
    "aws_key": r"\bAKIA[0-9A-Z]{16}\b",
    "email": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
}


def main(path: str) -> int:
    r = pypdf.PdfReader(path)
    pages = len(r.pages)
    marks = 0

    def walk(o):
        nonlocal marks
        for x in o:
            if isinstance(x, list):
                walk(x)
            else:
                marks += 1
    walk(r.outline)
    links = bad_links = 0
    for pg in r.pages:
        for a in pg.get("/Annots") or []:
            a = a.get_object()
            if a.get("/Subtype") == "/Link":
                links += 1
                dest = a.get("/Dest") or (a.get("/A") or {}).get("/D")
                if dest is None and "/URI" not in (a.get("/A") or {}):
                    bad_links += 1
    hits = {}
    for i, pg in enumerate(r.pages):
        t = pg.extract_text() or ""
        for k, pat in PATTERNS.items():
            n = len(re.findall(pat, t))
            if n:
                hits[k] = hits.get(k, 0) + n
    print({"pages": pages, "bookmarks": marks, "links": links, "links_without_target": bad_links, "pattern_hits": hits})
    return 0 if pages >= 250 and not hits and not bad_links else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
