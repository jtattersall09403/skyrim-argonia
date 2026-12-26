---
name: world-creatures
description: The new world's creatures, hostile people and critters changed by rows over the fixed base - one kind swapped or removed, cells placed again, the countryside's calm animals, wild life round built places, insects' landings and swarms, encounters along the ways at their spacing, how a creature behaves and the name it shows. Use when a creature or an encounter of the open world is added, moved, removed, renamed or reported wrong; world-build runs the stage.
---

# The world's creatures

One of the patches over the fixed base that [world-build](../world-build/SKILL.md) runs (its sections 1, 2 and 5 hold here). The design and its
numbers are [ecology](../../../docs/design/ecology.md). A place's own people, animals and critters are its own files' (`place-npcs`,
`place-grounds`).

The creatures change only by a row of `newworld/sources/ecology_patches.jsonl`, laid by the `ecology-patch` stage
(`tools/newworld/ecology/patch.py`) from the base (`out/newworld/plugin/placed/ecology`) into `out/newworld/plugin/ecology`, which
everything after it reads. With no rows the patched ecology is the base byte for byte.

## The rows

Every row names `why` and `by`; a `swap` or `remove` may name `cells` to act there only.

| `op` | Fields | What it does | Code, in `tools/newworld/ecology/` |
|---|---|---|---|
| `swap` | `from`, `to` | every creature of one record made another in place: position, rotation, identity and form id kept, the band actor copied with the new record's own toughness | `patch.py` |
| `remove` | `base` | every creature of one record, or every critter spawner of one base with its landing markers, taken out with nothing in its place | `patch.py` |
| `replace` | `cells` | those cells placed again by the placer's rules (the cells a place change touched); every earlier row is then applied again inside them, and outside them may only add what was not there | `patch.py` |
| `relabel` | `kind`, `hostile`, optional `base` | every creature of that kind (of that one record only, with `base`) counted hostile or calm (How a creature behaves, below) | `patch.py` |
| `thicken` | | the countryside's calm animals at the province's own density: each cell short of Skyrim's calm animals per cell of its like class, times its habitat's ratio, is given groups of its region's own calm kinds; every creature is kept, clear of roads and places; every calm kind a region's plan gives is placed there at least once | `thicken.py` |
| `unhide` | | every calm walking kind stands where a walker sees it, on open ground of its habitat lower than itself, by its bindings row's measured `stands`; `thicken` keeps the same rule. Both measure cover by the grass's median blade, never its tallest | `seen.py` |
| `approach` | `places: "built"` | a built place's own wild life round its ways in and along the roads near it, at the surrounding country's density, Skyrim's village counts the floor: insects and birds as critter spawners only, a bird critter at every way in; no actor its people would fight, no wild animal inside a town, and no hostile near a way in or on any held cell of a place held since the creatures were laid | `approach.py`, `foes.own_ground` |
| `swarm` | `per: 4, hist: 5, ring: [3, 14], cap: 12` | every torchbug spot of the wilds grown to a swarm within the night spawner's leash | `swarm.py` |
| `landing` | `marker`, `spawners`, `per`, optional `ring` [near, far], `lift` (units) | that many landing markers round every critter of those spawner records, each its `lift` above the ground at its own spot (over water, above the surface), in `ecology/landing`: flying insects die at once with no plant of Skyrim's list or landing marker in reach | `patch.py` |
| `relook` | | every placed hostile person drawn from a look whose winning record (the load order's last override) is Unaggressive, or is a test actor of Skyrim's, redrawn from its group's looks in place | `looks.py` |
| `foes` | | the main quest's ways through D1 and D2 given D1 encounters of animals and minor monsters (a ford, a nest; people or the dead only from a lore group whose `npc_encounters.json` row gives `on_ways` with its local reason), within reach of the way at Skyrim's number a km along its roads, 69 m from anything a place built | `foes.py` |
| `foes` | `mode: "spacing"` | every road, path and stretch of open land of bands D1 to D5 given encounters of the same kinds at the cell's band, so a traveller meets one at the band's spacing (`newworld/sources/encounter_spacing.json`) | `foes.py` |

**The order of the rows**, from the top of the file down:

1. An `approach` row stands before the `landing` row, so its insects get their landing markers.
2. A new `remove` row stands after every row that shares animals out and just before the first `foes` row: earlier than a sharing row it moves
   the animals of cells far off, and the lane fails it. One that takes nothing out is named wrong and fails too.
3. A `foes` row stands last, and its laying stays in `tools/newworld/ecology/waylay.py`, never in a module an earlier row reads, so the
   stage's prefix cache serves every row before it and a change of the foes reruns their rows alone.

**What a run lays again.** Only the cells whose own reads changed since the last run (`tools/newworld/ecology/window.py`, which
records them in `out/newworld/ecology-cells.json`): the heights, slope or habitat of the cell, its plants, a travel landing in it, a
new `remove` row's cells, the cells near a built piece, person or critter spawner of a place that moved, and the reach of a place's ways
in where those changed. A pot, a lamp or a plant moved in a place's dressing lays nothing. Every other line stays to the byte, and the
rules count what stands there. A change of a rule's code, a roster, a rate or any other row reaches every cell: make it with the
other changes of its kind, in one run. A new read of the stage is given its cells in `window.take`, or it lays the whole world.

**A place newly held** (its row in `newworld/sources/terrain_held.json`) takes nothing out by itself. Its `remove` rows do, one a record, each
with its `base` and exactly the cells it stands in:

- the wild creatures and critter spawners in every cell the place's `land.jsonl` reshapes, and the hostiles in its held cells, as
  `python -m tools.newworld.ecology.place check` lists them ("inside a place, on its carried ground"; "hostile in a held or landing cell"). A spawner's
  landing markers go with it;
- the wild harvest plants wherever the place moved the ground 15 units or more (`ecology.place.ground_moved`), its edge cells too:
  `python -m tools.newworld.ecology.patch lane --removes` lists each one left with its base and cell.

Never a `replace` row for this, which also lays the cells' harvest plants again.

**Form ids.** Every thing keeps the form id the ledger (`out/newworld/ecology-fids.json`, by shard kind and id) gives it, so a form
id in a save names the same thing from run to run, and a new thing never takes an id once given.

**A new op** that lays or moves a creature tries each spot by the placer's own test (`place.RowJudge`, the check's `row_faults`),
gives it the band actor of the cell it lands in, and counts every actor of that cell against the band's cap.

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

## The name it shows

A creature's shown name is one row: `shown_name` (and `shown_replaces`, the author's word it replaces) on the kind in
`newworld/sources/ecology/bindings.json`. The `ecology-patch` stage writes it on the kind's band copies (the base's actors are never
placed again, so a rename reaches them only there), the places writer on the world file's records, and the loot check reads the same
row: a renamed kind's copies must carry that name and fail with the author's. A lane that renames a kind runs
`pytest tools/tests/test_newworld_ecology_loot.py` and the small world, whose esm stage runs the loot check, before it lands.

## Before it lands

A count of what was laid proves nothing the checks hold (bands, caps, the prey gap, the roster).

1. `python -m tools.newworld.ecology.patch plan` prints each row's count (swapped, removed; kept, added, removed per replaced
   cell) without writing; the stage prints the same before it writes.
2. A lane that changes a row, an op, a kind's name or a rule the ecology reads (a region's roster in
   `newworld/sources/ecology/regions/` among them) runs `python -m tools.newworld.ecology.patch lane` under
   `tooling/job_guard.sh`: the stage and every check over its rows, into a scratch plugin folder beside main's, main's
   game files untouched. It lands only on all PASS. New `remove` rows alone are proved with no lay by `lane --removes`: every check on main's standing output less those creatures,
   failing on any fault main's output has not already (about three minutes).
3. A region's roster also names the soundscape's insects and birds, so the same lane runs
   `python -m tools.newworld.soundscape design` and commits `newworld/sources/soundscape/regions.json` with the roster.
4. A change to how dense the world's hostiles are is judged by `python -m tools.newworld.ecology.spacing measure --eco <the lane's
   ecology>` against the design's targets (ecology.md, Encounter spacing), before and after.

What the checks fail: a row no patch touches that differs from the base's by a byte, or a form id given twice; a placement,
harvest or roster fault; a mod's creature on a vanilla race whose gait and voice are jarring for the animal, unless reviewed onto the animation audit's allow
list; a loot name unlike the bindings row's; a region or habitat under nine tenths of its density target; a region's kind, or a
built place's country's, more than half hidden; a way short of its encounters; a look that is Unaggressive or a test actor; a built
place with a hostile nearer its arrival than Skyrim's median, any approach actor, any other wild creature on its carried ground, or
a point of its walks or a way in without a day insect or bird near (the place check's own small-life test, run over the world being
made). The `approach` row reads each built place's arrival, ways in, walks, own ground and own critters, so a place's change to
those makes the stage stale.
