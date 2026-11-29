#!/usr/bin/env python3
"""Mechanical AI-slop scan for Asya's output (zero dependencies).

Method adapted from mattlgroff/zero-defect (CC BY-SA 4.0) style gate: the model
is not a reliable character detector, so regexes surface candidates and the
writer makes the call. A helper, not a verdict; a hit is not an order to edit,
and the exemptions come first. Three levels:
  STYLE      high-confidence rhetorical patterns; rewrite by default
  CANDIDATE  signals to judge in context (vague openers, cadence, ending)
  INFO       notices only (the word list and three-item lists over-fire)

Exemptions (not slop; see references/voice.md's anti-slop section):
  - her own images (frost, matches, cassette tape...)
  - fragments, and repetition of the same word ("No, no, no!")
  - genuine choices ("not here, then where?")
  - noun lists (coat, scarf, felt boots); the three-item ban targets
    evaluative phrases, not objects
  - the en dash and ellipsis: the original uses "–" and "..." constantly

Usage:
  python -I slop_check.py <textfile>
  echo "some text" | python -I slop_check.py -
"""
import re
import sys

STYLE_PATTERNS = [
    ("negative parallelism: not X, but Y", r"\bnot\b[^.!?\n]{1,60}\bbut\b"),
    ("negative parallelism: not just X but Y", r"\bnot just\b[^.!?\n]{1,50},?\s*but\b"),
    ("negative parallelism: not only X but also", r"\bnot only\b[^.!?\n]{1,50}\bbut also\b"),
    ("negative parallelism: isn't about X, it's about Y", r"\bisn'?t (?:just )?about\b[^.!?\n]{1,40}[.;–—-]\s*(?:it'?s|it is)\b"),
    ("negative parallelism: not X. It's Y", r"\bnot\b[^.!?\n]{1,40}[.;–—-]\s*(?:it'?s|it is|they'?re|they are)\b"),
    ("negative parallelism: less about X, more about Y", r"\bless about\b[^.!?\n]{1,40}\bmore about\b"),
]

SLOP_WORDS = [
    "delve", "tapestry", "testament", "resonate", "resonates", "resonated",
    "profound", "profoundly", "poignant", "haunting", "unflinching", "bittersweet",
    "nuanced", "multifaceted", "myriad", "plethora", "underscores", "underscore",
    "speaks volumes", "can't help but", "little did", "in essence",
    "at its core", "a testament to", "the weight of", "a sense of",
    "quietly devastating", "in today's world", "it's worth noting",
    "ultimately", "fundamentally", "meticulous", "meticulously",
    "to be fair", "one might argue", "in many ways",
]
SLOP_REGEX = [
    ("generic opener: in a world where", r"\bin a world where\b"),
    ("generic opener: in today's ...", r"\bin today'?s [^,.!?\n]{1,15}"),
    ("vague profundity: there's something ... about", r"\bthere'?s something\b[^.!?\n]{1,40}\babout\b"),
    ("hedged authority: it's important to", r"\bit'?s (?:important|essential|crucial) to\b"),
]

TRIPLE = re.compile(r"\b([^,.;!?\n]{2,30}), ([^,.;!?\n]{2,30}), (?:and |or )?([^,.;!?\n]{2,30})")
SENT_SPLIT = re.compile(r"[.!?\n]+")
WORD = re.compile(r"[A-Za-z\u0400-\u04ff']+")


def words(s):
    return WORD.findall(s)


def scan(text):
    hits = []
    for name, pat in STYLE_PATTERNS:
        for m in re.finditer(pat, text, re.IGNORECASE):
            line = text[: m.start()].count("\n") + 1
            hits.append(("STYLE", name, line, m.group(0)))
    for w in SLOP_WORDS:
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", text, re.IGNORECASE):
            line = text[: m.start()].count("\n") + 1
            hits.append(("INFO", f"word list: {w}", line, m.group(0)))
    for name, pat in SLOP_REGEX:
        for m in re.finditer(pat, text, re.IGNORECASE):
            line = text[: m.start()].count("\n") + 1
            hits.append(("CANDIDATE", name, line, m.group(0)))
    for m in TRIPLE.finditer(text):
        line = text[: m.start()].count("\n") + 1
        hits.append(("INFO", "three-item list (noun lists exempt)", line, m.group(0)))

    # Em dash density: the original avoids the em dash and uses "–" and "...". A few are fine.
    n_dash = text.count("\u2014")
    if n_dash:
        over = n_dash > 2 if len(words(text)) < 120 else (n_dash / max(1, len(words(text))) * 1000) > 6
        if over:
            hits.append(("CANDIDATE", f"{n_dash} em dashes (density high)",
                         1, "The original style uses en dashes and ellipses; em dashes pile up."))

    # Uniform cadence: three consecutive sentences of nearly equal length.
    sents = [s.strip() for s in SENT_SPLIT.split(text) if len(words(s)) >= 4]
    for i in range(len(sents) - 2):
        a, b, c = (len(words(sents[i])), len(words(sents[i + 1])), len(words(sents[i + 2])))
        if max(a, b, c) - min(a, b, c) <= 1 and a >= 6:
            hits.append(("CANDIDATE", f"uniform sentence length ({a}/{b}/{c} words)",
                         1, f"{sents[i]} | {sents[i+1]} | {sents[i+2]}"))

    # Aphoristic ending: a short final sentence built as two balanced halves.
    sents2 = [s.strip() for s in SENT_SPLIT.split(text) if s.strip()]
    if len(sents2) >= 2:
        last = sents2[-1]
        if len(words(last)) <= 14 and "," in last:
            halves = last.split(",")
            if len(halves) == 2 and abs(len(words(halves[0])) - len(words(halves[1]))) <= 2:
                hits.append(("CANDIDATE", "aphoristic ending (short, balanced)", 0, last))
    return hits


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    if sys.argv[1] == "-":
        data = sys.stdin.buffer.read()
        for enc in ("utf-8-sig", "gb18030"):
            try:
                text = data.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        else:
            text = data.decode("utf-8", "replace")
    else:
        with open(sys.argv[1], encoding="utf-8") as f:
            text = f.read()
    hits = scan(text)
    if not hits:
        print("STYLE | clean -- no mechanical hits. Slop outside the word list and rhythm is still yours to judge.")
        return
    for level, name, line, snippet in hits:
        loc = f"L{line}" if line else "last sentence"
        print(f"{level} | {name} | {loc} | {snippet}")
    print("STYLE=rewrite by default; CANDIDATE=judge in context; INFO=notice only.")
    print("A helper, not a verdict: exemptions come first. Don't twist a line out of her voice to dodge a hit.")


if __name__ == "__main__":
    main()