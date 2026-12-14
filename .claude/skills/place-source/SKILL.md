---
name: place-source
description: Find and judge a place's source - write the one test list first (site and plan, then buildings and rooms, people, gives and traders, the promise list, look and culture), search the same way every time (the mined index and the piece index, Skyrim's own places as our load order leaves them, the DLC, then Nexus), measure each serious candidate from its records and look at it as a place, grade site and buildings apart, write each option as a plan of a base and its donors, always beside the option of a place designed and placed by hand from carried components, answer the owner in one fixed form and pin the choice. Use when a place needs its source, when a source is questioned, and before a place is redrafted on a new source.
---

# The source

Step 2b of the place path ([place-system](../place-system/SKILL.md)). Before: the record read as the brief and the
promise list (`place-plan`, sections 1 and 2). After: `draft.plan` (`place-plan`, section 4), then the ground and
the baseline (`place-site`). This skill alone owns finding a place's source, judging it, choosing between a carried
source and a place placed by hand from components, and pinning the choice.

One skill, not two: the search and the judging share one test list, and a candidate found is judged at once against
it, so splitting them would say the list twice.

Every step below is done, in order, for every place; a step with nothing to say writes that it found nothing and why.
Work goes in the place's notes (`newworld/places/<place_id>/notes/source.md`), written as you go, so a successor
picks up where you stopped.

## 1. The test list, written before any candidate is opened

Write it from the record, the lore (`story/lore/<place>.md`) and the promise list. Nothing is graded against a list
written after the candidates were seen. In this order:

1. **Site and plan.** What the place is as a settlement before any building: its siting (a coastal estuary port, a
   walled town on a ridge, a stilt village over a channel), the terrain it needs, its water (sea, river, channel,
   docks and what moors there), its slope, its walls and gates, its spine (the main street or quay) and lanes, and
   its size as a rough figure (record sizes are rough estimates, never a pass mark). Read our ground at the position
   with place-site's tools (`python -m tools.places site <place_id>`, `section`), so the list says what our ground
   gives (the tool's output is notes, never a pass mark; a carried place brings its ground as a local patch): where the water lies, how steep, which side the roads come in.
2. **Buildings and rooms.** Each kind of building the place needs (its seat of rule, temple, inn, trades, homes,
   barracks, docks and warehouses), and the rooms the quests name.
3. **People, gives and traders.** How many people, which races and sexes (`python -m tools.places demographics
   <place_id>`), each `place_give`, each trader and service.
4. **What each quest and story needs.** Every row of the promise list, its quest states among them.
5. **Look and culture.** What the lore says the architecture is; the Nordic rule
   ([0006](../../../docs/decisions/0006-black-marsh-immersion-nothing-we-add-is-nordic.md)): a carried building keeps
   its maker's pieces, nothing we choose for what we author is Nordic, doors and hatches apart; a piece taken from
   vanilla Skyrim is used in its Tropical Skyrim version; a snowy source is read as it will stand after the snow is
   swapped for moss (`docs/research/new-art/ruins-and-weathering.md`), and a source is never ruled out for snow alone.

## 2. The search, the same way every time

Search every source in this order and write down each search made, so a reader sees what was covered:

1. **Mods we hold.** The mined index (`newworld/places/sources_mined.jsonl`), the catalogue
   (`python3 -m tools.places search query "<kind of place>"` with the list's words and their synonyms), the committed
   match (`newworld/sources/source_match/place_source.jsonl`; the card's `source 0..3`) and the piece index
   (`search palette`) for whole buildings and kits that would serve.
2. **Skyrim's own places as our load order leaves them**, then the DLC (Dawnguard, Dragonborn): each read from the
   winning records (the last plugin that overrides each form), Tropical Skyrim and the Unofficial Patch included.
   A Skyrim city with no row in the mined index is extracted (`python3 -m tools.places extract <worldspace or
   location>`) and given its row.
3. **Nexus**, by `tooling/nexus_search.py` (the Nexus API): by descriptor (port town, walled city, stilt village),
   by vibe, by culture and style, by their synonyms and the lore's own names, and by the big authors of place mods.
   A mod new to us is read before use: its permissions and its page for any clause against use with AI (a mod whose
   author forbids it is never used), and it gets its row in `mods/dependencies.json` and its credit in
   `mods/sourcing-register.json` at first use.
4. **What is taken.** For each candidate, which places already use it as their base (`place_source.jsonl`, the
   `JUDGED` table in `tools/places/sources_match.py`). Two major cities (importance 5) never share a base, so no two
   cities are clones; any place may take buildings and pieces of another's source as donors, mixed and matched.

Black Marsh & Valenwood's places are poor sources as a rule; a place another mod can give is drafted from that mod.
Where a piece is used in more than one mod, how it is used (its leaf, offset, scale, setting, what stands with it) is
read from a mod other than Black Marsh & Valenwood first.

## 3. Each serious candidate measured and looked at

A candidate is serious once its site or its buildings could meet the list's first two parts. For each:

1. **Measured from its records**: buildings by kit (counted by mesh path), doors that open onto a room, its
   interiors and what each is, its people by race and sex, its walking mesh, its extents, its height range, its
   water. Bundles from `python3 -m tools.places extract <source_id>`; plugins not held read with
   `tools.argonia_world.esm`.
2. **Looked at as a place in the studio**: `python -m tools.places look --source <source_id> survey --ring
   <radius_m>` (the overview sheet), `section` through its relief, `units --ring <radius_m>`, and stills along its
   streets at eye height. Read each still cold, as a stranger would, before judging it against the list
   ([place-look](../place-look/SKILL.md)).
3. Nothing is recommended unseen. What could not be seen (a mod not yet held, a cell that would not extract) is
   said, with what would see it.

## 4. Graded on site and on buildings, apart

Two grades per candidate, each good, fair or poor, with a sentence of evidence:

- **Site**: does its siting, water, slope, walls and spine match the list's first part? A walled hill town is poor
  for a coastal estuary port however fine its buildings.
- **Buildings**: does a room stand behind each door, is each room the size and material its outside promises, does
  each door fit a person, are its materials one culture's, do fronts face streets, how many shells are shut or stand
  alone, half in a bank or facing nothing?

Then the **share kept**: of the pieces inside the footprint, the share that would stay as made (kept, relabelled or
moved whole), against the list. Under half kept is the measure that sends the choice to the hand-placed option
(section 6). The grades size the adaptation: good is a light adaptation (swaps, a few prunes, rooms furnished for our
people); fair re-plans some buildings and adds rooms to shut shells; poor designs the settlement again
(`place-design` in full) before any building is touched.

## 5. Each option written as a plan

An option is a base and its donors:

- **Base**: the source carried whole, which part of it (its footprint, a carry radius round the one structure or
  layout worth keeping), its grades and its share kept.
- **Donors**: each addition (a building with its rooms and door pair, a quarter, a dock, a wall run) with the source
  it comes from. A donor may come from another city's source.
- **What the list still lacks** after base and donors, and which skill adds it.

## 6. Always beside the option placed by hand

Every answer carries one more option: the place **designed and placed by hand from components**. `place-design`
designs the settlement on our ground from the list; the drafter then places components from the mods we hold and
from vanilla, found by the piece index, lifting whole buildings with their door pairs and furnished interiors, and
treats every piece as its author did: doors as designed ([place-doors](../place-doors/SKILL.md)), each piece used for
what it was made for, nothing Nordic chosen for what we author, and never a new building made.

It is chosen at a first draft or a redraft on a new source; a drafted place is never redrafted by hand to change one
part (`place-change`).

Weigh it against the best carried option by measure:

- **It wins** when the best carried option keeps under half of its base, or its site grade is poor (a note on our ground, never a pass mark) while the
  components to build the list exist in the piece index.
- **A carried base gives free** what the hand-placed option must make: the source's ground shape, its walking mesh,
  its walks and patrols, its people's routines on their furniture, its ways in. Count what each option would have to
  make.
- **What the hand-placed option owes**, each with its skill: the layout and every building's function
  (`place-design`), placing and fitting on our ground (`place-site`, `place-look`), rooms with their door pairs
  (`place-rooms`, `place-doors`), streets, ways in and the walking mesh (`place-streets`), routines and furniture
  (`place-npcs`, `place-dressing`), light (`place-light`).

## 7. The answer and the pin

The answer to the owner, in this form and no other, returned to the lead with the number of the owner's issue it
belongs on (written to the owner's writing rules, `story/design/owner-bar.md`, "Writing"):

```
<Place>: what it needs (one sentence: its site, then its buildings).
Option A - <base> plus <donors>. Site <grade>, buildings <grade>, about <n>% kept. Owes: <the skills' work it leaves, each named>.
Option B - ...
Option H - designed and placed by hand from <main components>. Owes: <the skills' work it leaves, each named>.
I recommend <letter>, because <one sentence>.
Reply with the letter, or say what to change.
```

Where the owner has ruled, or the choice is the drafter's call (a minor place), pin it:

1. Add the place to the `JUDGED` table in `tools/places/sources_match.py` with the reason, then
   `python -m tools.places sources-match --pin <place_id>`; set `place.json` `source_id`. Never edit the match files
   by hand. A major city's base is checked against `JUDGED` before it is pinned
   (`test_major_cities_never_share_a_source`). For the hand-placed option, pin the source of its main components and
   write `hand-placed` in the plan's `source` line.
2. The plan's `source` line (`place-plan`, section 4) carries the source, why, its grades, the share kept and the
   adaptation the grades imply, and its donors.
3. Where a source another place already uses is taken, the place laid later writes its `differs` entry
   (`place-plan`, section 3).
4. When something must change to fit, change the cheapest thing with the fewest knock-on effects: a source note, then
   a minor record, before a main-quest text or a drafted place. Where the record clashes with the ground, the record
   changes; the place is not moved.
