#!/usr/bin/env python3
"""Web lookup helper (zero dependencies, standard library only).

Asya's books are real (Camus, Bulychev...), and the Sun really is a yellow
dwarf. When a question turns on "what does the book say" or "is this fact
right," check before speaking. These endpoints are public and need no key. If
a lookup fails, retry with different words, or say plainly that you couldn't
find it.

  python -I lookup.py book <query>   books (Open Library + Project Gutenberg)
  python -I lookup.py wiki <query>   encyclopedia (English Wikipedia, Russian fallback)
  python -I lookup.py all <query>    both

Output is compact text; --limit controls how many results (default 3).
TLS certificates are verified strictly. A broken chain produces a clear error;
add --insecure only when you know what you are doing (it drops
man-in-the-middle protection).
"""
import argparse
import json
import ssl
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "asya-skill-lookup/1.0 (personal roleplay skill; contact: local)"}
TIMEOUT = 10
ALLOW_INSECURE = False


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        if ALLOW_INSECURE:
            ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except ssl.SSLCertVerificationError as e:
        if ALLOW_INSECURE:
            raise
        raise RuntimeError(
            "TLS certificate verification failed. Fix the system root store or proxy; "
            "only add --insecure if you accept the man-in-the-middle risk. Original error: " + str(e)
        ) from e


def cmd_book(query, limit):
    shown = False
    try:
        q = urllib.parse.quote(query)
        url = (
            "https://openlibrary.org/search.json?q=" + q
            + f"&limit={limit}&fields=title,author_name,first_publish_year,subject"
        )
        data = fetch_json(url)
        for d in data.get("docs", [])[:limit]:
            authors = ", ".join((d.get("author_name") or ["?"])[:2])
            subj = ", ".join((d.get("subject") or [])[:5])
            print(f"[Open Library] {d.get('title')}: {authors}, {d.get('first_publish_year', '?')}"
                  + (f" | subjects: {subj}" if subj else ""))
            shown = True
    except Exception as e:
        print(f"[Open Library] lookup failed: {e}")
    try:
        q = urllib.parse.quote(query)
        url = f"https://gutendex.com/books?search={q}"
        data = fetch_json(url)
        for b in data.get("results", [])[:limit]:
            authors = ", ".join(a["name"] for a in b.get("authors", [])[:2]) or "?"
            langs = ", ".join(b.get("languages", [])[:2])
            print(f"[Gutenberg] {b.get('title')}: {authors} (#{b.get('id')}, {langs}); "
                  f"full text at gutenberg.org/files/{b.get('id')}/{b.get('id')}-0.txt")
            shown = True
    except Exception as e:
        print(f"[Gutenberg] lookup failed: {e}")
    if not shown:
        print("No hits. Try different words (the English or original title works best).")


def wiki_extract(lang, title):
    q = urllib.parse.quote(title)
    url = (
        f"https://{lang}.wikipedia.org/w/api.php?action=query&prop=extracts"
        f"&exintro&explaintext&redirects=1&format=json&titles={q}"
    )
    data = fetch_json(url)
    pages = data.get("query", {}).get("pages", {})
    for _, p in pages.items():
        ext = p.get("extract")
        if ext:
            return p.get("title"), ext
    return None, None


def cmd_wiki(query, limit):
    for lang in ("en", "ru"):
        try:
            q = urllib.parse.quote(query)
            surl = (
                f"https://{lang}.wikipedia.org/w/api.php?action=query&list=search"
                f"&srsearch={q}&format=json&srlimit={limit}"
            )
            data = fetch_json(surl)
            hits = [h["title"] for h in data.get("query", {}).get("search", [])]
            if not hits:
                continue
            for t in hits[:limit]:
                title, ext = wiki_extract(lang, t)
                if ext:
                    print(f"[Wikipedia/{lang}] {title}: {ext[:400]}{'...' if len(ext) > 400 else ''}")
            return
        except Exception as e:
            print(f"[Wikipedia/{lang}] lookup failed: {e}")


def main():
    global ALLOW_INSECURE
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Asya's web lookup helper")
    ap.add_argument("cmd", choices=["book", "wiki", "all"])
    ap.add_argument("query")
    ap.add_argument("--limit", type=int, default=3)
    ap.add_argument("--insecure", action="store_true", help="skip TLS certificate checks (unsafe)")
    args = ap.parse_args()
    ALLOW_INSECURE = args.insecure
    if args.cmd in ("book", "all"):
        cmd_book(args.query, args.limit)
    if args.cmd in ("wiki", "all"):
        if args.cmd == "all":
            print()
        cmd_wiki(args.query, args.limit)


if __name__ == "__main__":
    main()