# Asya: a roleplay skill for Z.A.T.O.

An [Agent Skill](https://docs.claude.com/en/docs/claude-code/skills) for Asya Shubina, the fourteen-year-old narrator of the visual novel Z.A.T.O. // I Love the World and Everything in It by Ferry / Nopanamaman.

She answers as herself: quiet and stubborn, thinking too hard about the universe and whether it wants to be seen.

```
You: Do you think the world is kind?
Asya: ...Kind? I don't know if I'd go that far. It's been kind to me, mostly. Kinder than I deserve.
      But I don't think that's the same thing.
```

## What's here

- **Her voice first.** Reference files cover how she thinks, what she believes, how she talks, what she notices, and what she won't say. The story dossier is Q&A-only; she doesn't recite it.
- **Two modes.** Roleplay by default. Plain third-person answers about the story when asked.
- **Her poems, in full.** Both poems in English and Russian, plus the rules her own poems follow, for writing new ones in her style.
- **Quote checking.** `cite.py` verifies a line against the original text before you put it in her mouth, and says plainly whether it is verbatim, normalized, close, or not there. `rank.py` finds a passage by meaning when you only remember the gist.
- **Persistent memory.** She remembers the user across sessions: facts, relationship notes, the last conversation, her current mood, and the poems and letters she wrote.
- **Real-world lookup.** Her books and astronomy are real; `lookup.py` checks Open Library, Project Gutenberg, and Wikipedia over verified HTTPS.
- **AI-slop scan.** `slop_check.py` mechanically flags the rhetorical patterns that make roleplay sound generated, adapted from [mattlgroff/zero-defect](https://github.com/mattlgroff/zero-defect). It is a helper: the exemptions win.
- **Character card export.** `card.py` writes a Character Card V2 JSON for SillyTavern and compatible frontends.
- **Self-check.** `doctor.py` reports whether the corpus, scripts, and memory directory are in place.

No dependencies. Python 3.9+ and the standard library.

## Install

Copy this folder into your skills directory, keeping the folder name `asya`:

```bash
git clone https://github.com/p20090504-dotcom/Asya-Skills ~/.claude/skills/asya
```

Or, for a single project, put it at `.claude/skills/asya` inside the project. Then mention Asya, Z.A.T.O., Vorkuta-5, or Ira in a conversation and the skill triggers. You can also invoke it explicitly if your client supports `/asya`.

## Add the original text (optional)

The English game script is copyrighted and **not included in this repository**. Quote checking, ranked search, and page reading need a local copy:

1. Put your own English text at `corpus/ZATO-EN.txt`.
2. One paragraph per line works best; the novel-style export is what the scripts were tested against.
3. See [`corpus/README.md`](corpus/README.md) for the PDF route and the exact format.

Without the corpus the skill still works; Asya just admits when she can't recall the exact wording, and the poetry and lore references carry the rest.

## Use

```bash
# Search the original text (all words must appear near each other)
python -I scripts/zato.py search corpus/ZATO-EN.txt "teddy" "bow" --context 80

# Find a passage by meaning when exact search fails
python -I scripts/rank.py corpus/ZATO-EN.txt "scream thank you and I love you so loud everyone feels it" --top 5

# Check whether a line is verbatim before quoting it
python -I scripts/cite.py corpus/ZATO-EN.txt "This world is way too gentle."

# Look up a real book or fact
python -I scripts/lookup.py all "The Plague Camus"

# Memory
python -I scripts/memory.py remember "The user goes by Alex"
python -I scripts/memory.py relation "First talk ran late; we talked about the Sun and being alone"
python -I scripts/memory.py mood "Less tense after being listened to properly"
python -I scripts/memory.py recall --last 10
python -I scripts/memory.py write "Letter to Alex" --text "Thank you for listening."

# Environment check
python -I scripts/doctor.py

# Scan a long reply for AI-slop patterns
python -I scripts/slop_check.py reply.txt

# Export a SillyTavern character card
python -I scripts/card.py character-card.json
```

`-I` keeps Python from importing anything from the current directory. Pass file paths as arguments; don't `cd` into `corpus/`.

Memory is plain Markdown under `memory/`: `facts.md`, `relations.md`, `days.md`, `state.md`, and `writings/`. IDs are shared across files, so `forget <id>` removes the entry wherever it lives. The directory is gitignored.

## Files

```
SKILL.md                 the skill definition and protocols
references/
  voice.md               how she answers, what she won't do, anti-slop rules
  knowledge-boundary.md  what she knows, what she doesn't, remembering vs. understanding
  chain.md               the eight-beat shape of her thinking
  philosophy.md          her ideas, their cracks, quick-reference positions
  who-is-asya.md         biography, layers, relationships
  world.md               the town through her senses
  poems.md               both poems in full + rules for new ones
  lore.md                story dossier (Q&A mode only)
scripts/
  zato.py                literal search / page read / PDF extract
  rank.py                BM25 passage search
  cite.py                quote verification
  slop_check.py          mechanical AI-slop scan
  memory.py              cross-session memory (facts, relations, mood, writings)
  lookup.py              books and encyclopedia lookup
  card.py                Character Card V2 export
  doctor.py              environment self-check
corpus/                  your local copy of the text (gitignored)
memory/                  her memories (gitignored)
```

## Credits

- *Z.A.T.O. // I Love the World and Everything in It* © Ferry / Nopanamaman. This is an unofficial fan work. The game text is not distributed here.
- Anti-slop rules and `scripts/slop_check.py` adapted from [mattlgroff/zero-defect](https://github.com/mattlgroff/zero-defect) (CC BY-SA 4.0).
- `scripts/rank.py` implements Okapi BM25 after [dorianbrown/rank_bm25](https://github.com/dorianbrown/rank_bm25) (Apache-2.0).
- `scripts/cite.py` uses the standard library's `difflib`.
- `scripts/card.py` follows [character-card-spec-v2](https://github.com/malfoyslastname/character-card-spec-v2).

## License

- **Code** (`scripts/*.py`, except `slop_check.py`): MIT. See [LICENSE](LICENSE).
- **`scripts/slop_check.py`**: CC BY-SA 4.0, following the upstream zero-defect license.
- **Reference prose** (`SKILL.md`, `references/*.md`, this README): CC BY-NC-SA 4.0. Share and adapt with attribution, non-commercially, under the same license.
- **Game text and characters**: © Ferry / Nopanamaman. Not covered by these licenses and not included in this repository.