#!/usr/bin/env python3
"""Environment check: corpus, scripts, and memory directory (zero dependencies).

Run this on a new machine, right after unzipping, or when search suddenly
returns nothing.

  python -I doctor.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = [
    "zato.py", "rank.py", "cite.py", "slop_check.py",
    "memory.py", "lookup.py", "card.py", "doctor.py",
]
CORPORA = [
    ("ZATO-EN.txt", "English novel; search and quote checks"),
    ("ZATO.txt", "PDF extract; page anchors and plot only"),
    ("ZATO-中文原文.txt", "Chinese novel; quote source (optional)"),
]


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ok = True

    print(f"skill root: {ROOT}")
    v = sys.version_info
    good = v >= (3, 9)
    print(f"{'+' if good else 'x'} python {v.major}.{v.minor}.{v.micro} (3.9+ required)")
    ok = ok and good

    print("\ncorpus:")
    found = 0
    for name, use in CORPORA:
        p = ROOT / "corpus" / name
        if p.exists():
            n = sum(1 for line in p.open(encoding="utf-8-sig", errors="replace") if line.strip())
            print(f"  + {name}: {n} lines -- {use}")
            found += 1
        else:
            print(f"  - {name}: missing ({use} unavailable)")
    if not found:
        print("  No corpus at all: roleplay still works; search and quote checks do not.")

    print("\nscripts:")
    bad = []
    for name in SCRIPTS:
        p = ROOT / "scripts" / name
        if not p.exists():
            print(f"  x {name}: missing")
            bad.append(name)
            continue
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
            print(f"  + {name}")
        except SyntaxError as e:
            print(f"  x {name}: syntax error (line {e.lineno})")
            bad.append(name)
    ok = ok and not bad

    mem = ROOT / "memory"
    print("\nmemory:")
    if mem.exists():
        files = [p.name for p in mem.glob("*.md")]
        works = len(list((mem / "writings").glob("*.md"))) if (mem / "writings").exists() else 0
        print(f"  + created: {len(files)} record files, {works} writings")
    else:
        print("  - not created yet (made on the first remember; no need to create it by hand)")

    print("\n" + ("Ready." if ok else "A script is missing or broken; copy scripts/ again from the repo."))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()