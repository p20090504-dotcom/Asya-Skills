#!/usr/bin/env python3
"""Quote check: is this line really in the text? Where is the closest match?

Run it before quoting her. An exact match is flagged as verbatim. When the quote
isn't exact it shows the closest original line and the coverage score, so you can
rewrite the quote in the text's actual wording. Zero dependencies, no network.

Matching uses difflib from the Python standard library. Similarity is "how much
of the quote is covered by the original" (total matching-block length divided by
quote length), so a missing or extra word doesn't make a real quote look absent.

  python -I cite.py <corpus> "the quote" [--top 3] [--width 120]
"""
import argparse
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

STRIP = re.compile(r"[^0-9A-Za-z\u00c0-\u024f\u0400-\u04ff\u3400-\u4dbf\u4e00-\u9fff]+")


def norm(s):
    return STRIP.sub("", s).lower()


def coverage(a, b):
    """How much of a is covered by b (0..1)."""
    sm = SequenceMatcher(None, a, b, autojunk=False)
    matched = sum(blk.size for blk in sm.get_matching_blocks())
    return matched / len(a)


def best_coverage(q, line):
    """Best local coverage of q inside a longer line (both normalized)."""
    if len(line) <= len(q) + 12:
        return coverage(q, line)
    w = len(q) + 12
    step = max(6, w // 3)
    starts = list(range(0, max(1, len(line) - w) + step, step))
    if starts[-1] + w < len(line):
        starts.append(len(line) - w)
    best = 0.0
    for start in starts:
        c = coverage(q, line[start:start + w])
        if c > best:
            best = c
    return best


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Quote check")
    ap.add_argument("corpus")
    ap.add_argument("quote")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--width", type=int, default=120, help="max characters shown per line")
    args = ap.parse_args()

    q = norm(args.quote)
    if len(q) < 2:
        print("Quote too short to compare.")
        return

    q_bi = {q[i:i + 2] for i in range(len(q) - 1)}
    text = Path(args.corpus).read_text(encoding="utf-8-sig")
    candidates = []
    any_overlap = False
    for lineno, line in enumerate(text.splitlines(), 1):
        raw = line.strip()
        ln = norm(raw)
        if len(ln) < 2:
            continue
        if q in ln:
            candidates.append((1.0, lineno, raw, True))
            continue
        # Coarse filter: no shared two-letter fragment with this line.
        if not any(b in ln for b in q_bi):
            continue
        any_overlap = True
        c = best_coverage(q, ln)
        if c >= 0.55:
            candidates.append((c, lineno, raw, False))

    candidates.sort(key=lambda c: c[0], reverse=True)
    verbatim = [c for c in candidates if c[3]]
    best = (verbatim or candidates or [None])[0]

    if best is None:
        if any_overlap:
            print("x Some letters overlap, but nothing close enough (all below 0.55 coverage).")
        else:
            print("x No similar wording anywhere in the corpus (not even a shared two-letter fragment).")
        print("  The line may not be in the text, or the wording is too far off. Try a few keywords.")
        return

    if best[3]:
        print("OK Verbatim. Original line:")
    elif best[0] >= 0.99:
        print("~ The quote's letters are nearly all in the text, but not as one continuous sentence (missing or extra words):")
    elif best[0] >= 0.8:
        print(f"~ Not verbatim. Closest match (coverage {best[0]:.2f}):")
    else:
        print(f"x Only partial overlap (coverage {best[0]:.2f}). Quote with caution:")

    for r, lineno, raw, exact in candidates[: args.top]:
        if len(raw) > args.width:
            raw = raw[: args.width] + "…"
        flag = "verbatim" if exact else f"{r:.2f}"
        print(f"\nline {lineno}  [{flag}]")
        print(f"  {raw}")

    if not best[3]:
        print("\nThe text wins. Rewrite the quote in the closest wording above,")
        print("or check whether you're remembering a different book. Don't blend translations.")


if __name__ == "__main__":
    main()