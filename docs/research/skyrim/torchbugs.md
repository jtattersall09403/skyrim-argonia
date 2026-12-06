# Torchbugs: why our world showed almost none, and how Skyrim does it

Measured on 2026-12-06 from Skyrim.esm, Skyrim's own script sources, and the game files of our world as they stood
that day (the world file and the places file).

## How Skyrim makes torchbugs

A torchbug is not placed in the world. Skyrim places an invisible spawner, and the spawner's script
(`CritterSpawn`) makes the bugs when the player comes near.

- The spawner used for night insects is `critterSpawnInsects_ManyNocturnalOnly` (Skyrim.esm 0D96C3). Its list of
  insects is `critterInsectsNocturnal` (0C5203): the torchbug `CritterFirefly` (0C2D3F) and the luna moth
  `CritterMothLuna` (02221E), one picked at random for each insect. Its settings: from 20:00 to 23:00 only, three
  insects at most, a 1000-unit leash (14 m), and the player within 4000 units (57 m).
- Skyrim's day-and-night spawners carry two scripts: `critterSpawnInsects_Many` (0C5209) makes moths from 06:00 to
  18:00 and torchbugs from 20:00 to 23:00. `critterSpawnFirefly24x7` (0DDF4C) makes up to two torchbugs at any hour.
- The spawner waits while it is loaded and checks every two seconds. It spawns its whole batch once the player is
  within 57 m, the hour is inside its window and the weather is not rain or snow. It never spawns in rain.
- Each new torchbug (script `FireFly`) or moth (script `critterMoth`) then looks for a landing spot: a reference of
  any base in Skyrim's moth plant list, `AAAMothPlantTypes` (06F3F7), within 1000 units of its spawner. The list
  holds 35 of Skyrim's own plants (mountain flowers, lavender, thistle, hanging moss, nirnroot and so on) and one
  invisible marker, `CritterLandingMarker_Small` (022201). **If the insect finds none, it deletes itself after ten
  seconds.** Bees and Black Marsh's flesh flies use the same script and the same list.
- In Tamriel, 503 of Skyrim's 507 torchbug spawners have such a plant or marker within 1000 units (a median of six).
  Skyrim places 2,427 of the invisible landing markers in Tamriel for places that lack listed plants.
- No mod in our load order changes any of these records or scripts.

## What our world held

- 5,399 spawners that make torchbugs stood in our world (4,465 night-only, 811 day-and-night, 72 single night-only,
  47 at all hours, 7 of the two-script kind), and 10 more at places' Hists. Tamriel has 507. In the marsh regions a
  player standing at a random spot had at least one spawner within 57 m about half to three quarters of the time
  (Nushara Bayou 51%, Ultherus Swamp 67%, Murkwood 71%, Lake Ulaish 75%).
- But only 199 of our 6,378 flying-insect spawners (3%) had a plant of Skyrim's list or a landing marker within
  1000 units. Our world's plants are Black Marsh's and our own copies, none of them on the list. So nearly every
  torchbug the game made deleted itself ten seconds after it appeared. All ten spawners at places' Hists, Teel-Fen's
  among them, had none.
- The weather makes it rarer still: our regions rain or storm between 17% and 56% of the time (Nushara Bayou 50%),
  and torchbugs never come out in rain. That is the same rule as Skyrim's, and we keep it.

## Every earlier fix and what it changed

Each one changed how many spawners stood where, and each was judged by counting spawners in our files. None looked
at whether a spawned bug lived.

- b4bec1f12, 74e6aed3f: Skyrim's critter spawners measured; our density set to Skyrim's.
- 58e99b01b: 500 night spawners per square kilometre of inland still water, and one at every wild Hist.
- 73f8e9e40, 042f7cf8e: each spot a pair of spawners.
- a12eebdf0, f9f94948b: caps per cell, so no cell holds too many.
- 6ae3cd80a, 253f007c0, 6ef2e6365: torchbugs at the proving ground's, Teel-Fen's and Jal-Veesa's Hists and sap pools.

## The cure

Every flying-insect spawner now gets four of Skyrim's own invisible landing markers, 2 to 9 m round it and about
half a metre above it: 25,516 in the world, and four round each spawner a place holds. With them, 6,327 of the
world's 6,378 spawners have a landing spot in reach (99%, against Skyrim's 99%). A check reads the game files and
fails when fewer than 98% of the spawners have one: it read 3% before the cure.
