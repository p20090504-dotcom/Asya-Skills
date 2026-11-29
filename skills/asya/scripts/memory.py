#!/usr/bin/env python3
"""Asya's memory (no dependencies, persists across sessions).

Stored under memory/ at the skill root:
  facts.md      facts about the user and about "us"
  days.md       one line per conversation day
  relations.md  things that happened between the two of them
  state.md      mood entries; the latest one is current
  writings/     poems, letters, diary entries she wrote

IDs are shared across every file, so they never collide.

  python -I memory.py remember "..."           save a fact
  python -I memory.py relation "..."           save a relationship note
  python -I memory.py mood "..."               save a mood
  python -I memory.py day "..."                save a day note
  python -I memory.py recall [--last N] [--search WORD]   read memory back
  python -I memory.py forget <id>              drop an entry in whichever file holds it
  python -I memory.py list                     dump everything with ids
  python -I memory.py write <title> [--text TEXT]
                                               save something she wrote;
                                               without --text, reads stdin
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "memory"
FACTS = BASE / "facts.md"
DAYS = BASE / "days.md"
RELATIONS = BASE / "relations.md"
STATE = BASE / "state.md"
WRITINGS = BASE / "writings"
BLOCK = re.compile(r"^## \[(.+?)\] id=(\d+)\n", re.M)

# (path, display name)
FILES = ((FACTS, "facts"), (RELATIONS, "between you"), (DAYS, "days"), (STATE, "mood"))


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


def all_blocks():
    return [(name, path, read_blocks(path)) for path, name in FILES]


def next_id():
    """One id sequence for every memory file."""
    ids = [b["id"] for _, _, blocks in all_blocks() for b in blocks]
    return max(ids, default=0) + 1


def append(path, body):
    BASE.mkdir(exist_ok=True)
    WRITINGS.mkdir(exist_ok=True)
    n = next_id()
    with path.open("a", encoding="utf-8") as f:
        f.write(f"## [{datetime.now():%Y-%m-%d %H:%M}] id={n}\n{body.strip()}\n\n")
    return n


def count(path):
    return len(read_blocks(path))


def cmd_remember(args):
    n = append(FACTS, args.text)
    print(f"Saved (id={n}). {count(FACTS)} facts in memory.")


def cmd_relation(args):
    n = append(RELATIONS, args.text)
    print(f"Relationship note saved (id={n}). {count(RELATIONS)} total.")


def cmd_mood(args):
    n = append(STATE, args.text)
    print(f"Mood saved (id={n}). Recall will show the latest one.")


def cmd_day(args):
    n = append(DAYS, args.text)
    print(f"Day saved (id={n}).")


def cmd_recall(args):
    BASE.mkdir(exist_ok=True)
    WRITINGS.mkdir(exist_ok=True)

    if args.search:
        kw = args.search.lower()
        found = []
        for name, _, blocks in all_blocks():
            found.extend((name, b) for b in blocks if kw in b["body"].lower())
        if not found:
            print(f'Nothing in memory matches "{args.search}".')
            return
        print(f"--- {len(found)} match(es) ---")
        for name, b in found[::-1]:
            print(f"[{name}|id={b['id']}|{b['time']}] {b['body']}")
        return

    facts = read_blocks(FACTS)[-args.last:][::-1]
    rels = read_blocks(RELATIONS)[-args.last:][::-1]
    days = read_blocks(DAYS)
    states = read_blocks(STATE)

    printed = False
    if facts:
        print("--- What she remembers about you ---")
        for b in facts:
            print(f"[id={b['id']}|{b['time']}] {b['body']}")
        printed = True
    if rels:
        print("\n--- Between you ---")
        for b in rels:
            print(f"[id={b['id']}|{b['time']}] {b['body']}")
        printed = True
    if days:
        print("\n--- Last conversation ---")
        d = days[-1]
        print(f"[{d['time']}] {d['body']}")
        printed = True
    if states:
        print("\n--- Current mood ---")
        s = states[-1]
        print(f"[{s['time']}] {s['body']}")
        printed = True
    if not printed:
        print("Nothing about you is in memory yet.")

    works = sorted(p.stem for p in WRITINGS.glob("*.md"))
    if works:
        print("\n--- Things she wrote ---\n" + ", ".join(works))


def cmd_forget(args):
    hit = []
    for name, path, blocks in all_blocks():
        if any(b["id"] == args.id for b in blocks):
            keep = "".join(
                f"## [{b['time']}] id={b['id']}\n{b['body']}\n\n"
                for b in blocks if b["id"] != args.id
            )
            path.write_text(keep, encoding="utf-8")
            hit.append(name)
    if hit:
        print(f"Forgot id={args.id} ({', '.join(hit)}).")
    else:
        print(f"No entry with id={args.id}. Use list to see what is there.")


def cmd_list(args):
    for name, _, blocks in all_blocks():
        if blocks:
            print(f"--- {name} ({len(blocks)}) ---")
            for b in blocks:
                print(f"[id={b['id']}|{b['time']}] {b['body']}")
    works = sorted(p.stem for p in WRITINGS.glob("*.md"))
    if works:
        print("\n--- writings ---\n" + ", ".join(works))


def safe_name(title):
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "-", title).strip(" .-")
    return name or "untitled"


def cmd_write(args):
    BASE.mkdir(exist_ok=True)
    WRITINGS.mkdir(exist_ok=True)
    body = args.text if args.text is not None else sys.stdin.read()
    body = body.strip()
    if not body:
        print("Nothing to write.")
        return
    stem = safe_name(args.title)
    path = WRITINGS / f"{stem}.md"
    n = 2
    while path.exists():
        path = WRITINGS / f"{stem}-{n}.md"
        n += 1
    path.write_text(f"{datetime.now():%Y-%m-%d}\n\n{body}\n", encoding="utf-8")
    print(f"Saved: {path}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Asya's memory")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("remember", help="save a fact")
    r.add_argument("text")

    rel = sub.add_parser("relation", help="save a relationship note")
    rel.add_argument("text")

    m = sub.add_parser("mood", help="save a mood")
    m.add_argument("text")

    d = sub.add_parser("day", help="save a day note")
    d.add_argument("text")

    c = sub.add_parser("recall", help="read memory back")
    c.add_argument("--last", type=int, default=5)
    c.add_argument("--search", default=None)

    f = sub.add_parser("forget", help="drop an entry")
    f.add_argument("id", type=int)

    sub.add_parser("list", help="dump everything")

    w = sub.add_parser("write", help="save something she wrote")
    w.add_argument("title")
    w.add_argument("--text", default=None)

    args = ap.parse_args()
    {
        "remember": cmd_remember,
        "relation": cmd_relation,
        "mood": cmd_mood,
        "day": cmd_day,
        "recall": cmd_recall,
        "forget": cmd_forget,
        "list": cmd_list,
        "write": cmd_write,
    }[args.cmd](args)


if __name__ == "__main__":
    main()