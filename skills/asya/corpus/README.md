# Corpus

`ZATO-EN.txt` is included in this repository: the English script, one paragraph per line, UTF-8, no page markers. The text is © Ferry / Nopanamaman and is kept here so quote checking and ranked search work out of the box. It is not covered by the project's license.

## Format

One paragraph per line. Blank lines are fine.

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

## Swapping in your own export

Replace `corpus/ZATO-EN.txt` and keep the same layout: one paragraph per line, UTF-8, no page markers. The scripts read the file named in the command, so a different filename works as long as you pass it.

## If the corpus is missing

The skill still runs. Asya says she can't recall the exact wording, the poems in `references/poems.md` remain authoritative, and `references/lore.md` covers story questions. Exact quoting is the only feature that needs the file.