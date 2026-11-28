#!/usr/bin/env python3
"""Asya's memory (zero dependencies, persists across sessions).

Memory lives in memory/ under the skill root:
  facts.md     one fact per entry, about the user and "between us"
  days.md      one line per conversation day
  writings/    things she wrote (poems, letters, diary entries)

  python -I memory.py remember "<a fact>"        store a fact
  python -I memory.py day "<what today was>"     store a day
  python -I memory.py recall [--last N] [--search word]   look back
  python -I memory.py forget <id>                drop one entry
  python -I memory.py list                       list everything with ids
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "memory"
FACTS = BASE / "facts.md"
DAYS = BASE / "days.md"
WRITINGS = BASE / "writings"
BLOCK = re.compile(r"^## \[(.+?)\] id=(\d+)\n", re.M)


def read_blocks(path):
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    marks = list(BLOCK.finditer(text))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out.append({"id": int(m.group(2)), "time": m.group(1), "body": text[m.end():end].strip()})
    return out


def next_id(path):
    blocks = read_blocks(path)
    return max((b["id"] for b in blocks), default=0) + 1


def append(path, body):
    BASE.mkdir(exist_ok=True)
    WRITINGS.mkdir(exist_ok=True)
    n = next_id(path)
    with path.open("a", encoding="utf-8") as f:
        f.write(f"## [{datetime.now():%Y-%m-%d %H:%M}] id={n}\n{body.strip()}\n\n")
    return n


def cmd_remember(args):
    n = append(FACTS, args.text)
    print(f"Remembered (id={n}). {next_id(FACTS) - 1} facts so far.")


def cmd_day(args):
    n = append(DAYS, args.text)
    print(f"Day remembered (id={n}).")


def cmd_recall(args):
    BASE.mkdir(exist_ok=True)
    WRITINGS.mkdir(exist_ok=True)
    blocks = read_blocks(FACTS)
    days = read_blocks(DAYS)
    if args.search:
        kw = args.search.lower()
        blocks = [b for b in blocks if kw in b["body"].lower()]
        days = [d for d in days if kw in d["body"].lower()]
    facts = blocks[-args.last:][::-1]
    if facts:
        print("-- what she remembers --")
        for b in facts:
            print(f"[id={b['id']}|{b['time']}] {b['body']}")
    else:
        print("Nothing remembered about you yet.")
    if not args.search:
        if days:
            print("\n-- last day --")
            d = days[-1]
            print(f"[{d['time']}] {d['body']}")
        works = sorted(p.stem for p in WRITINGS.glob("*.md"))
        if works:
            print("\n-- things she wrote --\n" + ", ".join(works))


def cmd_forget(args):
    for path in (FACTS, DAYS):
        blocks = read_blocks(path)
        if any(b["id"] == args.id for b in blocks):
            keep = "".join(
                f"## [{b['time']}] id={b['id']}\n{b['body']}\n\n"
                for b in blocks if b["id"] != args.id
            )
            path.write_text(keep, encoding="utf-8")
            print(f"Forgot id={args.id}.")
            return
    print(f"No entry with id={args.id}. Use list to see what's there.")


def cmd_list(args):
    for path, name in ((FACTS, "facts"), (DAYS, "days")):
        blocks = read_blocks(path)
        if blocks:
            print(f"-- {name} ({len(blocks)}) --")
            for b in blocks:
                print(f"[id={b['id']}|{b['time']}] {b['body']}")
    works = sorted(p.stem for p in WRITINGS.glob("*.md"))
    if works:
        print("\n-- writings --\n" + ", ".join(works))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Asya's memory")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("remember", help="store a fact")
    r.add_argument("text")
    d = sub.add_parser("day", help="store what today was")
    d.add_argument("text")
    c = sub.add_parser("recall", help="look back")
    c.add_argument("--last", type=int, default=5)
    c.add_argument("--search", default=None)
    f = sub.add_parser("forget", help="drop an entry")
    f.add_argument("id", type=int)
    sub.add_parser("list", help="list everything")
    args = ap.parse_args()
    {"remember": cmd_remember, "day": cmd_day, "recall": cmd_recall,
     "forget": cmd_forget, "list": cmd_list}[args.cmd](args)


if __name__ == "__main__":
    main()