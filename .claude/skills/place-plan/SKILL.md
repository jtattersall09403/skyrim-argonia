---
name: place-plan
description: Start a place draft of the new world - read the place record as the brief, make the promise list (everything the record, its people and its quests promise of the place, each quest state among them), choose the source place by looking at candidates as places, grading each (good, fair, poor) and sizing the adaptation to the grade, testing them against the list, pin it, and write draft.plan (look, gives, structures kept, relabelled or pruned). Use before a place's first draft, and again when its source or plan changes.
---

# The record and the source

Step 2 of the place path ([place-system](../place-system/SKILL.md)). Before: the record (`place-research`). After:
the ground and the baseline (`place-site`).

## 1. Read the record as the brief

`python3 -m tools.newworld.place_card <place_id>`, read whole: what the place is, its kind and size (the footprint
radius), where it sits (water, banks, slope), its people, its promises (`gives`), dangers, and what the stories need
of it (the quests' rooms, things and persons at the place). In the database (`db.open("newworld")`): `place`,
`place_give`, `place_source` (rank 0 the allocated source, 1 to 3 the next most similar), `source_place`. Skyrim's
town rules: `docs/research/skyrim/town-life.md`.

Judge the site before anything is chosen or drafted: `python -m tools.places site <place_id> [--radius <units>]`
reads the built world in game units (70 to the metre) and fails a cell in the province's margin band (no walking mesh
is built there), a dry cell with no world navmesh, another place nearer than both footprints and a gap, an inland
footprint under the sea, ground steeper than the walks allow, and a hostile creature in the footprint; it says the
nearest places and road, the water bodies, the relief, the plants on the footprint and the wild round it. A fault is
mended in the record (`place-research`: the place moves to the nearest site that passes, `--at x,y` to try one), never
in the draft. Give `--radius` the reach of everything the place lays when it runs past the record's footprint.

Then write the place's character into its record, as three notes of the research record (`docs/design/town-character.md`):
`idea`, the one idea in a sentence the player could say after five minutes there; `conflict`, the quarrel inside the
place and who stands on each side; `arrival`, the moment that meets the player at a way in (two people, an hour and a
spot). Write them from the record and the lore, read the candidate sources (section 3) with the idea in view, and
once place-people has named the people, rewrite the conflict and the arrival to name them. Run
`python3 -m tools.newworld.refresh` to load them. Nothing else about the place's life is written down twice: who
rules is `held_by` and its `influences` (place-research), the secret is `hooks`, the source's character is
`source`, the day is the people's routines.
`python -m tools.places character <place_id>` checks the notes, news, services by size and ties.

## 2. Make the promise list

Before any source is looked at, list everything the place is promised to be: `newworld/places/<place_id>/promises.jsonl`
(the format is in `tools/places/promises.py`). The place is built from this list and checked against it at every step.

1. `python -m tools.places promises <place_id> --gather` prints every sentence that names a physical thing, a
   station, an hour or a state, from every aspect of the record's notes, its gives and story needs, its people rows
   (trades, backstories, what they keep) and every quest row that touches the place (placements and where each
   person is at an hour, things, journal and objective text, the dialogue intents of its people, each ending's
   world). Each has a key; `[state]` marks a quest's state of the place.
2. Group the sentences into rows, one per promise: `{id, what, said: [{key}], show, verdict, why}` with `show` how it
   will be shown: `kept` from the source, `relabelled`, `added`, a person's `schedule`, a quest `state`, a `give`, a
   `quest` spot. At plan time `verdict` is `open`; it becomes `built` with its evidence (`refs`, `person`, `quest`,
   `give`, `state`) as each step delivers it, or `accepted` with a reason (directions to another place, trade carried
   off the place). `python -m tools.places promises <place_id> --fill` copies each key's words and where they are said.
3. Every `[state]` sentence is a quest state the place must show: name it now as a row of `states.jsonl`
   (`place-story`, Quest states) so the source is chosen with it in view (a living and a dead Hist on the source's own
   enable parent is worth more than a bare tree).
4. **Who runs it is weighed.** Read the record's `influences`: a body's seat or hall there is chosen with the source
   in view. Once the design makes its call on who runs the place (place-design, Who runs it), each thing the call
   shows is a promise row: its people (`show: schedule`, `person` the head), its banner (`show: added`), its hall
   (`show: kept` or `relabelled`); so is each person the place's `the_state` entries put there for the Xeech-Leel
   or the Toh-Reel-Ka (place-design, The state here).
5. **What is owed across places is promised here too.** A person or group of one place may work, guard, trade,
   travel or have kin at another, or speak of a thing that stands there. Each such tie is one row of
   `newworld/sources/ties/ties.jsonl` naming both places, with what each end must author, design and build; the
   gather prints it at either end as `tie <id>`. `python -m tools.places ties <place_id>` shows each tie touching the
   place, what this end owes and what the far end owes. The tie's row here is built like any other: a warden's post
   and bedroll `added`, a person away on set days by their `schedule`, a buyer or a line of talk by its person. A
   tie whose far end is not drafted yet is still built at this end; what this end cannot build until the far end
   exists is `accepted`, its reason saying which place it waits on. A design question in the tie's `open` is settled
   in the plan and written back into the tie. The travel network's routes are ties of their own, derived and never
   written: the gather prints, as `route <mode> from <place>`, each route that comes here from a place whose stop lists
   this one, owed here until this place's operator of that mode lists it back (or a row says why not), and after its
   sentences the routes of this place's own stops still waiting on their far end (`accepted: waits on <place>`).
   `python -m tools.places routes <place_id>` shows both; `routes --owed` lists every route of the network built at one
   end only, and every disagreement between a `travels` tie, an operator's destinations and the network, which the
   place's agent settles (docs/design/consistency.md).
6. **Magic is promised like any give.** Read the place's rows in `newworld/sources/magic/magic.json`: a `sellers`
   or `trainers` row naming the place (or its culture, `culture:<id>`, or its kind, `kind:<id>`), a `communion` row
   naming it (its tree's scar, the deed's things and the minder are promises: `state` and `quest` rows), and its
   culture's `people_cast`. Each is a promise row, so the source is chosen with the seller's hall, the scar's tree and
   the deed's site in view. A place named in `communion_rules.no_communion` has a blessing and no scar.
7. `python -m tools.places promises <place_id> --check` lists what is still unsaid or unbuilt; `draft check` and the
   build's `promises` check fail on the same, so the list is met as the draft goes, not at hand-over. When a record,
   person or quest text changes, `--gather --new` shows the new sentences and the check names the rows whose words
   went.

## 3. Choose the source by looking

The record's `source` note and the allocated source are a first idea. Candidates: the card's `source 0..3`, the
committed match (`newworld/sources/source_match/place_source.jsonl`), the catalogue search
(`python3 -m tools.places search query "<kind of place>"`), and sources of the same kind and culture.

1. Get each candidate's bundle (`python3 -m tools.places extract <source_id>`) and **look at it as a place**:
   `python -m tools.places look --source <source_id> survey --ring <radius_m>` (the whole-place sheet), `section`
   through its relief and `units --ring <radius_m>` for what it holds inside the ring. Name what stands inside the ring: its structures, its water, its ground, its rooms.
2. **Grade it as a place, before anything else is weighed.** Look at its buildings, not its count of pieces: does a
   room stand behind each door, and is each room the size and the material its outside promises; does each door fit
   a person; are its materials one culture's; is there a street plan with fronts on streets; how many shells are shut
   or stand alone, half in a bank or facing nothing. Grade it **good** (a light adaptation: swaps, a few prunes, the
   rooms furnished for our people), **fair** (some buildings re-planned, rooms added to shut shells) or **poor**
   (the settlement designed again before any building is touched: `place-design` in full). The grade and the
   adaptation it implies go in the plan's `source` line, so the size of the work is known before it starts. Black
   Marsh & Valenwood is a poor source: a place another mod can give is drafted from that mod, and where a piece (a building, a frame, a leaf, a fixture, a piece of furniture) is used in more than one mod, how and where it is used (its leaf, offset, scale, setting, what stands with it) is read from a mod other than Black Marsh & Valenwood first; Black Marsh & Valenwood's own use of it is followed only when no other mod uses that piece.
3. Test each against the promise list: **within the footprint, over half of the source's pieces would be kept as
   built** against the record's look and the list's rows, its quest states shown cheaply, and **the quests' rooms are present or come cheaply from one other
   source**. Between two that pass, the better grade wins over the closer look. A place the main quest uses gets its closest match. Weigh, too, whether its people
   can serve the place's demographics (`python -m tools.places demographics <place_id>`): its actors give the races
   and sexes the record plans, or a source that holds them is named in `draft.people_from` beside it
   (`demographics actors <race> <sex>` lists them across the source bundles, the least used first). A source's people
   never decide who lives in our place: a source with the right buildings and no actor of a planned race keeps its
   grade, and the plan's `source` line names where those people come from.
   The record's size figures are rough estimates, never a test a source must pass. A piece taken from vanilla Skyrim
   is the Tropical Skyrim version of it.
4. A source another place already uses is allowed and never counted against a candidate, except that no two major cities
   (importance 5) take the same source as their base, so that no two cities are clones: a major city's base source
   is its own, checked against `JUDGED` before it is pinned (`test_major_cities_never_share_a_source`). Buildings and
   pieces of another city's source may be carried into it as donors, mixed and matched. The place laid later
   (by `place.json` `wholesale.laid`, which `draft wholesale` stamps; a baseline with no stamp counts as earliest)
   writes, first, a `differs` entry in `draft.plan` for each earlier place: `{place, takes, turn_and_approach,
   landmark, prunes, adds, dressing_and_people}`, a sentence each, after looking at the other place (`look <other> at
   <middle> --top` and eye-level views) and at the source (`look --source`). The baseline is laid to it (`pivot` and
   turn chosen by it): `draft wholesale` refuses without it, and `draft check` and the build's `promises` check fail a
   missing entry or the same part of the source at the same turn (`tools/places/draft/differs.py`).
5. Where too little of every candidate is useful, build from the asset pool round the nearest thing: carry the closest
   source with `--carry-radius` round the one structure or layout worth keeping, prune the rest, and add everything
   else (`place-adapt`). Say so in the plan.
6. When something must change to fit, change the cheapest thing with the fewest knock-on effects: a source note,
   then a minor record, before a main-quest text or a drafted place. Where the record clashes with the ground, the
   record changes; the place is not moved.
7. Pin it: add the place to the JUDGED table in `tools/places/sources_match.py` with the reason, then
   `python -m tools.places sources-match --pin <place_id>`; set `place.json` `source_id` to it. Never edit the match
   files by hand.
   The first `draft wholesale` of a new place seeds `draft.replace` from the easy-swap table
   (`newworld/sources/dressing/swaps.json`: tents, lamp posts, braziers and the Talos shrine swapped for held native
   pieces of like size, each passing `keeps_function`); a drafted place is never re-seeded, and its own rows stand.
   Each seeded swap is looked at in place by the swap pass (`place-adapt`) and kept or reverted.
8. **New art owed here.** Once the source is pinned, run `python3 -m tools.newart.at_draft <place_id>`. It lists the
   new art this place is the moment for (`newworld/sources/art/at-draft.json`, keyed on the record: a Xanmeer's
   overgrown ruin pieces, a chamber or a carving the record names, and music: a row naming a `skill`, such as
   `hall-music` for a place's seat of rule, is made by that skill once the room it plays in is known, and the
   promise list carries it until then). For each art row it lists, stop here: make the pieces
   by the new-art recipe (`docs/research/new-art/PROPOSAL.md`, sections 9 and 10, inside the budget of
   `docs/phases/nw-art.md`), lay them in this place's draft beside the held pieces they would replace, capture them at
   2, 8 and 30 m, and where the row has an `owner_check` return its question with the captures to the lead, naming the owner's issue it belongs on
   (the art approval, `tooling/owner_inbox.py --items`), for the lead to post there the same hour. Carry on drafting with the held pieces meanwhile; his answer is written to the row
   (`ruling`, or `made` with the asset id) and the place takes the made pieces then. Nothing listed means nothing is
   owed.
9. A place whose `place.json` carries a `redraft` mark (its source was re-chosen after it was drafted) is redrafted
   fresh from the new source: `source_id` set to the mark's, the mark removed, then this skill and `place-site` from
   the start; nothing of the old draft is carried over. Its `differs` duty is reckoned from the new source.

## 4. Write draft.plan

`draft.plan` (`tools/places/draft/plan.py`) is the record of the judgement:

```
{source, differs?: [{place, takes, turn_and_approach, landmark, prunes, adds, dressing_and_people}], look: [{line, by}], gives: [{kind, by}],
 structures: [{cluster | structure, what, verdict: kept|dropped, why}], indoors: {kind, services, day, buildings},
 hostiles: [{id, what, where, unseen?, reasoning}]}
```

- `source`: which source, why, its grade and the adaptation that grade implies (section 3, step 2), and how this place
  differs from others on it.
- `look`: a row for each thing the record's look names, with the source or added pieces that deliver it. Weigh,
  with the record's holder, factions, traders and inn in view, what the place needs to say whose it is and what is
  plied where, at every scale; the signs and banners chosen for it (or that it needs none) are a look row
  (`place-signs`, Banners and signs). It is a judgement for the place, not a count.
- `gives`: a row for each formal promise of the record (`place_give`), by its kind: the stock's deliveries. Everything
  else promised lives in the promise list, whose rows name a give as their evidence where one shows them.
- `structures`: a row for each major source structure (`python -m tools.places draft structures <place_id>`) and each
  source group with a standing building: `kept` (as built, relabelled or moved: the `why` says which and to what) or
  `dropped` (pruned). A `kept` building keeps its maker's door leaves in their frames where the maker set them,
  Nordic or not ([place-doors](../place-doors/SKILL.md)). What is added is a `draft.add` row or a hand placement; `look` names it.
- `indoors`: the place's kind and its indoor targets (`place-npcs`, Indoors by kind of place): which buildings
  hold which services, how much of the day its people spend indoors, and what gives each enterable building a reason
  to go in, carried from the settlement's design (`place-design`, made once the baseline stands). Choose the source
  with these in view: a city whose source has no buildings to hold its trades is the wrong source.
- `hostiles`: a row for each hostile and each thing the story needs unfound at or by the place, with its spot and
  the reasoning in words that put it there (`place-story`, Who sees what): who lives here, what they see from where
  they stand and work, what they would do about it, and why this spot is far enough and unseen.

`python -m tools.places draft plan <place_id>` prints the plan's faults; `draft check` and the consistency checker
fail on the same ones. The plan is updated whenever the adaptation changes a verdict.

## 5. A town's ways in, planned before the baseline is fitted

For a town, a city or a village, design its ways in before the source is fitted to its spot, by
[town-approaches](../../../docs/design/town-approaches.md) (The method, steps 1 to 4): read where the world's roads,
the water and the travel stops reach the spot (`placemap <place>` once a draft bundle stands, or the Atlas); write the
place's idea, heart and landmarks; and storyboard each way in from 300 m out to the heart. Choose the fit so each
road's threshold leads straight into the source's own main street, the heart lies at its far end with its landmark
in sight on the way, and no source building lands on a road's line. Write `approaches.json` and the storyboards in the
place's notes (`place-streets`, A town's plan); the arrival (`arrival.json`) stands on the main way just outside its threshold, facing it.
