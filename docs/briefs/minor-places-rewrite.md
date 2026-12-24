# Write one region's minor places again

You write one region of Black Marsh whole: every place on its page in
[docs/research/minor-places-review](../research/minor-places-review/README.md), and no other place. You need nothing but this
repository, on `main`, and python 3. You decide from the files and carry on: ask nobody, and write down each decision with its
reason. The authoring has to be perfect; the owner's bar for building places (nine tenths) is not the bar here.

What he asked for: "I wanted our set of minor places COMPLETELY OVERHAULED"; "Give me EXCITEMENT and uniqueness and wonder and
discovery. Ground everything in lore"; "Mainly (but not exclusively) I am interested in these places being *physically* places of
wonder"; "so it's not just random AI made up rubbish". A place is a strange, large, buildable thing with a cause in the lore. It is
neither a joke nor a hut.

## Read whole, before the first idea

1. [places-of-wonder](../design/places-of-wonder.md): the ten rules, the forms and their share, stone, water, names, the worked
   examples and the eleven questions. Everything you write is tested by it.
2. Its two research pages: [places-of-wonder](../research/places-of-wonder.md) (its table "Hard facts" twice) and
   [place-names](../research/place-names.md).
3. [The owner's words](../research/minor-places-review/owner-words.md) and
   [his comment](../research/places-of-wonder-owners-comment.md).
4. [The rulings for the whole set](../research/minor-places-review/README.md): which lore line and which outline belongs to which place,
   and the only places that may have a marvel. Your region's page. [keep.md](../research/minor-places-review/keep.md).
5. The record's one form: [place-record](../design/place-record.md) and [FORMAT](../../newworld/sources/research/FORMAT.md); the skill
   [place-research](../../.claude/skills/place-research/SKILL.md).
6. The writing rules: the section "Writing" of [owner-bar](../../story/design/owner-bar.md) and
   [style-core](../../story/design/text/style-core.md); [consistency](../design/consistency.md).
7. What the game can do: [minor-place-promises](../research/skyrim/minor-place-promises.md), the headings of
   [blocks](../design/blocks.md); what each people builds: [province-silhouettes](../design/province-silhouettes.md).
8. The lore of your region: `story/lore/README.md`, `story/lore/tribes.md`, your region's page in `story/lore/regions/`, the pages in
   `story/lore/topics/`. For each place search all of `story/lore` with synonyms before you settle its idea.

## What your page tells you of each place

- **Form given to it**: the place takes this form. You may move a form to another of your places by the conditions above the share
  table, and say so in `decisions.md`. You never take a form from another region.
- **Owed to the main quest**: stays true, whatever else changes. The quest records that mention the place are in
  `newworld/story/quests/` and `story/design/quests/lines/`: search them for its id and its name.
- **Verdict**: *mend* means that the form and the idea stand and the listed parts go. *New idea* means that the idea goes, and the
  form under "Stays" (or FORM NOW) bears a new one. *Pass* means that the place needs the record's form, its `name_from` and the
  writing rules only.
- The reviewer's wording is evidence, not text to copy. A proposal in "Must change" that another place already has is no use to you.

What stays as it is in every record: `id`, `siting`, `danger_band_id`, the spot on the map, each terrain need already there, and
`status` unless the idea cannot do without. A new need of the ground is a further row of `terrain_needs`, a patch inside the place. A
name on the map's label stays (it may be tweaked, and `name_from` says how). Every place is made from kits, so write the form first
and the list of kits from it (`newworld/places/kits.jsonl` has the kits; a new one is a row in `made.pieces`).

## The order of work

1. **Ideas for the region as one set.** In `newworld/rewrite/<region>/decisions.md` write one row for each place: its form, and
   whether it is met from afar, at the rim or inside; the sentence of rule 2, with its citation opened and quoted; who made it and why
   here; what the player does there with his body; what he takes; what is under it; its outline in words; its name and who gave it.
   Write two or three candidates for each place marked *new idea*, and say why the chosen one is the better place to find. Then read
   the set down each column: no two rows share a mass, an act, a prize or a lore line, the three nearest neighbours least of all, and
   most places have no magic in them.
2. **A reader who did not write it.** Start a subagent with fresh context. Give it places-of-wonder.md, both research pages, your
   region's page and the ideas, and never your reasons. It answers the eleven questions for each place, opens every citation, and says
   pass or fail. Cure and send back only what failed, until all pass.
3. **The records.** Write each whole in the one form into `newworld/rewrite/<region>/records.json` as `{"records": [...]}`: the fields
   of place-record.md at their limits, and no other field. Say each thing once. Goods, services, trainers and fights are gives that a
   player at that danger can use (place-research, step 8), and one give is `sharp`: the reason to go. Nothing is levelled to the
   player, and there are no companions. No toll, clerk, register, count or fee is a place's idea, custom, trouble or thing to do.
4. **The knock-ons.** Search the repository for each place's id, its old name and the things you took away (`git grep -n`). Leave
   `newworld/story/data/db/` and `story/design/world/` alone: they are generated. What the new record makes untrue goes in:
   - `ties.json`: `{"rows": [...], "drop": [...]}`, whole rows in the form of `newworld/sources/ties/ties.jsonl`, for each tie with
     an end in your region that changes. The other end's record stays as it is, so the tie agrees with it. Where the other end is in
     keep.md, your place does what the tie already says of that end;
   - `words.json`: `[{"file", "old", "new", "why"}]`, an exact passage that stands once in its file and the passage that takes its
     place. A quest keeps its shape: change where or with what a thing is done, not what the quest is about. Where a quest of a
     faction's line cannot work with the new place, the place gives way;
   - `names.json`: `[{"id", "old", "new"}]` for a changed name. The lane of the minor places moves every plain mention by one
     command, so a mention alone is not a row of `words.json`.
5. **The checks**, below, then the reader again on the finished records: the eleven questions, every sentence against the writing
   rules, and each record against its own ties and the main quest's need. Cure until every place passes. Its last table goes in
   `review.md`.

## The checks

```
python3 -m tools.newworld.region_rewrite check <region>     your places only, each written, every passage found
python3 -m tools.newworld.region_rewrite apply <region>     puts the records, ties and passages into the shared files
python3 -m tools.newworld.place_record check --base origin/main
python3 -m tools.newworld.prose_lint --base origin/main
git restore newworld/sources newworld/story newworld/places story docs    the shared files as they were
```

Commit your folder before `apply`. `git status` afterwards shows nothing outside it. These run in a bare clone. `prose_lint` needs
PyYAML, and `--base` needs `origin/main` fetched.

Two more, once the tables on `main` read the new form (`grep -c place_record tools/newworld/discovery.py` is not 0 there; until then
they judge the old form, so check their rules by eye): `python3 -m tools.newworld.place_names check --base origin/main` and
`python3 -m tools.newworld.discovery check --base origin/main`. `python3 -m tools.newworld.place_designs check` (no two outlines alike
in the province) needs numpy and Pillow as well: `pip install pyyaml numpy pillow`. `make land`, the plugin's build, the database and
the Atlas need the game's files or the build machine: the lane of the minor places runs them, and you never do.

## What you commit

- Branch `minor/<region>`, from `origin/main`. Only files under `newworld/rewrite/<region>/`: `decisions.md`, `records.json`,
  `ties.json`, `words.json`, `names.json`, `review.md`. A change of a shared file, a table or a tool is refused at the merge: say what
  you need in `decisions.md`.
- Commit and push after each step, so that a stopped session loses nothing. Never commit a game or mod file.
- Open one pull request to `main`, titled `Minor places: <region>`, when every place passes. Its text says how many places, how many
  new ideas and new names, what gave way, and anything not done, by name. The lane of the minor places merges it, runs what needs the
  game's files, and keeps the province's places unlike one another.
