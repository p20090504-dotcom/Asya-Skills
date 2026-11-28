#!/usr/bin/env python3
"""BM25 ranked passage search: find passages by meaning.

Use it when exact search misses and you remember roughly what was said but
not the words. BM25 puts the most relevant passages first.

Okapi BM25 (k1=1.5, b=0.75), following github.com/dorianbrown/rank_bm25
(Apache-2.0) and Lucene's idf variant. English words are tokenized with a word
regex; CJK runs fall back to single characters plus adjacent pairs. Standard
library only.

  python -I rank.py <corpus> "<query>" [--top 8] [--width 160]
"""
import argparse
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

CJK_RUN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]+")
WORD = re.compile(r"[0-9A-Za-z\u0400-\u04ff]+")
K1 = 1.5
B = 0.75

STOP = frozenset("""
a an and are as at be been being but by can could did do does doing for from had has
have having he her here hers him his how i if in into is it its just me more most my
no not of on or our out she should so some than that the their them then there these
they this those to too up was we were what when where which who why will with would
you your yours about after again all also any because before between both each few
get got make made many may might must now off once only other over own same say said
see seen still such take than through under until very want way well were while
""".split())


def tokenize(text):
    text = text.lower()
    toks = []
    for run in CJK_RUN.findall(text):
        toks.extend(run)
        if len(run) > 1:
            toks.extend(run[i:i + 2] for i in range(len(run) - 1))
    toks.extend(w for w in WORD.findall(text) if len(w) > 1 and w not in STOP)
    return toks


def load_docs(path):
    docs = []
    text = Path(path).read_text(encoding="utf-8-sig")
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.strip():
            docs.append((lineno, line.strip()))
    return docs


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="BM25 passage search")
    ap.add_argument("corpus")
    ap.add_argument("query")
    ap.add_argument("--top", type=int, default=8, help="passages to return")
    ap.add_argument("--width", type=int, default=160, help="max characters per result")
    args = ap.parse_args()

    docs = load_docs(args.corpus)
    if not docs:
        print("The corpus is empty.")
        return

    doc_toks = [tokenize(t) for _, t in docs]
    n = len(docs)
    df = Counter()
    for toks in doc_toks:
        df.update(set(toks))
    idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}
    total = sum(len(t) for t in doc_toks)
    avgdl = total / n if total else 1.0

    postings = defaultdict(list)
    for idx, toks in enumerate(doc_toks):
        for w, c in Counter(toks).items():
            postings[w].append((idx, c))

    q_toks = tokenize(args.query)
    if not q_toks:
        print("The query has no searchable words.")
        return

    scores = defaultdict(float)
    for w in set(q_toks):
        if w not in postings:
            continue
        w_idf = idf[w]
        for idx, tf in postings[w]:
            dl = len(doc_toks[idx])
            scores[idx] += w_idf * tf * (K1 + 1) / (tf + K1 * (1 - B + B * dl / avgdl))

    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[: args.top]
    if not ranked:
        print("No relevant passages. Try more common wording, or separate keywords.")
        return

    print(f"-- ranked by relevance, {len(scores)} matching passages --")
    for rank, (idx, score) in enumerate(ranked, 1):
        lineno, text = docs[idx]
        if len(text) > args.width:
            text = text[: args.width] + "…"
        print(f"\n#{rank}  score={score:.2f}  line {lineno}")
        print(text)


if __name__ == "__main__":
    main()