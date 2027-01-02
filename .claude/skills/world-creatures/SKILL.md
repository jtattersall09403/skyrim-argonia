---
name: world-creatures
description: The new world's creatures, hostile people and critters changed by edits over the fixed base - one kind swapped or removed, the creatures of named cells laid by today's rules, the countryside's calm animals, wild life round built places, insects' landings and swarms, encounters along the ways at their spacing, how a creature behaves and the name it shows. Use when a creature or an encounter of the open world is added, moved, removed, renamed or reported wrong; world-build holds the edit command.
---

# The world's creatures

Each change here is an edit of the built world ([world-build](../world-build/SKILL.md)). The design and its
numbers are [ecology](../../../docs/design/ecology.md). A place's own people, animals and critters are its own files' (`place-npcs`,
`place-grounds`). A crocodile is placed in water alone: no row, place or text puts one on a bank, a roof or a deck.

The creatures change by a row of `newworld/sources/ecology_patches.jsonl` and an edit over the cells it means:

    tools/newworld/edit.sh creatures --why "..." --cells <cells> | --place <id>

The tool is `tools/newworld/ecology/patch.py`; what stands is `out/newworld/plugin/ecology`. New `swap`, `remove` and `place` rows speak of
single things: they are laid over what stands, and every other creature of the same cells stays to the byte. New rows of any other kind lay the
named cells' creatures from the base and all the rows. Every other cell's creatures stay as they are, whatever a rule, a roster or a row
would now make of them.

## The rows

Every row names `why` and `by`; a `swap` or `remove` may name `cells` to act there only. A `place` row's cells are those of its spots.

| `op` | Fields | What it does | Code, in `tools/newworld/ecology/` |
|---|---|---|---|
| `swap` | `from`, `to`, optional `kind` | every creature of one record made another in place: position, rotation, identity and form id kept, the band actor copied with the new record's own toughness. `kind` where the new record is another kind of animal, which then counts as that kind at its size | `patch.py` |
| `remove` | `base` | every creature of one record, or every critter spawner of one base with its landing markers, taken out with nothing in its place | `patch.py` |
| `place` | `id`, `base`, `kind`, `size`, `hab`, `at`: each spot's `id`, `x`, `y`, `z` and `rz` (radians) | one creature of that record at each spot, where a design says it stands (a lake's monsters, a beast at its den), with the record's own toughness at its band's cap. Each keeps its form id by its row's and its spot's ids, so a spot moved is the same creature. In water, `z` is below the surface and above the bed as built | `patch.py` |
| `replace` | `cells` | those cells laid by the placer's rules of today (the cells a change of a place touched); every earlier row is then applied again inside them, and outside them may only add what was not there | `patch.py` |
| `relabel` | `kind`, `hostile`, optional `base` | every creature of that kind (of that one record only, with `base`) counted hostile or calm (How a creature behaves, below) | `patch.py` |
| `thicken` | | the countryside's calm animals at the province's own density: each cell short of Skyrim's calm animals per cell of its like class, times its habitat's ratio, is given groups of its region's own calm kinds; every creature is kept, clear of roads and places; every calm kind a region's plan gives is placed there at least once | `thicken.py` |
| `unhide` | | every calm walking kind stands where a walker sees it, on open ground of its habitat lower than itself, by its bindings row's measured `stands`; `thicken` keeps the same rule. Both measure cover by the grass's median blade, never its tallest | `seen.py` |
| `approach` | `places: "built"` | a built place's own wild life round its ways in and along the roads near it, at the surrounding country's density, Skyrim's village counts the floor: insects and birds as critter spawners only, a bird critter at each way in; a place whose builder chose no such life (`place-grounds`, Small life) has it taken out by `remove` rows that name its cells; no actor its people would fight, no wild animal inside a town, and no hostile near a way in or on any held cell of a place held since the creatures were laid | `approach.py`, `foes.own_ground` |
| `swarm` | `per: 4, hist: 5, ring: [3, 14], cap: 12` | every torchbug spot of the wilds grown to a swarm within the night spawner's leash | `swarm.py` |
| `landing` | `marker`, `spawners`, `per`, optional `ring` [near, far], `lift` (units) | that many landing markers round every critter of those spawner records, each its `lift` above the ground at its own spot (over water, above the surface), in `ecology/landing`: flying insects die at once with no plant of Skyrim's list or landing marker in reach | `patch.py` |
| `relook` | | every placed hostile person drawn from a look whose winning record (the load order's last override) is Unaggressive, or is a test actor of Skyrim's, redrawn from its group's looks in place | `looks.py` |
| `foes` | | the main quest's ways through D1 and D2 given D1 encounters of animals and minor monsters (a ford, a nest; people or the dead only from a lore group whose `npc_encounters.json` row gives `on_ways` with its local reason), within reach of the way at Skyrim's number a km along its roads, 69 m from anything a place built | `foes.py` |
| `foes` | `mode: "spacing"` | every road, path and stretch of open land of bands D1 to D5 given encounters of the same kinds at the cell's band, so a traveller meets one at the band's spacing (`newworld/sources/encounter_spacing.json`) | `foes.py` |

**The order of the rows**, from the top of the file down:

1. An `approach` row stands before the `landing` row, so its insects get their landing markers.
2. A new `remove` row stands after every row that shares animals out and just before the first `foes` row: earlier than a sharing row it moves
   the animals of cells far off, and the lane fails it. One that takes nothing out is named wrong and fails too.
3. A new `swap` or `place` row stands at the very end, after the `foes` rows, and so does a `remove` row for what a `foes` row laid. Where a
   `remove` clears ground that a `place` fills, the `remove` comes first.
4. A `foes` row stands after every other row but those, and its laying stays in `tools/newworld/ecology/waylay.py`, never in a module an earlier row reads, so the
   rows before it are worked out once and served from their cache.

**The cells to name.** A `swap`, `remove` or `replace` row: the cells it names, or every cell that holds the record where it names none. A place's change
(its ways in, its walks, its own ground, a person or a critter spawner of its own): `--place <id>`, with the cells 1 round it where its ways
run out. A rule or a rate (`thicken`, `foes`, a roster): the region or the ways he asked to have changed. A pot, a lamp or a plant moved in
a place's dressing asks for nothing.

**A place newly held** (its row in `newworld/sources/terrain_held.json`) takes nothing out by itself. Its `remove` rows do, one a record, each
with its `base` and exactly the cells it stands in:

- the wild creatures and critter spawners in every cell the place's `land.jsonl` reshapes, and the hostiles in its held cells, as
  `python -m tools.newworld.ecology.place check` lists them ("inside a place, on its carried ground"; "hostile in a held or landing cell"). A spawner's
  landing markers go with it;
- the wild harvest plants wherever the place moved the ground 15 units or more (`ecology.place.ground_moved`), its edge cells too:
  `python -m tools.newworld.ecology.patch lane --over` lists each one left with its base and cell.

Never a `replace` row for this, which also lays the cells' harvest plants again.

**Form ids.** Every thing keeps the form id the ledger (`out/newworld/ecology-fids.json`, by shard kind and id) gives it, so a form
id in a save names the same thing from run to run, and a new thing never takes an id once given.

**A new op** that lays or moves a creature tries each spot by the placer's own test (`place.RowJudge`, the check's `row_faults`),
gives it the band actor of the cell it lands in, and counts every actor of that cell against the band's cap.

## How big a foe may be

A region's roster gives a kind one size class, and the kind's records may differ in length ten times over. So a foe's band goes by
its own record's body, measured from its mesh in its race and at its height (`tools/newworld/ecology/bodies.py`, held in
`newworld/sources/ecology/bodies.json`):

| Band | The longest foe it holds | Skyrim's measure |
|---|---|---|
| D1 | 5.0 m | the giant frostbite spider of Bleak Falls Barrow, its first dungeon: 4.6 m |
| D2 | 8.3 m | its mammoth, the longest thing that walks its open ground |
| D3 to D5 | any | |

1. Bind a kind to its records, then run `~/.argonia/venv/bin/python -m tools.newworld.ecology.bodies --write` and read each new record's
   length beside Skyrim's animals, before a roster names the kind. A record with no measured body fails its test.
2. Give a kind that lives in D1 or D2 at least one record short enough for them. The placer and the encounters of the ways draw only the
   records that fit the cell's band, and a kind with none that fits is not met there.
3. A foe that stands in a band too gentle for it is swapped in its own spot for one of its region's foes that fits. Where it stands beside a
   way, the new one's reach (`foes.reach_m`) covers the way as the old one's did, or the way loses an encounter.
4. The placer's check fails a longer foe in D1 or D2, with its length. A beast that never attacks may be any length anywhere.

## How a creature behaves

Every creature behaves as its author made it, as a carried building keeps what its maker gave it: the writer copies its record's
aggression, confidence, assistance, ring, factions and packages and changes none of them.

- Read each author's record before binding a kind. A kind the plan calls calm is bound only to records its authors made
  Unaggressive (an aggressive record is left out, and its copies swapped for a calm record of the same animal); a kind whose
  records all attack is hostile (`relabel`).
- Any other behaviour is a `behaviour.override` in the kind's bindings row with its `why`; the world's read-back fails a copy
  unlike its author's without one (`verify.py` `behaves_as_authored`).
- A hostile counts as an encounter only where its record attacks and its reach covers the way: its attack radius whenever its aggro
  radius behaviour is on, whatever its aggression (Skyrim's wolf is aggression 0 with a 21 m radius). A kind a `relabel` row calls
  calm never counts. Read each record's AI data before counting a kind as one the player meets.
- A look added to a people group in `bindings.json` is first checked by `python3 -m tools.newworld.ecology.looks audit`
  (aggression above 0, no `Warehouse*` or `Test*` editor id).

## Where a creature's blows land

Precision makes a bite, a claw or a tail hurt only where that part of the body reaches. It picks a block by the body part data of the
creature's race and by the name of the attack. Our blocks are `newworld/sources/precision/blocks.json`, one a kind of body, written into the
Precision row by `tools/newworld/precision.py write`. `precision measure` reads every placed kind; a boss or a creature of a quest gets a row
in `bosses.json` and is read by name with `precision_fit measure`.

1. Find what each attack strikes with in its own animation: the bones that swing while the blow is out (`tools/newworld/hkanim.py` reads the
   clip and its `weaponSwing` times). An attack's name says nothing: the sabre cat's `AttackRight1` is its left paw.
2. See whether those bones carry flesh in this creature (`precision_fit bones <boss>`). A creature that borrows a body often wears nothing on
   the bone that its owner bites with.
3. Lay each shape on the flesh, from the mesh's own points: `precision_fit.wanted`, or `lay` between two points. A shape is its bone's
   capsule multiplied, or a ball of 4.8 units where the bone has none, so its width is `RadiusMult`. `Radius` only shortens it.
   `precision_fit show <boss>` says how much of the flesh is inside.
4. Give every shape of one swing the same `ID`, or the blow lands once for each shape. Where the animation swings one limb and then another,
   each limb has its own number. Where it swings the same limb twice, one shape without an `ID` may land both times.
5. An attack over an area (a breath, a cloud, a stamp) stays in no block and is listed in the boss's `area`.
6. A creature whose flesh asks for other bones than its body's kind gets its own copy of the body part data and its own block. A block whose
   copy isn't made yet says what it waits for (`waits`) and isn't written into the row.

`precision check` refuses a bone that isn't there, a shape with no width, a blow without a shared `ID` and a boss's attack that nobody placed.

## The name it shows

A creature's shown name is one row: `shown_name` (and `shown_replaces`, the author's word it replaces) on the kind in
`newworld/sources/ecology/bindings.json`. A `creatures` edit over the cells that hold the kind writes it on the kind's band copies, the places writer on the world file's records, and the loot check reads the same
row: a renamed kind's copies must carry that name and fail with the author's. A lane that renames a kind runs
`pytest tools/tests/test_newworld_ecology_loot.py` and `tools/newworld/edit.sh small`, whose world file runs the loot check, before it lands.

## Before it lands

A count of what was laid proves nothing the checks hold (bands, caps, the prey gap, the roster).

1. `python -m tools.newworld.ecology.patch plan` prints each row's count (swapped, removed; kept, added, removed per replaced
   cell) without writing; the edit prints the same.
2. A lane that changes a row, an op, a kind's name or a rule the ecology reads (a region's roster in
   `newworld/sources/ecology/regions/` among them) runs `python -m tools.newworld.ecology.patch lane` under
   `tooling/job_guard.sh`: the tool and every check over its rows, into a scratch plugin folder beside main's, main's
   game files untouched. It lands only on all PASS. New `swap`, `remove` and `place` rows are proved with no lay by `lane --over`: they are laid over main's
   standing output, as the edit lays them, and every check fails only on a fault main's output has not already (about three minutes).
3. A region's roster also names the soundscape's insects and birds, so the same lane runs
   `python -m tools.newworld.soundscape design` and commits `newworld/sources/soundscape/regions.json` with the roster.
4. A change to how dense the world's hostiles are is judged by `python -m tools.newworld.ecology.spacing measure --eco <the lane's
   ecology>` against the design's targets (ecology.md, Encounter spacing), before and after.

What the checks fail: a row no patch touches that differs from the base's by a byte, or a form id given twice; a placement,
harvest or roster fault; a foe longer than its band holds; a mod's creature on a vanilla race whose gait and voice are jarring for the animal, unless reviewed onto the animation audit's allow
list; a loot name unlike the bindings row's; a region or habitat under nine tenths of its density target; a region's kind, or a
built place's country's, more than half hidden; a way short of its encounters; a look that is Unaggressive or a test actor; a built
place with a hostile nearer its arrival than Skyrim's median, any approach actor, or any other wild creature on its carried
ground. The `approach` row reads each built place's arrival, ways in, walks, own ground and own critters: after a change to
those, the place's cells are named in a `creatures` edit where the wild life round it should follow.
