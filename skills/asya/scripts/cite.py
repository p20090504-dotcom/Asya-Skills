#!/usr/bin/env python3
"""Quote check: is this line really in the text? Where is the closest match?

Run it before quoting her. Results come in tiers:
  VERBATIM    appears character for character in the corpus
  NORMALIZED  matches once punctuation, case, and whitespace are ignored
              (safe to quote; use the wording of the original line)
  CLOSE       similar in meaning, but not the original (reference only)
  WEAK        not enough overlap; do not put it in quotation marks
  NOT FOUND   nothing close in the corpus

English quotes are compared word by word; quotes containing CJK are compared
character by character. The coverage score is a rough signal, not proof that a
line is original. Only VERBATIM and NORMALIZED may be quoted.
Uses difflib from the standard library. No dependencies, no network.

  python -I cite.py <corpus> "the quote" [--top 3] [--width 120]
"""
import argparse
import re
import sys
from bisect import bisect_right
from difflib import SequenceMatcher
from pathlib import Path

STRIP = re.compile(r"[^0-9A-Za-z\u00c0-\u024f\u0400-\u04ff\u3400-\u4dbf\u4e00-\u9fff]+")
WORD = re.compile(r"[0-9A-Za-z\u00c0-\u024f\u0400-\u04ff]+(?:['’\-][0-9A-Za-z\u00c0-\u024f\u0400-\u04ff]+)*")
CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")

STOP = {
    "the", "a", "an", "and", "or", "but", "of", "to", "in", "on", "at", "for",
    "with", "is", "are", "was", "were", "it", "its", "this", "that", "these",
    "those", "i", "you", "he", "she", "they", "we", "my", "your", "his", "her",
    "their", "our", "me", "him", "them", "us", "do", "does", "did", "not", "no",
    "so", "if", "as", "be", "been", "being", "have", "has", "had", "will",
    "would", "can", "could", "should", "may", "might", "must", "there", "here",
    "what", "which", "who", "whom", "when", "where", "why", "how", "just",
    "very", "really", "then", "than", "too", "also",
}


def norm(s):
    return STRIP.sub("", s).lower()


def words(s):
    return [w.lower() for w in WORD.findall(s)]


def coverage(a, b):
    """How much of a is covered by b (0..1). a may be a string or a word list."""
    if not a:
        return 0.0
    sm = SequenceMatcher(None, a, b, autojunk=False)
    matched = sum(blk.size for blk in sm.get_matching_blocks())
    return matched / len(a)


def best_coverage(q, line, pad):
    """Best local coverage of q inside a longer line."""
    if len(line) <= len(q) + pad:
        return coverage(q, line)
    w = len(q) + pad
    step = max(2, w // 3)
    starts = list(range(0, max(1, len(line) - w) + step, step))
    if starts[-1] + w < len(line):
        starts.append(len(line) - w)
    best = 0.0
    for start in starts:
        c = coverage(q, line[start:start + w])
        if c > best:
            best = c
    return best


def show(raw, width):
    if len(raw) > width:
        return raw[:width] + "…"
    return raw


def norm_span(text, q):
    """Normalized search over the whole text (may span lines). Returns start line or None."""
    parts, offs, nums = [], [], []
    off = 0
    for i, line in enumerate(text.splitlines(), 1):
        n = norm(line)
        if not n:
            continue
        offs.append(off)
        nums.append(i)
        parts.append(n)
        off += len(n)
    idx = "".join(parts).find(q)
    if idx == -1:
        return None
    return nums[bisect_right(offs, idx) - 1]


def word_span(text, qw):
    """Whole-text word-sequence search (ignores punctuation, case, line breaks)."""
    toks, nums = [], []
    for i, line in enumerate(text.splitlines(), 1):
        for w in words(line):
            toks.append(w)
            nums.append(i)
    n = len(qw)
    for i in range(len(toks) - n + 1):
        if toks[i:i + n] == qw:
            return nums[i]
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Quote check")
    ap.add_argument("corpus")
    ap.add_argument("quote")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--width", type=int, default=120, help="max characters shown per line")
    args = ap.parse_args()

    if len(norm(args.quote)) < 2:
        print("Quote too short to compare.")
        return

    text = Path(args.corpus).read_text(encoding="utf-8-sig")
    rawq = args.quote.strip()

    # Exact appearance in the raw text (may span lines).
    pos = text.find(rawq) if rawq else -1
    if pos != -1:
        lineno = text.count("\n", 0, pos) + 1
        start = text.rfind("\n", 0, pos) + 1
        end = text.find("\n", pos)
        line = text[start:end if end != -1 else len(text)].strip()
        print("OK VERBATIM: appears exactly as written in the corpus.")
        print(f"\nline {lineno}")
        print("  " + show(line, args.width))
        return

    q = norm(args.quote)
    use_words = bool(words(args.quote)) and not CJK.search(args.quote)
    qw = words(args.quote) if use_words else []

    # Normalized match across the whole text (punctuation, case, line breaks ignored).
    line_no = word_span(text, qw) if use_words else norm_span(text, q)
    if line_no is not None:
        line = text.splitlines()[line_no - 1].strip()
        print("OK NORMALIZED: matches the text once punctuation, case, and spacing are ignored.")
        print("Safe to quote; use the original line's wording.")
        print(f"\nline {line_no}")
        print("  " + show(line, args.width))
        return

    informative = {w for w in qw if w not in STOP and len(w) > 2} or set(qw)
    q_bi = {q[i:i + 2] for i in range(len(q) - 1)}

    candidates = []
    any_overlap = False
    for lineno, line in enumerate(text.splitlines(), 1):
        raw = line.strip()
        ln = norm(raw)
        if not ln:
            continue

        if q in ln:
            candidates.append((1.0, 3, lineno, raw, "NORMALIZED"))
            continue

        if use_words:
            lw = words(raw)
            if not lw or not (informative & set(lw)):
                continue
            any_overlap = True
            if any(lw[i:i + len(qw)] == qw for i in range(max(0, len(lw) - len(qw) + 1))):
                candidates.append((1.0, 3, lineno, raw, "NORMALIZED"))
                continue
            c = best_coverage(qw, lw, 6)
        else:
            if len(ln) < 2 or not any(b in ln for b in q_bi):
                continue
            any_overlap = True
            c = best_coverage(q, ln, 12)

        if c >= 0.55:
            kind = "CLOSE" if c >= 0.78 else "WEAK"
            candidates.append((c, 1 if kind == "CLOSE" else 0, lineno, raw, kind))

    candidates.sort(key=lambda c: (c[1], c[0]), reverse=True)
    if not candidates:
        print("x NOT FOUND: nothing close enough in the corpus.")
        if any_overlap:
            print("  Some words overlap, but they don't form a line.")
        print("  The quote may not be in the text, or it is a paraphrase. Don't quote it.")
        return

    best = candidates[0]
    kind = best[4]
    if kind == "NORMALIZED":
        print("OK NORMALIZED: matches the text once punctuation, case, and spacing are ignored.")
        print("Safe to quote; use the original line's wording.")
    elif kind == "CLOSE":
        print(f"~ CLOSE (coverage {best[0]:.2f}): similar wording, not original. Reference only.")
    else:
        print(f"x WEAK (coverage {best[0]:.2f}): not enough overlap. Don't quote it.")

    for cov, _, lineno, raw, k in candidates[: args.top]:
        flag = "match" if k == "NORMALIZED" else f"{k} {cov:.2f}"
        print(f"\nline {lineno}  [{flag}]")
        print("  " + show(raw, args.width))

    if kind != "NORMALIZED":
        print("\nCoverage means the wording is close, nothing more. It is not evidence of an original line.")
        print("Rewrite the quote in the wording above; don't blend translations.")


if __name__ == "__main__":
    main()