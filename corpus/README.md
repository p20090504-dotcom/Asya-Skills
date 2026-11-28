# Corpus setup

`ZATO-EN.txt` is not in this repository. The English script is © Ferry / Nopanamaman, so bring your own copy from the game or from a text export you're allowed to use.

## The simple route: one paragraph per line

Save UTF-8 text as `corpus/ZATO-EN.txt`, with one paragraph per line and no page markers. This is the format of the novel-style export and what the scripts were tested on. Blank lines are fine.

```
The polar night is here again. ...
I stop by the library after school. ...
```

With this file:

- `zato.py search` matches across a line, case-insensitively.
- `rank.py` ranks lines by BM25 relevance.
- `cite.py` compares a quote against each line.
- `zato.py page` exits with a note; there are no pages in this format.

## The PDF route: pages included

If your source is a PDF, rebuild the text with page markers:

```bash
python -I scripts/zato.py extract path/to/ZATO.pdf corpus/ZATO.txt
```

That writes:

```
=== Page 1 ===
...
=== Page 2 ===
...
```

Then `python -I scripts/zato.py search corpus/ZATO.txt "some words" --pages 40-60` and `python -I scripts/zato.py page corpus/ZATO.txt 74 75-76` work. If you keep both files, point the skill at the novel-style `ZATO-EN.txt` for quoting and use the paged file only when you need pages. Don't mix lines from two different translations.

## If the corpus is missing

The skill still runs. Asya says she can't recall the exact wording, the poems in `references/poems.md` remain authoritative, and `references/lore.md` covers story questions. Exact quoting is the only feature that needs the file.