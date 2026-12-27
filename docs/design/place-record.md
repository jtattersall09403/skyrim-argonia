# The record of a place

One record for each place of the province, city and ruin alike, written once in
`newworld/sources/research/places/*.json` and read as one page on the Atlas. This page says what is in it, which table
each fact has as its home, and the check that proves it. The JSON itself, field by field, is in
[FORMAT](../../newworld/sources/research/FORMAT.md); how a record is written is the skill
[place-research](../../.claude/skills/place-research/SKILL.md); what makes a minor place worth finding is
[places-of-wonder](places-of-wonder.md).

## What a reader sees, in order

A minor place is read in about a minute. The limits are in words for a minor place, and twice that for a city or a town.

| On the page | Field | Limit | What it says |
|---|---|---|---|
| the name | `name` | | |
| under the name | `what` | 2 to 7 | what it is, unlike any other place (a minor place; a city or a town shows its kind) |
| the drawing | `made.outline` | | its outline against the sky, drawn to scale |
| the lead | `summary` | 50 | the one thing found only here, opened on straight away, and one plain fact left open |
| What you see | note `look` | 60 | its outline from afar, how it is built, what grows and stands round it, its sound, light or smell |
| Under it and inside | `under`, note `under` | 50 | how large it is below and within, what is there, and what the outside does not tell |
| Who lives here | note `people` | 40 | who they are, what they believe, and the custom a stranger gets wrong |
| What they live by | note `economy` | 20 | what they make, catch, trade and need; for a ruin, what draws people now |
| What is going on now | note `present` | 40 | what has happened and what is about to, with the story that a player can walk into |
| Its past | note `history` | 30 | who built it and why it stands here in this form |
| Dangers | note `dangers`, the computed bands | 20 | what can hurt a visitor, then how hard it is and why |
| What you find and do | `gives` | | the reason to go first, then the rest |
| What the quests need of it | `quest_needs` | | the people, rooms, things and ways that a quest uses here |
| What it rests on (folded) | `lore`, `name_from` | | each lore source and what of the place rests on it; where the name comes from |
| How it is made (folded) | `made` | | the kits, the materials, the pieces to be made for it, and `made.brief`: what its builder needs that the sections do not say (silhouette, stance, tradition) |
| Where it stands (folded) | the facts of the map and the network | | region, people, siting, cells, travel, law, ground |

A drafted place also has the three notes of its character ([town-character](town-character.md)): `idea` is shown under the
lead, `conflict` and `arrival` under What is going on now. Its finished design (`design.md`) opens from How it is made.

Nothing is said twice on the page. The lead says the one thing; What you see does not repeat it. The reason to go is
one of the gives, marked, never a second sentence about it.

## Where each fact has its home

The sources are normal: a fact is stored once, against the key it depends on, and nothing is stored that follows from
other facts. The tables in `newworld/story/data/db/` are made from the sources by `tools/newworld/build_db.py`. Some of
them hold what the build works out (`computed` below); those are never authored, and no source repeats them.

| Table | Key | Holds | From |
|---|---|---|---|
| `place` | `id` | where it stands on the map, its name, status, siting, size, importance, `summary` | the map, the record |
| `place_design` | `place_id` → `place` | `what`, `under_scale`, the marked give (`give_seq` → `place_give`), `method`, `family`, `shape`, `crown`, `outline`, `materials`, `interiors`, `source_note`, `brief` | `what`, `under`, `made` |
| `place_kit` | `place_id`, `seq` | each kit it is built from (`kit_id`, a row of `newworld/places/kits.jsonl`) and the part of that kit | `made.kits` |
| `place_piece` | `place_id`, `seq` | each piece or building block that has to be made for it, with Skyrim's own example of a block | `made.pieces`, `made.blocks` |
| `place_name`, `place_name_word` | `place_id`; `place_id`, `seq` | where the name comes from; each word it is built of | `name_from` |
| `place_note` | `place_id`, `aspect_id` → `note_aspect` | the prose sections | `notes` |
| `place_lore` | `place_id`, `seq` | each source (`source_id` → `source`, null for an extrapolation) and what rests on it | `lore` |
| `place_give` | `place_id`, `seq` | what a player gets and does | `gives` |
| `place_quest_need`, `place_quest_asker` | `place_id`, `seq`; and `asked_by` | what the place must have; each quest that asks for it | `quest_needs` |
| `place_alias`, `place_influence`, `place_state`, `place_state_person`, `place_demographics`, `place_race`, `place_terrain_need` | as in the schema | | the record |
| `place_role`, `place_danger`, `place_encounter`, `place_law`, `place_wealth` | `place_id` | computed: when a player meets it, how hard it is, its law, its wealth | the build |

What follows from other facts, and is therefore not in a record:

- `population` where the record has `demographics`: the sum of its counts. A 0 beside them is a fact of its own: a band works
  the place and none of them lives there.
- `held_by` where the record has a `governs` influence: that body.
- how the place builds: its materials and its look (`stylesdb.resolve`), with no row of its own in `building_styles.jsonl`.
- "Built from": the kit list in words (`place_designs.source_note`).
- when a player meets it: from the danger of the ground and the main quest's first places (`discovery.role`).
- ties with other places and travel: `newworld/sources/ties/ties.jsonl` and `newworld/sources/travel/network.json`, never `quest_needs`.

## A place that the owner has signed off

Some places stand as the owner signed them off: the destinations of the main quest, and the chief places of each faction. They are
listed once, in his ruling's own row (`newworld/places/rulings.jsonl`, `kept-destinations`; `place_record.kept`), and no record says it
again. The check fails any change of such a place's name, `what`, `under`, summary, notes, lore and gives. How it is made and what a quest
needs of it stay open to its builder and the quests, and no limit, discovery rule or writing list is put to it. A main quest
destination may be reauthored as a proposal; it leaves the list when the owner has approved it, in the commit that writes its record.

## The check

`python3 -m tools.newworld.place_record check [--base origin/main]` fails a record with a field the form lacks, a missing
field, a fact stored beside the one it follows from, a sentence said twice, a kit, quest or lore
file that does not exist, a change of a signed place and, in a record written again, a section over its limit or a minor place whose
`lore` has not exactly one extrapolation. `python3 -m tools.newworld.prose_lint` holds every sentence to the owner's writing rules. The lane check
runs both on the places that a branch changed.
