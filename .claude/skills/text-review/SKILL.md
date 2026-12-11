---
name: text-review
description: Review player-visible or world-record prose (place records, quest rows, text strings, dialogue) before commit. Cheap `reader` agents, never the writer, read every sentence against the writing rules; the writer rewrites each flagged section whole; the prose linter catches only the mechanical faults. Run by the agent that owns the change.
---

# Text review

In the quest path ([quest-system](../quest-system/SKILL.md)) this follows dialogue-write and comes before the intent check (dialogue-write section 6); its truth reader runs again once the quest is built.

Who does what:
- **The reader judges.** Text is reviewed by cheap `reader` agents (their model is in `.claude/agents/reader.md`),
  each given the writing rules whole and a slice of the text, reading every sentence as an editor. A reader is never
  the writer. Every rule that needs judgement (personification, figurative keep and hold, a thing that means, nouns
  butting together, the bare sale, passive for the actor, "and" for "but", closers, compression, register) is the
  reader's.
- **The linter is for the very basic things.** `.claude/skills/dialogue-write/lint.py` catches mechanical faults (a
  banned word, a non-ASCII mark, "you" in a record, a counted distance, a sentence over 150 characters) and gives the
  reader a list of places to look first. It never stands in for a reader.
- **The writer rewrites.** Each flagged section goes back to an Opus writer (the one who owns the text: the place's
  agent, the person's dialogue writer, the quest writer), who rewrites the whole section, never only the flagged
  sentence, keeping every fact, name, number, lore claim, statement tier and source.

## Steps

1. **The rules.** Make one rules file for the readers: the "People and talk" section of
   [owner-bar](../../../story/design/owner-bar.md) whole (each bullet that states a writing rule ends with the ids
   of its bans), [style-core](../../../story/design/text/style-core.md) whole, and for dialogue the culture register
   and the `review` entries of `.claude/skills/dialogue-write/bans.yaml` whole (rule, bad, good), each checked by id:
   a reader's report row names the id it found. Head it with the register of the text (records are reference prose,
   a UESP page; dialogue is the speaker's) and with any example the owner gave of the fault in hand.
2. **The slices.** Give each reader a fixed slice it can read whole (about 50,000 characters), each field or line
   with its key and the linter's hits beside it. Place, region and culture records:
   `python3 -m tools.newworld.prose_lint --dump FILE` lists every prose field by key, and `--all --out FILE` gives
   the linter's hits. Dialogue is read as a table from the database, one row per line with its speaker, place, stage
   window, prompt, reply topics and `sets`, grouped by place, in the order a player meets it. Launch every reader in
   one message.
3. **The read.** Each reader writes one row per fault to its report: the key, the failing sentence verbatim, the
   rule, the reason. For dialogue and journal text the brief adds:
   - a question or demand put to the player with no reply topic listed beside the line;
   - an offer, hand-over or promise with no `sets` listed beside the line;
   - a fact two speakers of the same place and stage window both state;
   - a noun for a place, prop or scene that is not in the quest's hosts and things;
   - a pronoun that disagrees with the person's listed sex; a person named by role where a name is listed;
   - a prompt that is a bare label, not a sentence the player would say;
   - a sentence that does not parse on a slow read (a verb doubled, a referent missing);
   - a squeezed sentence: read with only the sentence before it, a stranger cannot say who does what to whom and why
     ("I carry for them": what, from where, for whom, for what pay);
   - two clauses joined by a comma and "and" (the linter's B42 finds most; the reader finds the rest).
3b. **The variety read** (dialogue). A second reader is given the whole of a place's talk at once, every speaker, and
   another the quests' lines across places, each read line by line, never by a count or a script. Each lists every
   distinctive phrase, image, sentence shape, opening or closing that recurs more often than a player would expect
   from different people, with every line that uses it. Ordinary English and names do not count. A third reader is
   given every line that explains one term a newcomer cannot know (the Owing, the Hist, the naheesh, the runners:
   `grep` the term over all talk, quest lines, journals and scenes) side by side, and lists any frame or closing
   sentence of the explanation ("That debt is an Owing") used by more than three speakers: most speakers use the word
   inside the telling, some never define it because their sentence already shows it, a few define it outright. Each
   use goes back to
   the writer, who rewrites it from what that speaker would say (their trade, mood, relation to the hearer and the
   facts), never by putting another stock phrase in its place; the reader reads the changed lines again and the round
   ends when no new phrase has become the common one.
4. **The truth reader** (quest and talker text, once the plugin is built). Read the forms back
   (`plugin.sh questform-read out/questform-read`), then per quest or settlement build the input with
   `python3 -m tools.argonia_world.truth_brief <quest id | settlement id> --out BRIEF.md`: every line, journal entry,
   objective (and a talker's stated trade) beside the surroundings sheet of its speaker and of each person or thing
   it names (`python3 -m tools.argonia_world.surroundings <ref or id>`). Spawn one fresh `reader` per quest or place,
   never the writer, all in one message, each told to read BRIEF.md and do what it asks. It writes
   `story/design/quests/review/truth/<quest>.md`: every claim the sheet does not support, each with the sheet's fact
   and a true rewrite. Fix each at its source, one way only: the line (through dialogue-write's change of a line),
   or, inside the quest ceiling's world edits, the placement. Note under each row how it was fixed, or why it stands.
5. **The rewrite.** Group the faults by section (a record's note, a person's topic) and send each group to the
   writer with the rules file. A person's service `detail` copies the place record's promise word for word, so a rewrite of either changes both in the same change. The writer rewrites each flagged section whole to every rule, varying the fix from
   one section to the next, and changes no fact; a sentence that cannot be put right without deciding a fact is
   listed for the lead. Records are written back through their source (`newworld/sources/research/`, then
   `~/.argonia/venv/bin/python -m tools.newworld.refresh`), never in a generated table. Some values are read from a
   record's words (a place's disposition from "wary of strangers" or "turns them away", its law from "ex-Imperial" or
   "Archwarden" in who has it, its wealth from trade words such as "merchant" or "toll"), so after the refresh compare
   `place_danger`, `place_law` and `place_wealth` with main: a value that moved is a fact that moved, and the wording is
   put back until it reads the same.
6. **The linter, last.** Dialogue: `python3 .claude/skills/dialogue-write/lint.py LINES.txt --race <race>`. Records:
   `python3 -m tools.newworld.prose_lint --base origin/main` (the lane check runs it on every changed record field).
   Fix every hard hit; do not re-run the readers after it. Text the owner reads (plans, reports, issue text) is
   linted with `--owner-facing` too; `owner_inbox.py` runs those warnings on every post and comment.
7. **Finish.** Report the fields read, the faults found and rewritten, the sections listed for others, and any
   doubts about facts. Commit by pathspec.
