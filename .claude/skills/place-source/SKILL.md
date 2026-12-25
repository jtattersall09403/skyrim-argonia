---
name: place-source
description: Settle how a place is made - custom from kits, with a silhouette and an inside of its own, or from a source place where the owner allows it - then find and judge an allowed source: first what the place is on our ground and what its people build (site from our record, then the region's culture and look, rejecting at once any base that reads as another culture), then the test list, the same search every time (the mined index, the piece index searched deeply by words and by look, Skyrim's own places as Tropical Skyrim leaves them, the DLC, then Nexus; asset packs), each serious candidate measured and looked at outside and in its rooms, graded on site and on buildings apart, each option a base and its donors, always beside a real plan for the place placed by hand from whole components, answered to the owner in one fixed form with every statement marked measured, seen or quoted, and the choice pinned. Use when a place's way of being made is chosen, when a place needs its source, when a source is questioned, and before a place is redrafted on a new source.
---

# The source

Step 2b of the place path ([place-system](../place-system/SKILL.md)). Before: the record read as the brief and the
promise list (`place-plan`, sections 1 and 2). After: `draft.plan` (`place-plan`, section 4), then the ground and
the baseline (`place-site`). This skill alone owns the choice between a custom build from kits and an allowed
source place, and finding, judging and pinning the source (carried whole, or placed by hand from its components). It relies on `place-look` for eyes,
`place-design` for a settlement laid out again, `place-kit-intake` for a place built custom from kits (its order routes to each `place-kit-` step), and `place-site` for our ground.

## 0. How the place is made: custom from kits, or a source place the owner allows

Every place is **built custom from kits** (`/home/ubuntu/codex-city-kit-builder`, its `kits/`) and taken in by
`place-kit-intake`. A **source place** carried whole and adapted (this skill, then `place-site` onward) is used only
for a place the owner allows it for by name. For Nenria and Urvyn Farm he allows either: when the place is reached the
lead decides, from what the kits have proven they build well by then and the best source candidate's grades (sections 1
to 8 run far enough to grade one).

1. Read whether he allows it: the place's `rulings.jsonl` (`python -m tools.places rulings <place>`), the phase file
   and `tooling/rulings_recall.py "<place> source place"`. Allowed: do sections 1 to 8, passing over any candidate
   that is already another place's base (`source_id` in any `newworld/places/*/place.json`, or a pin in the `JUDGED`
   table of `tools/places/sources_match.py`; taking buildings, rooms or pieces as donors is not use). Where none
   grades good on look, good or fair on site and about half kept, the place is custom from kits after all.
2. Not allowed: the place is custom from kits. Write sections 1 and 2 (what the place is, the test list), which are
   the kit build's brief; sections 3 to 8 are not run.
3. Start its kit from the register of kits, which lists every kit and what each may take from the others
   (`docs/kits.md` in the kit repository; our copy is `newworld/places/kits.jsonl`, printed by
   `python3 -m tools.newworld.place_designs register [<kit>|<kind>]` with where each stands today). Code is reused,
   never another place's look:
   - **Find the row**: `python tools/register.py show <kit>` in the kit repository. The place's design says which
     families it is built from. A place with a kit of its own gets a row before any work starts: its look in one line, its
     family, branch, folders and places.
   - **Work in the order** of `docs/design/kit-approach.md`: the whole place coarse and walked, the list of its materials
     and parts, then all three levels raised together in rounds.
   - **Take what is shared**: all the code of a light kit and its budgets (`docs/light-kit.md` there, "Starting a
     kit"), costed as Skyrim's own by every one of its methods, never by triangles alone; the recipes for timber,
     stone, plaster, metal, reed, cloth and weather and the methods for joints, cranes, roofs and rooms
     (`docs/materials-and-methods.md` there), each given this place's own kind, colour, working and age; and the parts of
     its own family.
   - **Declare what is its own** in the row's `own`: what gives this place its outline and character. No other kit
     uses it, and this one uses nobody else's.
   - **What is held is used**: every Hist tree, every loose thing, and any piece that already looks right. What no kit
     gives and nobody has is made, as `docs/design/skyrim-asset-methods.md` (when a piece is worth making) decides,
     nothing Nordic in it.
   - **Rocks and cliffs are everyone's**: `register rocks` lists the rock and cliff kits, each with its picture, its
     country, its pieces and their ids, its cost and how to take it. Pick the row that says this country, look at its picture
     beside the place's study, and place its pieces as they are, by hand like any other static: runs end to end where `ends`
     says, turned up to 20 degrees at a joint; banks and boulders set into what stands beside them; an end or a corner
     where a run stops; the ground brought up behind the top edge and down to the foot (`cities/rocks/use/<kit>.md` in the
     kit repository, half a page with pictures). Where none fits, make one: sculpt it with
     `kits/core/lite/rock.py` in the kit repository by `docs/design/skyrim-asset-methods.md`, for this country's stone,
     and in the same push give it a row of its own (kind `rocks`: picture, pieces, measured cost, how to take it, and the
     start of its models' names in `models`), so that the next place finds it.
   - A row's `models` tells which game models are the kit's. After a row is added or changed on the kit repository's main,
     `python3 -m tools.newworld.place_designs kits` brings our copy level; a place that stands on a model no row owns
     fails its check.
   - `python tools/register.py check <kit>` passes before each push of the kit. A builder who solves something another
     place will meet writes it in the city's `lessons.md`, from where it joins the shared page.
4. Write the place's programme first ([place-programme](../../../docs/design/place-programme.md)): what its people,
   stories, services and law need of each building, room and street, exported to the kit repository's main before
   anything is designed. Then write the brief from the place's design (the `made` part of its record: its
   **silhouette**, outline, form, landmark and kits). Where the ground or the story asks for another form, change the row
   first, the mass before the words, until `python3 -m tools.newworld.place_designs check` is clean
   (`docs/design/province-silhouettes.md`, section 7). When the kit has laid the place out, compare it with its design:
   `python3 -m tools.newworld.place_designs built <place> --mesh <place.obj>`. Its interiors are as
   much its own as its outside: the design's `interiors` says about how many it has and of what kinds, and what sets
   them apart, as a set, from other places'. They are laid out now, when the place is built. Then what the kit makes, and the needs of the
   programme each part serves.
   Everything promised is something the kit can build.
5. Write the choice and its reason in the place's design (`newworld/places/<place>/design.md`, first section): custom
   from which kits and what is made new for it, or the owner's words allowing a source, with the best candidate's
   grades.

Every step that applies is done, in order; a step with nothing to say writes that it found nothing and why. Work
goes in the place's notes (`newworld/places/<place_id>/notes/source.md`), written as you go, so a successor picks up
where you stopped. Each statement in the notes carries how it is known: **measured** (a tool's number or a record
read, with the command), **seen** (a still, with its path) or **quoted** (a ruling, the lore or a mod page, with its
source). A claim from another agent's report is checked against its evidence before it is written as yours.

## 1. What the place is, from our record

Before any candidate is opened, write two short paragraphs. Nothing is graded against a list written after the
candidates were seen.

1. **Site.** From our place record (`newworld/story/data/db/place.jsonl`, its region's rows, `story/lore/<place>.md`)
   and our ground: what the place is as a settlement before any building. A coastal estuary port, a walled town on a
   ridge, a stilt village over a channel, a temple city round a square. Its water and what moors there, its slope,
   its walls and gates, its spine (main street, quay or square) and its ways in. Read our ground at the position:
   `python -m tools.places site <place_id> [--at x,y] [--radius m]` (relief and the record's faults),
   `python -m tools.places look <place_id> overview` and `look <place_id> section <x1,y1> <x2,y2>` for where the water
   lies, how steep, which side the roads come in. For a ring-by-ring share of land and water round a point, read the
   place's ground bundle (`out/places/bundles/ground.<place_id>/spaces/exterior/terrain.f32` with its
   `terrain.json`) in a few lines of numpy; no verb gives it. `site`'s faults are notes on our record and the world
   build, never a pass mark: a carried place brings its own ground as a local patch (`place-site`). Sizes in the
   record are rough; a source is never ruled in or out by a size alone.
2. **Culture and look.** What the place's people build: `python -m tools.places style <place_id>` prints its
   building style (what they build, materials, form, reference, the held mods that carry it, and its grounding),
   read from the place's design (its record's `made` and look), else its kind's (a ruin's builders), its culture's, else its
   region's row (`newworld/sources/styles/building_styles.jsonl`). Then what the region reads like: `region_note` (aspect look),
   `region_material.jsonl`, `region_atmosphere.jsonl`, and the owner's rulings on the place or region
   (`tooling/rulings_recall.py "<place> <region> look architecture"`, the place's `rulings.jsonl`). Write the look in
   words he could test against a still: materials, roof forms, the landmark building, what stands at the centre
   (for an Argonian temple town, a Xanmeer and a Hist on its square). The style's held mods are the first search
   for buildings (section 3). Where a ruling or the record makes this place build otherwise than its style says,
   its design is changed (`place-research`), never written only here.

Any candidate whose buildings read as another culture (Nordic halls for an Argonian town, Imperial stone for a
Xanmeer city) is rejected as a base at once, however good its rooms; it may still give donors whose look fits. The
Nordic rule ([0006](../../../docs/decisions/0006-black-marsh-immersion-nothing-we-add-is-nordic.md)): a carried
building keeps its maker's pieces; nothing we choose for what we author is Nordic, doors and hatches apart.

## 2. The test list

Then, from the record, the lore and the promise list, in this order:

1. **Buildings and rooms.** Each kind of building the place needs (seat of rule, temple, inn, trades, homes,
   barracks, docks, warehouses) and the rooms the quests name.
2. **People, gives and traders.** How many, which races and sexes (`python -m tools.places demographics <place_id>`),
   each `place_give`, each trader and service.
3. **What each quest and story needs.** Every row of the promise list, its quest states among them.

## 3. The search, the same way every time

Write down each search made, so a reader sees what was covered. In this order:

1. **Source places we hold.** `newworld/sources/source_match/source_place.jsonl` (each source's kind, interiors,
   residents, buildings, footprint, culture tags and description: the index to read), the place's ranked matches in
   `place_source.jsonl`, read whole.
2. **The held buildings, read whole.** `python -m tools.places pieces read-briefs --set buildings --kind <kind of
   place> --culture <its culture layer> --wealth <band> --about @<file>` (the paragraph: what the place is on our
   ground, who builds there and how, from section 1) prints the briefs a profile still needs; launch one `tally`
   child a brief, all in one turn, then `pieces read-gather --set buildings ...` lists every whole building, part and
   door the readers kept. A profile is read once and kept. Then look: `python -m tools.places search sheet --keys K
   ...` puts kept pieces on one contact sheet of 48, read by eye; `search palette` lists signs and banners.

   Reuse is right: a piece, a kit or a building used in another place may be used again. Two places are clones when
   their base, layout and landmark buildings are the same, not when they share pieces.
3. **Skyrim's own places as our load order leaves them**, then the DLC (Dawnguard, Dragonborn), read from the winning
   records (the last plugin that overrides each form; Tropical Skyrim and the Unofficial Patch among them). A vanilla
   place as Tropical Skyrim leaves it is a full candidate: look at it in its tropical textures (section 4) before
   anything is said of how Nordic it reads, and say in a sentence he can test why its look fits the region or not.
   A mod that expands a vanilla place (a bigger Dawnstar) is part of that base and gets its own source row.
4. **Nexus**, by `tooling/nexus_search.py`: by descriptor (port town, walled city, stilt village), by look and
   culture, by their synonyms and the lore's names, and by the big authors of place mods. A mod new to us is read
   before use: its permissions, and any clause against use with AI (`tooling/ai_clause.py`; where its pages refuse
   the tools, the API's description is read and the permissions page is put on
   `docs/research/licences-reading-list.md`). A mod is a candidate by a source row alone; its row in
   `mods/dependencies.json` and credit in `mods/sourcing-register.json` come when it is chosen, since every
   dependency row is laid on the play machine.
5. **Beyond mods**, only when no held or Nexus source gives the culture's look: asset packs whose licence lets them
   ship in a free mod, written as an option for the owner with its licence quoted and its cost (nothing is bought
   without his approval), and pieces made by our kits (section 0, step 3), which need no approval.
6. **What is taken.** For each candidate, which places use it as their base (`place_source.jsonl`, the `JUDGED`
   table in `tools/places/sources_match.py`). Two major cities never share a base; any place may take buildings,
   quarters and kits of another's source as donors, mixed and matched.

Black Marsh & Valenwood's places are poor sources as a rule; a place another mod can give is drafted from that mod,
and how a piece is used is read from another mod first.

## 4. Each serious candidate measured and looked at, outside and in

A candidate is serious once its site or its buildings could meet the list, and its look is not ruled out by
section 1. Donor buildings are looked at the same way. For each:

1. **Its bundle.** `python3 -m tools.places extract <source_id>` takes a row of `newworld/places/sources.jsonl` or
   `newworld/places/sources_mined.jsonl`. A place with no row (a Skyrim city's walled worldspace, a mod not in our
   stack) gets one in `sources.jsonl`: `source_id` (`candidate.<name>` for one under evaluation), `title`,
   `plugins` (the load order to read, the candidate's plugin last), `worldspace` (`<plugin>:<form id>`), `areas`
   (`[{"x", "y", "r"}]` in game units round the centre) or the cells, `follow_doors: true` so its rooms come with
   it, and `notes` saying it is a candidate; a plugin not in the stack is read from
   `out/places/catalogue/plugins/<name>/`. Check a city's pin is its walled worldspace, not only its location
   cells, or every count is wrong. Extraction, look daemons and place checks share the heavy lock: run one
   extraction at a time, read `python3 -m tools.places.heavy_lock status` first, run long ones in the background
   under `tooling/job_guard.sh`, and stop your own look daemon with `look --source stop` when done.
2. **Measured.** `python -m tools.places look --source <source_id> units --ring <radius_m>`: houses with rooms
   (each room's name and size), beds, work stations, docks and boats, walls, towers, shrines, farms, the pieces by
   class and by culture (Nordic, Imperial, orc, Dunmer, Argonian), the people and their roles. Plugins not held are
   read with `tools.argonia_world.esm`.
3. **Seen outside.** `look --source <source_id> overview --ring <radius_m>`, `at`, `section` and `survey`, and stills
   along its streets at eye height. Read each still cold, as a stranger would, before judging it against the list
   ([place-look](../place-look/SKILL.md)).
4. **Seen inside.** `look --source <source_id> in <room> overview` (the room by its cell id or the name its door
   shows; `units` lists them): from above with the ceiling cut and from its door at eye height, the source cell as it
   stands, as place-look shows a copied room; every view verb works there. In the studio the same rooms open from
   a door on the Source side (Go inside), once the candidate is in the `similar` list of the place's `place.json`.
   For every serious base and donor building, write of each room: furnished or bare, lit or dark, whose culture, and
   whether it matches the outside.
5. Every serious base and every donor building is seen, outside and in, before the answer is written; the answer
   has no place for what was not looked at. A candidate that will not load is made to load (its mod fetched and
   given a source row, the piece that fails to convert fixed or reported to the lead as a tool fault the same
   hour), and one that truly cannot be seen is left out of the options. A tool gap is written only after the
   tool's help and code were searched for it.

## 5. Graded on look, site and buildings, apart

Three grades per candidate, each good, fair or poor, with a sentence of evidence:

- **Look**: does it read as the culture of section 1 in its stills, inside and out? Poor rules it out as a base.
- **Site**: does its siting, water, slope, walls and spine match section 1? A walled hill town is poor for a coastal
  estuary port however fine its buildings.
- **Buildings**: is there a room behind each door, is each room the size and material its outside promises, does
  each door fit a person, do fronts face streets, how many shells are shut or stand alone?

Then the **share kept**: of the building pieces inside the ring (from `units` by class: buildings, walls, docks,
ruins; trees, plants and clutter are not counted), the share that stays as made (kept, relabelled or moved whole)
against the share swapped or pruned. Count it from `units` with the culture split; say the count's inputs. Under
half kept sends the choice to a custom build from kits (section 0) or the hand-placed option (section 7). The grades size the adaptation: good is light
(swaps, a few prunes, rooms furnished for our people); fair re-plans some buildings and adds rooms to shut shells;
poor designs the settlement again (`place-design` in full) before any building is touched.

## 6. Each option written as a plan

An option is a base and its donors:

- **Base**: the source carried whole, which part of it (its footprint, a carry radius round the one structure or
  layout worth keeping), its grades and its share kept.
- **Donors**: each addition (a building with its rooms and door pair, a quarter, a dock, a wall run, a kit) with the
  source it comes from; another city's source may give them. Mixing donors is how two places sharing pieces stay
  unlike each other.
- **What the list still lacks** after base and donors, and which skill adds it.

## 7. Always beside it, the place placed by hand

Every answer carries the option of the place **designed and placed by hand from components**, written as a real plan:

- **Its centre**: the square, quay or spine the place stands round, on our ground (`place-design`).
- **Its whole buildings**: each one named with its source, lifted with its door pair and its furnished rooms, and
  placed as its author made it to stand: doors as designed ([place-doors](../place-doors/SKILL.md)), each piece used
  for what it was made for, nothing Nordic chosen for what we author; a building no source gives is made by our kits.
- **Its kit pieces**: what is built from a held kit (walls, stairs, platforms, a Xanmeer's tiers), found in
  section 3.2, and built by hand by [place-kit-structures](../place-kit-structures/SKILL.md).
- **What it owes**, each with its skill: layout and functions (`place-design`), placing on our ground
  (`place-site`, `place-look`), rooms with their door pairs (`place-rooms`, `place-doors`), streets, ways in and the
  walking mesh (`place-streets`), routines and furniture (`place-npcs`, `place-interiors`), light (`place-light`).

Weigh it against the best carried option: it wins when the best carried base keeps under half, reads as another
culture, or its site is poor, while the components exist. A carried base gives free what this option must make (the
source's ground shape, walking mesh, walks and patrols, routines on furniture, ways in): count both. It is chosen at
a first draft or a redraft on a new source; a drafted place is changed narrowly (`place-change`).

## 8. The answer and the pin

The answer, returned to the lead with the number of the owner's issue it belongs on, short enough for one comment,
written to the owner's writing rules (`story/design/owner-bar.md`, "Writing"). Each statement ends with how it is
known: (measured), (seen) or (quoted: <source>).

```
<Place>: <its site, one sentence>. Its people build <the look, one sentence>.
Option A - <base> plus <donors>. Look <grade>, site <grade>, buildings <grade>, about <n>% kept. Rooms: <what they are>. Owes: <skills' work>.
Option B - ...
Option H - by hand round <centre>, with <whole buildings and their sources> and <kit>. Owes: <skills' work>.
I recommend <letter>, because <why its look and site fit, a sentence he can test against the stills>.
Record changes the ground forces: <each, or none>.
Reply with the letter, or say what to change.
```

Where the owner has ruled, or the choice is the drafter's call (a minor place), pin it:

1. Add the place to the `JUDGED` table in `tools/places/sources_match.py` with the reason, then
   `python -m tools.places sources-match --pin <place_id>`; set `place.json` `source_id`. The match files are written
   by that tool alone, never by hand: it lets a source's row go only when no drafted place is made from it or copies a
   room of it, a kit-built place's rooms included, and `python3 -m tools.places.sources_in_use` proves it in under a
   second after any change of the match, the designs or a room's `copy_of`. A major city's base is checked against `JUDGED` before it is pinned
   (`test_major_cities_never_share_a_source`). For the hand-placed option, pin the source of its main components and
   write `hand-placed` in the plan's `source` line. A chosen mod gets its dependency and register rows.
2. The plan's `source` line (`place-plan`, section 4) carries the source, why, its grades, the share kept, the
   adaptation the grades imply, and its donors.
3. Where a source another place uses is taken, the place laid later writes its `differs` entry (`place-plan`,
   section 3).
4. When something must change to fit, change the cheapest thing with the fewest knock-on effects: a source note,
   then a minor record, before a main-quest text or a drafted place. Where the record clashes with the ground, the
   record changes (by `place-research`); the place is not moved.
