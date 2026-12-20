---
name: text-review
description: Review world-record prose (place records, people sources) before commit, and any text the owner asks to have reviewed. Dialogue, journal text and quest lines are not sent through it unless the owner asks for a review of them; they are written once by their writer (dialogue-write). When he asks, dialogue runs as a tool, one command per step - every line a build reads collected, exact repeats folded to one entry, read by Sonnet `reader` agents in batches, the flagged lines rewritten by Sonnet `dialogue-rewriter` agents in a few large batches, each rewrite applied to every copy, linted and the changed lines read again. Run by the agent that owns the change, as a small coordinator that never holds line text itself.
---

# Text review

**What comes here.** Record prose (place-research, place-people) is reviewed here before it lands. Dialogue, journal
text, quest lines and scenes are not: a person's lines are written once by their `dialogue-writer` from the brief,
which applies every writing rule as it writes and runs the code checks itself (dialogue-write sections 5 and 6), and
neither the quest path ([quest-system](../quest-system/SKILL.md)) nor talk-write sends them here. They come here only
when the owner asks for a review of named lines; then the dialogue steps and the truth reader below are the recipe.

## Who does what, on which model

- **The coordinator** is the agent that owns the change. It runs the tool's steps and starts the agents. It holds
  paths and counts only: it never reads a batch, a flag file or a rewrite into its own context. A line it must judge
  itself (a fact no one holds) is read alone, by its id.
- **Readers judge, two to a batch.** Sonnet `reader` agents, never the writer, each given the rules and one batch;
  every batch is read by two readers who do not see each other's rows, and only a fault both flag under the same rule
  is rewritten (one reader's flags alone vary two to three times between identical runs, measured on Gideon). Every rule that
  needs judgement (personification, figurative keep and hold, a thing that means, nouns butting together, passive for
  the actor, "and" for "but", closers, compression, register, variety) is the reader's.
- **Rewriters rewrite.** Sonnet `dialogue-rewriter` agents (`.claude/agents/dialogue-rewriter.md`), each given one
  large batch of flagged lines, by the rewrite step (step 5), which an explain-back fail also goes through. A person written whole from a brief is
  `dialogue-writer`'s (Opus), never a review's.
- **The linter is for the very basic things.** `.claude/skills/dialogue-write/lint.py` catches mechanical faults (a
  banned word, a digit in a spoken line, a debt in months, days spent "on" a thing, a comma and "and" used more than once by one person). It never stands in for
  a reader.
- **Each agent costs about a dollar to start**, so batches are large: a reader takes about 100 lines, a rewriter
  about 60 flagged lines; never a handful.

## Dialogue: the steps

Every step is `python3 -m tools.dialogue_review <step> --label <place or lane> [--round N] --tree <worktree>`. The
tool names the run folder, `~/.argonia/state/talk-review/<label>/` (or `--run DIR` under the worktree's `out/`; a
scratch folder is refused): it is the record of the review, kept until the work lands, with each round's files in
`rN/`. Each step prints counts and paths only and skips work whose output exists, so a run resumes where it stopped
(`status` shows each round's counts). Whoever owns the tree commits the talk files after each round's apply.

1. **collect**: every line a build step reads (talk tsvs, the quest lines and journals of the new world's quests,
   scenes) to `all.json`, each with its id, store, speaker and topic. Text nothing builds is not reviewed.
2. **fold**: exact repeats folded to one entry with the list of its copies (`folded.json`). Each text is read and
   rewritten once.
3. **batch-read** (`--round N --size 100 --knows FILE`): `rN/readKK.txt`, headed with every rule of
   `.claude/skills/dialogue-write/bans.yaml` by id and its text (its `review` bans, which only a reader can judge,
   among them), the place's player-knows list (`--knows`: the "What a
   new player knows" section of the place's briefs), the mandate to flag only by a listed rule, and the output
   template (`uNNNN | rule id | why`). Round 1 reads every folded entry; a later round reads only the entries the
   round before changed, as they now read (its `changed_map.json`). Start two `reader` agents per batch, all in one
   message, each told: read `story/design/owner-bar.md` "People and talk" whole, then every line of the batch as an
   editor, and write `rN/readKK.a.out` (the first) or `rN/readKK.b.out` (the second). For dialogue and journal text
   the rules include: a question to the player with no reply listed; an offer or hand-over with nothing set; a noun
   for a place or thing not in the quest's hosts and things; a pronoun against the person's sex; a prompt that is a
   bare label; a sentence that does not parse on a slow read; a squeezed sentence a stranger cannot follow with only
   the sentence before it; each is flagged under its rule id.
4. **The variety read and the explain-back read**, launched with round 1's readers so their finds go into the one
   rewrite.
   - The variety read: readers given whole sets side by side, read line by line, never by a script: a place's talk
     whole, every speaker, and the quests' lines across places (every distinctive phrase, image, opening or closing
     that recurs more often than a player would expect from different people); every line that explains one term a
     newcomer cannot know, `grep`ped over all stores (a frame or closing sentence used by more than three speakers);
     every line about an Owing (the same act told as a misdeed twice, or a misdeed told in exactly the same words
     twice; "days of labour" used by nearly everyone where other wordings would vary it; a frame used more than three
     times; numbers are not counted, the sentence table in `story/lore/topics/labour-and-bondage.md` §7 sets them).
     Two readers each, writing `r1/varietyKK.a.out` and `.b.out` rows in the same template, gathered with the batches.
   - The explain-back read, for every line that explains a concept with an approved explanation
     (`story/lore/concepts.json`: the Owing, a bought debt): list them as `id<TAB>concept`, then
     `explain-back --list FILE` writes `ebNN.txt`, each line with the line before it and the concept's questions
     (who decides, what is done, for whom, for how long, what ends it), never the answers. A Sonnet `reader` per
     batch answers from those two lines and the writing rules alone, no lore and no brief, marking each answer stated
     (quoting the words that say it plainly), inferred or missing. `explain-check` fails a line with any step inferred
     or missing, or a quote not in the text: a squeezed explanation. Its fails go to the rewrite with the missing
     questions, and the rewritten lines are read back the same way until all pass.
5. **gather** (`--round N`): `rN/flags.json`, the (entry, rule) pairs both readers flagged, and `rN/single.json`, those
   one reader alone flagged (never rewritten; listed for the lead at the end). It refuses a batch with only one
   reader's file. Then **batch-rewrite** (`--size 60`): `rN/rwKK.json`, each agreed entry with its text, speaker,
   topic and flags. Start one `dialogue-rewriter` per batch, all in one message. **The rewrite step**, which each
   rewriter follows: read owner-bar "People and talk" and dialogue-write section 4 with `bans.yaml` once; judge each
   flag, leaving a false one unchanged; otherwise write the whole line again, in that speaker's own way, so every
   fault is gone and every rule holds, varying the fix from line to line and never swapping in another stock phrase;
   change no fact, name, number, direction or intent and add none; a line that needs a fact no one holds is left and
   returned as SHORT with the fact wanted; write `{uNNNN: new line}` to `rN/rwKK.out.json`.
6. **apply** (`--round N`): every rewrite onto every copy of its entry, matched on the old text, so a row moved by
   another change is still found; a copy whose text has changed since collect is refused and listed. Writes
   `rN/changed.json` (each copy) and `rN/changed_map.json` (each entry, old and new: the next round's input).
7. **lint** (`--round N`): the linter over the changed lines, and the deploy check's quest-text check on them
   (`questtext.out`: a line that asks, "Tell me" or "Show me", with no reply declared, or opens "Here is" with no
   `gives`); every hard hit is fixed: the reply or `gives` declared where the quest has one, an allow row with its why
   in `story/data/quest_text_allow.json` where the line asks or hands nothing a topic answers, otherwise the line
   rewritten again. A line said twice in one stage's window (`python3 -m tools.argonia_world.echoes check`) is cured
   the same way, its allow row in `.claude/skills/dialogue-write/echoes.yaml`.
8. **verdict**: each round's entries read and agreed flags. Exit 3: read round N+1 (step 3 with `--round N+1`) and go
   round steps 3 to 7 again. Exit 0, the loop stops: the last round's agreed flags are none, or no fewer than the round
   before, so what is left is reader noise or a fact the brief lacks, never a rewording. It writes `left.json`, every
   flag still standing with its rule (agreed and one-reader), and the coordinator hands that file to the lead with the
   SHORT facts the rewriters asked for; a cure for a rule flagged again and again is a fact for the brief (talk-write),
   not another round.
9. **Once the text is in the stores**, for each changed place: `python3 -m tools.argonia_world.talk_names
   hearings --place P` and `talk_check --place P` (at most 8 responses an answer, 120 characters each);
   `python3 -m tools.questform.scenes check P`, a listener reader for each stale scene and `listen P S --pass`;
   `tooling/check_my_quests.sh` under `tooling/job_guard.sh` where a quest's lines changed.

## Records and other prose

- **The rules and slices.** One rules file: owner-bar "People and talk" whole and
  [style-core](../../../story/design/text/style-core.md), headed with the register (records are reference prose, a
  UESP page). `python3 -m tools.newworld.prose_lint --dump FILE` lists every prose field by key and `--all --out FILE`
  the linter's hits; readers take slices of about 50,000 characters, all launched in one message, and write one row
  per fault (key, sentence, rule, reason).
- **The rewrite.** The faults grouped by section go to a `dialogue-rewriter` by the rewrite step, the whole section
  rewritten. A person's service and a promise row refer to a give by its seq, so a give is
  rewritten in the record alone. Records are written back through their source (`newworld/sources/research/`, then
  `~/.argonia/venv/bin/python -m tools.newworld.refresh`), never in a generated table; after the refresh compare
  `place_danger`, `place_law` and `place_wealth` with main, and a value that moved is wording put back until it reads
  the same.
- **The linter, last**: `python3 -m tools.newworld.prose_lint --base origin/main`; text the owner reads also with
  `--owner-facing`.

## The truth reader (quest and talker text, once the plugin is built)

Read the forms back (`plugin.sh questform-read out/questform-read`), then per quest or settlement
`python3 -m tools.argonia_world.truth_brief <quest id | settlement id> --out BRIEF.md`. One fresh `reader` per
quest or place, all in one message, reads BRIEF.md and writes `story/design/quests/review/truth/<quest>.md`: every
claim its surroundings sheet does not support, with the sheet's fact and a true rewrite. Each is fixed at its source,
the line (by the rewrite step) or, inside the quest ceiling's world edits, the placement, with how under each row.

## Finish

Report the lines read, flagged, rewritten and judged false, the SHORT items, and the shas. Commit by pathspec.
