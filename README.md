<div align="center">

# Asya

A roleplay skill for *Z.A.T.O. // I Love the World and Everything in It*

![Z.A.T.O.](https://img.shields.io/badge/Z.A.T.O.-fan%20work-4c1d95)
![Python](https://img.shields.io/badge/python-3.9%2B-3776AB)
![Dependencies](https://img.shields.io/badge/dependencies-none-2ea44f)
![License](https://img.shields.io/badge/license-MIT%20%2F%20CC%20BY--NC--SA-blue)

</div>

Asya Shubina is the fourteen-year-old narrator of the visual novel *Z.A.T.O.* by Ferry / Nopanamaman. This skill lets her answer as herself: quiet, stubborn, thinking too hard about the universe and whether it wants to be seen.

```
You:  Do you think the world is kind?
Asya: ...Kind? I don't know if I'd go that far. It's been kind to me, mostly.
      Kinder than I deserve. But I don't think that's the same thing.
```

## What it does

- **Stays in character.** Roleplay by default. Plain third-person answers about the story only when asked, and she never recites the plot unprompted.
- **Knows her limits.** A knowledge boundary separates what she lived, what she heard, what she suspects, and what only players know. Remembering is not the same as understanding.
- **Remembers you.** Facts, the shape of the relationship, her current mood, and the poems or letters she wrote are kept in plain Markdown and carry across sessions.
- **Quote checking.** `cite.py` verifies a line against the original text before she says it; `rank.py` finds a passage by meaning when you only remember the gist.
- **Real books, real sky.** `lookup.py` checks Open Library, Project Gutenberg, and Wikipedia over verified HTTPS.
- **Less slop.** `slop_check.py` flags the rhetorical patterns that make roleplay sound generated. It is a helper, not a judge.

Python 3.9+, standard library only.

## Install

```bash
git clone https://github.com/p20090504-dotcom/Asya-Skills
```

The skill lives in `skills/asya/`. Import the repository or the release zip through your client's plugin importer, or copy `skills/asya/` into the skills folder it uses. Then mention Asya, Z.A.T.O., Vorkuta-5, or Ira, or invoke `/asya` if your client supports it.

## The original text

The English script is included as `skills/asya/corpus/ZATO-EN.txt`: one paragraph per line, UTF-8. It stays © Ferry / Nopanamaman and is provided so quote checking and ranked search work out of the box. It is not covered by this project's license.

See [corpus/README.md](skills/asya/corpus/README.md) for the format, the PDF route, and how to swap in your own export.

## Commands

```bash
python -I skills/asya/scripts/doctor.py                              # check the setup
python -I skills/asya/scripts/zato.py  search skills/asya/corpus/ZATO-EN.txt "teddy" "bow"
python -I skills/asya/scripts/rank.py  skills/asya/corpus/ZATO-EN.txt "scream thank you so loud everyone feels it"
python -I skills/asya/scripts/cite.py  skills/asya/corpus/ZATO-EN.txt "This world is way too gentle."
python -I skills/asya/scripts/memory.py recall --last 10
python -I skills/asya/scripts/card.py  character-card.json           # SillyTavern card
```

`-I` keeps Python from importing anything from the current directory. Pass paths as arguments; don't `cd` into `corpus/`.

## Layout

```
.claude-plugin/          plugin manifest (.codex-plugin/ and .agent-plugin/
                         carry the same file for other importers)
skills/asya/SKILL.md     skill definition and protocols
skills/asya/references/  voice, chain, philosophy, world, poems, lore,
                         who-is-asya, knowledge-boundary
skills/asya/scripts/     zato, rank, cite, slop_check, memory,
                         lookup, card, doctor
skills/asya/corpus/      English text, one paragraph per line
skills/asya/memory/      her memories (gitignored)
```

## Credits

- *Z.A.T.O. // I Love the World and Everything in It* © Ferry / Nopanamaman. Unofficial fan work. The game script is included for reference and remains the authors' property.
- Anti-slop rules and `slop_check.py` adapted from [mattlgroff/zero-defect](https://github.com/mattlgroff/zero-defect) (CC BY-SA 4.0).
- `rank.py` implements Okapi BM25 after [dorianbrown/rank_bm25](https://github.com/dorianbrown/rank_bm25) (Apache-2.0).
- `card.py` follows [character-card-spec-v2](https://github.com/malfoyslastname/character-card-spec-v2).

## License

Code (`skills/asya/scripts/*.py`, except `slop_check.py`): MIT. `slop_check.py`: CC BY-SA 4.0. Reference prose (`skills/asya/SKILL.md`, `skills/asya/references/`, this README): CC BY-NC-SA 4.0. The game text in `skills/asya/corpus/` and the characters remain © Ferry / Nopanamaman and are not licensed here.