#!/usr/bin/env python3
"""Search the Z.A.T.O. English text. Standard library only.

  python -I zato.py search <txt> <word> [word ...]   find passages; all words by default
  python -I zato.py page <txt> <page> [start-end ...] print full pages
  python -I zato.py extract <pdf> <out.txt>          rebuild a page-marked text with pdftotext

search options:
  --any           match any of the words
  --pages A-B     limit to a page range
  --context N     characters of context each side (default 100, snapped to punctuation)
  --limit N       maximum hits to list (default 15)

The novel export has no page markers, so the whole file counts as page 0.
The PDF text uses "=== Page N ===" markers. Always pass paths as arguments and
run with -I; don't cd into the corpus directory.
"""
import argparse
import re
import shutil
import subprocess
import sys

PAGE_MARK = re.compile(r"^=== Page (\d+) ===$", re.M)
TERMINALS = ".!?…\"'”’"


def load(path):
    """Return {page: text}. No page markers means the whole text is page 0."""
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    marks = list(PAGE_MARK.finditer(text))
    if not marks:
        return {0: text.strip()}
    pages = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        pages[int(m.group(1))] = text[m.end():end].strip()
    return pages


def flow(page_text):
    """Undo PDF line wrapping so a phrase split across lines still matches."""
    out = []
    for line in page_text.splitlines():
        line = line.strip()
        if not line:
            continue
        if out:
            prev = out[-1]
            if prev.endswith("-") and len(prev) > 1 and prev[-2].isalpha() and line[:1].islower():
                out[-1] = prev[:-1]
            else:
                out.append(" ")
        out.append(line)
    return "".join(out)


def find_all(term, text):
    return [m.start() for m in re.finditer(re.escape(term), text, re.IGNORECASE)]


def window(text, start, end, context):
    a = max(0, start - context)
    b = min(len(text), end + context)
    while a > 0 and text[a - 1] not in TERMINALS:
        a -= 1
    while b < len(text) and text[b] not in TERMINALS:
        b += 1
    if b < len(text):
        b += 1
    return ("…" if a > 0 else "") + text[a:b] + ("…" if b < len(text) else "")


def parse_pages(spec, highest):
    pages = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-", 1)
            pages.update(range(int(lo), int(hi) + 1))
        else:
            pages.add(int(part))
    return sorted(p for p in pages if 1 <= p <= highest)


def cmd_search(args):
    pages = load(args.txt)
    paged = 0 not in pages
    wanted = parse_pages(args.pages, max(pages)) if paged else [0]
    hits = []
    for n in wanted:
        text = flow(pages[n])
        found = {term: find_all(term, text) for term in args.terms}
        if args.any:
            starts = sorted(set(s for pos in found.values() for s in pos))
        else:
            anchor = min(args.terms, key=lambda t: len(found[t]))
            span = args.context * 2
            starts = [
                s
                for s in found[anchor]
                if all(
                    any(s - span <= o <= s + span for o in found[t]) for t in args.terms if t != anchor
                )
            ]
        for s in starts:
            if hits and hits[-1][0] == n and s < hits[-1][2]:
                hits[-1] = (n, hits[-1][1], s + args.context)
            else:
                hits.append((n, max(0, s - args.context), s + args.context))

    shown = hits[: args.limit]
    for n, a, b in shown:
        text = flow(pages[n])
        label = f"Page {n}: " if paged else ""
        print(f"{label}{window(text, a, b, 0)}")
    more = f"; only the first {len(shown)} shown" if len(hits) > len(shown) else ""
    if paged:
        where = sorted({n for n, _, _ in hits})
        print(f"\n{len(hits)} hits, on pages {where}{more}.")
    else:
        print(f"\n{len(hits)} hits{more}.")


def cmd_page(args):
    pages = load(args.txt)
    if 0 in pages:
        sys.exit("This text has no page markers (novel export). Use search; page is for page-marked text.")
    for n in parse_pages(",".join(args.spec), max(pages)):
        print(f"=== Page {n} ===")
        print(pages[n])
        print()


def cmd_extract(args):
    exe = args.pdftotext or shutil.which("pdftotext")
    if not exe:
        sys.exit("pdftotext not found; pass its path with --pdftotext.")
    raw = subprocess.run(
        [exe, "-enc", "UTF-8", args.pdf, "-"], capture_output=True, check=True
    ).stdout.decode("utf-8")
    parts = [p for p in raw.split("\f")]
    while parts and not parts[-1].strip():
        parts.pop()
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        for n, part in enumerate(parts, 1):
            lines = part.rstrip().splitlines()
            # Drop a lone page number footer; the marker already records the page.
            if lines and re.fullmatch(r"\d{1,3}", lines[-1].strip()):
                lines.pop()
            f.write(f"=== Page {n} ===\n" + "\n".join(lines).strip() + "\n\n")
    print(f"Wrote {args.out}: {len(parts)} pages.")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Z.A.T.O. text search")
    sub = parser.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="search the text")
    s.add_argument("txt")
    s.add_argument("terms", nargs="+")
    s.add_argument("--any", action="store_true", help="match any word")
    s.add_argument("--pages", default="1-9999", help="page range, e.g. 40-60")
    s.add_argument("--context", type=int, default=100)
    s.add_argument("--limit", type=int, default=15)
    s.set_defaults(func=cmd_search)

    p = sub.add_parser("page", help="print pages")
    p.add_argument("txt")
    p.add_argument("spec", nargs="+", help="page or range, e.g. 74 75-76")
    p.set_defaults(func=cmd_page)

    e = sub.add_parser("extract", help="rebuild text from a PDF")
    e.add_argument("pdf")
    e.add_argument("out")
    e.add_argument("--pdftotext", default=None)
    e.set_defaults(func=cmd_extract)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()