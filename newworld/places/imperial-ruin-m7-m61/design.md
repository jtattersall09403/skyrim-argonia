# Calvian Waystation: the design

This page sets out what Calvian Waystation is to a player: how it is made, its part in a playthrough, what it holds
and gives, and the brief for its build from the city kits. Nothing on it is built yet. The owner asked on 20 December
2026 (#131, item 44) that it be built whole, its minor local quests apart, once the new way of placing things works
well, and not before: "Calvian way station: build custom using the imperial ruin kit from the Gideon city build kits."
It is also the slice's first Imperial ruin (owner, #125, 2026-12-14): "use as test case for developing imperial ruins
skills as part of the skills network". Room contents are planned by
[room-programme](../../../docs/design/room-programme.md) when the building starts.

## What it is in our world

A Third Empire staging post on the northern road toward Morrowind, north of Jal-Veesa, roofless and half sunk in mud:
a low stone wall and a standing gate arch in a field of reeds, and a plinth with a worn Imperial eagle. Built for the
Legion's couriers; empty since the Legion marched out at the secession, its metal stripped (the record's `overview`,
`history`, `economy` and `look` notes). The Empire's forty years of road-building in Black Marsh, and its failure, are
lore (quoted: `story/lore/black-marsh-province.md:100`; `story/lore/topics/history-timeline.md:68`). Scavengers sleep
in its corners as they pass.

## How it is made

Custom, from the owner's city kits, by his choice (place-source, section 0), taken in by `place-kit-intake`.

**What the Imperial ruin kit offers** (`/home/ubuntu/codex-city-kit-builder`, read 2026-12-20; module docstrings and
`register_parts`):
- `kits/blackwood/breach.py`, "Imperial wall and tower remains": the ruined castle of Giovesse. Wall runs on a 6.4 m
  scarp grid, each a surviving height trace: `RuinFall`, `RuinRake`, `RuinScarp`, `RuinTooth`, `RuinBreach`,
  `RuinLoophole` (a wall with a window) and `RuinGate`; towers `KeepBelfry`, `KeepRiven`, `KeepBeacon`, `KeepStub`,
  `KeepOratory`, each with its corner heights and its arches whole or broken to a springer; `KeepWard`, `RuinHaunch`
  and `RuinScree` (fallen stone); partial arches grow from a surviving jamb.
- `kits/blackwood/southwatch.py`, "A leaning Imperial signal tower and its dry approaches": Gideon South Watch
  (`imperial-ruin-m25-m85`, taken in whole): the drum, its apron, stone bank flights (`DeltaGrade`, `DeltaSeat`),
  pile jetties and the hatch seat of its cellar (`DeltaCellar`).
- `kits/blackwood/southcellar.py`: South Watch's cellar, one underground load destination of five bays.
- `kits/blackwood/outpost_parts.py`: a small rubble scatter and the watchtower's registration.
- `kits/blackwood/hamlet.py`: gable houses at the foot of the Imperial ruin.
- `cities/gideon/outposts.py` shows how South Watch is set on the map: the Watch article and `Ruin` and `RuinScree`
  pieces placed round it.

**The brief for the kit build.**
1. A walled yard about 40 m across (the record's footprint), its low wall from `RuinFall`, `RuinRake` and `RuinTooth`
   runs, broken in two places by `RuinBreach`; `RuinScree` and `RuinHaunch` where it fell.
2. The standing gate arch, `RuinGate`, facing the northern road, the arch whole: the landmark seen from the road.
3. One corner a `KeepStub` tower, roofless, where the scavengers' leader sleeps; the opposite corner a lean-to of the
   scavengers' own (their bedrolls and fire in the wall's lee), dressed from held pieces by `place-dressing`.
4. The plinth with the worn Imperial eagle in the yard's middle, with a hollow under it: the boss chest (record give
   2) and the courier's hoard (hook).
5. Half sunk: the kit's ground patch lowers the yard into mud on the side away from the road; reeds round it.
6. No roof, no interior and no load door, as the record has it ("roofless"); a cellar is not asked for.
7. Everything placed the kit's way (free space found from the real triangles first); nothing Nordic among what is
   added.

## Its part in a playthrough

Measured 2026-12-20 from the records: danger band D4; strength D4 (its boss), reach D3 (from the rootworm stop at
Jal-Veesa), reward D4; hostile. Its record point is 91 m from Jal-Veesa's, 506 m from Reed-Sill Weir, 541 m from
Stormhold, 1.6 km from Helstrom. No main quest sends the player there.

Role: **early warning**. It stands by the first village's northern road in a deadly band: seen in the first hours,
fought later. Its scavengers are fixed at the band (D4, foes about level 35: four in the corners and their leader) and
its reward is the band's in full (tier T4; the boss chest worth at least 700); nothing is softened because it is near
the start (0035).

What it gives, and when:
1. **Seen first**: the gate arch from the road north of Jal-Veesa.
2. **Warned of**: Jal-Veesa's wardens or a trader on the road tell the player that the scavengers at the old Legion
   post kill travellers, by name and direction (a line for `talk-write` at Jal-Veesa, from the existing record, no new
   person).
3. **Its danger plain before it hurts**: the scavengers' fire smoke and a stripped body by the road before the arch.
4. **The return**: the four scavengers and their leader, the boss chest in the plinth's hollow (gives 0 to 2), and the
   courier's hoard: Legion pay and a courier's sealed dispatch, a hook for a later quest.

Not a second copy: Nenria, its neighbour to the south, is an Ayleid ruin of the dead; Calvian is a ruin held by the
living, a fight against people.

## Its people

The record: no residents; scavengers sleep in its corners (`people`, `present`), four of them and their leader (gives
0 and 1). They are a band with no beds of the place's own and no patrol beyond the yard, as South Watch's smugglers are.
Their names and gear come from `place-people` and `place-stock` at the build.

## Ties

None in the records; none is invented here. Hooks, for minor local quests not written until the owner asks: the hoard
a Legion courier hid in the plinth; a scavenger who wants a witness (the record's `hooks`).

## Calls for the owner

1. **Too close to Jal-Veesa.** Its record point is 59 m from the nearest of Jal-Veesa's drafted references and 45 of
   them stand within 100 m (measured from `newworld/places/jal-veesa/spaces/exterior/refs.jsonl`); its 40 m footprint
   reaches to about 19 m from them. A hostile band there breaks his ruling that hostiles are never placed in or right
   beside a friendly place (`no-hostiles-in-friendly-places`). Recommended: move the record north along the northern
   road, out of sight of the village, by `place-research` (`python -m tools.places site imperial-ruin-m7-m61 --at x,y`
   to try a position), before the kit build is placed. The other choice, keeping the spot and making the waystation an
   empty ruin with its scavengers gone, would drop the record's fight and chest.

## Designed and not yet built

Everything on this page.
