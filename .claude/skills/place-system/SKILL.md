---
name: place-system
description: The map of Argonia's place skills. What a place draft of ours is (built custom from kits and taken in, or, where the owner allows it, its source carried whole and adapted by hand), the order of work from a place's record to its game files with the sub-skill for each step, who decides what, the working method, the hand-over bar, and how the lead briefs and continues the one agent that owns a place. Read it first, before drafting, changing, checking or handing over any place of the new world, and before briefing a place agent.
---

# The place system

Every place skill is one step of one path. This page is the path and says which skill to open; each skill holds
the recipe for its step.

## What a place draft of ours is

A place is built custom from kits; a source place is used only where the owner allows it for that place. The skill
[place-source](../place-source/SKILL.md), section 0, settles which, and the record says it (`place.json` `kind`: `kit`
or `carried`). Every place looks and feels unique inside and out and is told apart from every other by its silhouette
alone: kits and code are reused, places are never alike.

- **Kit-built**, the way places are made. The city kit (`jtattersall09403/codex-city-kit-builder`) builds the place whole off the game:
  its buildings, walls, roads, bridges, lamps, door leaves and interiors as models of its own, placed at our
  coordinates. We take it in as built and barely adapt it: its models become statics and doors of ours, its
  placements our refs, its terrain patch our ground, its interiors our rooms (`place-kit-intake`). Gideon, Castle
  Giovesse and Gideon South Watch are built so. What the kit's records say (its buildings, their uses, its door pairs)
  is the place as data, and our place records change to match it.
- **Carried from a source**, where the owner allows it. The place's **source place** (a town, camp or ruin of a plugin we hold, chosen as the
  closest match to the place's record) is carried onto our ground **whole**: every source piece inside the footprint
  at one transform and height, the chosen part of the source's ground under it, and what already works in the source
  carried with it (rooms and door pairs, walks, patrols, furniture and idle markers, lights with fixtures, ownership,
  its own walking mesh). The drafter then **adapts it by hand**, looking, until it reads as the record. Where
  `place-source` shows that most of any source would be thrown away, the place is instead **designed and placed by
  hand from carried components**: whole buildings lifted with their door pairs and furnished interiors from the mods we
  hold and vanilla, each piece treated as its author did.

From the doors onward both kinds take the same steps: people, story, light, grounds, dressing, signs, check and walk.

The draft is the place files under `newworld/places/<place_id>/`; the drafter's calls go in `place.json`'s `draft`
block, hand changes through `look commit`. The file contract is `docs/design/place-studio.md`; never write mod
record or asset content into a place file.

Doors, at every step: a building's door is part of the building and is never changed apart from it. The rule and its detail are
[place-doors](../place-doors/SKILL.md)'s.

## Who decides what

- **The place record is the brief.** `python3 -m tools.newworld.place_card <place_id>`: summary, `look`, people,
  promises (`gives`), dangers and what it is made of (`made`). What the record does not support is pruned; what it
  needs and the source lacks is added.
- **Every builder works from the whole of what the world says of the place**: its story, quests, people by race,
  services, law and rulings. Those who model a kit's outside and its rooms are given it before they model anything
  (`place-kit-session`, The kit's row and its brief); whoever furnishes a room or dresses a space is given it for that room or space
  (`place-interiors`, Furnish a place). What the lore, a quest, a ruling or a named person's role fixes is met; the
  record's number of people, its radius and its unnamed households are estimates that the build settles.
- **The place's character is the brief for every layer**: the record's `idea` and `arrival` notes,
  written at `place-plan` step 1 (`docs/design/town-character.md`). People, routines, rooms, dressing, stock, story
  and talk are each made against them.
- **The lead designs a city** as a place in a game (`place-design`): what each building is for, who works it, when
  it is open. A town's or village's design is the drafter's: it goes to the lead when written, and the drafter carries on.
- **The drafter** makes the judgement calls: the source, its grade, how much of its ground to bring, the transform, every
  adaptation, where an added building stands, people's spots, quest spots, what is accepted after looking.
- **The tools** lay the baseline, carry what works, measure and check. Their checks are the floor, never the finish.
- **Hand placement is authoritative** for every later tool, and what is built stays as it is built: a change of either is an edit of that thing (`place-change`).
- **The owner judges look.** He edits and notes the place in the studio; what he changed is never moved again, with
  one exception: a rule of his made after he placed a thing governs it. Where his own placement breaks such a rule
  (a hostile within the distance of a friendly stop), the agent moves it the least distance that meets the rule,
  along the line he chose, and tells him what moved and why.

## The order of work, and which skill to open

At whichever step an agent comes in, two things run beside the steps: its ledger of the owner's rulings
([rulings-ledger](../rulings-ledger/SKILL.md)), written before the first change and settled before every landing; and its worktree, time log
and landing ([place-lane](../place-lane/SKILL.md)).

The owner's standing rulings about one place are also rows of its `rulings.jsonl`, and those about every place rows of
`newworld/places/rulings.jsonl`. Read both with `python -m tools.places rulings <place> [words]` at the start of every
pass, whatever the brief says, and again before every hand-back. The look verbs that add, duplicate or swap a piece
answer with the rulings it breaks or touches (`rulings` in the answer): a line marked BREAKS is undone or changed at
once, never handed back. The draft check and the build's `rulings` check fail on any piece that breaks a machine rule.
A row is `{id, words, source, touches}`; its `rule` field, where one is given, is the machine rule itself (an object the
check reads), never prose: what a ruling means in words goes in `means`.

| Step | What | Skill |
|---|---|---|
| 1 | The place's record: what it is, what it promises, its danger, who lives there by race (its demographics, from its region's); its number of people and its radius early estimates the built place replaces | `place-research` |
| 2 | Read the record as the brief, with the place's lore dossier and UESP page; write the place's character into its record (`idea`, `arrival`; `docs/design/town-character.md`); make the promise list (record, people, quests, each quest state); write `draft.plan` | `place-plan` |
| 2a | A kit-built place, in place of 2b, 3 and 4. The parts below run in the order `place-kit-intake` gives (The order) | `place-kit-intake` |
| | Its kit's session: the register of kits, the programme and brief, the hand-over judged by its pictures, a fault sent back | `place-kit-session` |
| | A small site composed from pieces the game has already | `place-kit-compose` |
| | Its outside: models, bases, refs, plants, door ways; its records, services, signs and people matched to what is built | `place-kit-intake` |
| | Its ground: heights, yards, road ends, banks, paint, the road to the world's, the wilds round it | `place-kit-ground` |
| | Its rooms, with their fires, lamps, built beds and reserved spots | `place-kit-interiors` |
| | Its backs, lanterns, windows and joined streets, and the whole cost of a view | `place-kit-finish` |
| 2b | How the place is made: custom from kits (its programme, brief and silhouette written before anything is modelled, then 2a), or a source the owner allows. A carried place: find and judge the source: site from our record and the region's look first, then the test list; measured and looked at outside and in its rooms, graded on look, site and buildings; each option a base plus donors, beside the option designed and placed by hand from carried components; the answer to the owner; the pin | `place-source` |
| 3 | How much of the source's ground to bring; the baseline laid at one transform; the source's rooms, walks and mesh carried; the place fitted to our ground (mounds, sinks, banks) | `place-site` |
| 3a | The settlement's design, sized to its kind and the source's grade: quarters, the cast (who lives here and why, from the built place, the stories, the culture and the services), a building for every trade, what each door gives the player, a room behind every door, functions where a walker needs them, the first view inside each way in, signs and locks, the table of every building; the landmarks seen from afar | `place-design` |
| 3b | A place the player has to get through (a delve, ruin, cave, mine, tomb, wreck, fort cellar or lair): its size, levels, loops, puzzles and traps, its sheet written before any room | `place-design` (A place the player has to get through); then `place-kit-rooms` |
| | Within 3a, before the cast: who runs the place and how a player can tell, and the state and the Toh-Reel-Ka here | `place-rule` |
| 4 | Adapt to the record and the design: first the like-for-like swap pass by hand (pieces of another culture swapped for held ones that fit, from the piece index, judged by eye), then relabel, prune, move, add (an added building placed where it can be walked to) | `place-adapt` |
| 5 | Rooms: carried, added from one other source, inner doors, names; a room made new from a kit (an empty copy, its door added) or a copied room grown by one; each household its own room (no two rooms near copies); no wall one plain colour | `place-rooms`; `place-kit-rooms` |
| 5a | Doors, outside and in: every building has no door by design or the door it was designed with, kept exactly in its sitting as part of the building, moving, seating and sinking with it, never swapped; each re-pointed to its room, in and back out; arrivals, the name each shows; the door check green | `place-doors` |
| 6 | A town's ways in (its world map marker at the arrival: `world-markers`; each road, landing, travel stop and the arrival designed as a sequence of views to the heart, by town-approaches.md), its streets, lanes and squares; the walking mesh carried from the source; what a hand change does to it; spurs to what is added; patrols | `place-streets` |
| 7 | Every person of the place, any kind, made whole in order (who, base, face and body, voice and shared lines, clothes, what they carry, bed and day with the idle markers and point sounds they live among, service, talk, law, quest use): `place-npcs` is the person's map and owns the base, the day and the services; then the law and the watch | `place-npcs`; `place-law` |
| 7a | Who each person is: race and sex cast near the place's demographics, the record's count and split then set to the cast, each built on a source actor of that race and sex, names, households; written before step 7 is closed | `place-people` |
| 7b | General dialogue for everyone of the place (not a quest's lines): talkers, speaker briefs, lines; written as soon as the place's people and their spots are committed, before hand-over | `talk-write` |
| 8 | Quest things and persons placed where a player finds and recognises them, hostiles and hidden things far from the place's people and out of their sight; the sight test; each quest state built and checkable | `place-story` |
| 9 | The rules then a look: light and fire (lights with fixtures, lanterns, the camp fire) | `place-light` |
| 9a | The grounds: bare ground and every seam where a built piece meets the land dressed along its length, each living Hist's sap pool, small life, stations and a promised shrine, things outdoors | `place-grounds` |
| 9b | The place furnished and dressed, its rooms of any kind and its streets and spaces, by one command and one recipe: planned whole, every list written to Skyrim's amounts and kinds, placed in one run, counted, a sample read at the end; idle markers, point sounds | `place-interiors` |
| 9c | The signs and banners that say whose the place, its locales and its single things are, chosen from the palette (`search palette`) as the place needs | `place-signs` |
| 9d | What the place holds, every promise delivered | `place-stock` |
| 9e | What its heaviest view costs to draw, counted once it is dressed, for a place built from a kit of ours; a carried one stays as it is | `place-kit-finish`, section 4 |
| 10 | Look, probe and act in the studio's 3D scene; many stills on one sheet; the hand-over look | `place-look` (the inner loop of every step) |
| 10a | The place's map read as a check that every building, service and way in is what the record says | `place-check` (step 6) |
| 11 | Verify once at the end: draft check, seat, build with the carried mesh, the build's checks (footing among them), the promises check green | `place-check` |
| 11 (map) | Its far view and its buildings on the world map: made by the update of the play machine that carries the place; nothing is ordered for it | `world-lod` |
| 11a | The walk in the game, only in a session the owner has asked for, after a full update, and only for the new-shape cards; hand-over does not wait on it | `place-walk` (The loop); its film, `walk-film` |
| 11b | What only the owner can judge, and the possible faults nobody has looked into, on his walk checklist | `owner-checklist` |
| 12 | Any change to a drafted place; a fault cured as our other places have it; other drafts for him to compare | `place-change` |
| 12a | The owner's studio notes and edits, answered and closed | `place-notes` |
| 13 | Only when the owner chooses to finalise a save of his own studio edits: record, build, one commit, the Atlas redrawn, lessons, talk for anyone still without lines, report. No step waits on it: the place's game files are made from the agents' committed draft | `place-lessons` (the finalise chain) |

Steps 3 to 10 build against the promise list: each turns its rows `built` with their evidence, and `draft check`
fails what is still unsaid or unbuilt, so nothing promised is first found missing at the end.

Which skill for a common job:

| Job | Open |
|---|---|
| A first draft of a kit-built place | `place-plan`, `place-source` (section 0, the choice), `place-kit-session` (the kit's row and brief), `place-kit-intake` (its table says where 3a comes in), then the table's steps from 5a to 11 |
| A first draft of a carried place | `place-plan`, `place-source`, then the table's steps from 3 to 11 |
| A source questioned, or a place's source to choose | `place-source` |
| What each building is for; a shut shell; a trade with no building | `place-design` |
| A fault seen in the game: grass on a street, a fallen sign, a dark room, a door's text | `place-walk` (where it goes back) |
| Putting any thing in a place, kit-built or carried (furniture, a chest, clutter, a lamp, a sign, a plant, a story thing, a ware) | `place-look`, Placing a thing (the one placing recipe) |
| Moving, sinking or deleting a structure | `place-look` (the hands, `look commit`); what counts as a structure is in `place-site` |
| A post or leg short of our ground | `place-site` (mounds, sinks) |
| A site that is unfit (margin band, too near a place, under water, steep) | `place-plan` (`site`), then `place-site` (`shift`) |
| A source thing that makes no sense for our place | `place-adapt` |
| A carried piece drawn wrong in the game while its record is right (white planes in a crown, mud on a fire's logs) | `place-site` (Lay the baseline, step 6: texture swaps on the mesh we ship) |
| A building or room the story needs | `place-adapt`, then `place-rooms` |
| A dungeon of any kind to design; a puzzle, a trap, or a thing that moves | `place-design` (A place the player has to get through; What moves) |
| A ruin, cave run, hall or chamber no source cell holds as it is (made new from a kit, or a carried room grown) | `place-rooms` (when to make one), then `place-kit-rooms` |
| An outdoor stone structure no source holds whole (a plaza, terrace, shrine platform, quay edge, stone house) | `place-kit-structures` |
| A door: its leaf against its frame, a gap or a crossing, a door in thin air, a door given a room, swapped, moved or scaled; its pair, arrival or the name it shows | `place-doors` |
| A room's fit to its building, its light, water or private flag | `place-rooms` (Fitting the building outside, Cell settings) |
| Whether a thing is a held piece or a made one | `docs/design/skyrim-asset-methods.md` (When a piece is worth making) |
| A kit's outside or its rooms to be briefed; a kit's stone, timber or metal to be made | `place-kit-session` (The kit's row and its brief) |
| A kit-built room to furnish before its city's outside is taken in | `place-kit-interiors` |
| A kit's piece that shows its back, is a hole, or reads plain or wrong | `place-kit-session` (A fault goes back to the kit) |
| A view that costs too much to draw: triangles, draws, textures, lamps | `place-kit-finish` (section 4) |
| Land through paving, spikes before a wall, a cliff at a shore, grass in a kit's street | `place-kit-ground` |
| A person standing at nothing; no sound at a landing, a weir or an inn | `place-interiors`, setting-things (Where people spend the day; Point sounds) |
| Several stills to take at once, or a before and an after | `place-look` (Many stills and one sheet) |
| A form id clash, a rebase stopped on a ledger, a job that waits for the machine | `place-lane` |
| An arcade, an open-sided hall, a porch, a market stall | `place-interiors` (streets and spaces, Covered and open-sided) |
| "Furnish and dress <place>", any room or space of it, its tableware, soft goods, books and hangings | `place-interiors` (Furnish a place); what containers hold, `place-stock` |
| A house the player can buy | `place-npcs` (A house for sale); its room, `place-rooms` |
| A sign or banner: a faction's, a trade's, a household's; swapped for a source's or placed fresh | `place-signs` (Banners and signs) |
| A light, lantern or fire: a glow with no fixture, a dark room, a lantern in the air | `place-light` |
| A sap pool, small life, a station, a shrine, bare ground or a thing outdoors | `place-grounds` |
| A room's walking mesh | `place-streets` (A room's walking mesh) |
| A direction post at a town's fork | `place-streets` (Direction posts in a town) |
| A streets, doors or people check failing | `place-streets` or `place-npcs`, as `place-check`'s table says |
| A place's world map marker: that it has one, its type, its name, where it stands (at its arrival) | `world-markers`; every new place has one |
| A quest thing with no spot | `place-story` |
| A place that reads as parts, not one place; what its people do, say and are known for | the place's character notes (`place-plan`, step 1; `docs/design/town-character.md`) |
| An owner's note | `place-notes` |
| Who runs a place, whose its banners and guards are, the state or the Toh-Reel-Ka in it | `place-rule` |
| The play machine to be updated, wholly or fast | `play-machine-update` |

Read `docs/design/consistency.md` before any work: one world, told the same everywhere, and which side changes when two disagree.

## The working method

- **One agent at a time owns a place**, a `place-drafter`, from the record to the hand-over (or one change to a
  drafted place), and works through it iteratively: do, look, judge, do more. Everything a successor needs is in STATE.md and the ledgers.
- **A short STATE.md** for the place (at most 50 lines, current truth: what the place is, the source and transform,
  what is done, the last check verdicts, what is next, decisions made) lives beside its notes and is kept current,
  as is the lane's state file (Done with shas, Next) under `~/.argonia/state/`.
- **A place lands in pieces, what others wait on first**: its people and their factions, its quest spots and its
  map marker land before its dressing and stock, each piece as soon as it is green, and the lane's state file says
  who waits on what (a quest lane on a spot, the map on a marker).
- **Eyes and hands for the layout, code for the furnishing.** A place's streets, its plan and a carried place's
  adapting are worked in the scene: look (`look overview`, `at`, `section`), measure (`look probe`), change one thing, look
  again. Furnishing and dressing, indoors and out, are authored for the whole place, placed by code in one run and
  judged by count (`place-interiors`). Measure for truth, look for judgement.
- **Distances are game units, written with their metres, converted by the tool.** The game measures in units,
  70 to a metre (Bethesda's scale: a unit is 1.428 cm), and a cell is 4,096 units (58.5 m) a side. Every distance
  written down, in a note, a fault row, a verdict, a caption, a hand-back or a report to the owner, has its unit and
  its metres together, as the tools print it ("3,186 units (45.5 m)"). Convert with `python3 -m tools.game_units
  <units>`, never in your head: 3,186 units is 45 m, not 3.2 km. The walk's ledgers and captions refuse a distance without its unit, or metres that do not
  match the units beside them (`python3 -m tools.game_units lint "<text>"` shows the conversion). Every skill that
  measures (the world's, a place's, a walk's) works to this line.
- **Every change is tested against "did this break something that worked?"**: a joint that met, a door that
  landed, a walk that ran, a person's spot that was reached.
- **Real shapes, not boxes.** A piece is its mesh in its pose: its feet, the surfaces stood on, its eaves, a tree's
  root collar, a stair's end lines. A box is only a first reject.
- **Many captures from many sides**, at eye level and from above, with sections on two axes. Routine before and
  after looks at a small size; full size for a final judgement. A place is never judged from one or two views.
- **Question every capture.** Ask whether it shows its subject (out of frame, behind a crown, the camera inside a
  solid); a failed capture is retaken. Nothing is called missing or broken until a `look probe` agrees. When
  something looks impossible, suspect the viewer first (`look truth`).
- **What the studio cannot show, the game walk does.** Grass is judged on the `strip` sheets that draw it; light,
  physics settling, music and door text are judged in the game on the place's walk (`place-walk`), never from a
  studio still.
- **Heavy steps once**, at the end (`place-lane`, Heavy jobs beside other lanes').
- **Fix the class, not the case.** When a tool misleads, blocks or cannot show what is needed, mend it with its test
  (or name the fault exactly for a tool lane) and say it once in the skill that owns it; then carry on.
- **Never bend a place to a check, or a check to a place.** A check that disagrees with how Skyrim does it is the
  tool's fault. A finding seen to be right as built is accepted with its reason (`place-check`), never hidden.

## The 90 per cent bar

The bar is for the built place: its buildings outside and inside, their furnishing and their dressing, and the kits they are
made of. Each piece of that work is taken to 90 per cent and handed over. This is the one bar for every sitting and loop
of the skills that build.

Everything else is outside it and is finished only when it has no known gap: quests, people, dialogue, routines, services,
stock, law, the walking mesh, doors, lights, sounds and records are delivered as their skills and the owner's rulings say.
A gap found in one of them is cured, never written as "left at 90". Authoring too: a place's record and design are finished
only when they are right (`place-research`, A minor place is a discovery).

A piece of the built place reaches 90 so:

- **Rooms and streets are finished by their counts and the checks in code**, with no still taken. At the place's end one sample drawn by code (one room in eight, one street or
  space in eight, at least three of each) is read cold, and a fault seen in it becomes a check over every room and street (`place-interiors`, step 9).
- **The buildings have one reader sitting** with no brief (an `inspector` or a `reader`), which returns every finding.
- **Cured from it:** what is plainly broken (a thing floating, sunk, through a wall, on the floor when it is made to
  hang, a hole, a door walled over), what stops a player, what breaks a ruling of the owner's, and what makes a room or
  place not read as what it is. Each is cured once, at the tool or kit that made it, for every place.
- **Every other finding** (taste, small variety, a mark a few points under Skyrim's, slivers, one more prop) is one
  line in the work's log under "left at 90".
- **One check** of the views that showed the cured faults, that each cure took. Then hand over and start the next owed
  item.

A reader's mark is a guide, never a gate. The tool checks pass as each skill says, and a still that is taken is read tile by tile.

## The hand-over bar

The place's agent states how far each item stands at the start of its work, every 30 minutes while it works, whether it
moved or not, and at hand-over:

`python3 tooling/place_progress.py set <place> outside=85 "<why, in one line>" talk=none "<why>" --by "<agent>"`

- A figure is the measured share done of that item's own count (rooms at Skyrim's fullness of all rooms, people with
  their talk of all people), read at that moment, with the count in its reason. `none`: the place has no such thing;
  `done`: finished.
- Name every item still short of its bar each time, for each is shown to the owner with its own hour.
- Say of an item only what you measured in this sitting: words copied out of a file or an older report are the old
  figure.
- Where `furnishing` is stated, the command first reads against Skyrim's the rooms that changed since they were last
  read (seconds a room, nothing is placed); a room still short holds the figure under 90: furnish it, never state over
  it.

The items make two figures, each a chart of the owner's:

| Figure | Items | Bar |
|---|---|---|
| The built place | `outside` (the buildings from outside alone), `rooms` (the built rooms alone: shell, plan, doors, light), `furnishing` (what is in the rooms, their dressing with it), `dressing` (streets, yards and open spaces) | 90 |
| Everything else | `people`, `routines` (whole days, beds, idle markers), `talk`, `services`, `stock` (with who owns it), `law`, `quests`, `ground`, `build` (walking mesh and the built checks), `doors`, `lights`, `life` (sounds, small life), `records` (with promises) | 100 |

Each of the four built items reaches 90 by itself. Furnishing and dressing are scored in their own items alone: a building or a
room is never marked down for how full or how dressed it is. An item of the second figure is 100 when what the owner asked for
is delivered, his rules and the checks pass and no gap is known, never when a reader finds nothing left to prefer.

Whether it is on main and on the play machine is measured. An item of the second figure under 100 says its gap in its
reason, so that whoever reads it knows what to do next. What is not known is not stated. The charts read the file from
the worktree at once; commit it with the work. A place not in `docs/place-progress/places.json` gets its row at the end.

A place is handed over when all of this holds; the owner may open and edit it in the studio as soon as its files are committed,
with builds and checks run beside his editing:

1. `look <place> probe --all` reports nothing open (accepted faults listed with their reasons).
2. `draft check` PASS, `needs check` PASS, `seat` 0 refs moved, the build's checks green (footing: every leg on the ground, every door clear of it) with accepted
   findings named, `units` and `units --joints` read and every flag mended or accepted (`place-check`).
3. The hand-over look taken and read (`place-look`, The hand-over look): no PLACE tile and no "cannot be walked to"
   left, every fault the 90 per cent bar cures fixed and its view recaptured (`place-check`, step 10), the inspector's
   tables kept. A place that passes its checks and has not had that look is not done.
4. Every sentence of the record's `look` matched to an image that shows it; a line not yet met named.
5. Every named person with a role has a bed, a work spot and a sleep package (who has none: `place-npcs`, Beds decide the people); every quest thing and person at the
   place has a spot a player finds and recognises (`place-story`).
6. A place sharing its source with a place laid earlier passes `look <place> versus <other>` read whole (the same
   views of both on one sheet), confirming what its plan's `differs` fixed.
7. Each new shape of the place has its card for the walk the owner asks for (`place-walk`, The loop); hand-over does not wait
   on it.
8. The place furnished and dressed: `furnish <place>` ends with nothing left to do (`place-interiors`).
9. The last change of the place's files is made into what is built (`built check <place>` clean) and checked (`verify <place>`); `python3 -m tools.places
   handover <place_id>` says "built check current" (the consistency stage's rule, `edits/` aside).
10. Every note the owner submitted is answered and closed (`notes done`), its change landed on main over his open
   session: `handover` fails while one stays open past its answer time. No step waits on his studio review, Save
   or finalise: the place goes on to its game files from the agents' committed draft. His studio is his to use when he
   wishes; Save and finalise are his alone, and an agent never finalises, above all over his studio edits.
11. Every person of the place has general lines at hand-over (step 7b, `talk-write`); quest lines come when each
   quest is built.
12. The ledger of rulings checks ok (`rulings-ledger`, The ledger), and the hand-back names each structure added or
   swapped in the pass and, for each, the rulings rows it was held to (`rulings <place> <its words>`), with how it
   meets each.

## Planner sessions: how the lead runs place work

- **Start a stretch of place work with the scout** ([rulings-ledger](../rulings-ledger/SKILL.md), The list): the list is fresh before the first brief goes out.
- **Every brief sets the bar and leaves the agent to reach it** (`tooling/lead-guidance.md`, The bar), measured as the hand-over bar
  above says.
- **Brief a `place-drafter`** with: the place id and its record; the source chosen, or the ask to choose it by `place-source`; the path of the place's STATE.md; what "done" is (the hand-over bar above: every check, the read
  survey, the captures); the owner's own words and its sections of the rulings list (`rulings-ledger`, The brief); and the rule,
  the check and the paths for each call it will meet (`tooling/lead-guidance.md`, In the brief). Never offer running short of room as a reason to stop.
- **A picture the work made anyway goes to the owner's gallery** (`python3 tooling/gallery.py add <place> <still> --title "<what it
  is>" --note "<what it shows>"`), a clean still of the real pieces, with no boxes or labels. No picture is made for it, and no brief asks for one.
- **Continue the drafter while it is warm, succeed it when cold.** Before more work on its place goes to it (the
  owner's notes, a walk's faults), `python3 tooling/agent_idle.py <id>`: exit 0, SendMessage to it; exit 3 (idle past
  the hour its stored context lasts), never wake it: start a new `place-drafter` briefed as above plus
  `agent_idle.py handover <id> --out <file>`. A drafter is never succeeded for its context size: it compacts itself at 400k and stays the same agent. Never two agents on one place at once.
- **Split only tool work** into separate lanes (`deliver`): a tool fault the drafter names becomes a tool lane while
  the drafter carries on.
- **A brief never asks for a full gate**: a lane runs the scoped gate its change reaches.
- **Hand the place to the owner's studio first**: as soon as its files are committed it is his to open and edit;
  builds and checks run beside his editing, never before it.
- **Read the final captures yourself** before telling the owner anything; a passing check is not a look.
- **Record your own calls** as "decided by the lead, for the owner to confirm" in `docs/owner-rulings.md`; never
  wait for him.
- **While the owner is away** the lead decides what would otherwise be put to him, as `tooling/lead-guidance.md` says (While the owner is away).

## How the skills learn

The owner's finalised edits run `place-lessons`, and each walk's lessons go the same way: the sub-skill that owns the
step is rewritten (`place-walk` for what a walk records and how it judges). A skill grown past one job is split (the
[skills README](../README.md)).

## Tested on

Every place change faces the tests in docs/design/what-your-change-is-tested-on.md. Read the section for the change before starting it, and run its command before the change joins main.
