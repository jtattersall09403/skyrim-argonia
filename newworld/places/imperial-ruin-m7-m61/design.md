# Calvian Waystation: the design

This page sets out what Calvian Waystation is to a player: how it is made, its part in a playthrough, what it holds
and gives, and the brief for its build from the city kits. Nothing on it is built yet. The owner asked on 20 December
2026 (#131, item 44) that it be built whole, its minor local quests apart, once the new way of placing things works
well, and not before: "Calvian way station: build custom using the imperial ruin kit from the Gideon city build kits."
It is also the slice's first Imperial ruin (owner, #125, 2026-12-14): "use as test case for developing imperial ruins
skills as part of the skills network". Room contents are planned by
[room-programme](../../../docs/design/room-programme.md) when the building starts.

## What it is in our world

A Third Empire staging post on the old way north toward Morrowind, behind the rise north of Jal-Veesa, roofless and half sunk in mud:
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
2. The standing gate arch, `RuinGate`, facing south toward Jal-Veesa over the rise, the arch whole: the landmark a
   player sees on cresting the rise.
3. One corner a `KeepStub` tower, roofless, where the scavengers' leader sleeps; the opposite corner a lean-to of the
   scavengers' own (their bedrolls and fire in the wall's lee), dressed from held pieces by `place-interiors`.
4. The plinth with the worn Imperial eagle in the yard's middle, with a hollow under it: the boss chest (record give
   2) and the courier's hoard (hook).
5. Half sunk: the kit's ground patch lowers the yard into mud on the side away from the road; reeds round it.
6. No roof, no interior and no load door, as the record has it ("roofless"); a cellar is not asked for.
7. Everything placed the kit's way (free space found from the real triangles first); nothing Nordic among what is
   added.

## Its part in a playthrough

Measured 2026-12-20 from the records: danger band D4; strength D4 (its boss), reach D3 (from the rootworm stop at
Jal-Veesa), reward D4; hostile. Its record point is 270 m north of Jal-Veesa's (moved there 2026-12-20, below), 270 m
across the marsh on foot from the rootworm stop. No main quest sends the player there; quest 12 of the Chainbreakers'
line, The Catch-Captain, does.

Role: **early warning**. It stands just over the rise north of the first village in a deadly band: found in the
first hours by a player who wanders north, fought later. Its scavengers are fixed at the band (D4, foes about level 35: four in the corners and their leader) and
its reward is the band's in full (tier T4; the boss chest worth at least 700); nothing is softened because it is near
the start (0035).

What it gives, and when:
1. **Warned of**: Jal-Veesa's wardens or a trader on the road tell the player that the scavengers at the old Legion
   post kill travellers, by name and direction (a line for `talk-write` at Jal-Veesa, from the existing record, no new
   person).
2. **Its danger plain before it hurts**: the scavengers' fire smoke over the rise, and a stripped body on the slope
   before the arch.
3. **The return**: the four scavengers and their leader, the boss chest in the plinth's hollow (gives 0 to 2), and the
   courier's hoard: Legion pay and a courier's sealed dispatch, a hook for a later quest.

Not a second copy: Nenria, its neighbour to the south, is an Ayleid ruin of the dead; Calvian is a ruin held by the
living, a fight against people.

## Its people

The record: no residents; scavengers sleep in its corners (`people`, `present`), four of them and their leader (gives
0 and 1). They are a band with no beds of the place's own and no patrol beyond the yard, as South Watch's smugglers are.
Their names and gear come from `place-people` and `place-stock` at the build.

## Ties

- The Chainbreakers' line, quest 12, The Catch-Captain (`story/design/quests/lines/chainbreakers-newworld.md`):
  Ah-Kesh camps here with hired scavengers, his strongbox (Expert lock) in the plinth's hollow, holding the key to the
  cellar at Julo. The boss and the chest of the record are his when the quest runs; the build gives the spots.
- The landmark find `cache.fit.imperial-ruin-m7-m61` (`newworld/sources/caches.jsonl`): a Legion courier who fled the
  waystation lies dead on the tower beside it; its spot is set again by the caches stage at the next world run.

No tie is invented here. Hooks, for minor local quests not written until the owner asks: the hoard
a Legion courier hid in the plinth; a scavenger who wants a witness (the record's `hooks`).

## Where it stands

Moved 2026-12-20 from the map's mark, which stood 91 m from Jal-Veesa's centre and 59 m from its nearest placed
object, to 270 m north of the centre (world -85627, 194888; cell -11, 23), behind the rise that hides it from the
village. Measured: seen from none of Jal-Veesa's 185 placed objects at eye height (a line over the world's heights to a
point 4 m above its ground); the site check clean but for the world's walking mesh, which this part of the province
lacks and which the kit build brings; 3% of its footprint steeper than 25 degrees; 249 m from the nearest road, so the
way is across the marsh. The owner agreed the move (#131, 2026-12-20: "Calvian way station: agree with the move."), from his rule that hostiles
are never placed in or right beside a friendly place (`no-hostiles-in-friendly-places`). What gave way: the record's "on the northern
road" (no road runs north of Jal-Veesa), now "behind the rise north of Jal-Veesa", in the record and the Chainbreakers'
line.

## Designed and not yet built

Everything on this page.
