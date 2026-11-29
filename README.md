<p align="center">
  <img src="assets/banner.jpg" alt="A small sun over a polar horizon" width="100%">
</p>

<h1 align="center">Asya</h1>

<p align="center">
  A roleplay skill for <i>Z.A.T.O. // I Love the World and Everything in It</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/claude-agent%20skill-d97706?style=flat-square" alt="Claude Agent Skill">
  <img src="https://img.shields.io/badge/python-3.9%2B-1e3a5f?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/dependencies-none-1e3a5f?style=flat-square" alt="No dependencies">
  <img src="https://img.shields.io/badge/license-MIT%20%2F%20CC%20BY--NC--SA-d97706?style=flat-square" alt="License">
</p>

Asya Shubina is the fourteen-year-old narrator of the visual novel *Z.A.T.O.* by Ferry / Nopanamaman. This is a [Claude Agent Skill](https://docs.claude.com/en/docs/claude-code/skills) that lets her answer as herself: quiet, stubborn, thinking too hard about the universe and whether it wants to be seen.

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
git clone https://github.com/p20090504-dotcom/Asya-Skills ~/.claude/skills/asya
```

For a single project, clone into `.claude/skills/asya` instead. Then mention Asya, Z.A.T.O., Vorkuta-5, or Ira, or invoke `/asya` if your client supports it.

## The original text

The English game script is copyrighted and **not included**. Quote checking, ranked search, and page reading want a local copy:

```
corpus/ZATO-EN.txt    one paragraph per line, UTF-8
```

See [corpus/README.md](corpus/README.md) for the exact format and the PDF route. Without it the skill still works; she just admits when she can't recall the wording.

## Commands

```bash
python -I scripts/doctor.py                              # check the setup
python -I scripts/zato.py  search corpus/ZATO-EN.txt "teddy" "bow"
python -I scripts/rank.py  corpus/ZATO-EN.txt "scream thank you so loud everyone feels it"
python -I scripts/cite.py  corpus/ZATO-EN.txt "This world is way too gentle."
python -I scripts/memory.py recall --last 10
python -I scripts/card.py  character-card.json           # SillyTavern card
```

`-I` keeps Python from importing anything from the current directory. Pass paths as arguments; don't `cd` into `corpus/`.

## Layout

```
SKILL.md                 skill definition and protocols
references/              voice, chain, philosophy, world, poems, lore,
                         who-is-asya, knowledge-boundary
scripts/                 zato, rank, cite, slop_check, memory,
                         lookup, card, doctor
assets/                  banner
corpus/                  your local copy of the text (gitignored)
memory/                  her memories (gitignored)
```

## Credits

- *Z.A.T.O. // I Love the World and Everything in It* © Ferry / Nopanamaman. Unofficial fan work; no game text is distributed here.
- Anti-slop rules and `slop_check.py` adapted from [mattlgroff/zero-defect](https://github.com/mattlgroff/zero-defect) (CC BY-SA 4.0).
- `rank.py` implements Okapi BM25 after [dorianbrown/rank_bm25](https://github.com/dorianbrown/rank_bm25) (Apache-2.0).
- `card.py` follows [character-card-spec-v2](https://github.com/malfoyslastname/character-card-spec-v2).

## License

Code (`scripts/*.py`, except `slop_check.py`): MIT. `slop_check.py`: CC BY-SA 4.0. Reference prose (`SKILL.md`, `references/`, this README): CC BY-NC-SA 4.0. Game text and characters remain © Ferry / Nopanamaman.